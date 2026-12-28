# Tes sudut kamera versi RAPI: bangunan detail teratur + perspektif miring.
# Prinsip rapi: outline konsisten, tekstur pola teratur tanpa noise acak,
# elemen sedikit dan tidak bertumpuk, ruang napas di sekitar karakter,
# label di strip bawah tersendiri. Karakter dari karakter.py, tidak digambar ulang.
from karakter import *
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import math, random
random.seed(7)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(n): return ImageFont.truetype(FONT, int(n * S))
def poly(L, p, c1, c2, line=3):
    shape(L, p, c1, c2, line, False)
def ln(L, p, c, w=3):
    ImageDraw.Draw(L).line(k(p), fill=c, width=int(w * S), joint='curve')
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def qp(q, u, v):  # titik di quad [kiri-atas, kanan-atas, kanan-bawah, kiri-bawah]
    return lerp(lerp(q[0], q[1], u), lerp(q[3], q[2], u), v)
def sub(q, u0, u1, v0, v1):
    return [qp(q, u0, v0), qp(q, u1, v0), qp(q, u1, v1), qp(q, u0, v1)]

# ---------- tekstur teratur, tanpa variasi acak ----------
def tekstur_bata(L, q, baris=10, kolom=5):
    # garis bata tipis teratur mengikuti perspektif, warna dasar dari poly sebelumnya
    for j in range(1, baris):
        ln(L, [qp(q, 0, j / baris), qp(q, 1, j / baris)], (90, 52, 52, 90), 2)
    for j in range(baris):
        off = 0.5 / kolom if j % 2 else 0
        for i in range(kolom + 1):
            u = (i + off) / kolom
            if 0 < u < 1:
                ln(L, [qp(q, u, j / baris), qp(q, u, (j + 1) / baris)], (90, 52, 52, 70), 2)

def tekstur_papan(L, q, baris=8):
    for j in range(1, baris):
        ln(L, [qp(q, 0, j / baris), qp(q, 1, j / baris)], (150, 110, 78, 110), 2)

def tekstur_genteng(L, q, baris=5):
    for j in range(1, baris):
        ln(L, [qp(q, 0, j / baris), qp(q, 1, j / baris)], (96, 54, 60, 130), 2.5)

def jendela(L, q, hangat=True):
    # bingkai rapi, kaca hangat, gorden atas sederhana, ambang salju tipis
    poly(L, sub(q, -.05, 1.05, -.04, 1.04), (250, 246, 238), (226, 216, 204), 3)
    if hangat:
        poly(L, q, (255, 226, 158), (242, 168, 96), 3)
    else:
        poly(L, q, (198, 216, 240), (150, 172, 210), 3)
    inner = sub(q, .08, .92, .08, .92)
    poly(L, sub(inner, 0, 1, 0, .30), (196, 96, 110), (164, 72, 90), 2)  # gorden atas
    ln(L, [qp(inner, .5, 0), qp(inner, .5, 1)], (96, 70, 66, 255), 3)
    ln(L, [qp(inner, 0, .55), qp(inner, 1, .55)], (96, 70, 66, 255), 3)
    amb = [qp(q, -.07, 1.02), qp(q, 1.07, 1.02), qp(q, 1.04, 1.12), qp(q, -.04, 1.12)]
    poly(L, amb, (250, 251, 255), (210, 218, 240), 2)

def salju_atap(L, p):
    poly(L, p, (250, 251, 255), (212, 220, 242), 3)

def asap(L, x, y, skala=1.0):
    b = layer(); d = ImageDraw.Draw(b)
    for i in range(3):
        r = (15 + i * 11) * skala
        cx, cy = x + i * 14 * skala, y - i * 28 * skala
        d.ellipse([(cx - r) * S, (cy - r * .72) * S, (cx + r) * S, (cy + r * .72) * S],
                  fill=(255, 255, 255, 105 - i * 22))
    L.alpha_composite(b.filter(ImageFilter.GaussianBlur(6 * S)))

def lampu(L, x, y, tinggi=300, arah=1):
    ln(L, [(x, y), (x, y - tinggi)], (56, 54, 76, 255), 7)
    ln(L, [(x, y - tinggi), (x + arah * 52, y - tinggi - 20)], (56, 54, 76, 255), 6)
    gx, gy = x + arah * 60, y - tinggi - 12
    glow = layer()
    ImageDraw.Draw(glow).ellipse([(gx - 58) * S, (gy - 58) * S, (gx + 58) * S, (gy + 58) * S],
                                 fill=(255, 216, 130, 95))
    L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(15 * S)))
    poly(L, ell(gx, gy, 18, 22), (255, 240, 190), (246, 186, 88), 3)
    poly(L, [(gx - 28, gy - 22), (gx + 28, gy - 22), (gx + 15, gy - 42), (gx - 15, gy - 42)],
         (62, 60, 86), (40, 38, 58), 3)
    salju_atap(L, [(gx - 30, gy - 40), (gx + 30, gy - 40), (gx + 17, gy - 52), (gx - 17, gy - 52)])

def pohon(L, x, y, s=1.0):
    ln(L, [(x, y), (x - 4 * s, y - 170 * s)], (82, 60, 58, 255), 12 * s)
    for dx, dy in ((-64, -248), (0, -300), (62, -258)):
        ln(L, [(x - 4 * s, y - 160 * s), (x + dx * s, y + dy * s)], (82, 60, 58, 255), 6 * s)
        ln(L, [(x + dx * s, y + dy * s - 4), (x + (dx + 10) * s, y + (dy - 34) * s)],
           (248, 250, 255, 230), 4 * s)

def salju_turun(L, n=42):
    d = ImageDraw.Draw(L, 'RGBA')
    for _ in range(n):
        x, y = random.uniform(0, 720), random.uniform(0, 1120)
        r = random.uniform(2, 4.5)
        d.ellipse([x * S - r * S, y * S - r * S, x * S + r * S, y * S + r * S],
                  fill=(255, 255, 255, int(110 + r * 18)))

def jejak(L, pts):
    d = ImageDraw.Draw(L)
    for i, (x, y) in enumerate(pts):
        s = 0.6 + i * 0.11
        dx = 12 * s if i % 2 else -12 * s
        d.ellipse([(x + dx - 10 * s) * S, (y - 5 * s) * S, (x + dx + 10 * s) * S, (y + 6 * s) * S],
                  fill=(186, 198, 228, 255))

def taruh(L, kar, skala, cx, tanah_y):
    w, h = int(W * S * skala), int(H * S * skala)
    L.alpha_composite(kar.resize((w, h), Image.LANCZOS),
                      (int((cx - 330 * skala) * S), int((tanah_y - 1078 * skala) * S)))

def taruh_potong(L, kar, skala, cx, tanah_y, potong_y=925):
    kar = kar.crop((0, 0, W * S, int(potong_y * S)))
    w, h = int(W * S * skala), int(potong_y * S * skala)
    L.alpha_composite(kar.resize((w, h), Image.LANCZOS),
                      (int((cx - 330 * skala) * S), int((tanah_y - 1078 * skala) * S)))

def selesai(bg, teks, salju=True):
    if salju:
        salju_turun(bg)
    im = bg.convert('RGB').resize((W, H), Image.LANCZOS)
    # strip label bersih di bawah, tidak menabrak gambar
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1168, W, H], fill=(38, 32, 48))
    d.text((360, 1224), teks, font=ImageFont.truetype(FONT, 38),
           fill='white', anchor='mm')
    return im

# ---------- 1. Sudut jalan kota ----------
def adegan_jalan():
    L = grad(W * S, H * S, (86, 78, 132), (248, 186, 158))
    # dua bangunan tiap sisi, menyempit teratur ke titik hilang
    gedung = [
        ([(-10, 210), (190, 285), (190, 880), (-10, 950)], (186, 112, 100), (146, 84, 80), 'ROTI'),
        ([(190, 285), (330, 350), (330, 760), (190, 880)], (204, 152, 108), (162, 116, 84), 'BUKU'),
        ([(730, 190), (530, 275), (530, 868), (730, 940)], (140, 140, 176), (104, 104, 142), 'APOTEK'),
        ([(530, 275), (405, 345), (405, 748), (530, 868)], (198, 132, 112), (156, 98, 86), 'KOPI'),
    ]
    for q, c1, c2, nama in gedung:
        poly(L, q, c1, c2, 3)
        tekstur_bata(L, q, 11, 5)
        # atap miring sederhana + salju + satu cerobong
        atap = [(q[0][0] - 6, q[0][1] + 4), ((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2 - 52),
                (q[1][0] + 6, q[1][1] + 4), (q[1][0], q[1][1] + 22), (q[0][0], q[0][1] + 22)]
        poly(L, atap, (112, 80, 92), (80, 56, 70), 3)
        salju_atap(L, [(atap[0][0], atap[0][1] - 3), (atap[1][0], atap[1][1] - 5),
                       (atap[2][0], atap[2][1] - 3), (atap[2][0] - 16, atap[2][1] + 14),
                       (atap[0][0] + 16, atap[0][1] + 14)])
        cx = (q[0][0] + q[1][0]) / 2 + 30
        cy = (q[0][1] + q[1][1]) / 2 - 46
        rect(L, cx - 12, cy - 42, 24, 48, (156, 100, 90), (118, 72, 66), 3)
        rect(L, cx - 16, cy - 52, 32, 13, (250, 251, 255), (212, 220, 242), 2)
        asap(L, cx, cy - 66, .55)
        # jendela 2 baris x 2 kolom, sejajar rapi
        for v0 in (.12, .36):
            for u0 in (.14, .56):
                jendela(L, sub(q, u0, u0 + .30, v0, v0 + .18))
        # papan nama bebas, tidak tertutup apa pun
        papan = sub(q, .10, .90, .60, .685)
        poly(L, papan, (64, 52, 76), (46, 36, 58), 3)
        px, py = qp(papan, .5, .52)
        ImageDraw.Draw(L).text((px * S, py * S), nama, fill=(255, 234, 176, 255),
                               anchor='mm', font=font(26 if abs(q[1][0] - q[0][0]) > 160 else 22))
        # etalase bersih dengan dua garis vertikal
        et = sub(q, .10, .90, .72, .96)
        poly(L, et, (255, 230, 164), (242, 172, 100), 3)
        for i in (1, 2):
            ln(L, [qp(et, i / 3, 0), qp(et, i / 3, 1)], (104, 74, 64, 255), 3)
        aw = [qp(q, .05, .695), qp(q, .95, .695), qp(q, .98, .73), qp(q, .02, .73)]
        poly(L, aw, (98, 148, 110), (68, 112, 82), 3)
    # trotoar + jalan menyempit
    poly(L, [(-10, 1168), (190, 880), (330, 760), (405, 748), (530, 868), (730, 940), (730, 1168)],
         (232, 238, 250), (172, 184, 214), 0)
    poly(L, [(190, 1168), (300, 852), (368, 756), (410, 752), (492, 862), (566, 1168)],
         (128, 124, 148), (94, 90, 116), 3)
    for t in (.18, .42, .66):
        a = lerp((392, 1168), (396, 770), t)
        b = lerp((392, 1168), (396, 770), t + .09)
        ln(L, [a, b], (248, 236, 178, 235), 6 - 3 * t)
    jejak(L, [(232, 1130), (254, 1082), (276, 1040), (296, 1004)])
    taruh(L, girl_side(0.2, x=370), 0.58, 272, 1146)
    return selesai(L, '1. Jalan kota - sudut jalan')

# ---------- 2. Sekolah dari sudut ----------
def adegan_sekolah():
    L = grad(W * S, H * S, (104, 112, 164), (248, 194, 164))
    depan = [(70, 320), (440, 240), (440, 800), (70, 872)]
    samping = [(440, 240), (632, 312), (632, 836), (440, 800)]
    poly(L, samping, (178, 126, 112), (138, 92, 84), 3)
    tekstur_bata(L, samping, 10, 4)
    poly(L, depan, (212, 148, 118), (168, 110, 92), 3)
    tekstur_bata(L, depan, 10, 6)
    atap_d = [(52, 326), (440, 178), (440, 240), (70, 320)]
    atap_s = [(440, 178), (650, 320), (632, 312), (440, 240)]
    poly(L, atap_s, (134, 84, 88), (100, 60, 68), 3)
    poly(L, atap_d, (162, 98, 100), (120, 70, 76), 3)
    tekstur_genteng(L, atap_d, 4)
    tekstur_genteng(L, atap_s, 4)
    salju_atap(L, [(58, 320), (440, 174), (440, 206), (84, 322)])
    salju_atap(L, [(440, 174), (644, 314), (622, 316), (440, 206)])
    rect(L, 540, 222, 32, 60, (156, 100, 90), (118, 72, 66), 3)
    rect(L, 534, 210, 44, 15, (250, 251, 255), (212, 220, 242), 2)
    asap(L, 556, 194, .65)
    papan = sub(depan, .18, .82, .05, .15)
    poly(L, papan, (72, 100, 132), (50, 72, 102), 3)
    px, py = qp(papan, .5, .53)
    ImageDraw.Draw(L).text((px * S, py * S), 'SEKOLAH', fill='white', anchor='mm', font=font(42))
    for v0 in (.24, .52):
        for u0 in (.08, .38, .68):
            jendela(L, sub(depan, u0, u0 + .24, v0, v0 + .20))
        for u0 in (.16, .58):
            jendela(L, sub(samping, u0, u0 + .28, v0, v0 + .20))
    pintu = sub(depan, .40, .60, .78, 1.0)
    poly(L, pintu, (102, 68, 62), (70, 46, 46), 3)
    ln(L, [qp(pintu, .5, 0), qp(pintu, .5, 1)], (56, 38, 38, 255), 4)
    jw = sub(pintu, .22, .78, .12, .42)
    poly(L, jw, (255, 230, 162), (242, 172, 100), 3)
    gx, gy = qp(pintu, .84, .58)
    poly(L, ell(gx, gy, 7, 7), (248, 210, 116), (204, 154, 64), 2)
    # tanah + jalan setapak lurus ke gerbang
    poly(L, [(-10, 872), (440, 800), (632, 836), (730, 872), (730, 1168), (-10, 1168)],
         (234, 240, 252), (176, 188, 218), 0)
    poly(L, [(232, 1168), (262, 900), (342, 900), (414, 1168)],
         (214, 220, 240), (172, 182, 210), 2)
    jejak(L, [(310, 1128), (316, 1082), (322, 1042), (328, 1008)])
    pohon(L, 104, 940, 1.0)
    # tiang bendera utuh di dalam frame
    ln(L, [(596, 918), (596, 500)], (96, 98, 118, 255), 7)
    poly(L, [(596, 504), (676, 526), (596, 556)], (216, 76, 84), (176, 48, 60), 3)
    poly(L, [(596, 530), (656, 542), (596, 556)], (250, 250, 252), (212, 218, 236), 2)
    # pagar besi rapi dua sisi, celah di tengah untuk jalan
    for (x0, y0, x1, y1) in ((-10, 1030, 218, 982), (452, 978, 730, 1026)):
        ln(L, [(x0, y0 - 78), (x1, y1 - 78)], (56, 58, 80, 255), 6)
        ln(L, [(x0, y0 - 30), (x1, y1 - 30)], (56, 58, 80, 255), 5)
        for i in range(11):
            p = lerp((x0, y0), (x1, y1), i / 10)
            ln(L, [p, (p[0], p[1] - 96)], (56, 58, 80, 255), 5)
            ImageDraw.Draw(L).polygon(k([(p[0] - 6, p[1] - 96), (p[0] + 6, p[1] - 96),
                                         (p[0], p[1] - 112)]), fill=(56, 58, 80, 255))
    for x, y in ((232, 980), (438, 976)):
        rect(L, x - 22, y - 138, 44, 138, (194, 140, 114), (148, 102, 86), 3)
        rect(L, x - 28, y - 154, 56, 18, (250, 251, 255), (212, 220, 242), 2)
    taruh(L, girl_var(1.2, 'senang', 'lambai'), 0.54, 556, 1152)
    return selesai(L, '2. Sekolah - sudut miring')

# ---------- 3. Kafe interior sudut ----------
def adegan_kafe():
    L = grad(W * S, H * S, (158, 112, 98), (220, 168, 136))
    sudut = (336, 220)
    kiri = [(-10, 130), sudut, (336, 880), (-10, 972)]
    kanan = [sudut, (730, 160), (730, 952), (336, 880)]
    poly(L, kiri, (238, 204, 172), (206, 164, 134), 3)
    poly(L, kanan, (224, 182, 150), (188, 142, 114), 3)
    tekstur_papan(L, kiri, 8)
    tekstur_papan(L, kanan, 8)
    ln(L, [sudut, (336, 880)], (132, 94, 72, 255), 5)
    # lantai papan: garis perspektif sedikit dan teratur
    poly(L, [(-10, 972), (336, 880), (730, 952), (730, 1168), (-10, 1168)],
         (176, 126, 90), (128, 88, 62), 0)
    for i in range(1, 6):
        x = -10 + i * 124
        ln(L, [(x, 1168), lerp((336, 880), (730, 952), i / 6)], (104, 70, 48, 140), 3)
    ln(L, [(-10, 1064), (336, 972), (730, 1048)], (104, 70, 48, 110), 3)
    # jendela besar kiri: gedung bersalju sederhana di luar
    jw = sub(kiri, .08, .66, .12, .60)
    poly(L, jw, (98, 76, 70), (66, 50, 50), 4)
    dalam = sub(jw, .06, .94, .06, .94)
    poly(L, dalam, (176, 196, 232), (232, 204, 196), 2)
    for bx, by, bw in ((.10, .44, .26), (.44, .32, .28), (.78, .48, .18)):
        b = sub(dalam, bx, bx + bw, by, .88)
        poly(L, b, (156, 118, 134), (116, 86, 106), 2)
        salju_atap(L, [b[0], b[1], (b[1][0], b[1][1] + 12), (b[0][0], b[0][1] + 12)])
        for vv in (.20, .52):
            for uu in (.18, .58):
                poly(L, sub(b, uu, uu + .26, vv, vv + .22), (255, 228, 158), (242, 168, 96), 2)
    poly(L, sub(dalam, 0, 1, .88, 1), (244, 248, 254), (206, 216, 240), 0)
    ln(L, [qp(dalam, .5, 0), qp(dalam, .5, 1)], (98, 76, 70, 255), 5)
    ln(L, [qp(dalam, 0, .5), qp(dalam, 1, .5)], (98, 76, 70, 255), 5)
    # papan menu kanan, teks sejajar
    menu = sub(kanan, .18, .70, .10, .44)
    poly(L, menu, (66, 62, 72), (46, 44, 56), 4)
    mx, my = qp(menu, .5, .15)
    ImageDraw.Draw(L).text((mx * S, my * S), 'MENU', fill=(255, 234, 176, 255),
                           anchor='mm', font=font(34))
    for i, teks in enumerate(('KOPI    15', 'COKELAT 18', 'ROTI    12', 'SUP     20')):
        px, py = qp(menu, .5, .40 + i * .16)
        ImageDraw.Draw(L).text((px * S, py * S), teks, fill=(242, 238, 228, 255),
                               anchor='mm', font=font(24))
    # satu rak cangkir sejajar rapi
    a, b = qp(kanan, .16, .60), qp(kanan, .84, .60)
    ln(L, [a, b], (118, 80, 58, 255), 9)
    for i, warna in enumerate(((216, 128, 118), (128, 174, 156), (242, 200, 116), (156, 176, 222))):
        px, py = lerp(a, b, .14 + i * .24)
        rect(L, px - 18, py - 40, 36, 38, warna, tuple(max(0, c - 46) for c in warna), 2)
        ln(L, [(px + 18, py - 30), (px + 31, py - 21), (px + 18, py - 11)], (96, 72, 64, 255), 3)
    # dua lampu gantung saja
    for x, y in ((292, 286), (652, 300)):
        ln(L, [(x, 96), (x, y)], (64, 52, 52, 255), 4)
        glow = layer()
        ImageDraw.Draw(glow).ellipse([(x - 74) * S, (y - 30) * S, (x + 74) * S, (y + 96) * S],
                                     fill=(255, 210, 118, 95))
        L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16 * S)))
        poly(L, [(x - 50, y + 36), (x + 50, y + 36), (x + 23, y - 16), (x - 23, y - 16)],
             (88, 116, 108), (56, 82, 76), 3)
        poly(L, ell(x, y + 42, 23, 17), (255, 242, 196), (248, 192, 96), 2)
    # kursi + karakter duduk menyamping, paha membulat tidak kotak
    poly(L, [(116, 842), (192, 832), (198, 1028), (124, 1040)], (138, 94, 64), (100, 66, 46), 3)
    poly(L, [(112, 1028), (336, 1010), (348, 1050), (126, 1072)], (156, 108, 74), (110, 74, 50), 3)
    ln(L, [(148, 1068), (140, 1158)], (102, 68, 46, 255), 10)
    ln(L, [(330, 1046), (338, 1136)], (102, 68, 46, 255), 10)
    taruh_potong(L, girl_var(1.2, 'netral', 'duduk'), 0.58, 282, 1164)
    # kaki duduk: paha membulat (smooth) + betis + sepatu, dua kaki sejajar
    for dx, dy, c1, c2 in ((0, 30, (240, 198, 176), (214, 160, 148)),
                           (40, 0, (252, 214, 190), (226, 172, 160))):
        shape(L, [(252 + dx, 1012 + dy), (318 + dx, 1002 + dy), (372 + dx, 1018 + dy),
                  (376 + dx, 1050 + dy), (322 + dx, 1066 + dy), (260 + dx, 1058 + dy)], c1, c2, 3)
        shape(L, [(350 + dx, 1044 + dy), (382 + dx, 1048 + dy), (380 + dx, 1122 + dy),
                  (352 + dx, 1120 + dy)], c1, c2, 3, False)
        shape(L, [(350 + dx, 1096 + dy), (382 + dx, 1100 + dy), (380 + dx, 1126 + dy),
                  (352 + dx, 1122 + dy)], (250, 250, 255), (196, 200, 228), 2, False)
        shape(L, [(348 + dx, 1120 + dy), (384 + dx, 1124 + dy), (420 + dx, 1148 + dy),
                  (406 + dx, 1164 + dy), (350 + dx, 1158 + dy)], (82, 68, 94), (38, 30, 50), 3, False)
    # rok menutup pangkal paha supaya pose duduk terbaca sopan dan rapi
    poly(L, [(222, 928), (344, 922), (374, 1018), (212, 1028)], (64, 76, 126), (34, 38, 78), 3)
    for i in range(1, 5):
        ln(L, [lerp((222, 928), (344, 922), i / 5), lerp((212, 1028), (374, 1018), i / 5)],
           (26, 28, 60, 255), 3)
    ln(L, [(218, 1002), (368, 994)], (170, 60, 88, 255), 5)
    # meja kanan bersih, cangkir + piring
    poly(L, [(478, 1006), (716, 976), (730, 1040), (502, 1080)], (172, 118, 80), (122, 80, 54), 3)
    for i in (1, 2, 3):
        ln(L, [lerp((478, 1006), (716, 976), i / 4), lerp((502, 1080), (730, 1040), i / 4)],
           (118, 76, 50, 140), 3)
    ln(L, [(532, 1074), (524, 1158)], (102, 68, 46, 255), 11)
    ln(L, [(684, 1042), (692, 1132)], (102, 68, 46, 255), 11)
    rect(L, 540, 950, 56, 46, (230, 126, 120), (182, 86, 88), 3)
    ln(L, [(596, 964), (622, 976), (596, 990)], (126, 74, 70, 255), 5)
    asap(L, 568, 932, .45)
    poly(L, ell(632, 994, 58, 18), (246, 242, 234), (208, 202, 194), 2)
    poly(L, ell(632, 983, 42, 22), (234, 182, 112), (194, 134, 74), 2)
    return selesai(L, '3. Kafe - sudut interior', salju=False)

# ---------- 4. Rumah pagi sudut luar ----------
def adegan_rumah():
    L = grad(W * S, H * S, (118, 124, 178), (252, 198, 164))
    kiri = [(84, 438), (428, 348), (428, 892), (84, 960)]
    kanan = [(428, 348), (656, 438), (656, 928), (428, 892)]
    poly(L, kanan, (232, 194, 156), (196, 154, 120), 3)
    poly(L, kiri, (248, 216, 176), (210, 172, 138), 3)
    tekstur_papan(L, kiri, 9)
    tekstur_papan(L, kanan, 9)
    ln(L, [(428, 348), (428, 892)], (158, 118, 88, 255), 6)
    atap_k = [(58, 450), (428, 252), (428, 348), (84, 438)]
    atap_r = [(428, 252), (682, 450), (656, 438), (428, 348)]
    poly(L, atap_r, (148, 90, 90), (108, 62, 68), 3)
    poly(L, atap_k, (176, 108, 104), (130, 76, 80), 3)
    tekstur_genteng(L, atap_k, 5)
    tekstur_genteng(L, atap_r, 5)
    salju_atap(L, [(64, 444), (428, 248), (428, 292), (100, 438)])
    salju_atap(L, [(428, 248), (676, 444), (640, 438), (428, 292)])
    rect(L, 536, 278, 40, 88, (174, 110, 98), (130, 78, 72), 3)
    rect(L, 528, 264, 56, 19, (250, 251, 255), (212, 220, 242), 2)
    asap(L, 556, 242, .8)
    jendela(L, sub(kiri, .10, .40, .16, .44))
    jendela(L, sub(kiri, .58, .88, .16, .44))
    jendela(L, sub(kanan, .18, .54, .18, .46))
    # pot bunga sederhana di dua ambang depan
    for q in (sub(kiri, .10, .40, .16, .44), sub(kiri, .58, .88, .16, .44)):
        a, b = qp(q, .14, 1.14), qp(q, .86, 1.14)
        ln(L, [a, b], (146, 90, 70, 255), 11)
        for i in range(3):
            px, py = lerp(a, b, .2 + i * .3)
            poly(L, ell(px, py - 14, 15, 12), (216, 116, 136), (174, 78, 102), 2)
            poly(L, ell(px + 13, py - 7, 12, 9), (102, 172, 114), (64, 126, 80), 2)
    pintu = sub(kiri, .37, .65, .58, 1.0)
    poly(L, pintu, (134, 88, 66), (96, 60, 48), 4)
    for i in (1, 2, 3):
        ln(L, [qp(pintu, i / 4, 0), qp(pintu, i / 4, 1)], (90, 58, 44, 170), 3)
    jw = sub(pintu, .26, .74, .10, .36)
    poly(L, jw, (255, 230, 162), (242, 172, 100), 3)
    ln(L, [qp(jw, .5, 0), qp(jw, .5, 1)], (96, 60, 48, 255), 3)
    gx, gy = qp(pintu, .85, .56)
    poly(L, ell(gx, gy, 8, 8), (248, 210, 116), (204, 154, 64), 2)
    for i in range(2):
        y = 946 + i * 24
        poly(L, [(226 - i * 22, y), (388 + i * 22, y), (402 + i * 22, y + 24), (212 - i * 22, y + 24)],
             (210, 216, 236), (164, 174, 204), 2)
    # tanah, jalan setapak, pagar rendah rapi, pohon, satu semak
    poly(L, [(-10, 960), (428, 892), (656, 928), (730, 960), (730, 1168), (-10, 1168)],
         (236, 242, 254), (180, 192, 222), 0)
    poly(L, [(246, 1168), (288, 1006), (366, 1006), (458, 1168)],
         (216, 222, 242), (176, 186, 214), 2)
    jejak(L, [(340, 1132), (342, 1088), (340, 1050), (338, 1018)])
    pohon(L, 76, 1004, 0.95)
    for (x0, y0, x1, y1) in ((8, 1092, 196, 1044), (506, 1040, 712, 1088)):
        ln(L, [(x0, y0 - 56), (x1, y1 - 56)], (156, 114, 84, 255), 7)
        ln(L, [(x0, y0 - 20), (x1, y1 - 20)], (156, 114, 84, 255), 6)
        for i in range(8):
            p = lerp((x0, y0), (x1, y1), i / 7)
            poly(L, [(p[0] - 8, p[1]), (p[0] + 8, p[1]), (p[0] + 8, p[1] - 82),
                     (p[0], p[1] - 96), (p[0] - 8, p[1] - 82)],
                 (182, 136, 100), (138, 100, 72), 2)
    taruh(L, girl_var(1.2, 'senang', 'lambai'), 0.52, 560, 1154)
    return selesai(L, '4. Rumah pagi - sudut luar')

if __name__ == '__main__':
    frames = [
        ('sudut-rapi-1-jalan-kota.png', adegan_jalan()),
        ('sudut-rapi-2-sekolah.png', adegan_sekolah()),
        ('sudut-rapi-3-kafe.png', adegan_kafe()),
        ('sudut-rapi-4-rumah.png', adegan_rumah()),
    ]
    for nama, im in frames:
        im.save(nama)
    sheet = Image.new('RGB', (W, H), 'white')
    for i, (_, im) in enumerate(frames):
        sheet.paste(im.resize((W // 2, H // 2), Image.LANCZOS), ((i % 2) * W // 2, (i // 2) * H // 2))
    sheet.save('sudut-rapi-semua.png')
    print('selesai', [n for n, _ in frames])
