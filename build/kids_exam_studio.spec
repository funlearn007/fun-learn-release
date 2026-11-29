# PyInstaller spec — builds the single program users run.
#   Windows : dist/KidsExamStudio.exe      (one file, no console window)
#   macOS   : dist/Kids Exam Studio.app    (one app; zipped by the workflow)
#   Linux   : dist/KidsExamStudio          (one file, used for the CI smoke test)
# Run from the repo root:  pyinstaller --noconfirm build/kids_exam_studio.spec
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
datas = [
    (os.path.join(STAGE, "kids_exam", "templates"), "kids_exam/templates"),
    (os.path.join(STAGE, "kids_exam", "static"), "kids_exam/static"),
    (os.path.join(STAGE, "content"), "content"),
]
for name in ("USER_GUIDE.md", "default_settings.json", "build_info.json", "secure_minimums.json", "manifest.json"):
    datas.append((os.path.join(STAGE, name), "."))
# the manifest also lists the app's .py files: ship them as data too, so Security check can verify them
for fn in os.listdir(os.path.join(STAGE, "kids_exam")):
    if fn.endswith(".py"):
        datas.append((os.path.join(STAGE, "kids_exam", fn), "kids_exam"))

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
    [os.path.join(STUDIO, "kids_exam_studio.py")],
    pathex=[STUDIO, STAGE],
    datas=datas,
    hiddenimports=collect_submodules("kids_exam") + ["appinfo", "updater", "selfcheck", "yaml"],
    excludes=["pytest", "IPython", "numpy", "pandas", "matplotlib", "PIL", "bandit", "pip_audit", "setuptools", "pip"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

if sys.platform == "darwin":
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="KidsExamStudio", console=False,
              upx=False, icon=icon, target_arch=os.environ.get("TARGET_ARCH") or None)
    coll = COLLECT(exe, a.binaries, a.datas, name="KidsExamStudio", upx=False)
    with open(os.path.join(STAGE, "build_info.json"), encoding="utf-8") as f:
        import json
        version = json.load(f)["version"]
    app = BUNDLE(coll, name="Kids Exam Studio.app", icon=icon, bundle_identifier="org.kidsexamstudio.app",
                 version=version,
                 info_plist={"CFBundleShortVersionString": version, "CFBundleVersion": version,
                             "NSHighResolutionCapable": True, "LSMinimumSystemVersion": "11.0"})
else:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="KidsExamStudio", console=False,
              upx=False, icon=icon, runtime_tmpdir=None)
