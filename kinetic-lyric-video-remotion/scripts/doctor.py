#!/usr/bin/env python3
"""doctor.py - Cek kesiapan lingkungan untuk merender video lirik.

Pemakaian: python3 -I scripts/doctor.py [--project <folder proyek>]
Memeriksa node/npm/npx, ffmpeg/ffprobe, Pillow, browser Chromium untuk Remotion,
dan (jika --project) node_modules + timeline.json + file media di public/.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
from pathlib import Path


def ver(cmd: list[str]) -> str | None:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        out = (r.stdout or r.stderr).strip().splitlines()
        return out[0] if out else "ok"
    except Exception:
        return None


def find_local_chrome() -> str | None:
    pats = [
        "/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell",
        os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"),
        os.path.expanduser("~/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-mac*/chrome-headless-shell"),
    ]
    for p in pats:
        hits = sorted(glob.glob(p))
        if hits:
            return hits[-1]
    for name in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable"):
        w = shutil.which(name)
        if w:
            return w
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    return mac if os.path.exists(mac) else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project")
    a = ap.parse_args()
    ok = True

    def line(label: str, val: str | None, need: bool = True, hint: str = ""):
        nonlocal ok
        mark = "OK " if val else ("!! " if need else "-- ")
        if need and not val:
            ok = False
        print(f"[{mark}] {label}: {val or 'tidak ditemukan'}" + (f"  -> {hint}" if (hint and not val) else ""))

    line("node", ver(["node", "-v"]), hint="pasang Node.js 18+ (nodejs.org)")
    line("npx", ver(["npx", "-v"]), hint="ikut terpasang bersama Node.js")
    line("ffmpeg", ver(["ffmpeg", "-version"]), hint="pasang ffmpeg dan masukkan ke PATH")
    line("ffprobe", ver(["ffprobe", "-version"]), hint="ikut terpasang bersama ffmpeg")
    try:
        import PIL  # noqa: F401
        pil = "terpasang"
    except Exception:
        pil = None
    line("Pillow (contact sheet)", pil, hint="pip install pillow")
    chrome = find_local_chrome()
    line("browser lokal (opsional)", chrome, need=False,
         hint="tidak wajib; Remotion mengunduh browsernya sendiri bila jaringan mengizinkan")
    if chrome:
        print(f"      bila 'npx remotion browser ensure' gagal, tambahkan:\n"
              f"      --browser-executable=\"{chrome}\" --chrome-mode=headless-shell")

    if a.project:
        p = Path(a.project)
        line("node_modules", "ada" if (p / "node_modules" / "remotion").exists() else None,
             hint=f"jalankan: cd {p} && npm install")
        tl = p / "src" / "timeline.json"
        if tl.exists():
            data = json.loads(tl.read_text(encoding="utf-8"))
            print(f"[OK ] timeline.json: {data.get('durationSec')} dtk, {len(data.get('scenes', []))} adegan")
            need = [data["audio"]] if data.get("audio") else []
            for s in data.get("scenes", []):
                ph = (s.get("props") or {}).get("photo")
                if ph:
                    need.append(ph)
            for f in sorted(set(need)):
                line(f"public/{f}", "ada" if (p / "public" / f).exists() else None, hint="salin file ke public/")
        else:
            line("src/timeline.json", None, hint="buat dengan scripts/lyrics_to_timeline.py")

    print("\nSIAP" if ok else "\nBELUM SIAP: perbaiki baris bertanda !!")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
