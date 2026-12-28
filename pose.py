# Perpustakaan pose karakter adegan salju.
#
# Cara pakai:
#   from pose import pose, POSE_TERSEDIA, EKSPRESI_TERSEDIA
#   layer_karakter = pose('duduk_minum', expr='senang', facing='kanan', t=1.2)
#   latar.alpha_composite(layer_karakter)
#
# pose() mengembalikan layer RGBA 720x1280 (sudah termasuk bayangan tanah
# untuk pose berdiri/berjalan/duduk). Ekspresi terpisah dari pose untuk
# pose tampak depan; pose samping memakai ekspresi profil bawaan.
# facing: 'depan' | 'kiri' | 'kanan' | 'tiga_perempat'
# expr:   'senang' | 'sedih' | 'terkejut' | 'mengantuk' | 'kedinginan' |
#         'senyum_tipis' | 'netral'
#
# Pose tersedia:
#   berdiri   menunggu, melambai, terkejut, mengantuk, senang, sedih
#   bergerak  berjalan_kiri, berjalan_kanan, berlari_kecil
#   duduk     duduk_minum, duduk_membaca, duduk_bangku
#   membungkuk bola_salju, ambil_tas, ikat_sepatu
#   memegang  payung, buku, cangkir, tas, bola (bola_salju_berdiri)
import math
from PIL import Image, ImageDraw, ImageFilter
from karakter import (W, H, S, O, layer, k, smooth, grad, shape, rect, ell,
                      girl_var, girl_side, girl_sit)

EKSPRESI_TERSEDIA = ('senang', 'sedih', 'terkejut', 'mengantuk',
                     'kedinginan', 'senyum_tipis', 'netral')
POSE_TERSEDIA = ('menunggu', 'melambai', 'terkejut', 'mengantuk', 'senang',
                 'sedih', 'berjalan_kiri', 'berjalan_kanan', 'berlari_kecil',
                 'duduk_minum', 'duduk_membaca', 'duduk_bangku',
                 'bola_salju', 'ambil_tas', 'ikat_sepatu',
                 'payung', 'buku', 'cangkir', 'tas', 'bola_salju_berdiri')

_EXPR = {'senyum_tipis': 'netral', 'kedinginan': 'sedih'}


def _cermin(L):
    return L.transpose(Image.FLIP_LEFT_RIGHT)


def _tiga_perempat(L):
    # pendekatan tiga perempat: badan dipersempit dan digeser, kepala tetap
    kecil = L.resize((int(W * S * 0.9), H * S), Image.LANCZOS)
    out = layer()
    out.alpha_composite(kecil, (int(W * S * 0.08), 0))
    return out


def _seg(L, p1, p2, w1, w2, c1, c2, line=3):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    ln = max(1.0, math.hypot(dx, dy)); ux, uy = -dy / ln, dx / ln
    shape(L, [(p1[0] + ux * w1 / 2, p1[1] + uy * w1 / 2),
              (p2[0] + ux * w2 / 2, p2[1] + uy * w2 / 2),
              (p2[0] - ux * w2 / 2, p2[1] - uy * w2 / 2),
              (p1[0] - ux * w1 / 2, p1[1] - uy * w1 / 2)], c1, c2, line, False)
    shape(L, ell(p2[0], p2[1], w2 / 2, w2 / 2), c1, c2, 0)


def _mitten(L, cx, cy, rx=29, ry=25):
    shape(L, ell(cx, cy, rx, ry), (86, 110, 190), (48, 62, 130))


def _kepala_profil(L, x, y, arah=1):
    # kepala profil sederhana menghadap arah (+1 kanan, -1 kiri), pusat (x, y)
    def P(dx, dy):
        return (x + arah * dx, y + dy)
    # rambut belakang mengalir ke bawah punggung
    shape(L, [P(-88, -70), P(-40, -128), P(40, -116), P(58, -30), P(30, 96),
              P(-38, 118), P(-84, 40)], (52, 44, 70), (24, 20, 36))
    shape(L, [P(-70, 30), P(-86, -60), P(-30, -110), P(46, -96), P(78, -30),
              P(92, 6), P(76, 20), P(80, 44), P(62, 78), P(10, 96), P(-46, 82)],
          (255, 222, 200), (238, 184, 168))
    shape(L, [P(-78, -34), P(-62, -118), P(16, -140), P(72, -100), P(76, -24),
              P(38, -64), P(-4, -56), P(-46, -70)], (60, 50, 78), (28, 22, 40))
    shape(L, [P(-84, -66), P(-68, -140), P(0, -172), P(62, -158), P(86, -96),
              P(80, -52), P(0, -80), P(-56, -76)], (70, 150, 100), (34, 92, 70))
    shape(L, ell(x + arah * 6, y - 176, 30, 28), (245, 240, 225), (205, 195, 180))
    blush = layer(); bd = ImageDraw.Draw(blush)
    bd.ellipse([(x + arah * 26 - 24) * S, (y + 16) * S,
                (x + arah * 26 + 24) * S, (y + 42) * S], fill=(238, 90, 110, 130))
    L.alpha_composite(blush.filter(ImageFilter.GaussianBlur(5 * S)))
    d = ImageDraw.Draw(L)
    ex, ey = x + arah * 48, y - 12
    shape(L, ell(ex, ey, 16, 14), (255, 255, 255), (225, 228, 240), 2)
    d = ImageDraw.Draw(L)
    d.ellipse([(ex + arah * 2 - 8) * S, (ey - 12) * S,
               (ex + arah * 2 + 8) * S, (ey + 12) * S], fill=(92, 52, 46, 255))
    d.line(k([P(30, -48), P(66, -42)]), fill=O, width=5 * S)
    d.arc([(x + arah * 52 - 18) * S, (y + 38) * S,
           (x + arah * 52 + 18) * S, (y + 68) * S], 20, 150,
          fill=(140, 58, 70, 255), width=4 * S)


def _membungkuk(target):
    # Membungkuk menyamping menghadap kanan; target: bola | tas | sepatu.
    # Kaki lurus menapak, pinggul tinggi, badan miring ke depan,
    # satu lengan terulur ke benda di tanah, lengan lain di lutut.
    L = layer(); x = 330
    sd = layer()
    ImageDraw.Draw(sd).ellipse([170 * S, 1050 * S, 600 * S, 1100 * S], fill=(50, 50, 100, 110))
    L.alpha_composite(sd.filter(ImageFilter.GaussianBlur(8 * S)))
    hip = (x - 40, 800)
    # kaki jauh dan dekat, lutut sedikit menekuk
    for dx, c1, c2 in ((-34, (238, 196, 174), (212, 158, 146)),
                       (26, (252, 214, 190), (226, 172, 160))):
        _seg(L, (hip[0] + dx, hip[1]), (x + dx - 6, 952), 58, 46, c1, c2)
        _seg(L, (x + dx - 6, 952), (x + dx, 1042), 46, 36, c1, c2)
        _seg(L, (x + dx - 3, 1000), (x + dx, 1042), 42, 36,
             (250, 250, 255), (190, 195, 225), 2)
        shape(L, [(x + dx - 18, 1036), (x + dx + 20, 1036), (x + dx + 58, 1062),
                  (x + dx + 44, 1078), (x + dx - 22, 1074)],
              (80, 66, 92), (36, 28, 48), 3, False)
    # rok jatuh dari pinggul mengikuti badan miring
    shape(L, [(x - 118, 742), (x + 34, 726), (x + 78, 842), (x - 62, 878), (x - 128, 824)],
          (64, 76, 126), (34, 38, 78), 3, False)
    d = ImageDraw.Draw(L)
    for i in range(4):
        d.line(k([(x - 88 + i * 38, 748 - i * 4), (x - 84 + i * 40, 862)]),
               fill=(26, 28, 60, 255), width=4 * S)
    # jaket miring ke depan (bahu jauh di kanan bawah)
    shape(L, [(x - 96, 768), (x - 70, 640), (x + 66, 566), (x + 150, 626),
              (x + 118, 742), (x - 10, 786)], (240, 178, 60), (190, 112, 32))
    # lengan jauh bertumpu di lutut
    _seg(L, (x + 66, 620), (x + 40, 756), 52, 42, (222, 158, 48), (176, 100, 28))
    _seg(L, (x + 40, 756), (x + 24, 906), 42, 36, (222, 158, 48), (176, 100, 28))
    _mitten(L, x + 22, 918, 27, 23)
    # lengan dekat terulur ke benda di tanah
    tangan = {'bola': (x + 196, 1006), 'tas': (x + 188, 986),
              'sepatu': (x + 84, 1036)}[target]
    _seg(L, (x + 104, 636), (x + 168, 796), 56, 44, (248, 190, 72), (196, 118, 34))
    _seg(L, (x + 168, 796), tangan, 44, 36, (248, 190, 72), (196, 118, 34))
    # benda di tanah
    if target == 'bola':
        shape(L, ell(x + 216, 1028, 52, 46), (250, 252, 255), (208, 218, 242))
        shape(L, ell(x + 150, 1052, 34, 28), (250, 252, 255), (208, 218, 242))
    elif target == 'tas':
        rect(L, x + 150, 952, 92, 104, (196, 84, 92), (140, 52, 66), 3)
        shape(L, [(x + 168, 952), (x + 196, 918), (x + 224, 952)],
              (150, 60, 70), (110, 42, 52), 3, False)
        rect(L, x + 176, 992, 40, 44, (242, 200, 116), (206, 158, 80), 2)
    _mitten(L, tangan[0], tangan[1], 28, 24)
    # syal dan kepala rendah menghadap kanan bawah
    shape(L, [(x + 62, 566), (x + 140, 584), (x + 150, 628), (x + 76, 640), (x + 48, 602)],
          (70, 150, 100), (34, 92, 70))
    _kepala_profil(L, x + 150, 520, arah=1)
    return L


def _duduk_dengan(isi):
    # girl_sit menghadap kanan; isi: minum | membaca | bangku
    L = layer()
    if isi == 'bangku':
        # bangku halte panjang di belakang/dudukan
        rect(L, 96, 700, 470, 26, (150, 96, 60), (104, 62, 38), 3)
        rect(L, 96, 782, 470, 26, (150, 96, 60), (104, 62, 38), 3)
        rect(L, 96, 906, 470, 30, (172, 118, 80), (122, 80, 54), 3)
        d = ImageDraw.Draw(L)
        for bx in (140, 520):
            d.line(k([(bx, 936), (bx, 1136)]), fill=(80, 84, 104, 255), width=14 * S)
            d.line(k([(bx, 726), (bx, 906)]), fill=(80, 84, 104, 255), width=12 * S)
        L.alpha_composite(girl_sit(1.2, 292))
        return L
    # kursi
    shape(L, [(148, 688), (218, 680), (224, 922), (156, 930)],
          (138, 94, 64), (100, 66, 46), 3, False)
    shape(L, [(148, 914), (454, 904), (460, 942), (156, 952)],
          (156, 108, 74), (110, 74, 50), 3, False)
    d = ImageDraw.Draw(L)
    d.line(k([(184, 948), (176, 1134)]), fill=(102, 68, 46, 255), width=12 * S)
    d.line(k([(430, 940), (438, 1126)]), fill=(102, 68, 46, 255), width=12 * S)
    L.alpha_composite(girl_sit(1.2, 292))
    if isi == 'minum':
        # meja + cangkir dipegang tangan kanan (536, 850)
        shape(L, [(478, 836), (714, 820), (722, 866), (492, 884)],
              (172, 118, 80), (122, 80, 54), 3, False)
        d.line(k([(678, 864), (686, 1130)]), fill=(102, 68, 46, 255), width=12 * S)
        rect(L, 500, 786, 62, 52, (230, 126, 120), (182, 86, 88), 3)
        shape(L, ell(531, 788, 31, 10), (150, 96, 60), (110, 66, 40), 2)
        _mitten(L, 536, 850, 28, 23)
    elif isi == 'membaca':
        # buku terbuka di pangkuan, kedua tangan menyangga bawah buku
        shape(L, [(404, 826), (516, 796), (516, 922), (404, 952)],
              (255, 250, 238), (232, 222, 200), 3, False)
        shape(L, [(628, 826), (516, 796), (516, 922), (628, 952)],
              (255, 246, 226), (226, 214, 190), 3, False)
        d = ImageDraw.Draw(L)
        for i in range(3):
            d.line(k([(452, 836 + i * 30), (518, 818 + i * 30)]),
                   fill=(120, 110, 120, 255), width=4 * S)
            d.line(k([(554, 818 + i * 30), (620, 836 + i * 30)]),
                   fill=(120, 110, 120, 255), width=4 * S)
        _mitten(L, 420, 944, 27, 22)
        _mitten(L, 612, 944, 27, 22)
    return L


def _depan_dengan_benda(nama, expr, t):
    # pose depan + benda yang benar-benar dipegang tangan
    peta = {'payung': 'payung', 'buku': 'baca', 'bola_salju_berdiri': 'bola'}
    L = girl_var(t, expr, peta.get(nama, 'diam'))
    x = 330
    if nama == 'payung':
        d = ImageDraw.Draw(L)
        d.line(k([(x + 118, 522), (x + 104, 252)]), fill=O, width=8 * S)
        d.arc([(x + 84) * S, 500 * S, (x + 126) * S, 552 * S], 0, 180, fill=O, width=8 * S)
        pts = [(x - 238, 300)]
        for a in [math.pi * i / 24 for i in range(25)]:
            pts.append((x + 104 + 342 * math.cos(a), 300 - 168 * math.sin(a)))
        pts.append((x + 446, 300))
        shape(L, pts, (216, 84, 96), (160, 52, 70))
        _mitten(L, x + 118, 502)
    elif nama == 'buku':
        shape(L, [(x - 118, 700), (x, 668), (x, 812), (x - 118, 844)],
              (255, 250, 238), (232, 222, 200), 3, False)
        shape(L, [(x + 118, 700), (x, 668), (x, 812), (x + 118, 844)],
              (255, 246, 226), (226, 214, 190), 3, False)
        d = ImageDraw.Draw(L)
        for i in range(4):
            d.line(k([(x - 96, 722 + i * 28), (x - 18, 706 + i * 28)]),
                   fill=(120, 110, 120, 255), width=4 * S)
            d.line(k([(x + 18, 706 + i * 28), (x + 96, 722 + i * 28)]),
                   fill=(120, 110, 120, 255), width=4 * S)
        for s in (-1, 1):
            _mitten(L, x + s * 104, 818)
    elif nama == 'bola_salju_berdiri':
        shape(L, ell(x, 756, 58, 52), (250, 252, 255), (208, 218, 242))
        for s in (-1, 1):
            _mitten(L, x + s * 60, 792)
    elif nama == 'cangkir':
        # dua tangan memegang cangkir hangat di depan dada
        L = girl_var(t, expr, 'bola')
        rect(L, x - 46, 706, 92, 78, (196, 84, 92), (140, 52, 66), 3)
        shape(L, ell(x, 708, 46, 13), (150, 96, 60), (110, 66, 40), 2)
        d = ImageDraw.Draw(L)
        d.arc([(x + 42) * S, 722 * S, (x + 92) * S, 772 * S], -75, 75, fill=O, width=8 * S)
        for sx in (x - 20, x + 16):
            d.line(k(smooth([(sx, 682), (sx - 8, 648), (sx + 6, 616)])),
                   fill=(255, 255, 255, 215), width=6 * S)
        for s in (-1, 1):
            _mitten(L, x + s * 56, 762, 27, 23)
    elif nama == 'tas':
        # tas selempang di sisi kiri, tangan kiri memegang talinya
        rect(L, x - 196, 742, 104, 128, (196, 84, 92), (140, 52, 66), 3)
        rect(L, x - 196, 742, 104, 40, (150, 60, 70), (110, 42, 52), 2)
        rect(L, x - 168, 812, 48, 44, (242, 200, 116), (206, 158, 80), 2)
        d = ImageDraw.Draw(L)
        d.line(k([(x + 60, 596), (x - 150, 748)]), fill=(110, 42, 52, 255), width=10 * S)
        _mitten(L, x - 106, 788)
    return L


def pose(nama, expr='netral', facing='depan', t=1.2):
    """Ambil layer karakter untuk satu pose. Lihat docstring modul."""
    if nama not in POSE_TERSEDIA:
        raise ValueError(f'pose tidak dikenal: {nama}; pilihan: {POSE_TERSEDIA}')
    if expr not in EKSPRESI_TERSEDIA:
        raise ValueError(f'ekspresi tidak dikenal: {expr}; pilihan: {EKSPRESI_TERSEDIA}')
    e = _EXPR.get(expr, expr)
    if nama == 'berjalan_kiri':
        L = girl_side(t)
    elif nama == 'berjalan_kanan':
        L = _cermin(girl_side(t))
    elif nama == 'berlari_kecil':
        L = girl_side(t * 1.7)
        if facing == 'kanan':
            L = _cermin(L)
    elif nama == 'duduk_minum':
        L = _duduk_dengan('minum')
        if facing == 'kiri':
            L = _cermin(L)
    elif nama == 'duduk_membaca':
        L = _duduk_dengan('membaca')
        if facing == 'kiri':
            L = _cermin(L)
    elif nama == 'duduk_bangku':
        L = _duduk_dengan('bangku')
        if facing == 'kiri':
            L = _cermin(L)
    elif nama in ('bola_salju', 'ambil_tas', 'ikat_sepatu'):
        target = {'bola_salju': 'bola', 'ambil_tas': 'tas',
                  'ikat_sepatu': 'sepatu'}[nama]
        L = _membungkuk(target)
        if facing == 'kiri':
            L = _cermin(L)
    elif nama in ('payung', 'buku', 'cangkir', 'tas', 'bola_salju_berdiri'):
        L = _depan_dengan_benda(nama, e, t)
        if facing == 'tiga_perempat':
            L = _tiga_perempat(L)
    else:
        peta = {'menunggu': ('diam', e), 'melambai': ('lambai', 'senang'),
                'terkejut': ('diam', 'terkejut'), 'mengantuk': ('diam', 'mengantuk'),
                'senang': ('diam', 'senang'), 'sedih': ('diam', 'sedih')}
        p, ee = peta[nama]
        if expr != 'netral':
            ee = e
        L = girl_var(t, ee, p)
        if facing == 'tiga_perempat':
            L = _tiga_perempat(L)
        elif facing == 'kiri':
            L = girl_side(t)
        elif facing == 'kanan':
            L = _cermin(girl_side(t))
    return L


# ================= Perpustakaan KEGIATAN harian =================
# Cara pakai:
#   from pose import kegiatan, KEGIATAN
#   layer = kegiatan('naik_bus', t=1.2)
# KEGIATAN mengelompokkan nama kegiatan: pagi_rumah, perjalanan, sekolah,
# sore_pulang, malam. Tiap kegiatan mengembalikan layer RGBA 720x1280
# berisi karakter + properti kegiatannya, siap ditempel di latar adegan.
KEGIATAN = {
    'pagi_rumah': ('bangun_tidur', 'menguap', 'sikat_gigi', 'cuci_muka',
                   'sarapan', 'memakai_jaket', 'memakai_ransel',
                   'membuka_pintu', 'keluar_rumah'),
    'perjalanan': ('berjalan', 'berlari', 'menunggu_bus', 'naik_bus',
                   'duduk_bus', 'turun_bus'),
    'sekolah': ('masuk_gerbang', 'duduk_kelas', 'menulis', 'membaca',
                'angkat_tangan', 'makan_siang', 'bermain_salju',
                'manusia_salju'),
    'sore_pulang': ('pulang_berjalan', 'masuk_rumah', 'minum_hangat',
                    'mengerjakan_pr', 'menatap_jendela', 'melambai_perpisahan'),
    'malam': ('tidur',),
}
KEGIATAN_TERSEDIA = tuple(n for grup in KEGIATAN.values() for n in grup)


def _tempat_tidur(L, selimut=True):
    rect(L, 92, 884, 536, 54, (150, 96, 60), (104, 62, 38), 3)
    rect(L, 92, 700, 44, 238, (138, 94, 64), (100, 66, 46), 3)
    rect(L, 592, 800, 36, 138, (138, 94, 64), (100, 66, 46), 3)
    rect(L, 136, 826, 150, 62, (255, 250, 240), (226, 216, 198), 2)
    if selimut:
        shape(L, [(250, 842), (628, 842), (628, 938), (250, 938)],
              (96, 140, 190), (62, 100, 150), 3, False)
        shape(L, [(250, 842), (628, 842), (628, 880), (250, 880)],
              (140, 180, 220), (104, 144, 190), 2, False)


def _pintu(L, terbuka=False):
    rect(L, 452, 330, 216, 640, (120, 76, 48), (84, 50, 32), 4)
    if terbuka:
        shape(L, [(468, 346), (624, 386), (624, 954), (468, 970)],
              (252, 232, 196), (240, 200, 150), 3, False)
        shape(L, [(468, 346), (560, 300), (560, 900), (468, 970)],
              (172, 118, 80), (122, 80, 54), 3, False)
    else:
        rect(L, 468, 346, 184, 608, (172, 118, 80), (122, 80, 54), 3)
        rect(L, 496, 392, 128, 210, (150, 100, 66), (106, 68, 44), 2)
        rect(L, 496, 648, 128, 210, (150, 100, 66), (106, 68, 44), 2)
        shape(L, ell(624, 664, 16, 16), (255, 214, 90), (226, 150, 50), 2)


def _bus(L, x0=330):
    # sisi bus kuning di kanan, pintu terbuka
    rect(L, x0, 470, 380, 430, (248, 196, 72), (214, 156, 44), 4)
    rect(L, x0, 470, 380, 70, (70, 150, 100), (48, 112, 74), 3)
    for i in range(3):
        rect(L, x0 + 24 + i * 118, 566, 96, 104, (196, 222, 246), (150, 186, 228), 3)
    rect(L, x0 + 24, 700, 104, 200, (90, 78, 70), (60, 52, 48), 3)
    rect(L, x0 + 140, 716, 216, 26, (70, 60, 52), (48, 42, 38), 2)
    for cx in (x0 + 76, x0 + 300):
        shape(L, ell(cx, 912, 52, 52), (52, 48, 58), (30, 28, 36), 3)
        shape(L, ell(cx, 912, 24, 24), (210, 214, 224), (160, 166, 182), 2)


def _meja_kelas(L, buku=True, pensil=False):
    shape(L, [(392, 852), (692, 836), (700, 882), (406, 900)],
          (196, 150, 104), (150, 108, 72), 3, False)
    d = ImageDraw.Draw(L)
    d.line(k([(648, 880), (656, 1128)]), fill=(102, 68, 46, 255), width=12 * S)
    if buku:
        shape(L, [(452, 838), (548, 818), (548, 868), (452, 886)],
              (255, 250, 238), (232, 222, 200), 2, False)
        shape(L, [(644, 838), (548, 818), (548, 868), (644, 886)],
              (255, 246, 226), (226, 214, 190), 2, False)
    if pensil:
        d.line(k([(520, 806), (566, 852)]), fill=(242, 178, 60, 255), width=10 * S)
        d.line(k([(566, 852), (578, 866)]), fill=(60, 50, 44, 255), width=6 * S)


def kegiatan(nama, t=1.2):
    """Ambil layer satu kegiatan harian. Lihat KEGIATAN untuk daftarnya."""
    if nama not in KEGIATAN_TERSEDIA:
        raise ValueError(f'kegiatan tidak dikenal: {nama}; pilihan: {KEGIATAN_TERSEDIA}')
    L = layer()
    if nama == 'tidur':
        _tempat_tidur(L)
        # kepala di bantal, badan di bawah selimut
        _kepala_profil(L, 216, 796, arah=1)
        # mata tertutup saat tidur
        d = ImageDraw.Draw(L)
        d.ellipse([244*S, 770*S, 288*S, 806*S], fill=(255, 222, 200, 255))
        d.arc([248*S, 776*S, 284*S, 802*S], 0, 180, fill=O, width=5*S)
        for i, (zx, zy, zs) in enumerate(((330, 700, 30), (386, 648, 40), (452, 586, 52))):
            d.text((zx * S, zy * S), 'Z', anchor='mm', fill=(90, 100, 160, 255),
                   font=__import__('PIL.ImageFont', fromlist=['ImageFont']).truetype(
                       '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', zs * S))
        return L
    if nama == 'bangun_tidur':
        _tempat_tidur(L, selimut=False)
        # duduk di tepi tempat tidur, kaki menjuntai
        geser = layer(); geser.alpha_composite(girl_sit(t, 300), (0, int(-70 * S)))
        L.alpha_composite(geser)
        return L
    if nama == 'menguap':
        return pose('mengantuk', t=t)
    if nama == 'sikat_gigi':
        L.alpha_composite(girl_var(t, 'netral', 'diam'))
        d = ImageDraw.Draw(L)
        d.line(k([(392, 536), (478, 500)]), fill=(96, 170, 220, 255), width=12 * S)
        rect(L, 468, 482, 44, 24, (255, 255, 255), (210, 226, 246), 2)
        _mitten(L, 430, 520, 27, 23)
        # cermin + wastafel
        rect(L, 486, 330, 170, 240, (196, 228, 246), (150, 196, 232), 4)
        rect(L, 452, 820, 240, 40, (246, 248, 252), (208, 216, 232), 3)
        rect(L, 540, 860, 56, 120, (226, 232, 242), (188, 198, 218), 2)
        return L
    if nama == 'cuci_muka':
        L.alpha_composite(girl_var(t, 'senang', 'bola'))
        rect(L, 420, 820, 260, 44, (246, 248, 252), (208, 216, 232), 3)
        rect(L, 522, 864, 56, 116, (226, 232, 242), (188, 198, 218), 2)
        d = ImageDraw.Draw(L)
        d.line(k([(550, 820), (550, 760), (516, 760)]), fill=(120, 130, 150, 255), width=12 * S)
        for fx, fy in ((300, 470), (356, 446), (262, 520), (392, 512)):
            shape(L, ell(fx, fy, 12, 18), (150, 200, 246), (96, 156, 222), 2)
        return L
    if nama == 'sarapan':
        return _duduk_dengan('minum')
    if nama == 'memakai_jaket':
        L.alpha_composite(girl_var(t, 'netral', 'lambai'))
        # syal terangkat di tangan, topi miring siap dipakai
        shape(L, [(430, 330), (560, 380), (540, 440), (420, 396)],
              (70, 150, 100), (34, 92, 70), 3, False)
        return L
    if nama == 'memakai_ransel':
        L.alpha_composite(girl_var(t, 'netral', 'diam'))
        rect(L, 468, 620, 110, 150, (196, 84, 92), (140, 52, 66), 3)
        rect(L, 492, 690, 62, 56, (242, 200, 116), (206, 158, 80), 2)
        d = ImageDraw.Draw(L)
        d.line(k([(404, 600), (478, 640)]), fill=(140, 52, 66, 255), width=12 * S)
        d.line(k([(256, 600), (330, 640)]), fill=(140, 52, 66, 255), width=12 * S)
        return L
    if nama == 'membuka_pintu':
        _pintu(L, terbuka=True)
        geser = layer(); geser.alpha_composite(girl_side(t), (int(-120 * S), 0))
        L.alpha_composite(_cermin(geser))
        return L
    if nama in ('keluar_rumah', 'masuk_rumah'):
        _pintu(L, terbuka=True)
        L.alpha_composite(pose('berjalan_kanan' if nama == 'keluar_rumah'
                               else 'berjalan_kiri', t=0.2))
        return L
    if nama == 'berjalan':
        return pose('berjalan_kiri', t=0.2)
    if nama == 'berlari':
        return pose('berlari_kecil', t=0.2)
    if nama == 'menunggu_bus':
        rect(L, 598, 520, 16, 470, (110, 116, 140), (60, 62, 88), 2, False)
        shape(L, ell(606, 510, 62, 62), (255, 214, 90), (226, 150, 50))
        L.alpha_composite(pose('sedih', t=t))
        return L
    if nama in ('naik_bus', 'turun_bus'):
        _bus(L)
        L.alpha_composite(pose('berjalan_kanan' if nama == 'naik_bus'
                               else 'berjalan_kiri', t=0.2))
        return L
    if nama == 'duduk_bus':
        # interior bus: jendela besar + kursi bus
        rect(L, 70, 300, 580, 300, (196, 222, 246), (150, 186, 228), 5)
        rect(L, 70, 600, 580, 26, (248, 196, 72), (214, 156, 44), 2)
        shape(L, [(120, 660), (240, 652), (248, 922), (128, 930)],
              (96, 140, 190), (62, 100, 150), 3, False)
        shape(L, [(120, 914), (470, 904), (476, 942), (128, 952)],
              (110, 156, 206), (76, 116, 166), 3, False)
        L.alpha_composite(girl_sit(t, 300))
        return L
    if nama == 'masuk_gerbang':
        for gx in (90, 606):
            rect(L, gx, 430, 44, 540, (156, 96, 96), (116, 68, 72), 3)
            shape(L, ell(gx + 22, 416, 34, 26), (250, 252, 255), (208, 218, 242), 2)
        rect(L, 90, 430, 560, 44, (70, 130, 96), (48, 98, 70), 3)
        L.alpha_composite(pose('berjalan_kanan', t=0.2))
        return L
    if nama in ('duduk_kelas', 'menulis', 'mengerjakan_pr'):
        # papan tulis di belakang
        rect(L, 330, 300, 360, 260, (70, 110, 96), (48, 84, 72), 5)
        shape(L, [(148, 688), (218, 680), (224, 922), (156, 930)],
              (138, 94, 64), (100, 66, 46), 3, False)
        shape(L, [(148, 914), (454, 904), (460, 942), (156, 952)],
              (156, 108, 74), (110, 74, 50), 3, False)
        L.alpha_composite(girl_sit(t, 292))
        _meja_kelas(L, buku=True, pensil=(nama != 'duduk_kelas'))
        if nama == 'menulis':
            _mitten(L, 536, 850, 28, 23)
        return L
    if nama == 'membaca':
        return pose('buku', expr='senyum_tipis', t=t)
    if nama == 'angkat_tangan':
        return pose('melambai', t=t)
    if nama == 'makan_siang':
        L.alpha_composite(_duduk_dengan('minum'))
        return L
    if nama == 'bermain_salju':
        return pose('bola_salju', t=t)
    if nama == 'manusia_salju':
        shape(L, ell(520, 1006, 96, 76), (248, 250, 255), (205, 215, 240))
        shape(L, ell(520, 896, 64, 58), (248, 250, 255), (205, 215, 240))
        d = ImageDraw.Draw(L)
        for ex in (500, 540):
            d.ellipse([(ex - 7) * S, 878 * S, (ex + 7) * S, 892 * S], fill=O)
        shape(L, [(520, 896), (576, 908), (520, 918)], (242, 140, 60), (206, 104, 36), 2, False)
        d.line(k([(462, 920), (396, 862)]), fill=(110, 76, 52, 255), width=9 * S)
        d.line(k([(578, 920), (644, 862)]), fill=(110, 76, 52, 255), width=9 * S)
        geser = layer(); geser.alpha_composite(pose('bola_salju_berdiri', expr='senang', t=t),
                                               (int(-150 * S), 0))
        L.alpha_composite(geser)
        return L
    if nama == 'pulang_berjalan':
        return pose('berjalan_kiri', t=0.2)
    if nama == 'minum_hangat':
        return pose('duduk_minum', t=t)
    if nama == 'menatap_jendela':
        rect(L, 360, 300, 300, 430, (120, 90, 74), (88, 64, 52), 5)
        rect(L, 378, 318, 264, 394, (176, 204, 240), (240, 204, 186), 2)
        d = ImageDraw.Draw(L)
        d.line(k([(510, 318), (510, 712)]), fill=(120, 90, 74, 255), width=8 * S)
        for fx, fy in ((430, 400), (560, 470), (470, 580), (590, 640), (420, 660)):
            d.ellipse([(fx - 6) * S, (fy - 6) * S, (fx + 6) * S, (fy + 6) * S],
                      fill=(255, 255, 255, 230))
        L.alpha_composite(_cermin(girl_side(t)))
        return L
    if nama == 'melambai_perpisahan':
        return pose('melambai', expr='senyum_tipis', t=t)
    raise ValueError(nama)
