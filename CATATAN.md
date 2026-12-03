# Catatan — Build 36: GIF Decoder (GIF89a + LZW)

## Konsep inti

- GIF menyimpan piksel sebagai indeks palet; kompresi LZW-nya
  menumbuhkan lebar kode dari ukuran minimum +1 sampai 12 bit
  seiring kamus membesar. Kapan persisnya lebar naik adalah
  jebakan klasik format ini: aturan yang terbukti benar di
  sini (pola giflib) — naikkan lebar sesudah entri ditambahkan
  yang membuat kode-berikutnya mencapai `2^lebar`.
- Kode clear boleh muncul kapan saja di aliran (lembar
  koreksi resmi spek menekankan ini — "deferred clear code"),
  dan kasus `kode == berikutnya` adalah pola KwKwK:
  entri = string sebelumnya + karakter pertamanya sendiri.
- Animasi adalah komposit: tiap bingkai digambar di atas
  kanvas persisten, piksel berindeks transparan dilewati,
  lalu disposal bingkai menentukan nasib persegi bingkai
  (biarkan / pulihkan ke warna latar / pulihkan ke potret
  sebelum bingkai).

## Temuan

- **Uji interlace hampir kosong**: memeriksa bit interlace
  lewat `data.find(0x2C)` menemukan byte 0x2C di dalam palet,
  bukan deskriptor. Pemeriksaan diperbaiki menelusuri
  struktur berkas (kepala + LSD + tabel global) — dan
  berkasnya memang interlace, pikselnya exact.
- **Satuan delay**: GIF menyimpan centisecond; Pillow
  menerima milisecond saat menyimpan. Harapan uji awal
  meleset 10×, dekodernya yang benar (120 ms -> 0,12 detik).
- **Model transparansi bingkai pertama**: spek menyatakan
  piksel tak tertutup menampilkan warna latar (layar tidak
  berubah oleh piksel transparan), jadi kanvas awal diisi
  warna latar buram. Pillow memodelkan piksel yang sama
  sebagai alpha 0. Divergensi ini didokumentasikan dan
  diuji eksplisit per piksel; piksel tertutup exact semua.
- Berkas derau 200×200 (kamus jenuh di 4096 entri, kode
  clear berulang) terdekode piksel-exact pada percobaan
  pertama — aturan lebar giflib terverifikasi oleh wasit.

## Hasil uji

- Irisan 1: 1.026 cek — gradien, interlace, derau jenuh,
  palet 4 warna piksel-exact vs Pillow; transparansi diuji
  per piksel dengan model spek.
- Irisan 2: 6 cek — animasi 3 bingkai (disposal 1/2/1)
  terkomposit exact vs Pillow seek di semua bingkai;
  delay & NETSCAPE loop terbaca.
- Irisan 3: 6 cek — berkas kosong/terpotong/tanda tangan
  salah ditolak GalatGIF; korupsi byte tengah tidak
  membuat crash liar.

Total: **1.038 cek, semua lulus.**
