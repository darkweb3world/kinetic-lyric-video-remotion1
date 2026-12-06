# Bedah video referensi (lyric video "editor motion")

Sumber: rekaman layar laptop (MacBook) yang memutar `… final v3.mp4` di QuickTime, diunggah ke TikTok dengan caption "Editor motion ga bakal mati / Claude : emang ya?". Durasi 23,2 detik, 576x1024 (9:16). Yang dibedah adalah video di panel kanan layar. Audio hanya terdengar pelan dari speaker dan tidak ditranskripsi. Lirik yang tampil di layar sengaja **tidak disalin** ke dokumen ini.

## Garis besar

- Lyric video 9:16, kinetic typography, sekitar **1 adegan per detik**, potong tepat di kata lirik.
- **Bookend hitam**: kartu judul serif kecil di awal (± 0-2 dtk), kartu penutup "follow @handle" serif di akhir (± 21-23 dtk, tahan ±2 dtk).
- Bagian tengah **latar putih-pink pucat**. Aksen: merah (tombol rekam), pink muda (ring), magenta + kuning (stabilo), biru (bubble dan seleksi teks). Warna perkiraan dari rekaman kamera.
- Ide kreatif utama: **tiap kata lirik diberi metafora tampilan aplikasi** (input, rekam, voice note, pesan, post IG, hati).

## Timeline kasar (detik dari awal)

| ± Detik | Adegan | Tipe di starter |
|---|---|---|
| 0-2 | Layar hitam, teks serif kecil di tengah, watermark handle kecil di bawah | `titleCard` |
| 2 | Teks dengan seleksi biru menyapu, foto buram di sudut | `selection` |
| 3 | Kata diketik dengan kursor, indikator titik kecil di bawah | `typewriter` |
| 4 | Satu kata di dalam kotak input membulat | `inputBox` |
| 5 | Tombol rekam merah dengan ring pink berdenyut, teks kecil di bawah | `recordButton` |
| 6 | UI voice note: gelombang merah, timer, titik rekam | `voiceNote` |
| 7 | Kalimat panjang diketik, diakhiri titik-titik dan kursor | `typewriter` |
| 8-9 | Teks ghost fade-in + avatar bulat buram naik dari bawah | `blurWord` + `avatarIcons` |
| 9-10 | Mockup post Instagram: avatar, username, foto, ikon like/comment/share | `instaPost` |
| 10 | Satu kata dengan stabilo magenta, motion blur | `markerWord` |
| 11 | Blok kuning menyapu layar dengan blur (wipe) | `colorWipe` |
| 12-13 | Satu kata abu-abu di tengah, lalu kursor kosong berkedip | `blurWord`, `blankCursor` |
| 14 | Tiga bubble iMessage biru terbang masuk dengan rotasi acak | `bubbles` |
| 15 | Garis pink horizontal (swoosh) + teks kecil | `swoosh` |
| 16-17 | Teks blur-in, lalu jeda kosong singkat | `blurWord` |
| 18 | Avatar bulat + ikon (musik, tanya, kamera) + teks kecil | `avatarIcons` |
| 19 | Foto dengan hati pink pop + teks kecil | `photoHeart` |
| 20 | Frasa tebal dengan stabilo magenta + kuning, garis bawah magenta menyapu | `markerPhrase` |
| 21-23 | Hitam, "follow" kecil + handle serif | `endCard` |

## Pola gerak dan transisi

- Masuk: blur-in + fade (±8-12 frame), spring untuk bubble dan stiker, typewriter 2 frame per huruf.
- Antar adegan: mayoritas **hard cut** tepat di kata lirik; wipe warna hanya sesekali sebagai aksen.
- Teks utama besar dan ringkas (1-3 kata); teks pendamping kecil abu-abu di bawah.

## Alur produksi (dibaca sebagian dari chat Claude di sisi kiri layar, tulisannya buram)

Terbaca potongan seperti: mengikuti panduan **"Clean Style" dari artifact**; gerak memakai **keyframe linear tiap 2 frame**; seluruh frame dirender per bagian; QA dengan **contact sheet seluruh video**; frame bermasalah **dirender ulang ke folder terpisah lalu video dibangun ulang jadi v3**; terakhir video disusun dan **audionya digabung**. Folder ekspor berformat `Export/<tanggal> – <judul>/<judul>`, file bernama `<judul> - final v3.mp4`. Detail lain tidak terbaca, jangan dianggap pasti.

## Yang belum diketahui

Font persis, durasi tiap kata terhadap lagu, isi panduan "Clean Style", dan audio. Gunakan default di skill ini sebagai pengganti dan minta user mengonfirmasi lewat draft v1.
