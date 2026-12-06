# Katalog adegan

Nama tipe = kunci `type` di `timeline.json` = komponen di `assets/templates/remotion-starter/src/scenes.tsx`. Semua adegan dimulai dari frame 0 dengan animasi masuk sendiri, jadi frame pertama sebuah adegan bisa tampak kosong (normal).

| Tipe | Tampilan | Props | Pakai untuk kata/makna |
|---|---|---|---|
| `titleCard` | Hitam, judul serif kecil, handle kecil di bawah | `text`, `handle?` | Pembuka |
| `endCard` | Hitam, "follow" kecil + handle serif, blur-in | `handle`, `lead?` | Penutup 2-3 dtk |
| `typewriter` | Teks diketik + kursor berkedip | `text`, `charFrames?`, `size?` | Kata yang "diucapkan pelan", kalimat menggantung |
| `inputBox` | Kata dalam kotak input membulat | `text` | Mengaku, menulis, mengetik, bertanya |
| `recordButton` | Tombol merah + ring pink berdenyut | `caption?` | Merekam, bicara, "mulai" |
| `voiceNote` | Gelombang merah, timer, titik rekam | `caption?` | Mendengar, suara, bisikan |
| `blurWord` | Satu kata abu-abu blur-in | `text`, `color?`, `size?` | Kata sambung, jeda, kata lembut |
| `selection` | Teks dengan seleksi biru menyapu + foto buram opsional | `text`, `photo?` | Kata yang "dipilih"/ditekankan, salin-tempel |
| `bubbles` | Bubble iMessage biru terbang masuk (maks 4) | `texts[]` | Bilang, kirim pesan, "katakan" |
| `markerWord` | Satu kata dengan stabilo magenta/kuning | `text`, `color?` | Kata kunci emosi |
| `markerPhrase` | Frasa tebal dengan stabilo ganda + garis bawah | `parts[{text,color}]` | Klimaks lirik, hook akhir |
| `colorWipe` | Blok warna menyapu (0,3-0,5 dtk) | `color?`, `frames?` | Aksen transisi, jangan lebih dari 2-3 kali |
| `instaPost` | Kartu post IG (avatar, username, foto, ikon) | `caption?`, `username?`, `photo?` | Cinta, pamer, publik, "kirim ke dunia" |
| `avatarIcons` | Avatar bulat + ikon musik/tanya/kamera | `text?`, `photo?` | Pikiran sendiri, cerita, profil |
| `photoHeart` | Foto dengan hati pink pop | `caption?`, `photo?` | Cinta, suka, kenangan |
| `swoosh` | Garis pink horizontal menyapu | `caption?` | Pengiring, pergerakan, jeda berirama |
| `blankCursor` | Kursor kosong berkedip | - | Jeda, menunggu, ragu |

## Aturan memilih

- Satu gagasan per adegan. Teks utama 1-3 kata, teks pendamping kecil.
- Jangan memakai tipe yang sama dua kali berturut-turut.
- Ritme: gabungkan 2-3 adegan cepat (0,5-0,8 dtk) lalu satu adegan tahan (1,2-1,5 dtk) di kata terpenting.
- Foto hanya dari user. Tanpa foto, placeholder gradien muncul otomatis; beri tahu user.
- Menambah tipe baru: buat komponen di `scenes.tsx`, daftarkan di objek `scenes`, tambahkan ke tabel ini.
