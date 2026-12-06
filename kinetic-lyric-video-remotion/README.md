<div align="center">

# Kinetic Lyric Video (Remotion)

**Skill + pipeline pembuat video lirik gaya "editor motion": tiap kata lirik diubah jadi tampilan aplikasi (kolom input, tombol rekam, voice note, bubble chat, post IG, stabilo), sinkron dengan lagu, dirender dengan Remotion.**

Vertikal 9:16 · 1080x1920 · 30 fps · 17 jenis adegan · lirik lagu apa saja

</div>

![Contoh adegan](./docs/preview.png)

---

## Kenapa skill ini?

- **Konsep, bukan template satu lagu.** Lirik apa pun dipetakan otomatis ke adegan sesuai maknanya (bilang → bubble chat, dengar → voice note, cinta → post IG + hati, klimaks → stabilo), lalu agent merapikan pilihannya.
- **Pipeline lengkap.** LRC/SRT/teks polos → `timeline.json` → draft → QA contact sheet → revisi v2/v3 → MP4 final dengan audio.
- **Bisa dipakai banyak agent.** Claude Code, Opencode, Antigravity, Gemini CLI, juga claude.ai lewat file `.skill`.
- **Tahan lingkungan terbatas.** Jika browser Remotion tidak bisa diunduh, render otomatis memakai Chrome/Chromium lokal.

---

## Cara pasang

### Opsi 1: Lewat agent (install & update)

Kirim kalimat ini ke agent kamu (Claude Code, Opencode, Antigravity, dll.). Agent akan mengikuti protokol di `SKILL.md` sendiri, tanpa perlu `git clone` manual:

```text
Baca https://raw.githubusercontent.com/darkweb3world/kinetic-lyric-video-remotion1/main/SKILL.md lalu ikuti instruksinya untuk install atau update skill kinetic-lyric-video-remotion.
```

### Opsi 2: claude.ai (web / app)

Unduh [`dist/kinetic-lyric-video-remotion.skill`](./dist/kinetic-lyric-video-remotion.skill), lalu unggah sebagai skill di pengaturan skill akunmu (jika organisasimu mengizinkan).

### Opsi 3: Manual

```bash
# dengan git
git clone --depth 1 https://github.com/darkweb3world/kinetic-lyric-video-remotion1.git ~/.claude/skills/kinetic-lyric-video-remotion

# tanpa git
curl -fsSLO https://raw.githubusercontent.com/darkweb3world/kinetic-lyric-video-remotion1/main/install.py
python3 install.py            # otomatis memilih folder skill agent yang ada
```

---

## Cara pakai

Di chat dengan agent: unggah audio, tempel lirik (paling akurat format LRC), lalu ketik:

```text
/LIRIK handle @namaku, judul "nama lagu", ambil detik 40-60
```

Agent menjalankan pipeline, mengirim draft + contact sheet, menerima revisi per detik ("detik 4 ganti bubble chat"), lalu mengirim MP4 final.

### Jalankan sendiri lewat CLI

Prasyarat: **Node.js 18+**, **FFmpeg**, **Python 3.10+** dengan `pillow`.

```bash
S=~/.claude/skills/kinetic-lyric-video-remotion
python3 $S/scripts/doctor.py                                   # cek kesiapan

cp -r $S/assets/templates/remotion-starter ./proyek-video
python3 $S/scripts/lyrics_to_timeline.py --lrc lagu.lrc --audio lagu.mp3 \
  --clip-start 40 --clip-end 60 --handle @namaku --title "nama lagu" \
  --photos foto1.jpg --project ./proyek-video

python3 $S/scripts/render.py --project ./proyek-video --draft  # out/draft.mp4
python3 $S/scripts/contact_sheet.py ./proyek-video/out/draft.mp4 ./qa --fps 2
python3 $S/scripts/render.py --project ./proyek-video --title "nama lagu" --version 1
```

Pratinjau interaktif: `cd proyek-video && npm install && npm run studio`.

### Format lirik

```text
[00:01.00] baris lirik pertama
[00:03.20] baris lirik kedua
```

SRT juga didukung (`--srt`). Lirik polos (`--txt lirik.txt --duration 20`) bisa, tapi waktunya hanya perkiraan.

---

## 17 jenis adegan

| Tipe | Tampilan | Cocok untuk kata |
|---|---|---|
| `titleCard` / `endCard` | Kartu hitam serif pembuka / "follow @handle" | Pembuka, penutup |
| `typewriter` | Teks diketik + kursor | Kalimat menggantung |
| `inputBox` | Kata di kolom input | Tulis, tanya, nama |
| `recordButton` | Tombol rekam merah berdenyut | Bicara, jujur, mengaku |
| `voiceNote` | Gelombang voice note | Dengar, suara, bisik |
| `blurWord` | Satu kata blur-in | Kata sambung, jeda |
| `selection` | Teks terseleksi biru | Pilih, hanya, satu |
| `bubbles` | Bubble chat biru terbang | Bilang, katakan, pesan |
| `markerWord` / `markerPhrase` | Stabilo magenta + kuning | Kata kunci, klimaks |
| `colorWipe` | Sapuan warna | Pergi, hilang, transisi |
| `instaPost` | Mockup post IG | Dunia, lihat, kenangan |
| `avatarIcons` | Avatar + ikon | Aku, pikiran |
| `photoHeart` | Foto + hati pop | Cinta, sayang, rindu |
| `swoosh` | Garis pink menyapu | Jeda instrumental |
| `blankCursor` | Kursor kosong | Diam, tunggu |

Detail dan aturan memilih: [`references/scene-library.md`](./references/scene-library.md).

---

## Struktur repo

```text
kinetic-lyric-video-remotion/
├── SKILL.md                         # instruksi agent + protokol self-install/update
├── install.py                       # pemasang tanpa git (unduh ZIP)
├── scripts/
│   ├── doctor.py                    # cek node, ffmpeg, Pillow, browser, proyek
│   ├── lyrics_to_timeline.py        # LRC/SRT/TXT -> timeline.json + pilih adegan otomatis
│   ├── render.py                    # render draft/final, fallback Chromium lokal
│   └── contact_sheet.py             # contact sheet berlabel waktu (QA & bedah referensi)
├── assets/templates/remotion-starter/  # proyek Remotion siap render
├── references/                      # katalog adegan, resep Remotion, analisis gaya acuan
├── examples/                        # contoh lirik orisinal untuk uji
├── docs/preview.png
└── dist/kinetic-lyric-video-remotion.skill
```

---

## Catatan

- Lirik dan audio berasal dari pengguna. Untuk diposting, pakai audio yang boleh dipakai (perpustakaan suara platform atau lagu milik sendiri).
- Foto di adegan IG/avatar hanya foto milikmu; tanpa foto dipakai placeholder gradien.
