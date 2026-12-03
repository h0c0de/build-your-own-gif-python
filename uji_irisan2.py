"""Irisan 2 — animasi: komposit + disposal + delay + loop."""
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


data = open(G + "animasi.gif", "rb").read()
gif = gifku.muat(data)
cek(len(gif.bingkai) == 3, "tiga bingkai")
cek(gif.delay == [0.12, 0.25, 0.09],
    f"delay terbaca (detik): {gif.delay}")
cek(gif.putaran == 0, "NETSCAPE loop 0 (selamanya)")

wasit = Image.open(G + "animasi.gif")
for i in range(3):
    wasit.seek(i)
    cek(gif.bingkai[i] == wasit.convert("RGBA").tobytes(),
        f"bingkai {i} terkomposit exact (disposal "
        f"{[1, 2, 1][i]})")

print(f"irisan 2: {lulus} cek lulus")
