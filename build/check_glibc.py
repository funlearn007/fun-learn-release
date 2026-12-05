#!/usr/bin/env python3
"""Linux only: check that the built app runs on older Linux too (Chromebooks keep old Linux versions for years).

    python build/check_glibc.py dist/FunLearnStudio [--max 2.28]

Looks at the program and every library packed inside it and finds the newest C library (glibc) version any of them
needs. Fails if that is newer than --max. Needs `objdump` (binutils), which GitHub's Ubuntu runners have.
"""
import argparse, os, re, subprocess, sys, tempfile

VER = re.compile(rb"GLIBC_(\d+(?:\.\d+)+)")


def needs(path):
    r = subprocess.run(["objdump", "-T", path], capture_output=True)  # security-ok: fixed tool, file path argument
    return {tuple(int(x) for x in m.decode().split(".")) for m in VER.findall(r.stdout)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exe")
    ap.add_argument("--max", default="2.28")
    a = ap.parse_args()
    limit = tuple(int(x) for x in a.max.split("."))
    from PyInstaller.archive.readers import CArchiveReader
    arc = CArchiveReader(a.exe)
    worst, bad = (0,), []
    with tempfile.TemporaryDirectory() as tmp:
        files = [("(program)", a.exe)]
        for name in arc.toc:
            if ".so" in os.path.basename(name):
                p = os.path.join(tmp, f"{len(files)}.so")
                with open(p, "wb") as f:
                    f.write(arc.extract(name))
                files.append((name, p))
        for name, p in files:
            v = max(needs(p), default=(0,))
            worst = max(worst, v)
            if v > limit:
                bad.append(f"{name} needs glibc {'.'.join(map(str, v))}")
    print(f"checked {len(files)} files · newest glibc needed: {'.'.join(map(str, worst))} (limit {a.max})")
    for b in bad:
        print("✘ " + b)
    if bad:
        print("✘ This build would not start on older Linux / Chromebooks.")
        return 1
    print("✔ Runs on Linux with glibc " + a.max + " or newer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
