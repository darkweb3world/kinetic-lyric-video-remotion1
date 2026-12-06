#!/usr/bin/env python3
"""install.py - Pasang atau perbarui skill kinetic-lyric-video-remotion.

Pemakaian:
  python3 install.py                 # pasang/perbarui ke folder skill agent yang terdeteksi
  python3 install.py --dir <folder>  # pasang ke folder tertentu
  python3 install.py --list          # tampilkan kandidat folder skill

Skill berada di subfolder repo (SUBDIR). Pemasang mengambil repo (git clone ke folder
sementara bila git ada, selain itu unduh ZIP), lalu menyalin isi subfolder itu ke folder
skill. Perintah yang sama dipakai untuk memperbarui. Hanya pustaka standar Python.
"""
from __future__ import annotations

import argparse
import io
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

REPO = "darkweb3world/kinetic-lyric-video-remotion1"
BRANCH = "main"
SUBDIR = "kinetic-lyric-video-remotion"  # folder skill di dalam repo ("" bila di akar)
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


def fetch_git(tmp: Path) -> Path | None:
    if not shutil.which("git"):
        return None
    dst = tmp / "repo"
    r = subprocess.run(["git", "clone", "--depth", "1", "--branch", BRANCH,
                        f"https://github.com/{REPO}.git", str(dst)])
    return dst if r.returncode == 0 else None


def fetch_zip(tmp: Path) -> Path:
    url = f"https://github.com/{REPO}/archive/refs/heads/{BRANCH}.zip"
    print(f"Mengunduh {url}")
    data = urllib.request.urlopen(url, timeout=120).read()
    zf = zipfile.ZipFile(io.BytesIO(data))
    root = zf.namelist()[0].split("/")[0]
    zf.extractall(tmp / "zip")
    return tmp / "zip" / root


def skill_root(repo_dir: Path) -> Path:
    for cand in ([repo_dir / SUBDIR] if SUBDIR else []) + [repo_dir]:
        if (cand / "SKILL.md").exists():
            return cand
    raise SystemExit(f"SKILL.md tidak ditemukan di {repo_dir}")


def copy_into(src: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        if item.name == ".git":
            continue
        target = dest / item.name
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
        if item.is_dir():
            shutil.copytree(item, target)
        else:
            shutil.copy2(item, target)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--zip", action="store_true", help="paksa unduh ZIP walau git ada")
    a = ap.parse_args()
    if a.list:
        for c in CANDIDATES:
            print(("[ada] " if c.exists() else "      ") + str(c))
        return 0

    dest = Path(a.dir).expanduser() if a.dir else pick_dir()
    action = "Memperbarui" if (dest / "SKILL.md").exists() else "Memasang"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        repo_dir = None if a.zip else fetch_git(tmp)
        if repo_dir is None:
            repo_dir = fetch_zip(tmp)
        src = skill_root(repo_dir)
        print(f"{action} {dest}  (sumber: {REPO}/{SUBDIR or '.'})")
        if (dest / ".git").exists():
            shutil.rmtree(dest / ".git")  # sisa instal lama dari clone penuh
        copy_into(src, dest)

    ok = (dest / "SKILL.md").exists() and (dest / "assets" / "templates" / "remotion-starter" / "src" / "scenes.tsx").exists()
    print(("\nTerpasang: " if ok else "\nGAGAL, file tidak lengkap: ") + str(dest))
    if ok:
        print("Cek lingkungan render: python3 " + str(dest / "scripts" / "doctor.py"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
