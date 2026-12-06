#!/usr/bin/env python3
"""Ekstrak frame dari video dan susun jadi contact sheet berlabel waktu.

Pemakaian:
  python3 -I contact_sheet.py <video.mp4> <outdir> [--fps 1] [--cols 4] [--rows 2] [--width 360]

Hasil: <outdir>/frames/f_0001.jpg ... dan <outdir>/sheet_0.jpg, sheet_1.jpg, ...
Tiap sel diberi label detik (mis. "3.0s"). Pakai untuk membedah video referensi
dan untuk QA video hasil render. Perlu ffmpeg dan Pillow.
"""
import argparse
import glob
import os
import subprocess
import sys

from PIL import Image, ImageDraw


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("outdir")
    ap.add_argument("--fps", type=float, default=1.0, help="frame yang diambil per detik")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--rows", type=int, default=2)
    ap.add_argument("--width", type=int, default=360, help="lebar tiap sel (px)")
    a = ap.parse_args()

    frames_dir = os.path.join(a.outdir, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    for old in glob.glob(os.path.join(frames_dir, "f_*.jpg")):
        os.remove(old)

    cmd = [
        "ffmpeg", "-v", "error", "-y", "-i", a.video,
        # select: ambil frame pertama pada/ setelah tiap kelipatan 1/fps detik (waktu tepat, tanpa pembulatan)
        "-vf", f"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,{1.0 / a.fps})',scale={a.width}:-2",
        "-vsync", "vfr",
        "-q:v", "3", os.path.join(frames_dir, "f_%04d.jpg"),
    ]
    if subprocess.run(cmd).returncode != 0:
        print("ffmpeg gagal membaca video", file=sys.stderr)
        return 1

    files = sorted(glob.glob(os.path.join(frames_dir, "f_*.jpg")))
    if not files:
        print("tidak ada frame yang diekstrak", file=sys.stderr)
        return 1

    per_sheet = a.cols * a.rows
    out_paths = []
    for s in range(0, len(files), per_sheet):
        chunk = files[s:s + per_sheet]
        ims = [Image.open(f).convert("RGB") for f in chunk]
        w, h = ims[0].size
        rows = (len(ims) + a.cols - 1) // a.cols
        sheet = Image.new("RGB", (w * a.cols, h * rows), (20, 20, 20))
        for i, im in enumerate(ims):
            x, y = (i % a.cols) * w, (i // a.cols) * h
            sheet.paste(im, (x, y))
            t = (s + i) / a.fps
            d = ImageDraw.Draw(sheet)
            d.rectangle([x, y, x + 64, y + 22], fill=(0, 0, 0))
            d.text((x + 6, y + 5), f"{t:.1f}s", fill=(255, 255, 255))
        p = os.path.join(a.outdir, f"sheet_{s // per_sheet}.jpg")
        sheet.save(p, quality=85)
        out_paths.append(p)

    print(f"{len(files)} frame, {len(out_paths)} sheet:")
    for p in out_paths:
        print(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
