"""Irisan 3 — ketahanan terhadap berkas rusak/asing."""
import sys

sys.path.insert(0, ".")

import gifku
from gifku import GalatGIF

lulus = 0
G = "../gif-ref/gambar/"


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1


def cek_galat(data, pesan):
    global lulus
    try:
        gifku.muat(data)
    except GalatGIF:
        lulus += 1
        return
    raise AssertionError(f"tidak naik GalatGIF: {pesan}")


dasar = open(G + "dasar.gif", "rb").read()
cek_galat(b"", "berkas kosong")
cek_galat(b"GIF89a", "hanya kepala")
cek_galat(b"BUKAN GIF........", "tanda tangan salah")
cek_galat(dasar[:40], "terpotong di tengah")
cek_galat(dasar[:-5], "ekor hilang")
# Rusak satu byte data LZW di tengah berkas derau
derau = bytearray(open(G + "derau.gif", "rb").read())
derau[len(derau) // 2] ^= 0xFF
try:
    gifku.muat(bytes(derau))
    hasil = "terdekode (isi berubah, struktur sah)"
except GalatGIF:
    hasil = "ditolak"
cek(hasil in ("terdekode (isi berubah, struktur sah)", "ditolak"),
    "byte rusak tidak membuat crash liar")

print(f"irisan 3: {lulus} cek lulus")
