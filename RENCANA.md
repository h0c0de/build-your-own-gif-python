# Rencana — Build 36: GIF Decoder (GIF89a + LZW)

Sumber: spesifikasi GIF89a utuh (di `../gif-ref/gif89a.txt`,
termasuk lembar koreksi resmi soal deferred clear code).
Wasit: Pillow 13.0.0 (venv build 27) — GIF itu lossless,
jadi standarnya piksel-EXACT, bukan toleransi seperti JPEG.

## Lingkup

- Dekoder saja (seperti build 34 JPEG): header + Logical
  Screen Descriptor, tabel warna global/lokal, blok gambar,
  ekstensi (GCE: disposal/transparansi/delay, komentar,
  NETSCAPE2.0), trailer.
- LZW: kode clear boleh muncul kapan saja (deferred clear),
  lebar kode tumbuh sampai 12 bit, kasus khusus KwKwK.
- Deinterlace 4 lintasan, komposit animasi di atas kanvas:
  disposal 0/1 (biarkan), 2 (pulihkan ke latar), 3 (pulihkan
  ke bingkai sebelumnya), indeks transparan.
- API: `muat(data)` -> objek berisi ukuran, daftar bingkai
  terkomposit penuh (RGBA), dan delay per bingkai.

## Irisan

- [x] Irisan 1 — LZW + gambar diam: berkas uji Pillow
      (gradien, derau jenuh 12-bit, palet kecil, interlace,
      transparan) terdekode piksel-exact vs Pillow.
- [x] Irisan 2 — animasi: banyak bingkai + disposal +
      transparansi terkomposit piksel-exact vs Pillow seek;
      delay & jumlah putaran terbaca.
- [x] Irisan 3 — ketahanan: berkas terpotong/rusak ditolak
      dengan GalatGIF; ekstensi asing dilewati dengan benar.
- [x] README + CATATAN lengkap. Total 1.038 cek
      (1.026+6+6), semua lulus.
- [x] Terbit di github.com/h0c0de/build-your-own-gif-python
