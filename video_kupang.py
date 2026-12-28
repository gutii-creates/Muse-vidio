# Video "Sekolah Jam 5 Pagi (Kupang)" mengikuti VO Yandra (vo-kupang.mp3).
# 14 kalimat VO = 14 adegan, timing dari transkripsi timestamp VO asli
# (durasi VO 59,64 detik). Karakter gadis jaket kuning dari karakter.py,
# latar dini hari Indonesia digambar di sini. 720x1280, 24 fps,
# subtitle satu kata sinkron VO, audio VO apa adanya.
import argparse, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karakter import girl, girl_side, girl_var, girl_sit

W, H, FPS = 720, 1280, 24
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
O = (50, 34, 44)
random.seed(7)
STARS = [(random.randint(0, 719), random.randint(0, 520), random.uniform(1, 2.6)) for _ in range(90)]

# (mulai_detik, kalimat, [waktu_mulai_tiap_kata dari VO])
ADEGAN = [
 (0.00, "Di Indonesia, ada siswa SMA yang pernah disuruh masuk sekolah jam lima pagi.",
  [0.00,0.26,1.52,1.72,2.12,2.72,3.06,3.48,3.82,4.04,4.58,4.95,5.60]),
 (6.36, "Bayangkan alarmmu berbunyi jam empat.", [6.60,7.80,8.52,8.92,9.28]),
 (10.21, "Di luar masih gelap. Matamu berat, perutmu kosong.",
  [10.46,10.56,10.86,11.18,12.22,12.70,13.74,14.16]),
 (15.31, "Kamu keluar ke pinggir jalan menunggu angkot.",
  [15.52,15.76,16.05,16.18,16.55,17.00,17.34]),
 (18.02, "Lima menit. Sepuluh menit. Tidak ada satu pun.",
  [18.48,18.66,19.68,20.38,21.22,21.52,22.08,22.40]),
 (23.06, "Ibumu terpaksa mengantar, sambil cemas melewati jalan sepi.",
  [23.36,23.74,24.32,25.36,25.58,26.12,26.40,26.80]),
 (27.50, "Sampai di kelas, pelajaran dimulai.", [27.60,28.32,28.50,29.28,29.74]),
 (30.70, "Tapi kepalamu masih di bantal.", [30.96,31.02,31.68,31.90,32.14]),
 (33.31, "Kamu bertanya, kenapa harus sepagi ini?", [33.38,33.54,34.70,35.22,35.48,35.78]),
 (36.92, "Jawabannya: supaya siswa disiplin dan sekolahnya jadi unggulan.",
  [36.98,38.18,38.56,38.94,39.52,39.80,40.48,40.90]),
 (41.79, "Orang tua protes. Ombudsman minta aturan itu dikaji ulang.",
  [42.08,42.34,42.62,43.78,44.74,44.80,45.04,45.28,45.52]),
 (46.40, "Awalnya jam lima, lalu digeser ke setengah enam.",
  [46.74,47.10,47.34,48.16,48.50,48.86,49.28,49.58]),
 (50.19, "Setelah gubernur berganti, aturan itu akhirnya dihentikan.",
  [50.42,50.86,51.06,52.18,52.42,52.88,53.44]),
 (54.70, "Menurutmu, bangun lebih pagi bikin lebih pintar, atau cuma lebih ngantuk?",
  [55.14,55.70,56.00,56.24,56.80,56.96,57.18,58.14,58.54,58.84,59.04]),
]
DURASI = 59.64

def font(n): return ImageFont.truetype(FONT, n)
def sky(top, bot):
    t = np.linspace(0, 1, H)[:, None]
    g = (np.array(top) * (1 - t) + np.array(bot) * t).astype(np.uint8)
    return Image.fromarray(np.repeat(g[:, None, :], W, 1), 'RGB').convert('RGBA')
def rr(d, box, r, fill, outline=O, width=4):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)
def text(d, xy, s, n, fill=(255, 255, 255), anchor='mm', stroke=0):
    d.text(xy, s, font=font(n), fill=fill, anchor=anchor,
           stroke_width=stroke, stroke_fill=O)
def stars(d, alpha=200):
    for x, y, r in STARS:
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 255, 240, alpha))
def moon(d, x=600, y=150, r=46):
    d.ellipse([x-r, y-r, x+r, y+r], fill=(245, 240, 210, 255), outline=O, width=4)
    d.ellipse([x-r+26, y-r-8, x+r+26, y+r-8], fill=(38, 44, 86, 255))
def lamp(d, x, y=980, h=430, glow=True):
    if glow:
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([x-120, y-h-90, x+120, y-h+150], fill=(255, 205, 110, 70))
        return g.filter(ImageFilter.GaussianBlur(38))
    d.rectangle([x-7, y-h, x+7, y], fill=(52, 56, 78, 255), outline=O, width=3)
    d.line([(x, y-h), (x+52, y-h-26)], fill=O, width=9)
    d.ellipse([x+34, y-h-46, x+76, y-h-6], fill=(255, 220, 130, 255), outline=O, width=4)
    return None
def road(d, y=980, off=0):
    # off = geseran marka jalan; saat karakter/kendaraan bergerak ke kanan,
    # marka harus bergerak ke kiri (off bertambah) supaya tidak jalan mundur.
    d.rectangle([0, y, W, 1160], fill=(58, 60, 78, 255))
    d.rectangle([0, y, W, y+14], fill=(120, 124, 150, 255))
    for x in range(-130 - int(off) % 130, W, 130):
        d.rectangle([x, y+82, x+70, y+96], fill=(245, 220, 130, 255))
    d.rectangle([0, 1160, W, H], fill=(44, 66, 58, 255))
def house(d, x, y, w, h, wall, roof, lit=True):
    d.rectangle([x, y, x+w, y+h], fill=wall, outline=O, width=4)
    d.polygon([(x-24, y), (x+w/2, y-86), (x+w+24, y)], fill=roof, outline=O, width=4)
    for i in range(2):
        wx = x + 26 + i * (w - 92)
        d.rectangle([wx, y+44, wx+52, y+116],
                    fill=(255, 214, 130, 255) if lit else (70, 80, 120, 255),
                    outline=O, width=4)
        d.line([(wx+26, y+44), (wx+26, y+116)], fill=O, width=3)
    d.rectangle([x+w/2-28, y+h-118, x+w/2+28, y+h], fill=(110, 72, 48, 255), outline=O, width=4)
def tree(d, x, y, s=1.0):
    d.rectangle([x-9*s, y-150*s, x+9*s, y], fill=(84, 58, 44, 255), outline=O, width=3)
    for dx, dy, r in [(0, -205, 78), (-58, -160, 56), (58, -160, 56)]:
        d.ellipse([x+dx*s-r*s, y+dy*s-r*s, x+dx*s+r*s, y+dy*s+r*s],
                  fill=(36, 84, 62, 255), outline=O, width=4)
def clock(d, cx, cy, r, hh, mm, face=(252, 248, 235, 255)):
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=face, outline=O, width=7)
    for i in range(12):
        a = i * math.pi / 6
        d.line([(cx+math.sin(a)*(r-16), cy-math.cos(a)*(r-16)),
                (cx+math.sin(a)*(r-4), cy-math.cos(a)*(r-4))], fill=O, width=5)
    for val, ln, wd in [((hh % 12 + mm/60) * math.pi/6, r*.52, 11),
                        (mm * math.pi/30, r*.78, 7)]:
        d.line([(cx, cy), (cx+math.sin(val)*ln, cy-math.cos(val)*ln)],
               fill=O, width=wd)
    d.ellipse([cx-10, cy-10, cx+10, cy+10], fill=(200, 70, 80, 255), outline=O, width=3)
def school(d, y=980, sign="SMA NEGERI", dawn=0.0):
    d.rectangle([60, 430, 660, y], fill=(238, 222, 196, 255), outline=O, width=5)
    d.polygon([(30, 430), (360, 300), (690, 430)], fill=(150, 74, 60, 255), outline=O, width=5)
    rr(d, [180, 452, 540, 522], 12, (46, 96, 140, 255))
    text(d, (360, 488), sign, 40)
    for i in range(4):
        wx = 96 + i * 142
        d.rectangle([wx, 560, wx+92, 700],
                    fill=(255, 222, 150, 255) if dawn < .5 else (190, 220, 245, 255),
                    outline=O, width=4)
        d.line([(wx+46, 560), (wx+46, 700)], fill=O, width=3)
        d.line([(wx, 630), (wx+92, 630)], fill=O, width=3)
    d.rectangle([308, 740, 412, y], fill=(96, 64, 46, 255), outline=O, width=5)
    d.line([(360, 740), (360, y)], fill=O, width=4)
    # pagar + gerbang
    for x in range(10, W, 44):
        if 280 < x < 440: continue
        d.rectangle([x, y-118, x+10, y], fill=(60, 66, 90, 255))
    d.rectangle([0, y-122, 282, y-108], fill=(60, 66, 90, 255))
    d.rectangle([438, y-122, W, y-108], fill=(60, 66, 90, 255))
def classroom(d, board="PELAJARAN PAGI"):
    d.rectangle([0, 0, W, H], fill=(240, 228, 204, 255))
    d.rectangle([0, 880, W, H], fill=(176, 132, 92, 255))
    for x in range(0, W, 90): d.line([(x, 880), (x-40, H)], fill=(150, 110, 74, 255), width=3)
    rr(d, [70, 120, 650, 470], 14, (44, 92, 76, 255), width=8)
    text(d, (360, 205), board, 44)
    for i, s in enumerate(["a + b = c", "Indonesia", "05.00 pagi"]):
        text(d, (360, 292 + i*62), s, 36, fill=(225, 240, 230, 255))
    clock(d, 632, 92, 58, 5, 5)
    d.rectangle([24, 540, 150, 800], fill=(120, 150, 190, 255), outline=O, width=4)
    d.rectangle([570, 540, 696, 800], fill=(120, 150, 190, 255), outline=O, width=4)
def desk(d, x, y, w=330):
    d.polygon([(x, y), (x+w, y), (x+w-26, y+44), (x+26, y+44)],
              fill=(196, 146, 96, 255), outline=O, width=4)
    d.rectangle([x+36, y+44, x+58, y+190], fill=(140, 100, 64, 255), outline=O, width=3)
    d.rectangle([x+w-58, y+44, x+w-36, y+190], fill=(140, 100, 64, 255), outline=O, width=3)
    rr(d, [x+w/2-72, y-16, x+w/2+72, y+8], 6, (252, 250, 240, 255), width=3)
    for i in range(3):
        d.line([(x+w/2-54, y-8+i*7), (x+w/2+54, y-8+i*7)], fill=(150, 160, 190, 255), width=2)
def angkot(d, x, y=1010, s=1.0):
    w, h = 430*s, 215*s
    rr(d, [x, y-h, x+w, y], 34*s, (240, 178, 60, 255), width=5)
    rr(d, [x+18*s, y-h+26*s, x+w-110*s, y-h+96*s], 14*s, (180, 220, 240, 255), width=4)
    for i in range(3):
        d.line([(x+(70+i*92)*s, y-h+26*s), (x+(70+i*92)*s, y-h+96*s)], fill=O, width=4)
    rr(d, [x+w-92*s, y-h+26*s, x+w-18*s, y-h+110*s], 12*s, (180, 220, 240, 255), width=4)
    d.rectangle([x, y-58*s, x+w, y-34*s], fill=(46, 96, 140, 255))
    text(d, (x+w/2, y-46*s), "ANGKOT", int(30*s))
    for cx in (x+82*s, x+w-82*s):
        d.ellipse([cx-42*s, y-42*s, cx+42*s, y+42*s], fill=(40, 40, 52, 255), outline=O, width=4)
        d.ellipse([cx-17*s, y-17*s, cx+17*s, y+17*s], fill=(210, 214, 226, 255), outline=O, width=3)
    d.ellipse([x+w-26*s, y-96*s, x+w+2*s, y-68*s], fill=(255, 236, 160, 255), outline=O, width=3)
def motorbike(d, x, y=1040):
    for cx in (x, x+300):
        d.ellipse([cx-56, y-56, cx+56, y+56], fill=(38, 38, 50, 255), outline=O, width=5)
        d.ellipse([cx-20, y-20, cx+20, y+20], fill=(205, 210, 224, 255), outline=O, width=3)
    d.polygon([(x+30,y-20),(x+96,y-128),(x+250,y-128),(x+292,y-30),(x+220,y-6),(x+90,y-6)], fill=(178,60,70,255), outline=O, width=5)
    d.line([(x, y), (x+110, y-118), (x+232, y-118), (x+300, y)], fill=(150, 48, 58, 255), width=18)
    d.line([(x+232, y-118), (x+268, y-208)], fill=O, width=12)
    d.line([(x+268, y-208), (x+232, y-226)], fill=O, width=10)
    rr(d, [x+66, y-158, x+238, y-118], 18, (52, 44, 60, 255), width=4)
    d.ellipse([x+282, y-196, x+322, y-156], fill=(255, 236, 160, 255), outline=O, width=4)
    beam = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(beam).polygon([(x+318, y-176), (x+560, y-120), (x+560, y-30)],
                                 fill=(255, 230, 150, 66))
    return beam.filter(ImageFilter.GaussianBlur(16))
def mother(d, x, y):
    # ibu berkerudung mengendarai motor, tampak samping
    d.polygon([(x-52, y), (x-30, y-150), (x+44, y-150), (x+62, y)], fill=(128, 84, 150, 255), outline=O, width=4)
    d.ellipse([x-44, y-238, x+44, y-150], fill=(150, 104, 172, 255), outline=O, width=4)
    d.ellipse([x-26, y-222, x+30, y-166], fill=(255, 222, 200, 255), outline=O, width=3)
    d.ellipse([x+8, y-202, x+18, y-190], fill=O)
    d.arc([x+2, y-192, x+26, y-172], 15, 140, fill=O, width=3)
    d.line([(x+34, y-128), (x+118, y-96)], fill=(128, 84, 150, 255), width=30)
    d.ellipse([x+104, y-112, x+134, y-82], fill=(255, 222, 200, 255), outline=O, width=3)
    d.line([(x+18, y-8), (x+74, y+66)], fill=(90, 62, 110, 255), width=34)
def sign_board(d, x, y, w, lines, bg=(252, 248, 235, 255), fg=O, n=34):
    h = 34 + len(lines) * (n + 12)
    d.rectangle([x+w/2-8, y+h, x+w/2+8, y+h+150], fill=(110, 78, 52, 255), outline=O, width=3)
    rr(d, [x, y, x+w, y+h], 12, bg, width=5)
    for i, s in enumerate(lines):
        text(d, (x+w/2, y+34+i*(n+12)), s, n, fill=fg)
    return h

_cache = {}
def char(kind, t, expr='netral', pose='diam', flip=False):
    # girl_side bawaan menghadap KIRI; flip=True membaliknya (mirror)
    # untuk berjalan/bergerak ke KANAN supaya wajah searah gerak.
    # cache per 1/8 detik fase supaya render cepat, gerakan tetap hidup
    q = round((t % 2.4) * 8) / 8
    key = (kind, q, expr, pose, flip)
    if key not in _cache:
        if kind == 'side': img = girl_side(q + 0.001)
        elif kind == 'sit': img = girl_sit(q + 0.001, x=300)
        elif kind == 'girl': img = girl(q + 0.001)
        else: img = girl_var(q + 0.001, expr=expr, pose=pose)
        img = img.crop(img.getbbox())
        if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT)
        _cache[key] = img
    return _cache[key]
def place(base, img, cx, feet, height):
    w = int(img.width * height / img.height)
    base.alpha_composite(img.resize((w, int(height)), Image.LANCZOS),
                         (int(cx - w/2), int(feet - height)))
def bubble(d, x, y, s, n=64):
    d.ellipse([x-58, y-58, x+58, y+58], fill=(255, 255, 255, 255), outline=O, width=5)
    d.polygon([(x-16, y+50), (x+8, y+50), (x-26, y+92)], fill=(255, 255, 255, 255), outline=O, width=4)
    text(d, (x, y), s, n, fill=(200, 70, 80, 255))

def scene(idx, t, lt):
    """lt = detik lokal dalam adegan."""
    if idx == 0:
        im = sky((34, 40, 84), (96, 84, 120)); d = ImageDraw.Draw(im, 'RGBA')
        stars(d); moon(d, 108, 140, 40); school(d)
        clock(d, 360, 268, 62, 5, 0)
        road(d, off=lt*55)
        x = 150 + min(1, lt/5.5) * 300
        place(im, char('side', t, flip=True), x, 1152, 430)
        tree(d, 652, 980, .8)
    elif idx == 1:
        im = sky((52, 48, 92), (86, 72, 110)); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle([0, 900, W, H], fill=(120, 88, 76, 255))
        d.rectangle([70, 130, 330, 470], fill=(30, 36, 76, 255), outline=O, width=6)
        stars(d, 160); moon(d, 262, 215, 30)
        d.line([(200, 130), (200, 470)], fill=O, width=5)
        # tempat tidur
        rr(d, [40, 820, 520, 960], 26, (90, 120, 180, 255), width=5)
        rr(d, [40, 760, 250, 850], 30, (252, 248, 240, 255), width=5)
        d.rectangle([40, 700, 84, 980], fill=(110, 74, 50, 255), outline=O, width=4)
        # jam weker besar 04.00 bergetar
        sh = math.sin(t * 40) * 4
        clock(d, 540 + sh, 560, 118, 4, 0, face=(255, 244, 214, 255))
        d.ellipse([452+sh, 408, 522+sh, 478], fill=(220, 90, 90, 255), outline=O, width=5)
        d.ellipse([558+sh, 408, 628+sh, 478], fill=(220, 90, 90, 255), outline=O, width=5)
        for a in (-0.7, -0.25, 0.25, 0.7):
            d.arc([540+sh-168, 560-168, 540+sh+168, 560+168],
                  math.degrees(a)-24, math.degrees(a)+24, fill=(255, 220, 130, 255), width=7)
        text(d, (540, 742), "04.00", 54, stroke=2)
        place(im, char('var', t, 'mengantuk'), 268, 1120, 560)
    elif idx == 2:
        im = sky((34, 40, 84), (80, 72, 112)); d = ImageDraw.Draw(im, 'RGBA')
        stars(d); moon(d, 612, 150, 44)
        house(d, 36, 560, 300, 420, (150, 116, 104, 255), (96, 62, 66, 255), lit=False)
        tree(d, 640, 980, .9); road(d)
        place(im, char('var', t, 'mengantuk'), 400, 1152, 600)
        # piring kosong + bunyi perut
        d.ellipse([492, 916, 632, 976], fill=(252, 250, 244, 255), outline=O, width=5)
        d.ellipse([520, 930, 604, 962], fill=(226, 230, 240, 255), outline=O, width=3)
        for i in range(3):
            yy = 884 - i * 30 - (t * 26 + i * 12) % 30
            d.arc([548, yy, 616, yy+34], 200, 340, fill=(255, 255, 255, 200), width=5)
        text(d, (566, 792), "krucuk…", 36, stroke=2)
    elif idx == 3:
        im = sky((36, 42, 88), (92, 80, 118)); d = ImageDraw.Draw(im, 'RGBA')
        stars(d); moon(d, 104, 138, 38)
        house(d, 420, 540, 264, 440, (158, 122, 106, 255), (100, 64, 68, 255))
        tree(d, 96, 980, .85)
        im.alpha_composite(lamp(d, 300)); lamp(d, 300)
        road(d, off=lt*108)
        x = 120 + min(1, lt/2.4) * 260
        place(im, char('side', t, flip=True), x, 1152, 470)
        sign_board(d, 520, 700, 176, ["ANGKOT"], n=30)
    elif idx == 4:
        im = sky((38, 44, 90), (104, 88, 122)); d = ImageDraw.Draw(im, 'RGBA')
        stars(d, 150); moon(d, 616, 140, 40)
        house(d, 24, 580, 240, 400, (146, 112, 100, 255), (92, 60, 64, 255), lit=False)
        im.alpha_composite(lamp(d, 596)); lamp(d, 596)
        road(d)
        place(im, char('var', t, 'mengantuk'), 330, 1152, 540)
        # penanda waktu menunggu
        label = "5 menit…" if lt < 2.2 else "10 menit…"
        rr(d, [196, 196, 524, 292], 22, (255, 255, 255, 235), width=5)
        text(d, (360, 244), label, 52, fill=O)
        clock(d, 360, 420, 66, 4, 20 + min(20, lt * 5))
        if lt > 3.4:
            text(d, (360, 540), "tidak ada satu pun", 38, stroke=2)
    elif idx == 5:
        im = sky((36, 42, 88), (98, 82, 118)); d = ImageDraw.Draw(im, 'RGBA')
        stars(d, 130); moon(d, 100, 132, 36)
        off = (t * 260) % 720
        for bx in (-off, 720 - off):
            house(d, bx + 60, 600, 220, 380, (140, 108, 98, 255), (88, 58, 62, 255), lit=False)
            tree(d, bx + 420, 980, .8)
        road(d)
        for x in range(-int(off) % 130, W, 130):
            d.rectangle([x, 1062, x+70, 1076], fill=(245, 220, 130, 255))
        beam = motorbike(d, 170, 1052)
        im.alpha_composite(beam); d = ImageDraw.Draw(im, 'RGBA')
        motorbike(d, 170, 1052)
        place(im, char('sit', t), 188, 1028, 372)
        mother(d, 302, 934)
        text(d, (360, 300), "jalan sepi…", 42, stroke=2)
    elif idx == 6:
        im = Image.new('RGBA', (W, H), (240, 228, 204, 255)); d = ImageDraw.Draw(im, 'RGBA')
        classroom(d)
        desk(d, 24, 884, 250)
        place(im, char('sit', t), 300, 1160, 520)
        desk(d, 368, 1006, 320)
    elif idx == 7:
        im = Image.new('RGBA', (W, H), (240, 228, 204, 255)); d = ImageDraw.Draw(im, 'RGBA')
        classroom(d, board="PELAJARAN DIMULAI")
        place(im, char('var', t, 'mengantuk', 'duduk'), 360, 1130, 580)
        desk(d, 176, 1000, 368)
        # gelembung pikiran bantal
        for (x, y, r) in [(478, 620, 18), (522, 566, 28), (586, 500, 70)]:
            d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 255, 255, 245), outline=O, width=4)
        rr(d, [526, 464, 646, 536], 32, (252, 248, 240, 255), width=5)
        text(d, (620, 614), "Z z z", 38, fill=(90, 110, 180, 255), stroke=1)
    elif idx == 8:
        im = sky((52, 56, 104), (140, 104, 124)); d = ImageDraw.Draw(im, 'RGBA')
        stars(d, 90); school(d, dawn=.3); road(d)
        place(im, char('var', t, 'terkejut'), 330, 1152, 580)
        bubble(d, 548, 330 + math.sin(t*3)*8, "?")
    elif idx == 9:
        im = sky((70, 76, 128), (190, 130, 120)); d = ImageDraw.Draw(im, 'RGBA')
        school(d, dawn=.6); road(d)
        # bendera + spanduk
        d.rectangle([92, 250, 102, 700], fill=(120, 124, 140, 255), outline=O, width=3)
        wv = math.sin(t * 5) * 8
        d.polygon([(102, 254), (212, 270+wv), (102, 316)], fill=(214, 60, 70, 255), outline=O, width=3)
        d.polygon([(102, 316), (212, 270+wv), (212, 330+wv), (102, 372)], fill=(252, 250, 244, 255), outline=O, width=3)
        rr(d, [196, 700, 684, 790], 16, (252, 248, 235, 255), width=5)
        text(d, (440, 746), "DISIPLIN • UNGGULAN", 38, fill=(46, 96, 140, 255))
        place(im, char('var', t, 'senang', 'lambai'), 108, 1152, 470)
    elif idx == 10:
        im = sky((96, 110, 160), (220, 170, 140)); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle([70, 330, 650, 980], fill=(226, 232, 240, 255), outline=O, width=5)
        d.polygon([(40, 330), (360, 220), (680, 330)], fill=(90, 110, 150, 255), outline=O, width=5)
        rr(d, [150, 356, 570, 436], 12, (46, 96, 140, 255))
        text(d, (360, 396), "OMBUDSMAN", 46)
        for i in range(4):
            d.rectangle([104+i*140, 480, 196+i*140, 640], fill=(190, 220, 245, 255), outline=O, width=4)
        road(d)
        # orang tua protes dengan papan
        for (x, s, c) in [(120, "KAJI\nULANG!", (252, 248, 235, 255)),
                          (600, "TERLALU\nPAGI!", (255, 232, 200, 255))]:
            bob = abs(math.sin(t * 4 + x)) * 14
            sign_board(d, x-92, 620-bob, 184, s.split("\n"), bg=c, n=32)
            d.ellipse([x-40, 856-bob, x+40, 936-bob], fill=(255, 222, 200, 255), outline=O, width=4)
            d.polygon([(x-62, 1076), (x-44, 928-bob), (x+44, 928-bob), (x+62, 1076)],
                      fill=(90, 130, 170, 255) if x < 360 else (170, 90, 110, 255), outline=O, width=4)
        for (x, s2, c) in [(120, '', None), (600, '', None)]:
            bob = abs(math.sin(t * 4 + x)) * 14
            d.ellipse([x-16, 884-bob, x-6, 896-bob], fill=O)
            d.ellipse([x+6, 884-bob, x+16, 896-bob], fill=O)
            d.arc([x-14, 898-bob, x+14, 920-bob], 15, 165, fill=O, width=4)
            d.line([(x, 960-bob), (x, 820-bob)], fill=O, width=12)
        place(im, char('var', t, 'netral'), 360, 1152, 470)
    elif idx == 11:
        im = sky((110, 130, 180), (248, 196, 150)); d = ImageDraw.Draw(im, 'RGBA')
        d.ellipse([520, 90, 660, 230], fill=(255, 214, 110, 255), outline=O, width=5)
        school(d, dawn=.8); road(d)
        p = min(1, max(0, (lt - .8) / 2.2))
        mm = p * 30
        clock(d, 360, 470, 150, 5, mm, face=(255, 248, 230, 255))
        label = "05.00" if p < .5 else "05.30"
        rr(d, [252, 650, 468, 732], 18, (255, 255, 255, 240), width=5)
        text(d, (360, 692), label, 56, fill=O)
        place(im, char('var', t, 'netral'), 150, 1152, 430)
    elif idx == 12:
        im = sky((130, 170, 220), (255, 214, 160)); d = ImageDraw.Draw(im, 'RGBA')
        d.ellipse([70, 80, 230, 240], fill=(255, 220, 120, 255), outline=O, width=5)
        for a in range(8):
            ang = a * math.pi / 4 + t * .15
            d.line([(150+math.cos(ang)*96, 160+math.sin(ang)*96),
                    (150+math.cos(ang)*126, 160+math.sin(ang)*126)],
                   fill=(255, 190, 80, 255), width=8)
        school(d, dawn=1); road(d)
        rr(d, [196, 700, 684, 796], 16, (70, 150, 100, 255), width=5)
        text(d, (440, 748), "ATURAN DIHENTIKAN", 40)
        place(im, char('var', t, 'senang', 'lambai'), 108, 1152, 480)
    else:
        im = sky((120, 160, 214), (255, 206, 158)); d = ImageDraw.Draw(im, 'RGBA')
        d.ellipse([500, 90, 640, 230], fill=(255, 220, 120, 255), outline=O, width=5)
        school(d, dawn=1); road(d)
        # dua pilihan: pintar vs ngantuk
        rr(d, [36, 560, 300, 700], 20, (255, 255, 255, 238), width=5)
        text(d, (168, 606), "LEBIH", 38, fill=O); text(d, (168, 654), "PINTAR?", 42, fill=(46, 130, 90, 255))
        rr(d, [420, 560, 684, 700], 20, (255, 255, 255, 238), width=5)
        text(d, (552, 606), "CUMA LEBIH", 34, fill=O); text(d, (552, 654), "NGANTUK?", 42, fill=(170, 80, 90, 255))
        place(im, char('var', t, 'netral'), 360, 1152, 560)
        bubble(d, 360, 300 + math.sin(t*3)*8, "?")
    return im

def subtitle(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([0, 1160, W, H], fill=(24, 20, 34, 255))
    word = ""
    for start, sent, times in ADEGAN:
        for w, wt in zip(sent.split(), times):
            if t >= wt: word = w
    if word:
        n = 58 if len(word) <= 9 else 46
        text(d, (360, 1220), word.strip('.,:'), n, stroke=1)
    return im

def frame(t):
    idx = max(i for i, a in enumerate(ADEGAN) if t >= a[0])
    im = scene(idx, t, t - ADEGAN[idx][0]).convert('RGB')
    return subtitle(im, t)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--vo', default='vo-kupang.mp3')
    ap.add_argument('--out', default='video-kupang.mp4')
    ap.add_argument('--frames', default='', help='folder contoh frame tiap adegan')
    a = ap.parse_args()
    if a.frames:
        os.makedirs(a.frames, exist_ok=True)
        for i, (start, sent, _) in enumerate(ADEGAN):
            end = ADEGAN[i+1][0] if i + 1 < len(ADEGAN) else DURASI
            frame((start + end) / 2).save(os.path.join(a.frames, f'adegan-{i+1:02d}.png'))
        print('frame contoh:', len(ADEGAN))
        return
    n = int(DURASI * FPS)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error',
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', a.vo,
           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
           '-c:a', 'aac', '-b:a', '160k', '-shortest', a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: sys.exit(p.returncode)
    print('selesai:', a.out, n, 'frame')

if __name__ == '__main__':
    main()
