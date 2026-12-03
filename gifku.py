"""gifku — dekoder GIF87a/89a dari nol (Python murni).

Mengikuti spesifikasi GIF89a: header, Logical Screen
Descriptor, tabel warna global/lokal, blok-blok gambar dan
ekstensi, dan inti formatnya — dekompresi LZW dengan lebar
kode yang tumbuh (kode clear boleh muncul kapan saja).

API utama: muat(data) -> GIF, dengan .bingkai berisi daftar
bingkai yang sudah terkomposit penuh ke kanvas (RGBA),
siap banding piksel dengan penampil mana pun.
"""


class GalatGIF(Exception):
    pass


# ------------------------------------------------------------------
# LZW

class _PembacaBit:
    """GIF mengemas kode LSB-first ke dalam byte."""

    def __init__(self, data):
        self.data = data
        self.pos = 0          # posisi bit

    def baca(self, lebar):
        if self.pos + lebar > len(self.data) * 8:
            return None
        nilai = 0
        for i in range(lebar):
            byte = self.data[(self.pos + i) >> 3]
            nilai |= ((byte >> ((self.pos + i) & 7)) & 1) << i
        self.pos += lebar
        return nilai


def lzw_dekode(data, ukuran_kode_min):
    """data: gabungan isi sub-blok data gambar."""
    if not (2 <= ukuran_kode_min <= 8):
        raise GalatGIF(f"ukuran kode minimum janggal: {ukuran_kode_min}")
    clear = 1 << ukuran_kode_min
    eoi = clear + 1
    baca = _PembacaBit(data)
    hasil = bytearray()
    tabel = None
    berikutnya = 0
    lebar = ukuran_kode_min + 1
    sebelumnya = None
    while True:
        kode = baca.baca(lebar)
        if kode is None:
            raise GalatGIF("data LZW habis sebelum kode EOI")
        if kode == clear:
            tabel = [bytes([i]) for i in range(clear)] + [b"", b""]
            berikutnya = eoi + 1
            lebar = ukuran_kode_min + 1
            sebelumnya = None
            continue
        if kode == eoi:
            return bytes(hasil)
        if tabel is None:
            raise GalatGIF("kode data sebelum kode clear")
        if sebelumnya is None:
            if kode >= clear:
                raise GalatGIF("kode pertama bukan literal")
            entri = tabel[kode]
            hasil += entri
            sebelumnya = entri
            continue
        if kode < berikutnya:
            entri = tabel[kode]
        elif kode == berikutnya:
            entri = sebelumnya + sebelumnya[:1]     # kasus KwKwK
        else:
            raise GalatGIF(f"kode LZW {kode} melewati kamus "
                           f"({berikutnya})")
        hasil += entri
        tabel.append(sebelumnya + entri[:1])
        berikutnya += 1
        if berikutnya == (1 << lebar) and lebar < 12:
            lebar += 1
        sebelumnya = entri


# ------------------------------------------------------------------
# Struktur berkas

class BingkaiMentah:
    pass


class GIF:
    def __init__(self):
        self.lebar = 0
        self.tinggi = 0
        self.warna_latar = None          # (r, g, b) atau None
        self.bingkai = []                # [bytes RGBA terkomposit]
        self.delay = []                  # [detik per bingkai]
        self.putaran = None              # None = tak ada blok NETSCAPE


class _Pembaca:
    def __init__(self, data):
        self.data = data
        self.pos = 0

    def ambil(self, n):
        if self.pos + n > len(self.data):
            raise GalatGIF("berkas terpotong")
        potong = self.data[self.pos:self.pos + n]
        self.pos += n
        return potong

    def byte(self):
        return self.ambil(1)[0]

    def u16(self):
        b = self.ambil(2)
        return b[0] | (b[1] << 8)

    def sub_blok(self):
        """Baca rangkaian sub-blok -> (gabungan isi, daftar mentah)."""
        gabung = bytearray()
        while True:
            n = self.byte()
            if n == 0:
                return bytes(gabung)
            gabung += self.ambil(n)


def _baca_tabel_warna(p, jumlah):
    mentah = p.ambil(3 * jumlah)
    return [(mentah[i], mentah[i + 1], mentah[i + 2])
            for i in range(0, 3 * jumlah, 3)]


def _urut_interlace(tinggi):
    urut = []
    for awal, langkah in ((0, 8), (4, 8), (2, 4), (1, 2)):
        urut.extend(range(awal, tinggi, langkah))
    return urut


def muat(data):
    p = _Pembaca(data)
    tanda = p.ambil(6)
    if tanda not in (b"GIF87a", b"GIF89a"):
        raise GalatGIF("bukan berkas GIF")
    gif = GIF()
    gif.lebar, gif.tinggi = p.u16(), p.u16()
    kemas = p.byte()
    latar_idx = p.byte()
    p.byte()  # rasio aspek, tak dipakai
    gct = None
    if kemas & 0x80:
        gct = _baca_tabel_warna(p, 2 << (kemas & 0x07))
        if latar_idx < len(gct):
            gif.warna_latar = gct[latar_idx]

    kanvas = bytearray(gif.lebar * gif.tinggi * 4)
    if gif.warna_latar is not None:
        r, g, b = gif.warna_latar
        kanvas = bytearray(bytes((r, g, b, 255)) * (gif.lebar
                                                    * gif.tinggi))
    gce = {"disposal": 0, "transparan": None, "delay": 0.0}
    potret_sebelum = None      # kanvas sebelum bingkai (disposal 3)

    while True:
        penanda = p.byte()
        if penanda == 0x3B:                       # trailer
            break
        if penanda == 0x21:                       # ekstensi
            label = p.byte()
            if label == 0xF9:                     # GCE
                isi = p.sub_blok()
                if len(isi) != 4:
                    raise GalatGIF("blok GCE rusak")
                kemas_gce, delay_cs, t_idx = isi[0], isi[1] | (isi[2] << 8), isi[3]
                gce = {
                    "disposal": (kemas_gce >> 2) & 0x07,
                    "transparan": t_idx if kemas_gce & 0x01 else None,
                    "delay": delay_cs / 100.0,
                }
            elif label == 0xFF:                   # aplikasi
                kepala = p.ambil(p.byte())
                isi = p.sub_blok()
                if kepala.startswith(b"NETSCAPE") and len(isi) >= 3 \
                        and isi[0] == 1:
                    gif.putaran = isi[1] | (isi[2] << 8)
            else:                                 # komentar dll.
                p.sub_blok()
            continue
        if penanda != 0x2C:
            raise GalatGIF(f"penanda blok tak dikenal: {penanda:#x}")

        # ---- deskriptor gambar ----
        kiri, atas = p.u16(), p.u16()
        lebar_b, tinggi_b = p.u16(), p.u16()
        kemas = p.byte()
        tabel_warna = gct
        if kemas & 0x80:
            tabel_warna = _baca_tabel_warna(p, 2 << (kemas & 0x07))
        if tabel_warna is None:
            raise GalatGIF("gambar tanpa tabel warna")
        mcs = p.byte()
        indeks = lzw_dekode(p.sub_blok(), mcs)
        if len(indeks) < lebar_b * tinggi_b:
            raise GalatGIF("data piksel kurang dari ukuran gambar")
        if kemas & 0x40:                          # interlace
            urut = _urut_interlace(tinggi_b)
            tersusun = bytearray(lebar_b * tinggi_b)
            for baris_sumber, baris_tujuan in enumerate(urut):
                mulai = baris_sumber * lebar_b
                tersusun[baris_tujuan * lebar_b:
                         (baris_tujuan + 1) * lebar_b] = \
                    indeks[mulai:mulai + lebar_b]
            indeks = bytes(tersusun)

        if gce["disposal"] == 3:
            potret_sebelum = bytes(kanvas)
        # Gambar di atas kanvas (transparan = lewati piksel)
        for y in range(tinggi_b):
            for x in range(lebar_b):
                idx = indeks[y * lebar_b + x]
                if gce["transparan"] is not None and idx == gce["transparan"]:
                    continue
                if idx >= len(tabel_warna):
                    raise GalatGIF("indeks warna di luar palet")
                r, g, b = tabel_warna[idx]
                pos = ((atas + y) * gif.lebar + (kiri + x)) * 4
                kanvas[pos:pos + 4] = bytes((r, g, b, 255))
        gif.bingkai.append(bytes(kanvas))
        gif.delay.append(gce["delay"])

        disposal = gce["disposal"]
        if disposal == 2:                         # pulihkan ke latar
            r, g, b = gif.warna_latar or (0, 0, 0)
            for y in range(tinggi_b):
                for x in range(lebar_b):
                    pos = ((atas + y) * gif.lebar + (kiri + x)) * 4
                    kanvas[pos:pos + 4] = bytes((r, g, b, 255))
        elif disposal == 3 and potret_sebelum is not None:
            kanvas = bytearray(potret_sebelum)
        gce = {"disposal": 0, "transparan": None, "delay": 0.0}

    if not gif.bingkai:
        raise GalatGIF("GIF tanpa bingkai gambar")
    return gif
