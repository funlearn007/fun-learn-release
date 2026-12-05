"""Fun Learn Studio — the one program users run.

A small window with six buttons. The web app runs inside this same program (no extra windows, no terminal):

  1  Start app        start the app and open it in the browser
  2  Stop app         stop it (the practice timer pauses — it only counts time spent on the page)
  3  Update app       download the newest release from GitHub (checked with SHA-256) and restart into it
  4  User guide       how to use the app
  5  Security check   module security check (integrity, module versions, advisories, settings)
  0  Quit             stop the app and close the window

Options (for testing / the release workflow):
  --source DIR        run from a folder made by build/stage.py instead of the packaged files
  --selftest FILE     no window: start the server, load the login page, run the checks, stop; write the result to FILE
"""
import os, queue, socket, sys, threading, time, traceback, webbrowser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appinfo  # noqa: E402
from appinfo import APP_NAME, OS, bundle_dir, build_info, data_dir, settings  # noqa: E402

LOCK_PORT = 47651          # single-instance lock (127.0.0.1 only)
HOST = "127.0.0.1"         # the app only answers on this computer


def _args(argv):
    opts = {"source": None, "selftest": None, "updated": None}
    it = iter(argv)
    for a in it:
        if a in ("--source", "--selftest", "--updated"):
            opts[a[2:]] = next(it, None)
    return opts


OPTS = _args(sys.argv[1:])
if OPTS["source"]:
    os.environ["FUN_LEARN_SOURCE"] = os.path.abspath(OPTS["source"])


def _prepare_data():
    d = data_dir()
    os.makedirs(d, exist_ok=True)
    if OS != "Windows":
        try:
            os.chmod(d, 0o700)
        except OSError:
            pass
    if not appinfo.FROZEN and bundle_dir() not in sys.path:
        sys.path.insert(0, bundle_dir())      # run from source: import the staged fun_learn package
    os.environ["FUN_LEARN_DATA"] = d
    os.environ["FUN_LEARN_CONTENT"] = os.path.join(bundle_dir(), "content")
    # a windowed program has no console: send messages to a log file in the data folder
    log_path = os.path.join(d, "studio.log")
    try:
        if os.path.getsize(log_path) > 2 * 1024 * 1024:     # keep the log small
            os.replace(log_path, log_path + ".1")
    except OSError:
        pass
    log = os.fdopen(os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600), "a", encoding="utf-8", buffering=1)
    if sys.stdout is None or appinfo.FROZEN:
        sys.stdout = log
    if sys.stderr is None or appinfo.FROZEN:
        sys.stderr = log
    return d


# ===================================================================== single instance
class InstanceLock:
    def __init__(self):
        self.sock = None

    def acquire(self, wait_s=0.0):
        end = time.monotonic() + wait_s
        while True:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            if OS == "Windows" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            try:
                s.bind((HOST, LOCK_PORT))
                s.listen(1)
                self.sock = s
                return True
            except OSError:
                s.close()
                if time.monotonic() >= end:
                    return False
                time.sleep(0.3)

    def release(self):
        if self.sock:
            self.sock.close()
            self.sock = None


# ===================================================================== the web server (in this process)
class Server:
    def __init__(self):
        self.srv = None
        self.thread = None
        self.port = None
        self.app = None

    @property
    def running(self):
        return self.srv is not None

    @property
    def url(self):
        return f"http://localhost:{self.port}" if self.port else None

    def state(self):
        return {"host": HOST if self.running else None, "debug": bool(self.app and self.app.debug)}

    @staticmethod
    def _free(port):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind((HOST, port))
            return True
        except OSError:
            return False
        finally:
            s.close()

    def start(self, out):
        if self.running:
            out(f"✔ Already running at {self.url}")
            return 0
        from werkzeug.serving import make_server
        if self.app is None:
            from fun_learn import create_app
            self.app = create_app()
            self.app.debug = False
        want = settings()["port"]
        port = next((p for p in range(want, want + 30) if self._free(p)), None)
        if port is None:
            out(f"✘ No free port between {want} and {want + 29}.")
            return 1
        if port != want:
            out(f"ℹ Port {want} is busy — using {port}.")
        self.srv = make_server(HOST, port, self.app, threaded=True)
        self.port = port
        self.thread = threading.Thread(target=self.srv.serve_forever, name="web", daemon=True)
        self.thread.start()
        out(f"✔ Fun Learn Studio is running at {self.url}")
        return 0

    def stop(self, out):
        if not self.running:
            out("○ The app is not running.")
            return 0
        self.srv.shutdown()
        self.srv.server_close()
        self.thread.join(timeout=5)
        self.srv = self.thread = None
        out("■ Stopped. (The practice timer only counts time with the page open.)")
        return 0


def _ping(url, path="/login"):
    import urllib.request, urllib.error
    try:
        with urllib.request.urlopen(url + path, timeout=3) as r:  # security-ok: http://localhost (this app)
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


# ===================================================================== actions
class Studio:
    def __init__(self, lock):
        self.lock = lock
        self.server = Server()
        self.update_rel = None

    def start(self, out):
        rc = self.server.start(out)
        if rc == 0:
            for _ in range(20):
                if _ping(self.server.url):
                    break
                time.sleep(0.15)
            out(f"✔ Opening {self.server.url} in your browser …")
            webbrowser.open(self.server.url)
        return rc

    def stop(self, out):
        return self.server.stop(out)

    def update(self, out, confirm):
        import updater
        info = build_info()
        out(f"Installed version: v{info['version'].lstrip('v')}")
        out("Checking GitHub for a newer release …")
        try:
            newer, rel = updater.check(out)
        except Exception as e:
            out(f"✘ Couldn't check for updates: {e if isinstance(e, RuntimeError) else type(e).__name__}")
            return 1
        if not newer:
            out("✔ You have the newest version.")
            return 0
        notes = (rel.get("body") or "").strip().splitlines()
        out(f"★ New version {newer} is available.")
        for line in notes[:12]:
            out("   " + line)
        if not confirm(f"Install {newer} now?\n\nThe app will stop, update and open again. "
                       "Your students, results and settings are kept."):
            out("Update not installed.")
            return 0

        def before_swap():
            self.server.stop(lambda *_: None)

        try:
            cmd = updater.install(rel, out, before_swap)
        except Exception as e:
            out(f"✘ Update stopped: {e if isinstance(e, RuntimeError) else type(e).__name__}")
            out("  Nothing was changed. You can also download the newest version from the release page.")
            return 1
        out(f"✔ Updated to {newer}. Restarting …")
        self.lock.release()
        updater.relaunch(cmd)
        return "quit"

    def security(self, out):
        import selfcheck
        return selfcheck.run(self.server.state(), out)

    def quietly_check_updates(self, notify):
        if not settings().get("check_for_updates") or not build_info().get("release_repo"):
            return
        try:
            import updater
            newer, rel = updater.check()
            if newer:
                self.update_rel = rel
                notify(newer)
        except Exception:
            pass   # offline: no message


# ===================================================================== user guide
def guide_text():
    try:
        with open(os.path.join(bundle_dir(), "USER_GUIDE.md"), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return "# User guide\n\nThe user guide is missing from this copy."


import re  # noqa: E402

LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def resolve_link(target):
    """Guide links like ../../releases/latest/download/x work on GitHub as they are. Inside the app they become
    the full address of this app's release repository (from build_info.json, filled in by the release workflow)."""
    if target.startswith(("https://", "http://")):
        return target
    if target.startswith("../../"):
        repo = build_info().get("release_repo", "")
        if repo.count("/") == 1:
            return f"https://github.com/{repo}/{target[6:]}"
    return None


def show_guide(root):
    import tkinter as tk
    from tkinter import font as tkfont
    win = tk.Toplevel(root)
    win.title("Fun Learn Studio — User guide")
    win.geometry("820x640")
    t = tk.Text(win, wrap="word", padx=18, pady=14, relief="flat")
    sb = tk.Scrollbar(win, command=t.yview)
    t.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    t.pack(fill="both", expand=True)
    base = tkfont.nametofont("TkDefaultFont").actual()
    t.tag_configure("h1", font=(base["family"], 20, "bold"), spacing1=10, spacing3=6)
    t.tag_configure("h2", font=(base["family"], 15, "bold"), spacing1=12, spacing3=4)
    t.tag_configure("h3", font=(base["family"], 12, "bold"), spacing1=8, spacing3=2)
    t.tag_configure("body", font=(base["family"], 12), spacing3=2)
    t.tag_configure("code", font=("Courier", 11), background="#f2f2f2")
    t.tag_configure("link", foreground="#1a5fb4", underline=True)
    links = []

    def put(text, tag):
        # text with [label](target) links: label stays, a resolvable target is shown as a clickable address
        pos = 0
        for m in LINK.finditer(text):
            t.insert("end", text[pos:m.start()], tag)
            url = resolve_link(m.group(2))
            if url and m.group(2).startswith("../../releases/latest/download/"):
                t.insert("end", url, (tag, "link", f"link{len(links)}"))
                links.append(url)
            elif url:
                t.insert("end", m.group(1) + " (", tag)
                t.insert("end", url, (tag, "link", f"link{len(links)}"))
                t.insert("end", ")", tag)
                links.append(url)
            else:
                t.insert("end", m.group(1), tag)
            pos = m.end()
        t.insert("end", text[pos:] + "\n", tag)

    for line in guide_text().splitlines():
        clean = re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"\1", line.replace("**", "").replace("`", ""))
        if line.startswith("### "):
            put(clean[4:], "h3")
        elif line.startswith("## "):
            put(clean[3:], "h2")
        elif line.startswith("# "):
            put(clean[2:], "h1")
        elif line.startswith("    ") or line.startswith("\t"):
            put(clean, "code")
        elif line.strip().startswith("|"):
            cells = [c.strip() for c in clean.strip().strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue                                   # table separator row
            put("   " + "   ·   ".join(cells), "body")
        elif line.strip().startswith(("- ", "* ")):
            indent = len(line) - len(line.lstrip())
            put(" " * indent + "  •  " + clean.strip()[2:], "body")
        else:
            put(clean, "body")
    for i, url in enumerate(links):
        t.tag_bind(f"link{i}", "<Button-1>", lambda e, u=url: webbrowser.open(u))
        t.tag_bind(f"link{i}", "<Enter>", lambda e: t.configure(cursor="hand2"))
        t.tag_bind(f"link{i}", "<Leave>", lambda e: t.configure(cursor=""))
    t.configure(state="disabled")


# ===================================================================== window
MENU = [("1", "▶  Start app", "start"), ("2", "■  Stop app", "stop"), ("3", "⟳  Update app", "update"),
        ("4", "📖  User guide", "guide"), ("5", "🛡  Security check", "security"), ("0", "✕  Quit", "quit")]


def _label(text):
    """Linux (and Chromebooks): Tk there often has no font with these symbols (📖 🛡 🦫 ▶ ⟳ … become empty
    boxes), so button and title labels are shown as plain words. Windows and macOS show them unchanged."""
    if OS != "Linux":
        return text
    import unicodedata
    out = "".join(ch for ch in text if ord(ch) < 0x2000 or not (unicodedata.category(ch).startswith("S") or ord(ch) >= 0xFE00))
    return re.sub(r"(\S)\s{3,}", r"\1   ", out).strip()


def run_window(studio):
    import tkinter as tk
    from tkinter import font as tkfont, messagebox

    root = tk.Tk()
    info = build_info()
    root.title(f"{APP_NAME}  v{info['version'].lstrip('v')}")
    root.geometry("820x560")
    root.minsize(680, 460)
    big = tkfont.Font(size=15, weight="bold")
    mid = tkfont.Font(size=12)
    mono = tkfont.nametofont("TkFixedFont").copy()
    mono.configure(size=11)
    q = queue.Queue()
    busy = {"on": False}

    top = tk.Frame(root, padx=16, pady=12)
    top.pack(fill="x")
    tk.Label(top, text=_label("🦫  Fun Learn Studio"), font=tkfont.Font(size=20, weight="bold")).pack(side="left")
    status = tk.Label(top, text="○ Stopped", font=mid, fg="#8a8a8a", cursor="hand2")
    status.pack(side="right")

    grid = tk.Frame(root, padx=16)
    grid.pack(fill="x")
    banner = tk.Label(root, text="", font=mid, fg="#9a3412")
    banner.pack(fill="x", padx=16, pady=(6, 0))

    frame = tk.Frame(root, padx=16, pady=10)
    frame.pack(fill="both", expand=True)
    text = tk.Text(frame, font=mono, wrap="word", height=10, relief="solid", borderwidth=1, padx=8, pady=6)
    sb = tk.Scrollbar(frame, command=text.yview)
    text.configure(yscrollcommand=sb.set, state="disabled")
    sb.pack(side="right", fill="y")
    text.pack(side="left", fill="both", expand=True)

    def write(line):
        text.configure(state="normal")
        text.insert("end", line + "\n")
        text.see("end")
        text.configure(state="disabled")

    buttons = {}

    def set_enabled(on):
        for key, b in buttons.items():
            if key not in ("guide",):
                b.configure(state="normal" if on else "disabled")

    def refresh_status():
        if studio.server.running:
            status.configure(text=f"● Running — {studio.server.url}  (click to open)", fg="#1a7f37")
        else:
            status.configure(text="○ Stopped", fg="#8a8a8a")

    def ask(question):
        """Ask on the window's thread and wait for the answer (called from a worker thread)."""
        box = queue.Queue()
        root.after(0, lambda: box.put(messagebox.askyesno(APP_NAME, question, parent=root)))
        return box.get()

    def quit_app():
        if busy["on"]:
            return
        studio.server.stop(lambda *_: None)
        studio.lock.release()
        root.destroy()

    def run(action, label):
        if action == "guide":
            show_guide(root)
            return
        if action == "quit":
            quit_app()
            return
        if busy["on"]:
            return
        busy["on"] = True
        set_enabled(False)
        write("")
        write(f"━━ {label.split('  ', 1)[-1]} ━━")

        def work():
            try:
                if action == "update":
                    rc = studio.update(q.put, ask)
                else:
                    rc = getattr(studio, action)(q.put)
            except Exception as e:
                traceback.print_exc()
                q.put(f"✘ {type(e).__name__}: {e}")
                rc = 1
            q.put(("done", rc))
        threading.Thread(target=work, daemon=True).start()

    def poll():
        try:
            while True:
                item = q.get_nowait()
                if isinstance(item, tuple) and item[0] == "done":
                    busy["on"] = False
                    set_enabled(True)
                    refresh_status()
                    if item[1] == "quit":
                        root.after(300, root.destroy)
                elif isinstance(item, tuple) and item[0] == "newer":
                    banner.configure(text=f"★ Version {item[1]} is available — click  3  Update app")
                    buttons["update"].configure(fg="#9a3412")
                else:
                    write(item)
        except queue.Empty:
            pass
        root.after(100, poll)

    for i, (key, label, action) in enumerate(MENU):
        b = tk.Button(grid, text=_label(f"{key}   {label}"), font=big, height=2, anchor="w", padx=14,
                      command=lambda a=action, l=label: run(a, l))
        b.grid(row=i // 3, column=i % 3, sticky="nsew", padx=6, pady=6)
        buttons[action] = b
    for c in range(3):
        grid.grid_columnconfigure(c, weight=1, uniform="col")

    def on_key(e):
        for key, label, action in MENU:
            if e.char == key:
                run(action, label)
        if e.keysym == "Escape":
            quit_app()

    status.bind("<Button-1>", lambda e: studio.server.running and webbrowser.open(studio.server.url))
    root.bind("<Key>", on_key)
    root.protocol("WM_DELETE_WINDOW", quit_app)
    write(f"Welcome! Press 1 to start.  (Your data folder: {data_dir()})")
    threading.Thread(target=studio.quietly_check_updates, args=(lambda v: q.put(("newer", v)),), daemon=True).start()
    poll()
    root.mainloop()


# ===================================================================== headless self-test (release workflow)
def _walkthrough(url, out):
    """Browser-like run through the app: admin setup, student sign-up, dashboard, an exam page, a picture."""
    import http.cookiejar, re, secrets, urllib.parse, urllib.request
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

    def get(p):
        with op.open(url + p, timeout=10) as r:  # security-ok: http://localhost (this app)
            return r.status, r.read().decode("utf-8", "replace")

    def post(p, data, form_page=None):
        _, html = get(form_page or p)
        data["_csrf"] = re.search(r'name="_csrf" value="([^"]+)"', html).group(1)
        req = urllib.request.Request(url + p, data=urllib.parse.urlencode(data).encode())
        with op.open(req, timeout=10) as r:  # security-ok: http://localhost (this app)
            return r.geturl().replace(url, "")

    pw = secrets.token_urlsafe(12)            # throwaway accounts in a throwaway data folder
    steps = [("admin setup", post("/setup", {"username": "selftest_admin", "display_name": "Admin", "password": pw}), "/login"),
             ("admin login", post("/login", {"username": "selftest_admin", "password": pw}), "/")]
    _, dash = get("/")
    steps.append(("admin dashboard", "/" if "logout" in dash.lower() else "?", "/"))
    post("/logout", {}, form_page="/")
    cj.clear()
    steps.append(("student sign-up", post("/register", {"username": "selftest_kid", "display_name": "Kid", "password": pw,
                                                       "grade": "5"}), "/login"))
    steps.append(("student login", post("/login", {"username": "selftest_kid", "password": pw}), "/"))
    _, dash = get("/")
    exams = sorted(set(re.findall(r'href="(/exam/[^"#?]+)"', dash)))
    steps.append(("learning categories", str(len(exams)), str(len(exams)) if exams else "≥1"))
    rc = 0
    for name, got, want in steps:
        ok = got == want
        out(f"{'✔' if ok else '✘'} {name}: {got}")
        rc |= 0 if ok else 1
    for e in exams[:3]:
        code, page = get(e)
        out(f"{'✔' if code == 200 else '✘'} page {e}: {code}")
        rc |= 0 if code == 200 else 1
    # one picture per learning category, through the app's own picture route (needs the login)
    import json
    with open(os.path.join(bundle_dir(), "manifest.json"), encoding="utf-8") as f:
        files = json.load(f)["files"]
    for e in exams[:3]:
        eid = e.rsplit("/", 1)[-1]
        pic = next((k for k in files if k.startswith(f"content/{eid}/images/")), None)
        if pic:
            code, _ = get(f"/content/{eid}/images/" + pic.split("/images/", 1)[1])
            out(f"{'✔' if code == 200 else '✘'} picture in {eid}: {code}")
            rc |= 0 if code == 200 else 1
    return rc


# ===================================================================== Linux / Chromebook
DESKTOP_ID = "funlearnstudio"


def _desktop_quote(path):
    """Quote a path for the Exec line of a .desktop file. Paths with characters that need escaping there
    (\\ " ` $ % or a line break) get None: no launcher entry rather than a wrong one."""
    if re.search(r'[\\"`$%\n\r]', path):
        return None
    return '"' + path + '"'


def linux_launcher():
    """Linux (and Chromebook Linux): add Fun Learn Studio to the app launcher, so after the first start from the
    Terminal it opens with a click like any other app. Points at wherever this program file is now; rewritten
    only when that changes. Never needed on Windows or macOS."""
    if OS != "Linux" or not appinfo.FROZEN:
        return
    exe = os.path.abspath(sys.executable)
    if _desktop_quote(exe) is None:
        print("launcher entry not written: unusual characters in the app's path")
        return
    share = os.environ.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share")
    apps = os.path.join(share, "applications")
    icons = os.path.join(share, "icons", "hicolor", "256x256", "apps")
    entry = "\n".join([
        "[Desktop Entry]",
        "Type=Application",
        f"Name={APP_NAME}",
        "Comment=Practice and exams for children",
        f"Exec={_desktop_quote(exe)}",
        f"Icon={DESKTOP_ID}",
        "Terminal=false",
        "Categories=Education;",
        "StartupNotify=true",
        ""])
    try:
        src = os.path.join(bundle_dir(), "icon.png")
        dst = os.path.join(icons, f"{DESKTOP_ID}.png")
        if os.path.isfile(src) and not os.path.isfile(dst):
            os.makedirs(icons, exist_ok=True)
            import shutil
            shutil.copyfile(src, dst)
        path = os.path.join(apps, f"{DESKTOP_ID}.desktop")
        try:
            with open(path, encoding="utf-8") as f:
                if f.read() == entry:
                    return
        except OSError:
            pass
        os.makedirs(apps, exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(entry)
        os.replace(tmp, path)
        print(f"launcher entry written: {path}")
    except OSError as e:
        print(f"launcher entry not written: {e}")


def _tk_check(out):
    """The window toolkit (Tk) is inside the app: load it. With FUN_LEARN_SELFTEST_TK=1 (CI, under a virtual
    display) also open and close a hidden window, which proves the bundled graphics libraries work."""
    try:
        import tkinter as tk
        out(f"tk: {tk.TkVersion}")
        if os.environ.get("FUN_LEARN_SELFTEST_TK") == "1":
            r = tk.Tk()
            r.withdraw()
            r.update()
            r.destroy()
            out("✔ Tk window opened and closed")
        return 0
    except Exception:
        out("✘ Tk check failed")
        out(traceback.format_exc())
        return 1


def selftest(path):
    import shutil, tempfile
    lines = []
    out = lines.append
    rc = 1
    tmp = tempfile.mkdtemp(prefix="kes-selftest-")
    os.environ["FUN_LEARN_DATA"] = tmp          # never the user's real data
    studio = Studio(InstanceLock())
    try:
        out(f"bundle: {'frozen' if appinfo.FROZEN else 'source'}")
        out(f"version: {build_info()['version']}")
        rc = studio.server.start(out)
        url = studio.server.url
        codes = {p: _ping(url, p) for p in ("/login", "/setup", "/static/css/app.css")}
        out(f"http: {codes}")
        if rc == 0 and not all(c in (200, 302) for c in codes.values()):
            rc = 1
        if _ping(url, "/does-not-exist") != 404:
            out("✘ 404 page check failed")
            rc = 1
        rc |= _walkthrough(url, out)
        rc |= _tk_check(out)
        import selfcheck
        r_int, _ = selfcheck.integrity(out)
        r_mod, _ = selfcheck.modules(out)
        rc |= r_int | r_mod | selfcheck.settings_check(studio.server.state(), out)
        studio.server.stop(out)
        if _ping(url) != 0:
            out("✘ server still answering after stop")
            rc = 1
    except Exception:
        out(traceback.format_exc())
        rc = 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out(f"SELFTEST {'PASSED' if rc == 0 else 'FAILED'}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return rc


def main():
    if OPTS["selftest"]:
        _prepare_data()
        return selftest(OPTS["selftest"])
    lock = InstanceLock()
    if not lock.acquire(wait_s=15 if OPTS["updated"] else 0):
        try:
            import tkinter as tk
            from tkinter import messagebox
            r = tk.Tk()
            r.withdraw()
            messagebox.showinfo(APP_NAME, "Fun Learn Studio is already open (look for its window).")
            r.destroy()
        except Exception:
            pass
        return 0
    appinfo.migrate_data()   # only now: no other copy is running (an older version's data folder → FunLearnStudio)
    _prepare_data()
    linux_launcher()
    if OPTS["updated"]:
        import updater
        threading.Thread(target=updater.cleanup_old, args=(OPTS["updated"],), daemon=True).start()
    run_window(Studio(lock))
    return 0


if __name__ == "__main__":
    sys.exit(main())
