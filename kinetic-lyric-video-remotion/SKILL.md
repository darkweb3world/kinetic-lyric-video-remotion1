---
name: kinetic-lyric-video-remotion
description: >-
  Membuat video lirik / kinetic typography vertikal 9:16 gaya "editor motion" dengan Remotion, di mana tiap kata lirik diubah jadi metafora tampilan aplikasi (kolom input, tombol rekam, voice note, bubble iMessage, post Instagram, stabilo). Pipeline otomatis dari audio + lirik (LRC/SRT/teks polos) ke timeline, pemilihan adegan per kata, render draft, QA contact sheet, revisi v2/v3, sampai MP4 final. Berlaku untuk lirik lagu apa saja. WAJIB gunakan skill ini setiap kali user mengunggah audio/lagu dan minta video lirik, lyric video, kinetic typography, motion text, editing motion pakai Remotion, "video seperti referensi TikTok editor motion", mengetik /LIRIK, atau meminta install/update skill ini, walaupun user tidak menyebut nama skill ini.
---

# Kinetic Lyric Video (Remotion)

Mengubah **audio + lirik bertimestamp** menjadi video vertikal 1080x1920, 30 fps, sekitar 1 adegan per detik, bergaya "editor motion": pembuka dan penutup hitam, latar pucat di tengah, dan tiap kata lirik diberi metafora tampilan aplikasi. Konsepnya berlaku untuk lagu apa pun.

Repo: `https://github.com/darkweb3world/kinetic-lyric-video-remotion1` (skill di subfolder `kinetic-lyric-video-remotion/`)

---

## Protokol self-install & update (agent tidak perlu menyuruh user clone manual)

Skill ini berada di subfolder `kinetic-lyric-video-remotion/` di dalam repo. Jika user meminta **install** atau **update**, atau menempelkan URL raw `SKILL.md` ini:

1. **Cari folder skill**, urutan: `~/.claude/skills/kinetic-lyric-video-remotion`, `~/.agents/skills/kinetic-lyric-video-remotion`, `~/.config/opencode/skills/kinetic-lyric-video-remotion`, `~/.gemini/config/skills/kinetic-lyric-video-remotion`, lalu `.claude/skills/…` atau `.agents/skills/…` di workspace. Jika belum ada, pakai root skill milik agent yang sedang aktif (default `~/.claude/skills/kinetic-lyric-video-remotion`).
2. **Pasang atau perbarui** dengan pemasang resmi (perintah sama untuk install dan update):
   ```bash
   curl -fsSL https://raw.githubusercontent.com/darkweb3world/kinetic-lyric-video-remotion1/main/kinetic-lyric-video-remotion/install.py -o /tmp/klv-install.py
   python3 /tmp/klv-install.py --dir "<dir>"
   ```
   (Windows: unduh file yang sama lalu `python install.py --dir "<dir>"`.) Pemasang mengambil repo lewat git bila ada, selain itu lewat ZIP, lalu menyalin **isi subfolder** ke `<dir>`.
   Manual tanpa pemasang: `git clone --depth 1 https://github.com/darkweb3world/kinetic-lyric-video-remotion1.git /tmp/klv` lalu salin isi `/tmp/klv/kinetic-lyric-video-remotion/` ke `<dir>`. **Jangan** clone repo langsung ke `<dir>`, karena SKILL.md akan terselip satu folder lebih dalam.
3. **Verifikasi**: pastikan `<dir>/SKILL.md` dan `<dir>/assets/templates/remotion-starter/src/scenes.tsx` ada, jalankan `python3 -I <dir>/scripts/doctor.py`, lalu laporkan hasilnya singkat (siap atau apa yang kurang).

Di claude.ai (web/app) agent tidak bisa memasang dari URL. User mengunggah file `dist/kinetic-lyric-video-remotion.skill` (di subfolder skill) sebagai skill.

---

## Pemicu

Jalankan jika user mengunggah/menyebut audio lagu **dan** meminta video lirik atau motion text, atau mengetik `/LIRIK` (boleh disertai catatan, mis. `/LIRIK handle @namaku, palet pink, 20 detik`). Jika user hanya memberi video referensi, bedah dulu (bagian Membedah referensi baru).

## Masukan yang dibutuhkan

Cek apa yang sudah ada, lalu tanyakan **sekaligus dalam satu pesan** apa yang belum ada:

1. **Audio** (mp3/wav/m4a). Jika lebih dari 30 detik, tanyakan bagian mana (detik awal-akhir); default bagian 20 detik yang paling padat lirik.
2. **Lirik + waktu**: file LRC/SRT (paling akurat), atau lirik polos (waktu diperkirakan, dikonfirmasi lewat draft). **Lirik hanya dari user**: jangan mengambil dari web dan jangan menulis dari ingatan.
3. **Teks kartu**: judul kecil (opsional) dan handle untuk kartu penutup.
4. **Foto** (opsional, 0-4) milik user, untuk adegan post IG, avatar, foto + hati. Tanpa foto dipakai placeholder gradien (beri tahu user).
5. **Gaya** (opsional): default "Clean Pink Pop". User boleh ganti palet/font di `scenes.tsx` (`palette`, `fonts`).

Mode tanpa pengawasan: pakai default, tulis asumsi di awal hasil, lanjutkan.

## Alur kerja (pipeline)

`<skill>` = folder skill ini.

```bash
# 0. cek lingkungan (node, ffmpeg, Pillow, browser)
python3 -I <skill>/scripts/doctor.py

# 1. salin template proyek
cp -r <skill>/assets/templates/remotion-starter ./proyek-video

# 2. lirik -> timeline otomatis (+ salin audio & foto ke public/)
python3 -I <skill>/scripts/lyrics_to_timeline.py --lrc lagu.lrc --audio lagu.mp3 \
    --clip-start 40 --clip-end 60 --title "judul kecil" --handle @namaku \
    --photos foto1.jpg,foto2.jpg --project ./proyek-video
#    (--srt file.srt, atau --txt lirik.txt --duration 20 untuk lirik polos)
#    (--audio-already-cut bila audio sudah dipotong mulai dari --clip-start)

# 3. draft cepat + QA
python3 -I <skill>/scripts/render.py --project ./proyek-video --draft
python3 -I <skill>/scripts/contact_sheet.py ./proyek-video/out/draft.mp4 ./qa --fps 2 --cols 4

# 4. final (ulangi 3 sampai lolos; naikkan --version tiap revisi)
python3 -I <skill>/scripts/render.py --project ./proyek-video --title "judul" --version 1
```

Langkah kreatif yang **wajib dilakukan agent** setelah timeline otomatis (langkah 2):

- **Tinjau pemetaan adegan.** Skrip memetakan kata ke adegan dengan kamus kata kunci id/en dan rotasi. Sunting `src/timeline.json` agar metafora benar-benar pas dengan makna lirik:
  - bicara/mengaku/jujur → `inputBox`, `recordButton`, `voiceNote`
  - "katakan/bilang/pesan" → `bubbles`, `markerWord`/`markerPhrase`
  - cinta/hati/rindu → `instaPost`, `photoHeart`
  - mendengar/suara → `voiceNote`
  - kata sambung pendek → `blurWord`, `avatarIcons`
  - klimaks/hook → `markerPhrase`
  Katalog lengkap: `references/scene-library.md`.
- **Ritme**: 2-3 adegan cepat (0,5-0,8 dtk) lalu satu adegan tahan (1,2-1,5 dtk) di kata terpenting. Tidak ada tipe sama berturut-turut.
- **Adegan baru**: tambah komponen di `src/scenes.tsx`, daftarkan di objek `scenes`, catat di `references/scene-library.md`.

Detail teknis (format timeline, audioStartSec, resep gerak, browser lokal): `references/remotion-recipes.md`. Analisis gaya acuan: `references/reference-analysis.md`.

## QA contact sheet (wajib sebelum mengirim)

Label waktu tiap sel tepat (tidak dibulatkan). Frame tepat di awal adegan memperlihatkan animasi masuk dan bisa tampak kosong; itu normal, jadi pakai `--fps 2` agar tengah adegan terlihat. Baca gambarnya dan periksa:

- teks terpotong/keluar area aman (sisakan ±150 px atas, ±250 px bawah, ±120 px kanan untuk UI TikTok)
- kata muncul tepat waktu (bandingkan dengan timeline)
- tidak ada frame kosong > 0,5 dtk kecuali jeda disengaja
- warna aksen konsisten, elemen tidak menumpuk
- kartu penutup tampil penuh ≥ 2 dtk
- audio: `ffmpeg -i out.mp4 -af silencedetect=n=-40dB:d=0.5 -f null -` untuk memastikan audio mulai di detik yang benar

Perbaiki di `timeline.json` atau `scenes.tsx`, lalu render ulang (versi naik). Untuk video panjang, render rentang saja: `render.py --frames 120-150 --out out/part.mp4`, lalu sambung dengan ffmpeg concat.

## Membedah referensi baru

Untuk video referensi lain (file mp4, bukan link yang diblokir):

```bash
python3 -I <skill>/scripts/contact_sheet.py ref.mp4 ./ref-qa --fps 1 --cols 4
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of default=nw=1 ref.mp4
ffmpeg -ss <detik> -i ref.mp4 -frames:v 1 -vf "crop=W:H:X:Y,scale=1080:-1:flags=lanczos" zoom.png
```

Catat timeline per detik (jenis adegan, warna, font, transisi), lalu tambahkan adegan baru ke katalog. Untuk rekaman layar, fokus ke panel yang memutar video. Tulisan buram dibaca sebagian dan dilaporkan sebagai sebagian, jangan ditebak.

## Standar kualitas & batasan

- Gerak halus (`Easing.out(Easing.cubic)`, `spring` untuk bubble/stiker). Linear hanya untuk typewriter/wipe.
- Satu gagasan per adegan, teks utama 1-3 kata (ukuran huruf otomatis lewat `fit()`).
- Font bebas pakai (Google Fonts via `@remotion/google-fonts` bila ingin font khusus).
- Foto hanya dari user. Nama akun di mockup IG/iMessage generik atau dari user.
- Audio disediakan user. Jika akan diposting, ingatkan sekali singkat agar memakai audio yang boleh dipakai (perpustakaan suara platform atau lagu milik sendiri).

## Pengiriman

1. Kirim MP4 final (dan contact sheet bila membantu) dengan satu kalimat konteks.
2. Bila user ingin mengedit sendiri atau render tidak bisa dilakukan di lingkungan agent, kirim proyek sebagai zip tanpa `node_modules`, dengan perintah: `npm install` lalu `npm run render`.
3. Tutup dengan satu saran lanjutan nyata (varian palet, versi 30 detik) dan daftar asumsi bila ada.

## Peta file

| File | Fungsi |
|---|---|
| `install.py` | Pasang/perbarui skill tanpa git (unduh ZIP) |
| `scripts/doctor.py` | Cek node, ffmpeg, Pillow, browser, dan isi proyek |
| `scripts/lyrics_to_timeline.py` | LRC/SRT/TXT → `timeline.json` dengan pemilihan adegan otomatis |
| `scripts/render.py` | Render draft/final, fallback ke Chromium lokal |
| `scripts/contact_sheet.py` | Contact sheet berlabel waktu untuk QA dan bedah referensi |
| `assets/templates/remotion-starter/` | Proyek Remotion siap render (17 adegan) |
| `references/scene-library.md` | Katalog adegan dan aturan memilih |
| `references/remotion-recipes.md` | Format timeline, perintah render, resep gerak |
| `references/reference-analysis.md` | Bedah video acuan gaya "editor motion" |
| `examples/` | Contoh lirik orisinal (LRC, SRT, TXT) untuk uji |
| `dist/kinetic-lyric-video-remotion.skill` | Paket untuk diunggah ke claude.ai |
