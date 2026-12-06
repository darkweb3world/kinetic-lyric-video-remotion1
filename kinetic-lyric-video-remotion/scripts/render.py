#!/usr/bin/env python3
"""render.py - Render proyek video lirik dengan Remotion (draft atau final).

Pemakaian:
  python3 -I scripts/render.py --project ./proyek --draft            # cepat, skala 0.5 -> out/draft.mp4
  python3 -I scripts/render.py --project ./proyek --version 2        # final 1080x1920 -> out/<judul> - final v2.mp4
  python3 -I scripts/render.py --project ./proyek --frames 120-150   # render rentang frame saja

Browser: memakai browser Remotion bila tersedia. Jika unduhan browser Remotion gagal
(jaringan diblokir), otomatis mencoba Chromium lokal (lihat doctor.py).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from doctor import find_local_chrome  # noqa: E402


def run(cmd: list[str], cwd: Path) -> int:
    print("$", " ".join(cmd))
    return subprocess.run(cmd, cwd=cwd).returncode


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--draft", action="store_true", help="skala 0.5, cepat untuk QA")
    ap.add_argument("--version", type=int, default=1, help="nomor versi untuk nama file final")
    ap.add_argument("--title", default="video lirik", help="judul untuk nama file final")
    ap.add_argument("--frames", help="rentang frame, mis. 120-150")
    ap.add_argument("--out", help="path keluaran (relatif ke proyek)")
    ap.add_argument("--muted", action="store_true")
    ap.add_argument("--concurrency", default="2")
    a = ap.parse_args()

    proj = Path(a.project).resolve()
    if not (proj / "node_modules" / "remotion").exists():
        if run(["npm", "install", "--no-audit", "--no-fund"], proj) != 0:
            return 1

    out = a.out or ("out/draft.mp4" if a.draft else f"out/{a.title} - final v{a.version}.mp4")
    cmd = ["npx", "remotion", "render", "src/index.ts", "Main", out, "--codec=h264",
           f"--concurrency={a.concurrency}"]
    cmd += ["--scale=0.5"] if a.draft else ["--crf=18", "--audio-codec=aac", "--audio-bitrate=192k"]
    if a.frames:
        cmd.append(f"--frames={a.frames}")
    if a.muted:
        cmd.append("--muted")

    has_remotion_browser = run(["npx", "remotion", "browser", "ensure"], proj) == 0
    if not has_remotion_browser:
        chrome = find_local_chrome()
        if not chrome:
            print("Tidak ada browser untuk merender. Pasang Chrome/Chromium atau izinkan unduhan browser Remotion.")
            return 1
        print(f"Memakai browser lokal: {chrome}")
        cmd += [f"--browser-executable={chrome}"]
        if "headless-shell" in chrome:
            cmd.append("--chrome-mode=headless-shell")
    rc = run(cmd, proj)
    if rc == 0:
        print(f"\nSelesai: {proj / out}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
