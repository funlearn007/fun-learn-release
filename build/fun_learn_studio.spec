# PyInstaller spec — builds the single program users run.
#   Windows : dist/FunLearnStudio.exe      (one file, no console window)
#   macOS   : dist/Fun Learn Studio.app    (one app; zipped by the workflow)
#   Linux   : dist/FunLearnStudio          (one file; released as FunLearn-linux-x64 / -linux-arm64, also for Chromebooks)
# Run from the repo root:  pyinstaller --noconfirm build/fun_learn_studio.spec
# Only build/stage/ (made by build/stage.py and checked by build/release_gate.py) and studio/ go in.
import os, sys
from PyInstaller.utils.hooks import collect_submodules, copy_metadata

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))
STAGE = os.path.join(ROOT, "build", "stage")
STUDIO = os.path.join(ROOT, "studio")
ICON_DIR = os.path.join(ROOT, "build", "icon")
if not os.path.isfile(os.path.join(STAGE, "manifest.json")):
    raise SystemExit("Run build/stage.py (and build/release_gate.py) first.")

sys.path.insert(0, STAGE)
PKG = "fun_learn"   # the web app's package
datas = [
    (os.path.join(STAGE, PKG, "templates"), f"{PKG}/templates"),
    (os.path.join(STAGE, PKG, "static"), f"{PKG}/static"),
    (os.path.join(STAGE, "content"), "content"),
]
for name in ("USER_GUIDE.md", "default_settings.json", "build_info.json", "secure_minimums.json", "manifest.json"):
    datas.append((os.path.join(STAGE, name), "."))
# Linux: the launcher icon (the app copies it to ~/.local/share/icons on first start)
if sys.platform.startswith("linux") and os.path.isfile(os.path.join(ICON_DIR, "icon.png")):
    datas.append((os.path.join(ICON_DIR, "icon.png"), "."))
# the manifest also lists the app's .py files: ship them as data too, so Security check can verify them
for fn in os.listdir(os.path.join(STAGE, PKG)):
    if fn.endswith(".py"):
        datas.append((os.path.join(STAGE, PKG, fn), PKG))

# package version info, so Security check can compare module versions
for pkg in ("Flask", "Werkzeug", "Jinja2", "MarkupSafe", "itsdangerous", "click", "blinker", "PyYAML"):
    try:
        datas += copy_metadata(pkg)
    except Exception:
        pass

icon = None
if sys.platform == "darwin" and os.path.exists(os.path.join(ICON_DIR, "icon.icns")):
    icon = os.path.join(ICON_DIR, "icon.icns")
elif sys.platform == "win32" and os.path.exists(os.path.join(ICON_DIR, "icon.ico")):
    icon = os.path.join(ICON_DIR, "icon.ico")

a = Analysis(
    [os.path.join(STUDIO, "fun_learn_studio.py")],
    pathex=[STUDIO, STAGE],
    datas=datas,
    hiddenimports=collect_submodules(PKG) + ["appinfo", "updater", "selfcheck", "yaml"],
    excludes=["pytest", "IPython", "numpy", "pandas", "matplotlib", "PIL", "bandit", "pip_audit", "setuptools", "pip"],
    noarchive=False,
    optimize=0,
)
if sys.platform.startswith("linux"):
    # every Linux has its own libgcc_s; the build machine's copy can need a newer C library (glibc) than older
    # Linux / Chromebooks have, and the app would not start there (build/check_glibc.py checks this)
    a.binaries = [b for b in a.binaries if not os.path.basename(b[0]).startswith("libgcc_s.so")]
pyz = PYZ(a.pure)

if sys.platform == "darwin":
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="FunLearnStudio", console=False,
              upx=False, icon=icon, target_arch=os.environ.get("TARGET_ARCH") or None)
    coll = COLLECT(exe, a.binaries, a.datas, name="FunLearnStudio", upx=False)
    with open(os.path.join(STAGE, "build_info.json"), encoding="utf-8") as f:
        import json
        version = json.load(f)["version"]
    app = BUNDLE(coll, name="Fun Learn Studio.app", icon=icon, bundle_identifier="org.funlearnstudio.app",
                 version=version,
                 info_plist={"CFBundleShortVersionString": version, "CFBundleVersion": version,
                             "NSHighResolutionCapable": True, "LSMinimumSystemVersion": "11.0"})
else:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="FunLearnStudio", console=False,
              upx=False, icon=icon, runtime_tmpdir=None)
