# Build Your Own GIF Decoder (GIF89a + LZW)

Dekoder GIF87a/89a dari nol dengan Python murni: header dan
tabel warna, dekompresi LZW berlebar-tumbuh dengan deferred
clear code, deinterlace, dan komposit animasi lengkap
dengan disposal method dan transparansi.

Bagian dari seri *build-your-own-x* (build ke-36).

## Isi

- `gifku.py` — dekodernya: `muat(data)` mengembalikan objek
  `GIF` (ukuran, bingkai RGBA terkomposit penuh, delay,
  jumlah putaran NETSCAPE).
- `uji_irisan1.py` — gambar diam piksel-exact vs Pillow:
  gradien, interlace, derau jenuh 12-bit, palet kecil,
  transparansi.
- `uji_irisan2.py` — animasi: komposit 3 bingkai dengan
  disposal 1/2/1 exact vs Pillow, delay & loop.
- `uji_irisan3.py` — ketahanan: berkas rusak ditolak rapi.
- `CATATAN.md` — konsep inti dan temuan.
- `RENCANA.md` — rencana irisan dan pagar selesai.

## Bukti

- **1.038 cek, semua lulus** — GIF itu lossless, jadi
  standarnya piksel-exact (bukan toleransi): semua berkas
  uji, termasuk derau acak 200×200 yang menjenuhkan kamus
  LZW, cocok byte-per-byte dengan keluaran Pillow 13.0.0.
- Satu divergensi wasit terdokumentasi: piksel transparan
  bingkai pertama — spek (warna latar) vs Pillow (alpha 0);
  lihat CATATAN.md.

## Menjalankan uji

Berkas gambar uji dibuat dengan Pillow dari skrip di
`../gif-ref` (tidak ikut diterbitkan); uji membutuhkan
Pillow sebagai wasit:

```bash
python3 -m venv venv && venv/bin/pip install Pillow
venv/bin/python uji_irisan1.py
venv/bin/python uji_irisan2.py
venv/bin/python uji_irisan3.py
```

## Contoh pakai

```python
from gifku import muat

gif = muat(open("animasi.gif", "rb").read())
print(gif.lebar, gif.tinggi, len(gif.bingkai), gif.delay)
bingkai_pertama_rgba = gif.bingkai[0]   # bytes RGBA terkomposit
```
