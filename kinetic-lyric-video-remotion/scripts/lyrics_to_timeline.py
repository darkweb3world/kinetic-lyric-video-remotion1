#!/usr/bin/env python3
"""lyrics_to_timeline.py - Ubah lirik bertimestamp menjadi timeline.json siap render.

Masukan yang didukung:
  --lrc file.lrc   LRC standar [mm:ss.xx] dan LRC enhanced <mm:ss.xx> per kata
  --srt file.srt   subtitle SRT
  --txt file.txt   lirik polos, satu baris per baris lirik (WAJIB --duration;
                   waktu dibagi rata, hanya perkiraan; konfirmasi lewat draft)

Contoh:
  python3 -I scripts/lyrics_to_timeline.py --lrc lagu.lrc --clip-start 42 --clip-end 62 \
      --title "judul kecil" --handle "@namaku" --audio song.mp3 --photos a.jpg,b.jpg \
      --project ./proyek-video

Hasil: <project>/src/timeline.json (atau --out). Dengan --project, audio dan foto
juga disalin ke <project>/public/. Adegan dipilih otomatis dari makna kata
(kamus id/en di bawah), dengan rotasi agar tidak ada tipe sama berturut-turut.
Hasil otomatis adalah titik awal: periksa dan sunting timeline.json bila perlu.
Skrip ini hanya memakai pustaka standar Python.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

# ---------- parsing ----------

LINE_TS = re.compile(r"\[(\d{1,2}):(\d{2})(?:[.:](\d{1,3}))?\]")
WORD_TS = re.compile(r"<(\d{1,2}):(\d{2})(?:[.:](\d{1,3}))?>\s*([^<]*)")
SRT_TS = re.compile(r"(\d+):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d+):(\d{2}):(\d{2})[,.](\d{1,3})")


def ts(m: str, s: str, frac: str | None) -> float:
    base = int(m) * 60 + int(s)
    if not frac:
        return float(base)
    return base + int(frac) / (10 ** len(frac))


def parse_lrc(text: str) -> list[dict]:
    """Kembalikan daftar baris {start, end?, words:[{text, start?}]} berurutan."""
    rows: list[dict] = []
    for raw in text.splitlines():
        line = raw.strip()
        stamps = list(LINE_TS.finditer(line))
        if not stamps:
            continue
        body = LINE_TS.sub("", line).strip()
        words: list[dict] = []
        if WORD_TS.search(body):
            for m in WORD_TS.finditer(body):
                for i, w in enumerate(m.group(4).split()):
                    words.append({"text": w, "start": ts(m.group(1), m.group(2), m.group(3)) if i == 0 else None})
        else:
            words = [{"text": w, "start": None} for w in body.split()]
        for st in stamps:  # satu baris bisa punya beberapa timestamp (chorus berulang)
            rows.append({"start": ts(st.group(1), st.group(2), st.group(3)), "end": None,
                         "words": [dict(w) for w in words]})
    rows.sort(key=lambda r: r["start"])
    return rows


def parse_srt(text: str) -> list[dict]:
    rows: list[dict] = []
    for block in re.split(r"\n\s*\n", text.strip()):
        m = SRT_TS.search(block)
        if not m:
            continue
        g = m.groups()
        start = int(g[0]) * 3600 + int(g[1]) * 60 + int(g[2]) + int(g[3]) / (10 ** len(g[3]))
        end = int(g[4]) * 3600 + int(g[5]) * 60 + int(g[6]) + int(g[7]) / (10 ** len(g[7]))
        body = " ".join(l.strip() for l in block[m.end():].splitlines() if l.strip())
        body = re.sub(r"<[^>]+>", "", body)
        rows.append({"start": start, "end": end, "words": [{"text": w, "start": None} for w in body.split()]})
    rows.sort(key=lambda r: r["start"])
    return rows


def parse_txt(text: str, duration: float, lead: float) -> list[dict]:
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    if not lines:
        return []
    span = max(0.5, (duration - lead) / len(lines))
    return [{"start": lead + i * span, "end": lead + (i + 1) * span,
             "words": [{"text": w, "start": None} for w in l.split()]} for i, l in enumerate(lines)]


# ---------- waktu per kata ----------

def word_weight(w: str) -> float:
    core = re.sub(r"[^\w]", "", w, flags=re.UNICODE)
    vowels = len(re.findall(r"[aiueoAIUEOyY]+", core)) or 1
    return 0.6 + 0.4 * vowels


def time_words(rows: list[dict], song_end: float, max_word: float) -> list[dict]:
    """Isi start/end setiap kata. Kata menyebar proporsional suku kata, tapi
    tidak lebih lambat dari max_word detik per kata (sisa jeda = instrumental)."""
    out: list[dict] = []
    for i, r in enumerate(rows):
        nxt = rows[i + 1]["start"] if i + 1 < len(rows) else song_end
        end = r["end"] if r["end"] is not None else nxt
        end = min(end, nxt) if nxt > r["start"] else end
        ws = r["words"]
        if not ws:
            continue
        if all(w["start"] is not None for w in ws[:1]) and any(w["start"] is not None for w in ws[1:]):
            # LRC enhanced: pakai stempel per kata yang ada, isi sisanya
            known = [w["start"] for w in ws]
            for k, w in enumerate(ws):
                if w["start"] is None:
                    w["start"] = known[k - 1] + 0.2 if k else r["start"]
                    known[k] = w["start"]
            for k, w in enumerate(ws):
                w["end"] = ws[k + 1]["start"] if k + 1 < len(ws) else min(end, w["start"] + max_word * 1.5)
        else:
            weights = [word_weight(w["text"]) for w in ws]
            speak = min(end - r["start"], len(ws) * max_word)
            t = r["start"]
            total = sum(weights)
            for w, wt in zip(ws, weights):
                d = speak * wt / total
                w["start"], w["end"] = t, t + d
                t += d
        line_end = end
        for k, w in enumerate(ws):
            out.append({"text": w["text"], "start": w["start"], "end": w["end"],
                        "lineEnd": line_end, "lastInLine": k == len(ws) - 1, "line": i})
    return out


# ---------- pengelompokan kata menjadi adegan ----------

def chunk_words(words: list[dict], max_words: int, max_chars: int, min_dur: float) -> list[dict]:
    chunks: list[dict] = []
    cur: list[dict] = []

    def flush():
        if cur:
            chunks.append({"text": " ".join(w["text"] for w in cur), "start": cur[0]["start"],
                           "end": cur[-1]["end"], "lineEnd": cur[-1]["lineEnd"],
                           "lastInLine": cur[-1]["lastInLine"], "line": cur[0]["line"]})
            cur.clear()

    for w in words:
        if cur and (w["line"] != cur[0]["line"]):
            flush()
        cand = " ".join(x["text"] for x in cur + [w])
        dur = w["end"] - (cur[0]["start"] if cur else w["start"])
        if cur and (len(cur) >= max_words or len(cand) > max_chars) and (cur[-1]["end"] - cur[0]["start"]) >= min_dur:
            flush()
        cur.append(w)
        _ = dur
    flush()
    return chunks


# ---------- pemetaan makna -> adegan ----------

KEYWORDS: list[tuple[str, list[str]]] = [
    ("bubbles", ["bilang", "katakan", "kata", "pesan", "chat", "kirim", "balas", "tell", "say", "text", "message", "call", "telpon", "telepon"]),
    ("recordButton", ["bicara", "ngomong", "suara", "teriak", "jujur", "akui", "mengaku", "confess", "speak", "talk", "voice", "scream", "rekam", "record"]),
    ("voiceNote", ["dengar", "dengarkan", "denger", "bisik", "nyanyi", "lagu", "hear", "listen", "whisper", "sing", "song"]),
    ("photoHeart", ["cinta", "sayang", "suka", "peluk", "cium", "love", "heart", "hati", "kiss", "hug", "rindu", "kangen", "miss"]),
    ("instaPost", ["dunia", "semua", "lihat", "foto", "kenangan", "world", "everyone", "see", "look", "photo", "memory", "story"]),
    ("inputBox", ["tulis", "ketik", "tanya", "nama", "cari", "write", "type", "ask", "name", "search", "why", "kenapa", "mengapa"]),
    ("avatarIcons", ["aku", "diriku", "sendiri", "pikir", "pikiran", "myself", "thought", "thoughts", "mind", "think"]),
    ("selection", ["pilih", "pilihlah", "hanya", "cuma", "satu", "choose", "pick", "only", "one", "just"]),
    ("colorWipe", ["pergi", "lari", "hilang", "lupa", "run", "go", "gone", "away", "leave", "forget", "lepas"]),
    ("blankCursor", ["diam", "tunggu", "sunyi", "hening", "wait", "silence", "quiet", "still"]),
]
TEXT_ROTATION = ["typewriter", "blurWord", "inputBox", "selection", "markerWord", "typewriter", "blurWord", "swoosh"]
CAPTION_TYPES = {"recordButton", "voiceNote", "photoHeart", "instaPost", "avatarIcons", "swoosh"}


def norm(w: str) -> str:
    return re.sub(r"[^\w]", "", w.lower(), flags=re.UNICODE)


def pick_type(text: str, emphasis: bool, prev: str | None, used_kw: dict, rot: list[int]) -> str:
    toks = [norm(t) for t in text.split()]
    if emphasis:
        cand = "markerPhrase" if len(toks) >= 2 else "markerWord"
        if cand != prev:
            return cand
    for typ, kws in KEYWORDS:
        if typ == prev:
            continue
        if any(t in kws for t in toks):
            # batasi adegan bergambar agar tidak mendominasi
            if used_kw.get(typ, 0) >= 2:
                continue
            used_kw[typ] = used_kw.get(typ, 0) + 1
            return typ
    for _ in range(len(TEXT_ROTATION)):
        typ = TEXT_ROTATION[rot[0] % len(TEXT_ROTATION)]
        rot[0] += 1
        if typ != prev:
            return typ
    return "blurWord"


def props_for(typ: str, text: str, photos: list[str], pidx: list[int], handle: str) -> dict:
    def photo() -> dict:
        if not photos:
            return {}
        p = photos[pidx[0] % len(photos)]
        pidx[0] += 1
        return {"photo": p}

    if typ == "bubbles":
        parts = text.split()
        if len(parts) >= 3:
            third = max(1, len(parts) // 3)
            texts = [" ".join(parts[:third]), " ".join(parts[third:2 * third]), " ".join(parts[2 * third:])]
        else:
            texts = [text] * 3
        return {"texts": [t for t in texts if t][:4]}
    if typ == "markerPhrase":
        parts = text.split()
        half = max(1, len(parts) // 2)
        return {"parts": [{"text": " ".join(parts[:half]), "color": "magenta"},
                          {"text": " ".join(parts[half:]) or parts[-1], "color": "yellow"}]}
    if typ == "markerWord":
        return {"text": text, "color": "magenta"}
    if typ == "colorWipe":
        return {"color": "#FFE600"}
    if typ == "blankCursor":
        return {}
    if typ == "instaPost":
        u = handle.lstrip("@") or "akun.contoh"
        return {"caption": text, "username": u, **photo()}
    if typ in ("photoHeart", "avatarIcons"):
        d = {"caption": text} if typ == "photoHeart" else {"text": text}
        return {**d, **photo()}
    if typ in CAPTION_TYPES:
        return {"caption": text}
    return {"text": text}


def build(args) -> dict:
    src_text = Path(args.lrc or args.srt or args.txt).read_text(encoding="utf-8", errors="replace")
    if args.lrc:
        rows = parse_lrc(src_text)
    elif args.srt:
        rows = parse_srt(src_text)
    else:
        if not args.duration:
            sys.exit("--txt butuh --duration (detik) karena lirik polos tidak punya waktu")
        rows = parse_txt(src_text, args.duration, args.intro)
    rows = [r for r in rows if r["words"]]
    if not rows:
        sys.exit("tidak ada baris lirik bertimestamp yang terbaca")

    song_end = args.clip_end if args.clip_end else rows[-1]["start"] + 4.0
    words = time_words(rows, song_end, args.max_word)

    c0 = args.clip_start or 0.0
    c1 = args.clip_end or song_end
    # hanya kata yang mulai di dalam jendela (kata yang terpotong di awal jendela dibuang)
    words = [w for w in words if w["start"] >= c0 - 0.05 and w["start"] < c1]
    if not words:
        sys.exit("tidak ada lirik di jendela --clip-start/--clip-end")

    # geser ke waktu video: intro hitam di depan
    if args.txt:
        offset = 0.0  # waktu txt sudah termasuk intro
        audio_start = None
    else:
        offset = args.intro - c0
        audio_start = c0
    for w in words:
        w["start"] = max(args.intro, w["start"] + offset)
        w["end"] = min(c1 + offset, w["end"] + offset)
        w["lineEnd"] = min(c1 + offset, w["lineEnd"] + offset)

    chunks = chunk_words(words, args.max_words, args.max_chars, args.min_scene)
    lyric_end = (c1 + offset) if args.clip_end else chunks[-1]["lineEnd"]

    scenes: list[dict] = []
    if args.intro > 0:
        scenes.append({"id": "s000", "startSec": 0.0, "endSec": round(args.intro, 3), "type": "titleCard",
                       "props": {"text": args.title or "", "handle": args.handle or ""}})
    prev = "titleCard"
    used_kw: dict = {}
    rot = [0]
    pidx = [0]
    n = len(chunks)
    for i, c in enumerate(chunks):
        start = c["start"]
        nxt = chunks[i + 1]["start"] if i + 1 < n else lyric_end
        end = nxt
        gap_after = 0.0
        if c["lastInLine"] and nxt - c["end"] > args.gap:
            # jeda instrumental panjang: tahan sebentar, lalu adegan jeda
            end = c["end"] + min(1.0, (nxt - c["end"]) / 2)
            gap_after = nxt - end
        emphasis = c["lastInLine"] and (end - start) >= args.hold_emphasis
        typ = pick_type(c["text"], emphasis, prev, used_kw, rot)
        scenes.append({"id": f"s{len(scenes):03d}", "startSec": round(start, 3), "endSec": round(end, 3),
                       "type": typ, "props": props_for(typ, c["text"], args.photo_list, pidx, args.handle)})
        prev = typ
        if gap_after > 0.05:
            gtyp = "swoosh" if prev != "swoosh" else "blankCursor"
            scenes.append({"id": f"s{len(scenes):03d}", "startSec": round(end, 3), "endSec": round(nxt, 3),
                           "type": gtyp, "props": {}})
            prev = gtyp

    # rapikan: tanpa celah/tumpang tindih, durasi minimum
    for a, b in zip(scenes, scenes[1:]):
        a["endSec"] = b["startSec"]
    scenes = [s for s in scenes if s["endSec"] - s["startSec"] >= 0.08]

    outro_start = scenes[-1]["endSec"] if scenes else args.intro
    if args.outro > 0:
        scenes.append({"id": f"s{len(scenes):03d}", "startSec": round(outro_start, 3),
                       "endSec": round(outro_start + args.outro, 3), "type": "endCard",
                       "props": {"handle": args.handle or "@namamu"}})
    duration = round(scenes[-1]["endSec"], 3)

    tl: dict = {"durationSec": duration, "fps": args.fps, "scenes": scenes}
    if args.audio:
        tl["audio"] = Path(args.audio).name
        # detik audio yang diputar pada detik video 0 (negatif = audio mulai tertunda)
        if audio_start is None:
            tl["audioStartSec"] = 0.0
        elif args.audio_already_cut:
            tl["audioStartSec"] = round(-args.intro, 3)
        else:
            tl["audioStartSec"] = round(audio_start - args.intro, 3)
    return tl


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--lrc")
    src.add_argument("--srt")
    src.add_argument("--txt")
    ap.add_argument("--duration", type=float, help="durasi total (detik), wajib untuk --txt")
    ap.add_argument("--clip-start", type=float, default=0.0, help="detik awal bagian lagu yang dipakai")
    ap.add_argument("--clip-end", type=float, default=0.0, help="detik akhir bagian lagu yang dipakai")
    ap.add_argument("--title", default="")
    ap.add_argument("--handle", default="")
    ap.add_argument("--audio", help="file audio (mp3/wav/m4a); dengan --project ikut disalin ke public/")
    ap.add_argument("--audio-already-cut", action="store_true", help="audio sudah dipotong mulai dari --clip-start")
    ap.add_argument("--photos", default="", help="daftar foto dipisah koma, milik user")
    ap.add_argument("--intro", type=float, default=1.0, help="durasi kartu pembuka hitam")
    ap.add_argument("--outro", type=float, default=2.5, help="durasi kartu penutup")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--max-words", type=int, default=3, help="kata maksimum per adegan")
    ap.add_argument("--max-chars", type=int, default=16, help="huruf maksimum per adegan")
    ap.add_argument("--min-scene", type=float, default=0.45, help="durasi minimum adegan (detik)")
    ap.add_argument("--max-word", type=float, default=0.55, help="durasi ucap maksimum per kata (detik)")
    ap.add_argument("--gap", type=float, default=1.6, help="jeda (detik) yang dianggap instrumental")
    ap.add_argument("--hold-emphasis", type=float, default=1.2, help="adegan akhir baris sepanjang ini jadi stabilo")
    ap.add_argument("--project", help="folder proyek Remotion: tulis src/timeline.json dan salin media ke public/")
    ap.add_argument("--out", help="path timeline.json (default: <project>/src/timeline.json atau ./timeline.json)")
    args = ap.parse_args()

    photo_paths = [p.strip() for p in args.photos.split(",") if p.strip()]
    args.photo_list = [Path(p).name for p in photo_paths]
    tl = build(args)

    out = Path(args.out) if args.out else (Path(args.project) / "src" / "timeline.json" if args.project else Path("timeline.json"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(tl, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.project:
        pub = Path(args.project) / "public"
        pub.mkdir(parents=True, exist_ok=True)
        for f in ([args.audio] if args.audio else []) + photo_paths:
            if Path(f).resolve() != (pub / Path(f).name).resolve():
                shutil.copy2(f, pub / Path(f).name)

    counts: dict = {}
    for s in tl["scenes"]:
        counts[s["type"]] = counts.get(s["type"], 0) + 1
    print(f"timeline: {out}  durasi {tl['durationSec']} dtk, {len(tl['scenes'])} adegan")
    print("tipe:", ", ".join(f"{k}x{v}" for k, v in sorted(counts.items(), key=lambda x: -x[1])))
    if args.txt:
        print("CATATAN: waktu dari lirik polos hanya perkiraan; cek draft dan geser startSec bila perlu.")
    if not photo_paths and any(s["type"] in ("instaPost", "photoHeart", "avatarIcons") for s in tl["scenes"]):
        print("CATATAN: tidak ada --photos; adegan foto memakai placeholder gradien.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
