# kegiatan_iggy.py — perpustakaan pose & kegiatan BERANIMASI versi Iggy.
# Karakter sama persis dengan adegan salju: gadis jaket kuning, topi+syal
# hijau, rok biru, outline gelap. Bedanya dari tempelan diam: tiap kegiatan
# punya parameter waktu t dan benar-benar bergerak (ayunan langkah, tangan
# menulis, cangkir terangkat, membungkuk berulang, napas tidur, dll).
#
# Pakai:
#   from kegiatan_iggy import kegiatan, tempel
#   layer = kegiatan('berjalan_kiri', t=1.2)          # RGBA 640x880 (x2)
#   tempel(bg, 'menulis', t, skala=0.9, cx=360, tanah_y=1080)
# bg adalah kanvas 1440x2560 (720x1280 supersampling 2x, seperti karakter.py).
# Titik jangkar layer: tengah-bawah (320, 830) = tanah di bawah sepatu.
from PIL import Image, ImageDraw, ImageFilter
import math

SS = 2
LW, LH = 640, 880
O = (50, 34, 44, 255)
KULIT = (255, 222, 200, 255); KULIT_G = (238, 184, 168, 255)
RAMBUT = (52, 44, 70, 255); RAMBUT_G = (28, 22, 40, 255)
JAKET = (240, 178, 60, 255); JAKET_G = (196, 118, 34, 255); JAKET_T = (248, 190, 72, 255)
HIJAU = (70, 150, 100, 255); HIJAU_G = (34, 92, 70, 255)
ROK = (64, 76, 126, 255); ROK_G = (34, 38, 78, 255)
SARUNG = (86, 110, 190, 255); SARUNG_G = (48, 62, 130, 255)
SEPATU = (80, 66, 92, 255)
PUTIH = (250, 250, 255, 255)


def _baru():
    return Image.new('RGBA', (LW * SS, LH * SS), (0, 0, 0, 0))


def _p(pts):
    return [(x * SS, y * SS) for x, y in pts]


def poly(d, pts, fill, line=3):
    d.polygon(_p(pts), fill=fill)
    if line:
        d.line(_p(pts + [pts[0]]), fill=O, width=line * SS, joint='curve')


def ell(d, cx, cy, rx, ry, fill, line=3):
    d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS],
              fill=fill, outline=O if line else None, width=line * SS if line else 1)


def seg(d, p1, p2, w1, w2, fill, line=3):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    ln = max(1.0, math.hypot(dx, dy)); ux, uy = -dy / ln, dx / ln
    poly(d, [(p1[0] + ux * w1 / 2, p1[1] + uy * w1 / 2),
             (p2[0] + ux * w2 / 2, p2[1] + uy * w2 / 2),
             (p2[0] - ux * w2 / 2, p2[1] - uy * w2 / 2),
             (p1[0] - ux * w1 / 2, p1[1] - uy * w1 / 2)], fill, line)
    ell(d, p2[0], p2[1], w2 / 2, w2 / 2, fill, 0)


def garis(d, pts, fill, w=4):
    d.line(_p(pts), fill=fill, width=int(w * SS), joint='curve')


_bayangan_cache = {}
def bayangan(L, cx=320, y=838, rx=150):
    if rx not in _bayangan_cache:
        sd = Image.new('RGBA', (rx * 2 * SS, 44 * SS), (0, 0, 0, 0))
        ImageDraw.Draw(sd).ellipse([4 * SS, 6 * SS, (rx * 2 - 4) * SS, 38 * SS],
                                   fill=(50, 50, 100, 105))
        _bayangan_cache[rx] = sd.filter(ImageFilter.GaussianBlur(6 * SS))
    L.alpha_composite(_bayangan_cache[rx], ((cx - rx) * SS, (y - 22) * SS))


def napas(L, x, y, t, arah=1):
    c = t % 1.6
    if c < 1:
        r = 12 + c * 34
        cx, cy = x + arah * c * 78, y - c * 24
        b = Image.new('RGBA', (int(r * 2 * SS), int(r * 1.5 * SS)), (0, 0, 0, 0))
        ImageDraw.Draw(b).ellipse([2 * SS, 2 * SS, b.width - 2 * SS, b.height - 2 * SS],
                                  fill=(255, 255, 255, int(145 * (1 - c))))
        L.alpha_composite(b.filter(ImageFilter.GaussianBlur(5 * SS)),
                          (int((cx - r) * SS), int((cy - r * .72) * SS)))


# ---------------- wajah ----------------
def wajah_depan(d, cx, cy, expr, t):
    # pipi merona
    for s in (-1, 1):
        d.ellipse([(cx + s * 52 - 22) * SS, (cy + 26) * SS, (cx + s * 52 + 22) * SS, (cy + 50) * SS],
                  fill=(238, 90, 110, 120))
    kedip = (t % 2.6) < 0.12
    for s in (-1, 1):
        ex, ey = cx + s * 38, cy
        if expr == 'senang':
            garis(d, [(ex - s * 19, ey - 34), (ex + s * 15, ey - 40)], O, 5)
            d.arc([(ex - 19) * SS, (ey - 15) * SS, (ex + 19) * SS, (ey + 17) * SS],
                  180, 360, fill=O, width=6 * SS)
        elif expr == 'terkejut':
            garis(d, [(ex - s * 19, ey - 50), (ex + s * 15, ey - 54)], O, 5)
            ell(d, ex, ey, 20, 21, (255, 255, 255, 255), 2)
            ell(d, ex, ey, 6, 8, (92, 52, 46, 255), 0)
        elif expr in ('mengantuk', 'tidur'):
            garis(d, [(ex - s * 19, ey - 28), (ex + s * 15, ey - 22)], O, 5)
            d.arc([(ex - 18) * SS, (ey - 13) * SS, (ex + 18) * SS, (ey + 9) * SS],
                  0, 180, fill=O, width=6 * SS)
        else:
            if expr in ('sedih', 'kedinginan'):
                garis(d, [(ex - s * 21, ey - 37), (ex + s * 17, ey - 27)], O, 5)
            else:
                garis(d, [(ex - s * 19, ey - 35), (ex + s * 15, ey - 35)], O, 5)
            if kedip:
                d.arc([(ex - 18) * SS, (ey - 11) * SS, (ex + 18) * SS, (ey + 7) * SS],
                      0, 180, fill=O, width=5 * SS)
            else:
                ell(d, ex, ey, 18, 14, (255, 255, 255, 255), 2)
                ell(d, ex, ey, 9, 12, (92, 52, 46, 255), 0)
                ell(d, ex - 3, ey - 4, 3, 3, (255, 255, 255, 255), 0)
                garis(d, [(ex - 19, ey - 9), (ex, ey - 16), (ex + 20, ey - 8)], O, 5)
    garis(d, [(cx - 2, cy + 18), (cx + 5, cy + 31)], (180, 110, 110, 255), 3)
    if expr == 'senang':
        d.pieslice([(cx - 25) * SS, (cy + 46) * SS, (cx + 25) * SS, (cy + 92) * SS],
                   0, 180, fill=(150, 60, 70, 255), outline=O, width=3 * SS)
        d.pieslice([(cx - 15) * SS, (cy + 68) * SS, (cx + 15) * SS, (cy + 92) * SS],
                   0, 180, fill=(238, 120, 130, 255))
    elif expr == 'terkejut':
        ell(d, cx, cy + 72, 13, 17, (150, 60, 70, 255), 3)
    elif expr == 'mengantuk':
        bukaan = 12 + 8 * (0.5 + 0.5 * math.sin(t * 2.2))   # menguap membuka-menutup
        ell(d, cx, cy + 70, 15, bukaan, (170, 90, 95, 255), 3)
    elif expr == 'netral':
        d.arc([(cx - 19) * SS, (cy + 44) * SS, (cx + 19) * SS, (cy + 80) * SS],
              15, 165, fill=(140, 58, 70, 255), width=4 * SS)
    elif expr == 'kedinginan':
        pts = [(cx - 17 + i * 6, cy + 68 + (4 if i % 2 else -2)) for i in range(7)]
        garis(d, pts, (140, 58, 70, 255), 3)
    else:
        garis(d, [(cx - 17, cy + 70), (cx, cy + 63), (cx + 17, cy + 70)], (140, 58, 70, 255), 3)


def kepala_depan(d, cx, cy, expr, t):
    poly(d, [(cx - 88, cy - 60), (cx - 58, cy - 112), (cx + 58, cy - 112), (cx + 90, cy - 52),
             (cx + 80, cy + 38), (cx + 38, cy + 92), (cx, cy + 105), (cx - 40, cy + 92),
             (cx - 82, cy + 36)], KULIT)
    poly(d, [(cx - 100, cy - 22), (cx - 88, cy - 120), (cx, cy - 150), (cx + 90, cy - 120),
             (cx + 102, cy - 22), (cx + 68, cy - 58), (cx + 28, cy - 52), (cx - 6, cy - 74),
             (cx - 38, cy - 52), (cx - 72, cy - 58)], RAMBUT)
    wajah_depan(d, cx, cy, expr, t)
    poly(d, [(cx - 104, cy - 58), (cx - 88, cy - 132), (cx - 38, cy - 168), (cx + 38, cy - 168),
             (cx + 88, cy - 132), (cx + 104, cy - 58), (cx, cy - 84)], HIJAU)
    ell(d, cx, cy - 174, 29, 27, (245, 240, 225, 255))


def syal_depan(d, cx, cy):
    poly(d, [(cx - 62, cy), (cx, cy + 20), (cx + 62, cy), (cx + 64, cy + 38),
             (cx, cy + 58), (cx - 64, cy + 38)], HIJAU)
    poly(d, [(cx + 18, cy + 44), (cx + 52, cy + 40), (cx + 58, cy + 112),
             (cx + 28, cy + 120)], HIJAU)


def sepatu(d, x, y, arah=1, gelap=False):
    c = (72, 58, 84, 255) if gelap else SEPATU
    poly(d, [(x - 16 * arah, y - 34), (x + 14 * arah, y - 34), (x + 38 * arah, y - 8),
             (x + 34 * arah, y), (x - 20 * arah, y)], c)


def kaki_depan(d, hip, lutut, mata_kaki, gelap=False):
    kulit = KULIT_G if gelap else KULIT
    seg(d, hip, lutut, 46, 38, kulit)
    seg(d, lutut, mata_kaki, 38, 30, kulit)
    seg(d, (lutut[0] + (mata_kaki[0] - lutut[0]) * .55, lutut[1] + (mata_kaki[1] - lutut[1]) * .55),
        mata_kaki, 36, 30, PUTIH, 2)
    sepatu(d, mata_kaki[0], mata_kaki[1] + 34, 1, gelap)


def lengan(d, bahu, siku, tangan, gelap=False):
    c = JAKET_G if gelap else JAKET_T
    seg(d, bahu, siku, 56, 46, c)
    seg(d, siku, tangan, 46, 38, c)
    ell(d, tangan[0], tangan[1], 27, 23, SARUNG_G if gelap else SARUNG)


def badan_depan(d, cx, bahu_y, pinggang_y, goyang=0):
    poly(d, [(cx - 84, pinggang_y - 6), (cx + 84, pinggang_y - 6),
             (cx + 122 + goyang, pinggang_y + 118), (cx - 122 + goyang, pinggang_y + 118)], ROK)
    for i in range(-4, 5):
        garis(d, [(cx + i * 18, pinggang_y), (cx + i * 27 + goyang, pinggang_y + 112)],
              (26, 28, 60, 255), 4)
    garis(d, [(cx - 108 + goyang * .7, pinggang_y + 76), (cx + 108 + goyang * .7, pinggang_y + 76)],
          (170, 60, 88, 255), 6)
    poly(d, [(cx - 68, bahu_y + 16), (cx, bahu_y), (cx + 68, bahu_y + 16),
             (cx + 96, bahu_y + 108), (cx + 88, pinggang_y + 14), (cx - 88, pinggang_y + 14),
             (cx - 96, bahu_y + 108)], JAKET)
    for yy in (bahu_y + 96, bahu_y + 146, bahu_y + 196):
        d.arc([(cx - 92) * SS, (yy - 20) * SS, (cx + 92) * SS, (yy + 14) * SS],
              20, 160, fill=(150, 86, 26, 255), width=3 * SS)
    garis(d, [(cx, bahu_y + 22), (cx, pinggang_y + 10)], (235, 240, 245, 255), 4)


# ---------------- tampak depan beranimasi ----------------
def _depan(t, expr, lengan_kiri, lengan_kanan, bob=0, goyang=0, ransel=False):
    L = _baru(); d = ImageDraw.Draw(L)
    cx = 320 + goyang
    bayangan(L, cx)
    if ransel:
        poly(d, [(cx - 118, 400 + bob), (cx - 92, 372 + bob), (cx + 92, 372 + bob),
                 (cx + 118, 400 + bob), (cx + 112, 560 + bob), (cx - 112, 560 + bob)],
             (196, 84, 92, 255))
    poly(d, [(cx - 112, 250 + bob), (cx, 180 + bob), (cx + 114, 250 + bob), (cx + 124, 420 + bob),
             (cx + 78, 478 + bob), (cx - 78, 478 + bob), (cx - 122, 415 + bob)], RAMBUT)
    for s in (-1, 1):
        kaki_depan(d, (cx + s * 40, 560 + bob), (cx + s * 46, 678), (cx + s * 44, 796))
    badan_depan(d, cx, 368 + bob, 548 + bob, goyang)
    for s, (siku, tangan) in ((-1, lengan_kiri), (1, lengan_kanan)):
        lengan(d, (cx + s * 72, 402 + bob), (cx + siku[0], siku[1] + bob),
               (cx + tangan[0], tangan[1] + bob))
    kepala_depan(d, cx, 262 + bob, expr, t)
    syal_depan(d, cx, 362 + bob)
    if ransel:
        for s in (-1, 1):
            garis(d, [(cx + s * 58, 392 + bob), (cx + s * 62, 520 + bob)], (150, 52, 62, 255), 13)
    return L


def _menguap(t):
    bob = math.sin(t * 2.2) * 4
    angkat = 0.5 + 0.5 * math.sin(t * 2.2)
    tangan = (26, 470 - angkat * 118)
    L = _depan(t, 'mengantuk', ((-118, 512), (-102, 598)), ((124, 500), tangan), bob=bob)
    return L


def _melambai(t):
    wv = math.sin(t * 7) * 26
    return _depan(t, 'senang', ((-118, 512), (-102, 598)),
                  ((148, 356), (162 + wv, 238)), bob=abs(math.sin(t * 3.5)) * -6)


def _terkejut(t):
    lompat = -abs(math.sin(min(t * 3, math.pi))) * 26 if t < 1.1 else 0
    return _depan(t, 'terkejut', ((-138, 492), (-88, 382)), ((138, 492), (88, 382)), bob=lompat)


def _menunggu(t):
    sh = math.sin(t * 34) * 2.2
    L = _depan(t, 'kedinginan', ((-118, 514), (-66, 578)), ((118, 514), (66, 578)),
               bob=math.sin(t * 3) * 3, goyang=sh, ransel=True)
    napas(L, 368, 348, t, 1)
    return L


def _membaca(t):
    L = _depan(t, 'netral', ((-122, 520), (-98, 622)), ((122, 520), (98, 622)),
               bob=math.sin(t * 2.4) * 3)
    d = ImageDraw.Draw(L)
    flip = (t % 2.4) / 2.4
    # buku terbuka dipegang dua tangan di sudut bawah
    poly(d, [(222, 540), (318, 522), (318, 632), (222, 648)], (252, 248, 238, 255))
    poly(d, [(318, 522), (414, 540), (414, 648), (318, 632)], (244, 238, 226, 255))
    poly(d, [(214, 532), (318, 512), (422, 532), (422, 556), (318, 536), (214, 556)],
         (170, 60, 88, 255))
    for i in range(4):
        garis(d, [(240, 566 + i * 18), (300, 556 + i * 18)], (150, 140, 130, 255), 3)
        garis(d, [(338, 556 + i * 18), (398, 566 + i * 18)], (150, 140, 130, 255), 3)
    if flip > 0.82:  # halaman membalik
        u = (flip - 0.82) / 0.18
        x = 318 + 96 * math.cos(u * math.pi)
        poly(d, [(318, 522), (x, 532 - 26 * math.sin(u * math.pi)), (x, 640), (318, 632)],
             (255, 252, 244, 255), 2)
    for s in (-1, 1):
        ell(d, 320 + s * 98, 622, 27, 23, SARUNG)
    return L


def _payung(t):
    goyang = math.sin(t * 2.6) * 7
    L = _depan(t, 'sedih', ((-118, 512), (-102, 598)), ((126, 470), (112, 356)),
               bob=math.sin(t * 3) * 3, goyang=goyang * .4)
    d = ImageDraw.Draw(L)
    gx, gy = 432 + goyang, 356
    garis(d, [(gx, gy + 60), (gx + goyang, 128)], (90, 70, 60, 255), 7)
    # kubah payung beruas
    pts = [(gx + goyang + 168 * math.cos(a), 150 - 92 * math.sin(a))
           for a in [i * math.pi / 14 for i in range(15)]]
    poly(d, pts, (64, 92, 168, 255))
    for i in range(1, 6):
        a = i * math.pi / 6
        garis(d, [(gx + goyang, 128),
                  (gx + goyang + 168 * math.cos(a), 150 - 92 * math.sin(a))],
              (40, 58, 116, 255), 3)
    ell(d, gx + goyang, 52, 8, 16, (90, 70, 60, 255), 2)
    ell(d, gx, gy, 27, 23, SARUNG)
    return L


def _bola_salju(t):
    bob = abs(math.sin(t * 4)) * -5
    L = _depan(t, 'senang', ((-122, 508), (-56, 600)), ((122, 508), (56, 600)), bob=bob)
    d = ImageDraw.Draw(L)
    r = 40 + math.sin(t * 4) * 3
    ell(d, 320, 588 + bob, r, r * .92, (250, 251, 255, 255))
    ell(d, 306, 574 + bob, 10, 7, (255, 255, 255, 255), 0)
    for s in (-1, 1):
        ell(d, 320 + s * 56, 600 + bob, 27, 23, SARUNG)
    return L


# ---------------- tampak samping: jalan / lari / bungkuk ----------------
def _samping(t, arah=-1, cepat=1.0, expr='sedih', ransel=False, langkah=118):
    # arah -1 menghadap kiri, +1 kanan. Fase langkah mengikuti t.
    L = _baru(); d = ImageDraw.Draw(L)
    d_ = arah
    ph = t * 2 * math.pi / (0.8 / cepat)
    s1, s2 = math.sin(ph), math.sin(ph + math.pi)
    bob = -abs(math.cos(ph)) * (7 if cepat == 1 else 12)
    condong = d_ * (6 if cepat == 1 else 20)
    cx = 320
    bayangan(L, cx, rx=170)
    hip = (cx, 566 + bob)
    bahu = (cx + condong, 402 + bob)
    kepala_c = (cx + condong + d_ * 26, 268 + bob)
    if ransel:
        poly(d, [(cx - d_ * 44, 392 + bob), (cx - d_ * 112, 410 + bob), (cx - d_ * 118, 548 + bob),
                 (cx - d_ * 52, 566 + bob)], (196, 84, 92, 255))
    # rambut belakang berkibar berlawanan arah
    kibar = math.sin(ph) * 10
    poly(d, [(kepala_c[0] - d_ * 30, kepala_c[1] - 92), (kepala_c[0] - d_ * 96, kepala_c[1] - 30),
             (kepala_c[0] - d_ * (118 + kibar), kepala_c[1] + 130),
             (kepala_c[0] - d_ * 62, kepala_c[1] + 196), (kepala_c[0] - d_ * 18, kepala_c[1] + 120),
             (kepala_c[0] - d_ * 6, kepala_c[1] + 10)], RAMBUT)

    def kaki(fase, gelap):
        ayun = math.sin(fase) * langkah
        angkat = max(0.0, math.cos(fase)) * (30 if cepat == 1 else 58)
        mata = (cx + d_ * ayun, 796 - angkat)
        lutut = ((hip[0] + mata[0]) / 2 + d_ * (26 + angkat * .35), (hip[1] + mata[1]) / 2 + 8)
        kulit = KULIT_G if gelap else KULIT
        seg(d, hip, lutut, 48, 39, kulit)
        seg(d, lutut, mata, 39, 30, kulit)
        seg(d, (lutut[0] + (mata[0] - lutut[0]) * .55, lutut[1] + (mata[1] - lutut[1]) * .55),
            mata, 37, 30, PUTIH, 2)
        sepatu(d, mata[0], mata[1] + 34, d_, gelap)

    def tangan_ayun(fase, gelap):
        ayun = math.sin(fase) * (82 if cepat == 1 else 108)
        siku = (bahu[0] + d_ * ayun * .45, bahu[1] + 108)
        tangan = (bahu[0] + d_ * ayun, bahu[1] + 182 - max(0, ayun * d_) * .18)
        lengan(d, (bahu[0] - d_ * 6, bahu[1] + 8), siku, tangan, gelap)

    kaki(ph + math.pi, True)
    tangan_ayun(ph, True)
    kaki(ph, False)
    # rok berayun
    sway = d_ * math.sin(ph) * 13
    poly(d, [(cx - 60, 540 + bob), (cx + 62, 540 + bob), (cx + 96 + sway, 660 + bob),
             (cx - 104 + sway, 660 + bob)], ROK)
    for i in range(-2, 3):
        garis(d, [(cx + i * 25, 548 + bob), (cx + i * 33 + sway, 652 + bob)], (26, 28, 60, 255), 4)
    garis(d, [(cx - 94 + sway, 618 + bob), (cx + 86 + sway, 618 + bob)], (170, 60, 88, 255), 6)
    # jaket condong ke arah jalan
    poly(d, [(bahu[0] - 58, bahu[1] - 26), (bahu[0] + 34, bahu[1] - 40), (cx + 62, 470 + bob),
             (cx + 56, 566 + bob), (cx - 54, 568 + bob), (bahu[0] - 72, 478 + bob)], JAKET)
    for yy in (470, 518):
        d.arc([(cx - 74) * SS, (yy - 20 + bob) * SS, (cx + 64) * SS, (yy + 14 + bob) * SS],
              15, 165, fill=(150, 86, 26, 255), width=3 * SS)
    tangan_ayun(ph + math.pi, False)
    # kepala profil
    hx, hy = kepala_c
    poly(d, [(hx - d_ * 58, hy - 88), (hx + d_ * 44, hy - 96), (hx + d_ * 76, hy - 30),
             (hx + d_ * 94, hy + 16), (hx + d_ * 76, hy + 30), (hx + d_ * 80, hy + 52),
             (hx + d_ * 62, hy + 84), (hx + d_ * 8, hy + 102), (hx - d_ * 52, hy + 82),
             (hx - d_ * 70, hy - 6)], KULIT)
    poly(d, [(hx - d_ * 72, hy - 34), (hx - d_ * 52, hy - 116), (hx + d_ * 30, hy - 140),
             (hx + d_ * 78, hy - 88), (hx + d_ * 80, hy - 18), (hx + d_ * 38, hy - 52),
             (hx - d_ * 8, hy - 46), (hx - d_ * 48, hy - 56)], RAMBUT)
    d.ellipse([(hx + d_ * 18 - 22) * SS, (hy + 24) * SS, (hx + d_ * 18 + 22) * SS, (hy + 48) * SS],
              fill=(238, 90, 110, 120))
    ex, ey = hx + d_ * 42, hy - 4
    if expr == 'senang':
        d.arc([(ex - 16) * SS, (ey - 13) * SS, (ex + 16) * SS, (ey + 15) * SS],
              180, 360, fill=O, width=6 * SS)
        d.pieslice([(hx + d_ * 52 - 18) * SS, (hy + 52) * SS, (hx + d_ * 52 + 18) * SS, (hy + 88) * SS],
                   0, 180, fill=(150, 60, 70, 255), outline=O, width=3 * SS)
    elif expr == 'kedinginan':
        garis(d, [(ex - d_ * 18, ey - 36), (ex + d_ * 16, ey - 26)], O, 5)
        ell(d, ex, ey, 15, 14, (255, 255, 255, 255), 2)
        ell(d, ex + d_ * 4, ey, 7, 11, (92, 52, 46, 255), 0)
        pts = [(hx + d_ * (44 + i * 6), hy + 66 + (4 if i % 2 else -2)) for i in range(6)]
        garis(d, pts, (140, 58, 70, 255), 3)
    else:
        garis(d, [(ex - d_ * 18, ey - 38), (ex + d_ * 16, ey - 29)], O, 5)
        if (t % 2.6) < 0.12:
            d.arc([(ex - 15) * SS, (ey - 11) * SS, (ex + 15) * SS, (ey + 7) * SS],
                  0, 180, fill=O, width=5 * SS)
        else:
            ell(d, ex, ey, 15, 14, (255, 255, 255, 255), 2)
            ell(d, ex + d_ * 4, ey, 7, 11, (92, 52, 46, 255), 0)
            ell(d, ex + d_ * 2, ey - 4, 3, 3, (255, 255, 255, 255), 0)
        garis(d, [(hx + d_ * 46, hy + 68), (hx + d_ * 62, hy + 62), (hx + d_ * 76, hy + 68)],
              (140, 58, 70, 255), 3)
    poly(d, [(hx - d_ * 82, hy - 62), (hx - d_ * 62, hy - 138), (hx - d_ * 4, hy - 172),
             (hx + d_ * 58, hy - 160), (hx + d_ * 84, hy - 96), (hx + d_ * 80, hy - 44),
             (hx, hy - 72), (hx - d_ * 52, hy - 76)], HIJAU)
    ell(d, hx - d_ * 2, hy - 178, 28, 26, (245, 240, 225, 255))
    # syal + ujung berkibar ke belakang
    poly(d, [(hx - d_ * 46, hy + 94), (hx + d_ * 26, hy + 108), (hx + d_ * 54, hy + 94),
             (hx + d_ * 54, hy + 126), (hx, hy + 144), (hx - d_ * 48, hy + 126)], HIJAU)
    kib = math.sin(ph + 1) * 12
    poly(d, [(hx - d_ * 40, hy + 116), (hx - d_ * (138 + kib), hy + 92 + kib),
             (hx - d_ * (152 + kib), hy + 136 + kib), (hx - d_ * 48, hy + 156)], HIJAU)
    napas(L, hx + d_ * 96, hy + 62, t, d_)
    return L


def _bermain_salju(t):
    # membungkuk berulang membentuk bola salju, manusia salju kecil di samping
    L = _baru(); d = ImageDraw.Draw(L)
    bayangan(L, 330, rx=190)
    u = 0.5 + 0.5 * math.sin(t * 2.6)          # 0 tegak .. 1 bungkuk penuh
    # manusia salju
    ell(d, 512, 776, 56, 50, (250, 251, 255, 255))
    ell(d, 512, 688, 40, 38, (250, 251, 255, 255))
    ell(d, 500, 680, 4, 4, O, 0); ell(d, 524, 680, 4, 4, O, 0)
    poly(d, [(512, 692), (544, 700), (512, 706)], (240, 140, 60, 255), 2)
    garis(d, [(478, 700), (438, 664)], (100, 72, 52, 255), 6)
    garis(d, [(546, 700), (584, 668)], (100, 72, 52, 255), 6)
    # kaki tetap, lutut sedikit menekuk saat bungkuk
    hip = (268, 566 + u * 26)
    for gelap, dx in ((True, -34), (False, 36)):
        mata = (268 + dx, 796)
        lutut = ((hip[0] + mata[0]) / 2 + 18 + u * 22, 688)
        kulit = KULIT_G if gelap else KULIT
        seg(d, hip, lutut, 48, 39, kulit)
        seg(d, lutut, mata, 39, 30, kulit)
        seg(d, (lutut[0] + (mata[0] - lutut[0]) * .55, lutut[1] + (mata[1] - lutut[1]) * .55),
            mata, 37, 30, PUTIH, 2)
        sepatu(d, mata[0], 830, 1, gelap)
    # rok + jaket miring mengikuti bungkuk
    poly(d, [(212, 540 + u * 24), (330, 540 + u * 24), (372, 662 + u * 18), (178, 662 + u * 18)], ROK)
    garis(d, [(190, 620 + u * 20), (358, 620 + u * 20)], (170, 60, 88, 255), 6)
    bahu = (268 + u * 96, 408 + u * 92)
    poly(d, [(bahu[0] - 62, bahu[1] - 30), (bahu[0] + 42, bahu[1] - 38), (338, 500 + u * 40),
             (330, 574 + u * 24), (214, 574 + u * 24), (bahu[0] - 78, 486 + u * 40)], JAKET)
    # lengan jauh turun ke bola
    bola = (408, 792)
    seg(d, (bahu[0] - 10, bahu[1] + 16), (bahu[0] + 52, bahu[1] + 140), 50, 42, JAKET_G)
    seg(d, (bahu[0] + 52, bahu[1] + 140), (bola[0] - 26, bola[1] - 18 - (1 - u) * 60), 42, 36, JAKET_G)
    # kepala menunduk ke bola
    hx, hy = bahu[0] + 34, bahu[1] - 118
    poly(d, [(hx - 84, hy - 20), (hx - 60, hy - 104), (hx + 34, hy - 122), (hx + 82, hy - 66),
             (hx + 92, hy + 6), (hx + 72, hy + 22), (hx + 74, hy + 48), (hx + 52, hy + 80),
             (hx - 6, hy + 94), (hx - 62, hy + 66)], KULIT)
    poly(d, [(hx - 92, hy - 28), (hx - 70, hy - 112), (hx + 20, hy - 136), (hx + 80, hy - 84),
             (hx + 82, hy - 12), (hx + 36, hy - 48), (hx - 16, hy - 42), (hx - 58, hy - 52)], RAMBUT)
    d.arc([(hx + 22) * SS, (hy - 16) * SS, (hx + 54) * SS, (hy + 14) * SS],
          180, 360, fill=O, width=6 * SS)
    d.pieslice([(hx + 38) * SS, (hy + 44) * SS, (hx + 74) * SS, (hy + 80) * SS],
               0, 180, fill=(150, 60, 70, 255), outline=O, width=3 * SS)
    d.ellipse([(hx + 6) * SS, (hy + 18) * SS, (hx + 50) * SS, (hy + 42) * SS],
              fill=(238, 90, 110, 120))
    poly(d, [(hx - 88, hy - 56), (hx - 68, hy - 132), (hx - 6, hy - 166), (hx + 56, hy - 150),
             (hx + 86, hy - 88), (hx + 80, hy - 38), (hx, hy - 66), (hx - 58, hy - 70)], HIJAU)
    ell(d, hx, hy - 172, 28, 26, (245, 240, 225, 255))
    poly(d, [(hx - 56, hy + 86), (hx + 30, hy + 100), (hx + 60, hy + 86), (hx + 62, hy + 124),
             (hx, hy + 144), (hx - 58, hy + 124)], HIJAU)
    # bola salju yang dibentuk + lengan dekat menepuknya
    r = 34 + u * 8
    ell(d, bola[0], bola[1], r, r * .9, (250, 251, 255, 255))
    seg(d, (bahu[0] + 8, bahu[1] + 20), (bahu[0] + 84, bahu[1] + 150), 54, 44, JAKET_T)
    seg(d, (bahu[0] + 84, bahu[1] + 150), (bola[0] + 8, bola[1] - 26 - (1 - u) * 74), 44, 38, JAKET_T)
    ell(d, bola[0] + 8, bola[1] - 26 - (1 - u) * 74, 26, 22, SARUNG)
    ell(d, bola[0] - 26, bola[1] - 18 - (1 - u) * 60, 24, 20, SARUNG_G)
    return L


# ---------------- duduk menyamping: minum / sarapan / menulis ----------------
def _duduk(t, mode):
    # mode: minum | sarapan | menulis | membaca_duduk
    L = _baru(); d = ImageDraw.Draw(L)
    br = math.sin(t * 2.6) * 3
    bayangan(L, 330, y=842, rx=210)
    # kursi
    garis(d, [(196, 470), (196, 826)], (110, 76, 52, 255), 13)
    garis(d, [(196, 560), (196, 560)], (110, 76, 52, 255), 13)
    poly(d, [(182, 606), (356, 606), (356, 632), (182, 632)], (146, 102, 66, 255))
    garis(d, [(216, 632), (216, 826)], (110, 76, 52, 255), 12)
    garis(d, [(336, 632), (336, 826)], (110, 76, 52, 255), 12)
    for yy in (500, 552):
        garis(d, [(190, yy), (252, yy)], (146, 102, 66, 255), 10)
    hip = (262, 596)
    # kaki jauh lalu dekat: paha mendatar, betis vertikal, sepatu menapak
    for gelap, dx, dy in ((True, -26, 8), (False, 0, 0)):
        lutut = (418 + dx, 612 + dy); mata = (418 + dx, 796 + dy)
        kulit = KULIT_G if gelap else KULIT
        seg(d, (hip[0] + dx * .4, hip[1] + dy), lutut, 54, 44, kulit)
        seg(d, lutut, mata, 44, 34, kulit)
        seg(d, (lutut[0], lutut[1] + 104), mata, 40, 34, PUTIH, 2)
        sepatu(d, mata[0], mata[1] + 34, 1, gelap)
    # rambut belakang
    poly(d, [(196, 330 + br), (262, 268 + br), (330, 316 + br), (344, 470 + br),
             (292, 540 + br), (222, 512 + br), (192, 420 + br)], RAMBUT)
    # lengan jauh di pangkuan
    seg(d, (282, 452 + br), (338, 548), 50, 42, JAKET_G)
    seg(d, (338, 548), (402, 592), 42, 36, JAKET_G)
    ell(d, 410, 596, 25, 21, SARUNG_G)
    # rok menutup pangkal paha
    poly(d, [(196, 548), (318, 556), (392, 620), (372, 664), (238, 660), (188, 606)], ROK)
    for i in range(4):
        garis(d, [(224 + i * 36, 562), (238 + i * 38, 650)], (26, 28, 60, 255), 4)
    garis(d, [(200, 628), (378, 640)], (170, 60, 88, 255), 6)
    # jaket
    poly(d, [(206, 448 + br), (262, 414 + br), (338, 430 + br), (362, 520), (344, 586),
             (222, 586), (198, 512)], JAKET)
    for yy in (498, 544):
        d.arc([(198) * SS, (yy - 20) * SS, (362) * SS, (yy + 14) * SS],
              15, 165, fill=(150, 86, 26, 255), width=3 * SS)
    garis(d, [(322, 436 + br), (328, 582)], (235, 240, 245, 255), 4)
    # meja
    poly(d, [(404, 560), (612, 560), (612, 584), (404, 584)], (146, 102, 66, 255))
    garis(d, [(428, 584), (428, 826)], (110, 76, 52, 255), 12)
    garis(d, [(586, 584), (586, 826)], (110, 76, 52, 255), 12)
    # kepala profil kanan
    hx, hy = 292, 330 + br
    poly(d, [(hx - 62, hy - 76), (hx + 36, hy - 88), (hx + 76, hy - 26), (hx + 94, hy + 18),
             (hx + 76, hy + 32), (hx + 80, hy + 54), (hx + 60, hy + 86), (hx + 4, hy + 102),
             (hx - 58, hy + 80), (hx - 74, hy - 4)], KULIT)
    poly(d, [(hx - 76, hy - 30), (hx - 54, hy - 112), (hx + 30, hy - 136), (hx + 80, hy - 84),
             (hx + 82, hy - 14), (hx + 38, hy - 48), (hx - 10, hy - 42), (hx - 52, hy - 52)], RAMBUT)
    d.ellipse([(hx + 16) * SS, (hy + 24) * SS, (hx + 60) * SS, (hy + 48) * SS],
              fill=(238, 90, 110, 120))
    ex, ey = hx + 44, hy - 2
    if mode in ('menulis', 'membaca_duduk'):
        d.arc([(ex - 15) * SS, (ey - 8) * SS, (ex + 15) * SS, (ey + 16) * SS],
              10, 170, fill=O, width=6 * SS)   # mata menunduk ke meja
        garis(d, [(ex - 17, ey - 32), (ex + 16, ey - 30)], O, 5)
    else:
        d.arc([(ex - 16) * SS, (ey - 14) * SS, (ex + 16) * SS, (ey + 14) * SS],
              180, 360, fill=O, width=6 * SS)
    d.arc([(hx + 44) * SS, (hy + 52) * SS, (hx + 80) * SS, (hy + 84) * SS],
          20, 150, fill=(140, 58, 70, 255), width=4 * SS)
    poly(d, [(hx - 84, hy - 58), (hx - 64, hy - 134), (hx - 4, hy - 168), (hx + 58, hy - 154),
             (hx + 86, hy - 92), (hx + 82, hy - 40), (hx, hy - 68), (hx - 56, hy - 72)], HIJAU)
    ell(d, hx, hy - 174, 28, 26, (245, 240, 225, 255))
    poly(d, [(hx - 58, hy + 90), (hx + 28, hy + 106), (hx + 62, hy + 90), (hx + 64, hy + 130),
             (hx, hy + 150), (hx - 60, hy + 130)], HIJAU)
    bahu = (318, 458 + br)
    if mode == 'minum':
        # cangkir terangkat ke mulut lalu turun, berulang
        u = 0.5 + 0.5 * math.sin(t * 1.9 - 1.2)
        u = u * u * (3 - 2 * u)
        tangan = (512 - u * 118, 548 - u * 128)
        siku = (420 - u * 30, 560 - u * 40)
        seg(d, bahu, siku, 54, 44, JAKET_T)
        seg(d, siku, tangan, 44, 37, JAKET_T)
        # cangkir di tangan, miring saat di mulut
        cxp, cyp = tangan[0] + 16, tangan[1] - 14
        poly(d, [(cxp - 30, cyp - 26), (cxp + 30, cyp - 26), (cxp + 24, cyp + 26),
                 (cxp - 24, cyp + 26)], (196, 84, 92, 255))
        ell(d, cxp, cyp - 26, 30, 9, (120, 72, 44, 255), 2)
        d.arc([(cxp + 22) * SS, (cyp - 18) * SS, (cxp + 52) * SS, (cyp + 18) * SS],
              -80, 80, fill=O, width=5 * SS)
        ell(d, tangan[0], tangan[1], 26, 22, SARUNG)
        for i in range(2):  # uap naik bergelombang
            pts = [(cxp - 12 + i * 24 + math.sin(t * 4 + i * 2 + j) * 7, cyp - 44 - j * 22)
                   for j in range(4)]
            garis(d, pts, (255, 255, 255, 190), 5)
    elif mode == 'sarapan':
        # sendok dari mangkuk ke mulut berulang
        u = 0.5 + 0.5 * math.sin(t * 2.3 - 1.2)
        u = u * u * (3 - 2 * u)
        tangan = (496 - u * 104, 536 - u * 116)
        siku = (414 - u * 24, 556 - u * 34)
        seg(d, bahu, siku, 54, 44, JAKET_T)
        seg(d, siku, tangan, 44, 37, JAKET_T)
        # mangkuk di meja + roti
        d.pieslice([452 * SS, 512 * SS, 556 * SS, 584 * SS], 0, 180,
                   fill=(86, 110, 190, 255), outline=O, width=3 * SS)
        ell(d, 504, 514, 52, 13, (252, 226, 178, 255), 2)
        ell(d, 566, 540, 34, 20, (232, 178, 110, 255))
        garis(d, [(tangan[0], tangan[1]), (tangan[0] + 34, tangan[1] - 22)], (150, 150, 160, 255), 6)
        ell(d, tangan[0] + 42, tangan[1] - 26, 14, 9, (190, 190, 200, 255), 2)
        ell(d, tangan[0], tangan[1], 26, 22, SARUNG)
        for i in range(2):
            pts = [(492 + i * 26 + math.sin(t * 4 + i * 2 + j) * 6, 492 - j * 20) for j in range(3)]
            garis(d, pts, (255, 255, 255, 180), 5)
    elif mode == 'menulis':
        # kertas di meja, tangan + pensil bergerak menulis baris demi baris
        poly(d, [(448, 528), (584, 528), (584, 562), (448, 562)], (252, 250, 244, 255))
        baris = int(t * 0.9) % 3
        for i in range(3):
            w = 118 if i < baris else (30 + (t * 0.9 % 1) * 88 if i == baris else 0)
            if w > 4:
                garis(d, [(462, 538 + i * 9), (462 + w, 538 + i * 9)], (120, 120, 140, 255), 3)
        tx = 470 + (t * 0.9 % 1) * 96
        ty = 532 + baris * 9 + math.sin(t * 22) * 2.5
        siku = (398, 576)
        seg(d, bahu, siku, 54, 44, JAKET_T)
        seg(d, siku, (tx, ty - 16), 44, 37, JAKET_T)
        garis(d, [(tx + 6, ty - 34), (tx, ty + 2)], (240, 170, 60, 255), 8)
        poly(d, [(tx - 5, ty - 6), (tx + 5, ty - 6), (tx, ty + 4)], (60, 50, 60, 255), 1)
        ell(d, tx + 2, ty - 18, 25, 21, SARUNG)
    else:  # membaca_duduk: buku di meja, halaman membalik
        poly(d, [(448, 516), (516, 506), (516, 556), (448, 562)], (252, 248, 238, 255))
        poly(d, [(516, 506), (584, 516), (584, 562), (516, 556)], (244, 238, 226, 255))
        flip = (t % 2.6) / 2.6
        if flip > 0.84:
            u = (flip - 0.84) / 0.16
            x = 516 + 68 * math.cos(u * math.pi)
            poly(d, [(516, 506), (x, 512 - 20 * math.sin(u * math.pi)), (x, 558), (516, 556)],
                 (255, 252, 244, 255), 2)
        seg(d, bahu, (412, 552), 54, 44, JAKET_T)
        seg(d, (412, 552), (470, 548), 44, 37, JAKET_T)
        ell(d, 474, 548, 25, 21, SARUNG)
    return L


def _tidur(t):
    L = _baru(); d = ImageDraw.Draw(L)
    napas_u = math.sin(t * 1.7) * 7
    bayangan(L, 320, y=700, rx=260)
    # ranjang
    poly(d, [(52, 470), (104, 470), (104, 700), (52, 700)], (110, 76, 52, 255))
    poly(d, [(560, 560), (604, 560), (604, 700), (560, 700)], (110, 76, 52, 255))
    poly(d, [(52, 620), (604, 620), (604, 664), (52, 664)], (146, 102, 66, 255))
    # bantal + kepala menyamping, mata terpejam
    poly(d, [(92, 548), (252, 536), (262, 612), (100, 624)], (250, 248, 244, 255))
    hx, hy = 196, 540 + napas_u * .3
    poly(d, [(hx - 66, hy - 30), (hx - 40, hy - 88), (hx + 42, hy - 92), (hx + 82, hy - 44),
             (hx + 88, hy + 10), (hx + 58, hy + 48), (hx - 6, hy + 58), (hx - 62, hy + 34)], KULIT)
    poly(d, [(hx - 74, hy - 30), (hx - 54, hy - 102), (hx + 28, hy - 116), (hx + 76, hy - 72),
             (hx + 74, hy - 34), (hx + 30, hy - 58), (hx - 20, hy - 52), (hx - 58, hy - 54)], RAMBUT)
    d.arc([(hx + 22) * SS, (hy - 14) * SS, (hx + 54) * SS, (hy + 12) * SS],
          0, 180, fill=O, width=6 * SS)
    d.ellipse([(hx + 34) * SS, (hy + 16) * SS, (hx + 76) * SS, (hy + 38) * SS],
              fill=(238, 90, 110, 110))
    d.arc([(hx + 48) * SS, (hy + 30) * SS, (hx + 78) * SS, (hy + 56) * SS],
          20, 150, fill=(140, 58, 70, 255), width=4 * SS)
    # topi dilepas di samping bantal, syal jadi selimut leher
    ell(d, 118, 660, 44, 26, HIJAU)
    ell(d, 118, 634, 20, 17, (245, 240, 225, 255))
    # selimut naik-turun mengikuti napas
    poly(d, [(238, 556 - napas_u), (380, 532 - napas_u), (520, 552), (588, 584),
             (588, 632), (238, 632)], (86, 110, 190, 255))
    poly(d, [(238, 556 - napas_u), (380, 532 - napas_u), (520, 552), (588, 584),
             (588, 600), (238, 600)], (110, 134, 210, 255))
    for i in range(4):
        garis(d, [(300 + i * 74, 552 - napas_u * .6), (300 + i * 74, 628)],
              (64, 84, 150, 255), 4)
    poly(d, [(232, 552 - napas_u), (296, 540 - napas_u), (302, 578), (240, 588)], HIJAU)
    ell(d, 282, 574 - napas_u * .5, 22, 17, KULIT)  # tangan di atas selimut
    # Zzz melayang naik
    from PIL import ImageFont
    for i in range(3):
        u = ((t * 0.45 + i / 3) % 1)
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                               int((30 + u * 34) * SS))
        d.text(((268 + u * 70) * SS, (452 - u * 150) * SS), 'Z', font=f,
               fill=(120, 130, 190, int(230 * (1 - u))), anchor='mm')
    return L


# ---------------- API ----------------
def kegiatan(nama, t=0.0):
    """Layer RGBA kegiatan beranimasi pada waktu t (detik)."""
    if nama == 'menguap': return _menguap(t)
    if nama == 'melambai': return _melambai(t)
    if nama == 'terkejut': return _terkejut(t)
    if nama in ('menunggu', 'menunggu_bus'): return _menunggu(t)
    if nama == 'membaca': return _membaca(t)
    if nama == 'payung': return _payung(t)
    if nama == 'bola_salju': return _bola_salju(t)
    if nama == 'berjalan_kiri': return _samping(t, -1, 1.0, 'kedinginan', ransel=True)
    if nama == 'berjalan_kanan': return _samping(t, 1, 1.0, 'netral', ransel=True)
    if nama == 'keluar_rumah': return _samping(t, 1, 1.0, 'senang', ransel=True)
    if nama == 'naik_bus': return _samping(t, 1, 1.25, 'senang', ransel=True, langkah=92)
    if nama == 'berlari': return _samping(t, -1, 1.9, 'kedinginan', ransel=True, langkah=150)
    if nama == 'bermain_salju': return _bermain_salju(t)
    if nama == 'minum_hangat': return _duduk(t, 'minum')
    if nama == 'sarapan': return _duduk(t, 'sarapan')
    if nama == 'menulis': return _duduk(t, 'menulis')
    if nama == 'membaca_duduk': return _duduk(t, 'membaca_duduk')
    if nama == 'tidur': return _tidur(t)
    raise ValueError('kegiatan tidak dikenal: ' + nama)


DAFTAR = ['menguap', 'sarapan', 'keluar_rumah', 'berjalan_kiri', 'berjalan_kanan',
          'berlari', 'menunggu_bus', 'naik_bus', 'menulis', 'membaca', 'membaca_duduk',
          'bermain_salju', 'bola_salju', 'minum_hangat', 'melambai', 'terkejut',
          'payung', 'tidur']


def tempel(bg, nama, t=0.0, skala=1.0, cx=360, tanah_y=1080):
    """Tempel kegiatan ke bg 1440x2560. skala 1 = karakter setinggi ~780px
    logis; cx/tanah_y dalam koordinat logis 720x1280."""
    kar = kegiatan(nama, t)
    w, h = int(LW * skala), int(LH * skala)          # ukuran logis
    kar = kar.resize((w * 2, h * 2), Image.BILINEAR)
    bg.alpha_composite(kar, (int((cx - 320 * skala) * 2), int((tanah_y - 830 * skala) * 2)))
    return bg


if __name__ == '__main__':
    # contact sheet semua kegiatan pada t=1.1
    from PIL import ImageFont
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    cols, rows = 6, 3
    sheet = Image.new('RGB', (cols * 330, rows * 470), (216, 222, 238))
    d = ImageDraw.Draw(sheet)
    for i, nama in enumerate(DAFTAR):
        kar = kegiatan(nama, 1.1).resize((320, 440), Image.LANCZOS)
        x, y = (i % cols) * 330 + 5, (i // cols) * 470 + 5
        sheet.paste(kar, (x, y), kar)
        d.text((x + 160, y + 452), nama, font=f, fill=(40, 34, 52), anchor='mm')
    sheet.save('kegiatan_iggy_sheet.png')
    print('sheet ok', sheet.size)
