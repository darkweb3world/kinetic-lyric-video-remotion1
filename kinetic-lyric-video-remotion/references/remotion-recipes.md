# Resep Remotion

## Memakai template

`assets/templates/remotion-starter/` adalah proyek Remotion lengkap (package.json dengan versi terkunci, tsconfig, `src/`, `public/`), sudah lulus type-check dan diuji render dengan Remotion 4.0.548.

- `src/index.ts`, `src/Root.tsx` : komposisi `Main`, 1080x1920, fps dan durasi dari `timeline.json`
- `src/Main.tsx` : satu `<Sequence>` per adegan + `<Audio>` dengan `audioStartSec` (positif = potong awal audio, negatif = audio tertunda)
- `src/scenes.tsx` : 17 tipe adegan, palet, font, `fit()` untuk ukuran huruf adaptif
- `src/timeline.json` : contoh timeline (ditimpa oleh `scripts/lyrics_to_timeline.py`)

```bash
cp -r <skill>/assets/templates/remotion-starter ./proyek-video
python3 -I <skill>/scripts/lyrics_to_timeline.py --lrc lagu.lrc --audio lagu.mp3 \
    --clip-start 40 --clip-end 60 --handle @namaku --project ./proyek-video
python3 -I <skill>/scripts/doctor.py --project ./proyek-video
python3 -I <skill>/scripts/render.py --project ./proyek-video --draft
```

Format `timeline.json`:

```json
{
  "durationSec": 22.5, "fps": 30, "audio": "lagu.mp3", "audioStartSec": 39.0,
  "scenes": [
    {"id": "s000", "startSec": 0, "endSec": 1, "type": "titleCard", "props": {"text": "judul", "handle": "@namaku"}},
    {"id": "s001", "startSec": 1, "endSec": 1.8, "type": "typewriter", "props": {"text": "kata"}}
  ]
}
```

Semua paket `remotion` dan `@remotion/*` harus versi yang sama persis.

## Render

```bash
npx remotion studio src/index.ts                         # pratinjau interaktif (lokal)
npx remotion still  src/index.ts Main out/s.png --frame=45
npx remotion render src/index.ts Main out/v1.mp4 --codec=h264 --scale=0.5     # draft cepat
npx remotion render src/index.ts Main "out/<judul> - final v2.mp4" --codec=h264 --crf=18
npx remotion render src/index.ts Main out/part.mp4 --frames=120-150           # rentang saja
```

### Jika browser Remotion tidak bisa diunduh (jaringan sandbox diblokir)

`npx remotion browser ensure` gagal dengan galat jaringan ke `remotion.media`. Pakai Chromium yang sudah ada di mesin:

```bash
ls /opt/pw-browsers/            # cari chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell
B=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render src/index.ts Main out/v1.mp4 --browser-executable="$B" --chrome-mode=headless-shell --codec=h264 --scale=0.5 --concurrency=2
```

Nomor versi folder bisa berbeda, sesuaikan dengan hasil `ls`. Jika tidak ada browser sama sekali, kemas proyek sebagai zip dan beri user perintah render lokal.

## Audio dan waktu

- Potong audio dengan ffmpeg: `ffmpeg -ss 12 -t 20 -i full.mp3 -c:a libmp3lame public/song.mp3`
- Deteksi jeda untuk memperkirakan batas baris: `ffmpeg -i song.mp3 -af silencedetect=n=-35dB:d=0.25 -f null -`
- Beat/onset (opsional): `pip install librosa --break-system-packages` lalu `librosa.beat.beat_track` / `onset_detect`.
- Gelombang yang bereaksi pada audio asli (opsional): `@remotion/media-utils` (`useAudioData`, `visualizeAudio`) menggantikan gelombang sinus di `VoiceNote`.
- Menggabung audio belakangan: `ffmpeg -i video.mp4 -i song.mp3 -c:v copy -c:a aac -b:a 192k -shortest out.mp4`

## Resep gerak yang dipakai

- Fade + blur-in: `opacity = k`, `filter: blur((1-k)*Npx)` dengan `k = interpolate(frame,[0,10],[0,1],{extrapolateRight:'clamp', easing: Easing.out(Easing.cubic)})`
- Typewriter: `text.slice(0, floor(frame / charFrames))` + kursor `floor(frame/8)%2`
- Ring berdenyut: tiga lingkaran dengan `t = ((frame + i*10) % 30) / 30`, ukuran naik dan opacity `(1-t)`
- Bubble: `spring({frame: frame - i*5, fps, config:{damping:11, stiffness:170}})` untuk scale + rotasi
- Stabilo: lebar latar `k*100%` di belakang teks, teks berganti warna setelah `k > 0.6`
- Wipe: `translateX` dari -100% ke 0 ke 100% dengan `Easing.inOut(Easing.cubic)`
- Keyframe linear tiap 2 frame (gaya referensi): untuk gerak mekanis, sampel `frame` ke kelipatan 2 (`Math.floor(frame/2)*2`) sebelum `interpolate` linear, memberi kesan "stop-motion" ala editor motion.
