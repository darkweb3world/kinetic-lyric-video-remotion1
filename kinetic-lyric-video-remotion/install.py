#!/usr/bin/env python3
"""install.py - Pasang atau perbarui skill kinetic-lyric-video-remotion tanpa perlu git.

Pemakaian:
  python3 install.py                 # pasang/perbarui ke folder skill agent yang terdeteksi
  python3 install.py --dir <folder>  # pasang ke folder tertentu
  python3 install.py --list          # tampilkan kandidat folder skill

Urutan: jika <folder>/.git ada -> git pull; jika git tersedia -> git clone;
selain itu unduh ZIP dari GitHub dan ekstrak (hanya pustaka standar Python).
"""
from __future__ import annotations

import argparse
import io
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

REPO = "darkweb3world/kinetic-lyric-video-remotion1"
BRANCH = "main"
SKILL = "kinetic-lyric-video-remotion"
HOME = Path.home()
CANDIDATES = [
    HOME / ".claude" / "skills" / SKILL,
    HOME / ".agents" / "skills" / SKILL,
    HOME / ".config" / "opencode" / "skills" / SKILL,
    HOME / ".gemini" / "config" / "skills" / SKILL,
    Path.cwd() / ".claude" / "skills" / SKILL,
    Path.cwd() / ".agents" / "skills" / SKILL,
]


def pick_dir() -> Path:
    for c in CANDIDATES:
        if c.exists():
            return c
    for c in CANDIDATES[:4]:  # root skill agent yang sudah ada
        if c.parent.exists():
            return c
    return CANDIDATES[0]


def git(*args: str) -> int:
    return subprocess.run(["git", *args]).returncode


def install_zip(dest: Path) -> None:
    url = f"https://github.com/{REPO}/archive/refs/heads/{BRANCH}.zip"
    print(f"Mengunduh {url}")
    data = urllib.request.urlopen(url, timeout=120).read()
    zf = zipfile.ZipFile(io.BytesIO(data))
    root = zf.namelist()[0].split("/")[0]
    tmp = dest.parent / f".{SKILL}-tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    zf.extractall(tmp)
    src = tmp / root
    dest.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        target = dest / item.name
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
        shutil.move(str(item), str(target))
    shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        for c in CANDIDATES:
            print(("[ada] " if c.exists() else "      ") + str(c))
        return 0

    dest = Path(a.dir).expanduser() if a.dir else pick_dir()
    dest.parent.mkdir(parents=True, exist_ok=True)
    has_git = shutil.which("git") is not None

    if (dest / ".git").exists() and has_git:
        print(f"Memperbarui {dest}")
        rc = git("-C", str(dest), "pull", "--ff-only", "origin", BRANCH)
    elif has_git and not dest.exists():
        print(f"Memasang ke {dest}")
        rc = git("clone", "--depth", "1", f"https://github.com/{REPO}.git", str(dest))
    else:
        print(f"Memasang/memperbarui (ZIP) ke {dest}")
        install_zip(dest)
        rc = 0
    if rc != 0:
        print("Git gagal, mencoba lewat ZIP...")
        install_zip(dest)

    ok = (dest / "SKILL.md").exists() and (dest / "assets" / "templates" / "remotion-starter" / "src" / "scenes.tsx").exists()
    print(("\nTerpasang: " if ok else "\nGAGAL, file tidak lengkap: ") + str(dest))
    if ok:
        print("Cek lingkungan render: python3 " + str(dest / "scripts" / "doctor.py"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
