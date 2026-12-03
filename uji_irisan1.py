"""Irisan 1 — LZW + gambar diam, piksel-exact vs Pillow."""
import sys

sys.path.insert(0, ".")

from PIL import Image

import gifku

lulus = 0
G = "../gif-ref/gambar/"


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1


def banding(nama, cek_interlace=False):
    data = open(G + nama, "rb").read()
    if cek_interlace:
        # Pastikan berkasnya BENAR interlace (bit 0x40 deskriptor
        # gambar pertama, dicari lewat struktur: kepala 6 + LSD 7
        # + tabel warna global), bukan uji kosong.
        kemas_lsd = data[10]
        pos = 13 + (3 * (2 << (kemas_lsd & 0x07))
                    if kemas_lsd & 0x80 else 0)
        assert data[pos] == 0x2C and data[pos + 9] & 0x40, \
            "berkas tidak interlace!"
        lulus_d = 1
    else:
        lulus_d = 0
    gif = gifku.muat(data)
    wasit = Image.open(G + nama)
    cek((gif.lebar, gif.tinggi) == wasit.size, f"{nama}: ukuran")
    cek(len(gif.bingkai) == 1, f"{nama}: satu bingkai")
    cek(gif.bingkai[0] == wasit.convert("RGBA").tobytes(),
        f"{nama}: piksel exact")
    return lulus_d


lulus += banding("dasar.gif")
lulus += banding("interlace.gif", cek_interlace=True)
lulus += banding("derau.gif")     # LZW jenuh: lebar 12 bit + clear
lulus += banding("kecil.gif")     # palet 4 warna, kode minimum 2

# Transparan: piksel tertutup harus exact; piksel transparan
# menurut spek = warna latar (layar tak berubah), sedangkan
# Pillow memodelkannya alpha 0 — divergensi terdokumentasi.
data = open(G + "transparan.gif", "rb").read()
gif = gifku.muat(data)
wasit = Image.open(G + "transparan.gif").convert("RGBA")
w_bytes = wasit.tobytes()
beda_model = 0
for i in range(32 * 32):
    saya = gif.bingkai[0][i * 4:i * 4 + 4]
    dia = w_bytes[i * 4:i * 4 + 4]
    if dia[3] == 0:
        cek(saya == bytes((0, 0, 0, 255)),
            "transparan -> warna latar menurut spek")
        beda_model += 1
    else:
        cek(saya == dia, f"piksel tertutup {i} exact")
cek(beda_model > 100, "cukup piksel transparan teruji")

print(f"irisan 1: {lulus} cek lulus")
