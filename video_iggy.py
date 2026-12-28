# video_iggy.py — video demo cerita salju versi Iggy.
# Karakter BERGERAK memakai kegiatan_iggy.py (jalan parallax, menguap,
# sarapan sendok ke mulut, naik bus melangkah, menulis, bermain salju
# membungkuk, cangkir terangkat, tidur bernapas). Latar detail dari sudut
# kamera, letak kamera bervariasi (close-up/medium/wide/sudut miring),
# subtitle satu kata, 24 fps, 720x1280, digabung ffmpeg jadi video-iggy.mp4.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from karakter import layer, grad, shape, ell, k, W, H, S
from tes_sudut_kamera import poly, ln, tekstur_bata, tekstur_papan, tekstur_genteng, \
    jendela, salju_atap, asap, lampu, pohon, qp, sub
from kegiatan_iggy import tempel, kegiatan
import math, random, subprocess, os

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FPS = 24
random.seed(11)


def teks(L, x, y, s, n=34, warna=(255, 255, 255, 255)):
    ImageDraw.Draw(L).text((x * S, y * S), s,
                           font=ImageFont.truetype(FONT, int(n * S)),
                           fill=warna, anchor='mm')


def lantai_kayu(L, y0=940):
    poly(L, [(0, y0), (720, y0 - 60), (720, 1280), (0, 1280)], (176, 132, 92), (140, 100, 66), 0)
    for i in range(7):
        ln(L, [(0, y0 + i * 52), (720, y0 - 60 + i * 52)], (120, 84, 54, 160), 3)
    for i in range(6):
        ln(L, [(i * 150 - 60, 1280), (260 + i * 90, y0 - 30)], (120, 84, 54, 120), 3)


def tanah_salju(L, y0=900):
    poly(L, [(0, y0), (720, y0 - 40), (720, 1280), (0, 1280)], (240, 244, 252), (205, 216, 240), 0)
    d = ImageDraw.Draw(L)
    for (x, y, rx) in [(90, 1030, 130), (620, 990, 150), (360, 1160, 200)]:
        d.ellipse([(x - rx) * S, (y - 26) * S, (x + rx) * S, (y + 26) * S],
                  fill=(222, 231, 248, 255))


def jendela_besar(L, x, y, w, h, malam=False):
    q = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    poly(L, sub(q, -.04, 1.04, -.03, 1.03), (250, 246, 238), (226, 216, 204), 3)
    if malam:
        poly(L, q, (34, 42, 86), (20, 26, 60), 3)
        d = ImageDraw.Draw(L)
        ell_c = (x + w * .72, y + h * .26)
        d.ellipse([(ell_c[0] - 30) * S, (ell_c[1] - 30) * S,
                   (ell_c[0] + 30) * S, (ell_c[1] + 30) * S], fill=(246, 240, 210, 255))
        d.ellipse([(ell_c[0] - 8) * S, (ell_c[1] - 34) * S,
                   (ell_c[0] + 34) * S, (ell_c[1] + 26) * S], fill=(30, 38, 80, 255))
        for _ in range(26):
            sx, sy = x + random.uniform(8, w - 8), y + random.uniform(8, h - 8)
            d.ellipse([sx * S - 3, sy * S - 3, sx * S + 3, sy * S + 3],
                      fill=(255, 255, 255, 220))
    else:
        poly(L, q, (196, 216, 242), (248, 206, 176), 3)
        poly(L, [(x, y + h * .78), (x + w * .4, y + h * .62), (x + w, y + h * .8),
                 (x + w, y + h), (x, y + h)], (240, 244, 252), (210, 220, 242), 0)
        pohon(L, x + w * .78, y + h * .92, 0.55)
    ln(L, [(x + w / 2, y), (x + w / 2, y + h)], (96, 70, 66, 255), 4)
    ln(L, [(x, y + h / 2), (x + w, y + h / 2)], (96, 70, 66, 255), 4)
    poly(L, [(x - 8, y + h + 4), (x + w + 8, y + h + 4), (x + w + 2, y + h + 20),
             (x - 2, y + h + 20)], (250, 251, 255), (212, 220, 242), 2)


# ---------------- latar per adegan ----------------
def bg_kamar(malam=False):
    L = grad(W * S, H * S, (52, 56, 104) if malam else (250, 226, 204),
             (34, 38, 78) if malam else (238, 196, 172))
    # dinding samping miring (sudut kamar)
    poly(L, [(520, 0), (720, 70), (720, 1280), (520, 1280)],
         (44, 48, 92) if malam else (240, 208, 182),
         (30, 34, 70) if malam else (222, 182, 152), 0)
    ln(L, [(520, 0), (520, 1280)], (90, 70, 80, 120), 3)
    jendela_besar(L, 70, 150, 300, 380, malam=malam)
    # jam dinding
    d = ImageDraw.Draw(L)
    d.ellipse([566 * S, 170 * S, 676 * S, 280 * S], fill=(252, 250, 244, 255),
              outline=(50, 34, 44, 255), width=4 * S)
    ln(L, [(621, 225), (621, 188)], (50, 34, 44, 255), 5)
    ln(L, [(621, 225), (648, 240)], (50, 34, 44, 255), 5)
    # poster + rak buku kecil
    poly(L, [(96, 600), (236, 600), (236, 760), (96, 760)], (196, 216, 242), (150, 176, 220), 3)
    pohon(L, 166, 752, 0.5)
    teks(L, 166, 632, 'SALJU', 26, (52, 64, 110, 255))
    poly(L, [(556, 420), (700, 438), (700, 458), (556, 442)], (146, 102, 66), (116, 78, 48), 2)
    for i, c in enumerate([(196, 84, 92), (70, 150, 100), (86, 110, 190), (240, 178, 60)]):
        poly(L, [(572 + i * 30, 368 + i * 4), (596 + i * 30, 372 + i * 4),
                 (596 + i * 30, 436 + i * 4), (572 + i * 30, 432 + i * 4)], c, c, 2)
    lantai_kayu(L, 980)
    # karpet
    d.ellipse([120 * S, 1040 * S, 600 * S, 1170 * S], fill=(196, 110, 120, 255),
              outline=(50, 34, 44, 255), width=3 * S)
    d.ellipse([180 * S, 1066 * S, 540 * S, 1144 * S], fill=(222, 150, 152, 255))
    return L


def bg_dapur():
    L = grad(W * S, H * S, (252, 234, 210), (240, 208, 178))
    # ubin dinding teratur
    for j in range(6):
        ln(L, [(0, 120 + j * 92), (720, 84 + j * 92)], (214, 188, 158, 150), 3)
    for i in range(7):
        ln(L, [(i * 116, 96), (i * 116 - 30, 640)], (214, 188, 158, 110), 3)
    jendela_besar(L, 430, 130, 230, 300)
    # rak cangkir + piring
    poly(L, [(52, 300), (360, 286), (360, 308), (52, 324)], (146, 102, 66), (116, 78, 48), 2)
    for i, c in enumerate([(196, 84, 92), (70, 150, 100), (86, 110, 190), (240, 178, 60)]):
        poly(L, [(84 + i * 66, 258), (128 + i * 66, 256), (122 + i * 66, 292),
                 (90 + i * 66, 294)], c, c, 2)
    # lampu gantung hangat
    ln(L, [(250, 0), (250, 120)], (70, 60, 70, 255), 5)
    glow = layer()
    ImageDraw.Draw(glow).ellipse([160 * S, 110 * S, 340 * S, 290 * S], fill=(255, 216, 130, 90))
    L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16 * S)))
    poly(L, [(196, 196), (304, 196), (272, 122), (228, 122)], (70, 150, 100), (34, 92, 70), 3)
    # meja dapur belakang
    poly(L, [(0, 700), (720, 664), (720, 760), (0, 800)], (196, 150, 104), (160, 116, 76), 3)
    poly(L, [(0, 800), (720, 760), (720, 980), (0, 1020)], (150, 178, 168), (116, 146, 136), 0)
    for i in range(4):
        poly(L, [(36 + i * 172, 824 - i * 10), (176 + i * 172, 816 - i * 10),
                 (176 + i * 172, 950 - i * 10), (36 + i * 172, 960 - i * 10)],
             (164, 192, 182), (132, 162, 152), 2)
    lantai_kayu(L, 1010)
    return L


def bg_rumah_luar():
    L = grad(W * S, H * S, (150, 176, 224), (250, 204, 172))
    tanah_salju(L, 880)
    # rumah dua sisi terlihat (sudut), papan bertekstur
    sisi_kiri = [(70, 430), (360, 350), (360, 900), (70, 940)]
    sisi_kanan = [(360, 350), (650, 440), (650, 920), (360, 900)]
    poly(L, sisi_kiri, (246, 222, 188), (226, 194, 154), 3)
    tekstur_papan(L, sisi_kiri, 9)
    poly(L, sisi_kanan, (238, 206, 168), (210, 172, 130), 3)
    tekstur_papan(L, sisi_kanan, 9)
    atap_k = [(36, 448), (360, 252), (360, 352), (70, 432)]
    atap_ka = [(360, 252), (688, 452), (650, 442), (360, 352)]
    poly(L, atap_k, (170, 92, 92), (132, 64, 68), 3); tekstur_genteng(L, atap_k, 5)
    poly(L, atap_ka, (158, 82, 84), (120, 58, 62), 3); tekstur_genteng(L, atap_ka, 5)
    salju_atap(L, [(36, 448), (360, 252), (392, 268), (80, 452)])
    salju_atap(L, [(360, 252), (688, 452), (648, 456), (336, 272)])
    # cerobong berasap
    poly(L, [(500, 268), (552, 284), (552, 368), (500, 352)], (176, 106, 96), (142, 80, 74), 3)
    tekstur_bata(L, [(500, 268), (552, 284), (552, 368), (500, 352)], 5, 2)
    asap(L, 528, 246, 1.1)
    jendela(L, [(120, 520), (252, 492), (252, 650), (120, 682)])
    jendela(L, [(452, 512), (584, 548), (584, 700), (452, 668)])
    # pintu kayu di sudut tengah, sedikit terbuka cahaya hangat
    poly(L, [(318, 580), (404, 588), (404, 902), (318, 900)], (128, 86, 56), (98, 62, 40), 3)
    poly(L, [(404, 588), (428, 596), (428, 904), (404, 902)], (255, 214, 140), (242, 176, 96), 2)
    for i in range(4):
        ln(L, [(336 + i * 18, 586), (336 + i * 18, 900)], (96, 62, 40, 170), 3)
    d = ImageDraw.Draw(L)
    d.ellipse([386 * S, 736 * S, 402 * S, 752 * S], fill=(240, 200, 90, 255),
              outline=(50, 34, 44, 255), width=2 * S)
    # pagar rendah + pohon + jejak
    for i in range(7):
        x = 24 + i * 46
        poly(L, [(x, 952 - i * 4), (x + 22, 950 - i * 4), (x + 22, 1040 - i * 4),
                 (x, 1042 - i * 4)], (250, 248, 242), (216, 212, 200), 2)
    ln(L, [(10, 982), (330, 956)], (216, 212, 200, 255), 8)
    pohon(L, 668, 980, 1.05)
    for i in range(6):
        d.ellipse([(420 + i * 34 - 12) * S, (962 + i * 30 - 6) * S,
                   (420 + i * 34 + 12) * S, (962 + i * 30 + 7) * S], fill=(196, 208, 234, 255))
    return L


def bg_jalan_lebar():
    # strip lebar 1440 logis untuk parallax geser
    W2 = 1440
    L = Image.new('RGBA', (W2 * S, H * S), (0, 0, 0, 0))
    L.alpha_composite(grad(W2 * S, H * S, (96, 92, 146), (250, 190, 156)))
    nama = ['ROTI', 'BUKU', 'KOPI', 'FLORIST', 'APOTEK', 'SUSU']
    warna = [(186, 112, 100), (150, 128, 168), (196, 150, 104), (140, 168, 140),
             (168, 120, 140), (150, 160, 190)]
    for i in range(6):
        x = i * 240
        q = [(x + 14, 300), (x + 226, 300), (x + 226, 900), (x + 14, 900)]
        poly(L, q, warna[i], tuple(max(0, c - 34) for c in warna[i]), 3)
        tekstur_bata(L, q, 11, 5)
        salju_atap(L, [(x + 6, 300), (x + 234, 300), (x + 222, 272), (x + 18, 272)])
        for r in range(2):
            for cix in range(2):
                jendela(L, sub(q, .14 + cix * .46, .42 + cix * .46, .10 + r * .30, .34 + r * .30))
        # etalase menyala + papan nama
        poly(L, [(x + 34, 712), (x + 206, 712), (x + 206, 884), (x + 34, 884)],
             (255, 224, 158), (242, 176, 96), 3)
        ln(L, [(x + 120, 712), (x + 120, 884)], (96, 70, 66, 255), 4)
        poly(L, [(x + 44, 648), (x + 196, 648), (x + 196, 694), (x + 44, 694)],
             (252, 248, 238), (230, 220, 204), 3)
        teks(L, x + 120, 672, nama[i], 30, (70, 56, 66, 255))
    # trotoar + jalan
    poly(L, [(0, 900), (W2, 900), (W2, 1010), (0, 1010)], (226, 232, 246), (198, 208, 232), 0)
    poly(L, [(0, 1010), (W2, 1010), (W2, 1280), (0, 1280)], (240, 244, 252), (208, 218, 242), 0)
    for i in range(9):
        ln(L, [(i * 180 + 30, 1120), (i * 180 + 130, 1120)], (190, 200, 226, 255), 7)
    for i in range(4):
        lampu(L, 130 + i * 380, 1006, 330, 1)
    return L


def bg_halte_bus():
    L = grad(W * S, H * S, (120, 132, 188), (250, 198, 164))
    tanah_salju(L, 920)
    # halte kiri: atap miring, tiang, bangku, papan BUS
    poly(L, [(36, 430), (330, 386), (356, 428), (56, 478)], (70, 110, 150), (48, 80, 116), 3)
    salju_atap(L, [(36, 430), (330, 386), (340, 404), (52, 450)])
    for x in (76, 306):
        ln(L, [(x, 470), (x, 940)], (62, 70, 96, 255), 11)
    poly(L, [(70, 520), (312, 496), (312, 820), (70, 848)], (196, 220, 242, 120),
         (160, 190, 224, 120), 2)
    for yy in (800, 838):
        ln(L, [(84, yy), (300, yy - 14)], (146, 102, 66, 255), 13)
    ln(L, [(110, 852), (110, 942)], (110, 76, 52, 255), 10)
    ln(L, [(272, 838), (272, 942)], (110, 76, 52, 255), 10)
    ln(L, [(356, 520), (356, 950)], (62, 70, 96, 255), 9)
    poly(L, [(300, 424), (414, 424), (414, 492), (300, 492)], (252, 248, 238), (230, 220, 204), 3)
    teks(L, 357, 459, 'BUS', 40, (52, 64, 110, 255))
    pohon(L, 36, 960, 0.9)
    # bus kuning kanan, pintu terbuka
    poly(L, [(430, 470), (760, 470), (760, 940), (430, 940)], (246, 190, 64), (214, 152, 40), 3)
    salju_atap(L, [(430, 470), (720, 470), (700, 440), (452, 440)])
    for i in range(2):
        jendela(L, [(612 + i * 66, 516), (668 + i * 66, 516), (668 + i * 66, 630),
                    (612 + i * 66, 630)], hangat=False)
    poly(L, [(452, 516), (592, 516), (592, 920), (452, 920)], (64, 58, 84), (40, 36, 60), 3)
    poly(L, [(452, 516), (592, 516), (592, 620), (452, 620)], (196, 220, 242), (150, 180, 220), 2)
    ln(L, [(522, 516), (522, 920)], (30, 28, 48, 255), 5)
    poly(L, [(452, 884), (592, 884), (592, 920), (452, 920)], (120, 116, 140), (92, 88, 112), 2)
    teks(L, 660, 700, 'SEKOLAH', 26, (90, 64, 30, 255))
    d = ImageDraw.Draw(L)
    for x in (492, 676):
        d.ellipse([(x - 52) * S, 884 * S, (x + 52) * S, 988 * S], fill=(44, 40, 56, 255),
                  outline=(50, 34, 44, 255), width=3 * S)
        d.ellipse([(x - 22) * S, 914 * S, (x + 22) * S, 958 * S], fill=(190, 194, 208, 255))
    return L


def bg_kelas():
    L = grad(W * S, H * S, (246, 232, 208), (236, 210, 182))
    poly(L, [(540, 0), (720, 60), (720, 1280), (540, 1280)], (238, 218, 190), (222, 196, 164), 0)
    # papan tulis besar
    poly(L, [(56, 150), (500, 128), (500, 470), (56, 496)], (62, 96, 84), (44, 74, 64), 4)
    poly(L, [(44, 138), (512, 116), (512, 142), (44, 164)], (146, 102, 66), (116, 78, 48), 2)
    teks(L, 278, 216, 'Pagi bersalju', 40, (240, 246, 240, 235))
    for i, w in enumerate([330, 270, 360]):
        ln(L, [(104, 292 + i * 56), (104 + w, 284 + i * 56)], (230, 240, 234, 170), 5)
    # jendela kanan melihat salju
    jendela_besar(L, 556, 150, 140, 320)
    # jam + bendera kecil
    d = ImageDraw.Draw(L)
    d.ellipse([452 * S, 44 * S, 522 * S, 114 * S], fill=(252, 250, 244, 255),
              outline=(50, 34, 44, 255), width=4 * S)
    ln(L, [(487, 79), (487, 56)], (50, 34, 44, 255), 4)
    ln(L, [(487, 79), (506, 90)], (50, 34, 44, 255), 4)
    lantai_kayu(L, 960)
    # meja-meja murid perspektif di latar bawah kiri
    for (x, y, s) in [(30, 900, 0.8), (196, 952, 0.95)]:
        poly(L, [(x, y), (x + 190 * s, y - 14 * s), (x + 206 * s, y + 26 * s),
                 (x + 14 * s, y + 42 * s)], (196, 150, 104), (160, 116, 76), 3)
        ln(L, [(x + 24 * s, y + 40 * s), (x + 24 * s, y + 150 * s)], (110, 76, 52, 255), 10)
        ln(L, [(x + 182 * s, y + 28 * s), (x + 182 * s, y + 138 * s)], (110, 76, 52, 255), 10)
    return L


def bg_halaman():
    L = grad(W * S, H * S, (150, 178, 226), (250, 206, 174))
    tanah_salju(L, 820)
    # sudut rumah kiri belakang
    sisi = [(0, 380), (250, 320), (250, 820), (0, 860)]
    poly(L, sisi, (246, 222, 188), (226, 194, 154), 3)
    tekstur_papan(L, sisi, 9)
    atap = [(-16, 396), (250, 238), (286, 330), (250, 322), (0, 382)]
    poly(L, atap, (170, 92, 92), (132, 64, 68), 3)
    salju_atap(L, [(-16, 396), (250, 238), (282, 262), (30, 404)])
    jendela(L, [(56, 500), (176, 478), (176, 632), (56, 656)])
    # pagar kayu melintang belakang
    for i in range(9):
        x = 286 + i * 52
        poly(L, [(x, 690 - i * 3), (x + 26, 688 - i * 3), (x + 26, 812 - i * 3),
                 (x, 814 - i * 3)], (250, 248, 242), (216, 212, 200), 2)
    ln(L, [(276, 724), (720, 700)], (216, 212, 200, 255), 9)
    ln(L, [(276, 782), (720, 758)], (216, 212, 200, 255), 9)
    pohon(L, 640, 880, 1.25)
    pohon(L, 330, 860, 0.8)
    lampu(L, 556, 950, 300, -1)
    return L


def bg_kafe():
    L = grad(W * S, H * S, (250, 230, 202), (238, 204, 172))
    # dua dinding sudut interior, papan bertekstur
    kiri = [(0, 0), (430, 60), (430, 1280), (0, 1280)]
    kanan = [(430, 60), (720, 0), (720, 1280), (430, 1280)]
    poly(L, kiri, (248, 226, 196), (234, 204, 168), 0)
    tekstur_papan(L, kiri, 11)
    poly(L, kanan, (240, 212, 180), (222, 190, 152), 0)
    tekstur_papan(L, kanan, 11)
    ln(L, [(430, 60), (430, 1280)], (150, 116, 84, 160), 4)
    # jendela besar berembun di dinding kiri
    jendela_besar(L, 56, 170, 280, 360)
    d = ImageDraw.Draw(L)
    for _ in range(20):
        x, y = random.uniform(70, 322), random.uniform(190, 510)
        d.ellipse([x * S - 7, y * S - 5, x * S + 7, y * S + 5], fill=(255, 255, 255, 70))
    # papan menu dinding kanan
    poly(L, [(486, 170), (676, 146), (676, 400), (486, 424)], (62, 58, 74), (44, 42, 58), 3)
    teks(L, 581, 216, 'MENU', 36, (255, 230, 170, 255))
    for i, s in enumerate(['Cokelat', 'Susu', 'Roti']):
        teks(L, 581, 282 + i * 52, s, 28, (246, 240, 230, 255))
    # rak cangkir
    poly(L, [(486, 500), (684, 482), (684, 504), (486, 524)], (146, 102, 66), (116, 78, 48), 2)
    for i, c in enumerate([(196, 84, 92), (70, 150, 100), (86, 110, 190)]):
        poly(L, [(512 + i * 58, 456 - i * 4), (552 + i * 58, 452 - i * 4),
                 (546 + i * 58, 492 - i * 4), (518 + i * 58, 496 - i * 4)], c, c, 2)
    # lampu gantung
    for x in (210, 540):
        ln(L, [(x, 0), (x, 96)], (70, 60, 70, 255), 5)
        glow = layer()
        ImageDraw.Draw(glow).ellipse([(x - 86) * S, 86 * S, (x + 86) * S, 258 * S],
                                     fill=(255, 216, 130, 85))
        L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(15 * S)))
        poly(L, [(x - 52, 168), (x + 52, 168), (x + 26, 98), (x - 26, 98)],
             (196, 84, 92), (160, 62, 72), 3)
    lantai_kayu(L, 1000)
    return L


# ---------------- adegan ----------------
ADEGAN = [
    # vo, kegiatan, latar, kamera(skala, cx, tanah_y), gerak cx, salju
    ('Pagi-pagi, ia bangun dan menguap pelan.', 'menguap', 'kamar', (1.08, 320, 1120), 0, False),
    ('Ia sarapan roti hangat sebelum berangkat.', 'sarapan', 'dapur', (0.98, 310, 1106), 0, False),
    ('Di luar rumah, jalanan putih tertutup salju.', 'keluar_rumah', 'rumah', (0.86, 210, 1100), 240, True),
    ('Ia berjalan ke halte sambil menggigil kedinginan.', 'berjalan_kiri', 'jalan', (0.95, 380, 1110), 0, True),
    ('Bus kuning akhirnya datang, ia pun naik.', 'naik_bus', 'halte', (0.88, 170, 1104), 300, True),
    ('Di kelas, ia menulis dengan rajin dan tenang.', 'menulis', 'kelas', (1.0, 330, 1112), 0, False),
    ('Sore hari, ia membuat manusia salju kecil.', 'bermain_salju', 'halaman', (0.92, 300, 1108), 0, True),
    ('Malamnya, ia minum cokelat hangat di kafe kecil.', 'minum_hangat', 'kafe', (1.0, 320, 1110), 0, False),
    ('Selamat tidur, sampai jumpa besok pagi.', 'tidur', 'kamar_malam', (1.12, 360, 1080), 0, False),
]
DURASI = 3.4


def buat_latar():
    return {
        'kamar': bg_kamar(False), 'kamar_malam': bg_kamar(True),
        'dapur': bg_dapur(), 'rumah': bg_rumah_luar(), 'jalan': bg_jalan_lebar(),
        'halte': bg_halte_bus(), 'kelas': bg_kelas(), 'halaman': bg_halaman(),
        'kafe': bg_kafe(),
    }


def salju_animasi(L, t, n=90):
    # L resolusi akhir 720x1280
    d = ImageDraw.Draw(L, 'RGBA')
    for i in range(n):
        seed = i * 37.7
        x = (seed * 13.1 + t * (26 + (i % 5) * 9)) % 760 - 20
        y = (seed * 7.3 + t * (95 + (i % 7) * 22)) % 1180
        r = 2.2 + (i % 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 150 + (i % 4) * 24))


def subtitle(L, vo, u):
    kata = vo.replace(',', '').replace('.', '').split()
    idx = min(len(kata) - 1, int(u * len(kata)))
    d = ImageDraw.Draw(L)
    d.rectangle([0, 1164, W, H], fill=(34, 28, 46, 255))
    d.rectangle([0, 1164, W, 1170], fill=(240, 178, 60, 255))
    d.text((360, 1224), kata[idx],
           font=ImageFont.truetype(FONT, 56), fill='white', anchor='mm')


def frame_adegan(latar, adegan, t_lokal, u):
    # latar: dict latar resolusi akhir (jalan: strip lebar 1440x1280)
    vo, keg, nama_bg, (skala, cx, tanah_y), gerak, salju = adegan
    bg = latar[nama_bg]
    if nama_bg == 'jalan':
        off = int((t_lokal * 150) % 720)
        L = bg.crop((720 - off, 0, 1440 - off, H)).copy()
    else:
        zoom = 1.0 + (0.022 if nama_bg in ('halte', 'rumah', 'halaman') else 0.055) * u
        w2, h2 = int(W / zoom), int(H / zoom)
        x0 = (W - w2) // 2
        y0 = int((H - h2) * 0.32)
        L = bg.crop((x0, y0, x0 + w2, y0 + h2)).resize((W, H), Image.BILINEAR)
    cx_t = cx + gerak * min(1.0, u * 1.15)
    tanah_t = tanah_y - (26 * max(0.0, u - 0.78) / 0.22 if keg == 'naik_bus' else 0)
    kar = kegiatan(keg, t_lokal).resize((int(640 * skala), int(880 * skala)), Image.BILINEAR)
    L.alpha_composite(kar, (int(cx_t - 320 * skala), int(tanah_t - 830 * skala)))
    if salju:
        salju_animasi(L, t_lokal + (sum(map(ord, nama_bg)) % 10))
    subtitle(L, vo, u)
    return L.convert('RGB')


def main():
    latar = {n: b.resize((b.width // 2, b.height // 2), Image.LANCZOS)
             for n, b in buat_latar().items()}
    os.makedirs('frame_iggy', exist_ok=True)
    total = int(len(ADEGAN) * DURASI * FPS)
    ff = subprocess.Popen(
        ['ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
         '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19',
         '-movflags', '+faststart', 'video-iggy.mp4'],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    prev = None
    for i, adegan in enumerate(ADEGAN):
        n = int(DURASI * FPS)
        for f in range(n):
            u = f / n
            im = frame_adegan(latar, adegan, f / FPS, u)
            if f < 6 and prev is not None:
                im = Image.blend(prev, im, (f + 1) / 7)
            if f == n - 1:
                prev = im
            if f == n // 2:
                im.save(f'frame_iggy/adegan-{i + 1}.png')
            ff.stdin.write(im.tobytes())
        print('adegan', i + 1, 'selesai', flush=True)
    ff.stdin.close(); ff.wait()
    print('video-iggy.mp4 jadi,', total, 'frame')


if __name__ == '__main__':
    main()
