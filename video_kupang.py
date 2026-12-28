# Video "Sekolah Jam 5 Pagi (Kupang)" mengikuti VO Yandra (vo-kupang.mp3).
# Render ulang menerapkan PELAJARAN-STRIP.md:
# kamera sudut dua sisi + perspektif titik hilang, jarak kamera berganti
# (close-up emosi / medium kegiatan / wide tempat), karakter di sepertiga
# frame dengan ruang pandang, dinding bertekstur, jendela berkusen bertirai
# bercahaya hangat, bayangan kontak, orang lain serapi karakter utama,
# gerakan kecil berkesinambungan, subtitle putih bergaris tepi di atas gambar.
# Logika arah per adegan ditulis di komentar scene(); girl_side bawaan
# menghadap KIRI, jalan ke kanan wajib mirror (flip=True).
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
    box = [min(box[0], box[2]), min(box[1], box[3]),
           max(box[0], box[2]), max(box[1], box[3])]
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)
def text(d, xy, s, n, fill=(255, 255, 255), anchor='mm', stroke=0):
    d.text(xy, s, font=font(n), fill=fill, anchor=anchor,
           stroke_width=stroke, stroke_fill=O)
def lp(a, b, t): return (a[0] + (b[0]-a[0])*t, a[1] + (b[1]-a[1])*t)
def poly(d, pts, fill, width=4):
    d.polygon(pts, fill=fill)
    if width: d.line(pts + [pts[0]], fill=O, width=width, joint='curve')
def stars(d, alpha=200):
    for x, y, r in STARS:
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 255, 240, alpha))
def moon(d, x=600, y=150, r=46):
    d.ellipse([x-r, y-r, x+r, y+r], fill=(245, 240, 210, 255), outline=O, width=4)
    d.ellipse([x-r+26, y-r-8, x+r+26, y+r-8], fill=(38, 44, 86, 255))
def shadow(im, cx, cy, w, alpha=95):
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([cx-w/2, cy-w*0.09, cx+w/2, cy+w*0.09],
                              fill=(18, 16, 34, alpha))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(9)))
def wall(d, quad, base, rows=9, cols=7):
    """Dinding bertekstur bata teratur mengikuti perspektif quad
    (kiri-atas, kanan-atas, kanan-bawah, kiri-bawah)."""
    poly(d, quad, base, 4)
    dark = tuple(max(0, c-34) for c in base[:3]) + (255,)
    lite = tuple(min(255, c+16) for c in base[:3]) + (255,)
    for i in range(1, rows):
        t = i / rows
        d.line([lp(quad[0], quad[3], t), lp(quad[1], quad[2], t)], fill=dark, width=2)
    for r in range(rows):
        t0, t1 = r/rows, (r+1)/rows
        off = 0.5 if r % 2 else 0.0
        for c in range(cols):
            u = (c + off) / cols
            if u >= 1: continue
            d.line([lp(lp(quad[0], quad[1], u), lp(quad[3], quad[2], u), t0),
                    lp(lp(quad[0], quad[1], u), lp(quad[3], quad[2], u), t1)],
                   fill=dark, width=2)
    d.line([quad[0], quad[1]], fill=lite, width=3)
def win(d, quad, lit=True, curtain=(196, 96, 104, 255)):
    """Jendela berlapis: kusen, kaca bercahaya, palang, tirai."""
    poly(d, quad, (252, 248, 238, 255), 4)
    cx = sum(p[0] for p in quad)/4; cy = sum(p[1] for p in quad)/4
    inner = [(cx+(p[0]-cx)*0.82, cy+(p[1]-cy)*0.86) for p in quad]
    poly(d, inner, (255, 216, 138, 255) if lit else (96, 118, 168, 255), 3)
    d.line([lp(inner[0], inner[1], .5), lp(inner[3], inner[2], .5)], fill=O, width=3)
    d.line([lp(inner[0], inner[3], .5), lp(inner[1], inner[2], .5)], fill=O, width=3)
    for s in (0, 1):
        a, b = inner[s], inner[3-s]          # tepi samping jendela
        top_in = lp(inner[0], inner[1], .30 if s == 0 else .70)
        bot_in = lp(inner[3], inner[2], .22 if s == 0 else .78)
        poly(d, [a, top_in, bot_in, b], curtain, 3)
    if lit:
        g = lp(inner[0], inner[2], .3)
        d.ellipse([g[0]-7, g[1]-7, g[0]+7, g[1]+7], fill=(255, 246, 210, 220))
def roof2(d, x, y, w, dep, h, c1=(158, 80, 64, 255), c2=(122, 60, 52, 255)):
    """Atap dua bidang berketebalan + bayangan lis."""
    poly(d, [(x-18, y), (x+w/2, y-h), (x+w+dep+18, y-dep*.55), (x+w+18, y)], c1, 4)
    poly(d, [(x+w/2, y-h), (x+w+18, y), (x+w+dep+18, y-dep*.55)], c2, 4)
    for i in range(1, 5):
        t = i/5
        d.line([lp((x-18, y), (x+w/2, y-h), t), lp((x+w+18, y), (x+w+dep+18, y-dep*.55), t)],
               fill=tuple(max(0, c-30) for c in c1[:3])+(255,), width=2)
    d.rectangle([x-18, y, x+w+dep+18, y+14], fill=(70, 44, 40, 160))
def building(d, x, y, w, h, dep, wallc, sign=None, lit=True, signbg=(46, 96, 140, 255)):
    """Gedung dua sisi: muka depan + samping menyempit, atap berketebalan."""
    side = tuple(max(0, c-36) for c in wallc[:3]) + (255,)
    wall(d, [(x+w, y), (x+w+dep, y-dep*.55), (x+w+dep, y+h-dep*.55), (x+w, y+h)], side, 10, 4)
    wall(d, [(x, y), (x+w, y), (x+w, y+h), (x, y+h)], wallc, 10, 8)
    roof2(d, x, y, w, dep, 92)
    if sign:
        rr(d, [x+34, y+22, x+w-34, y+88], 10, signbg)
        text(d, (x+w/2, y+56), sign, 36 if len(sign) < 12 else 30)
    nw = max(2, int(w // 130))
    for i in range(nw):
        wx = x + 30 + i * (w-60) / nw
        ww = (w-60)/nw - 26
        win(d, [(wx, y+116), (wx+ww, y+116), (wx+ww, y+248), (wx, y+248)], lit)
    for i in range(2):
        t = i/2
        q = [lp((x+w+16, y+70), (x+w+dep-14, y+70-dep*.55), t),
             lp((x+w+16, y+70), (x+w+dep-14, y+70-dep*.55), t+.42),
             lp((x+w+16, y+196), (x+w+dep-14, y+196-dep*.55), t+.42),
             lp((x+w+16, y+196), (x+w+dep-14, y+196-dep*.55), t)]
        win(d, q, lit)
    # pintu + anak tangga + pot tanaman
    dx = x + w/2
    d.rectangle([dx-46, y+h-168, dx+46, y+h], fill=(104, 70, 48, 255), outline=O, width=4)
    d.line([(dx, y+h-168), (dx, y+h)], fill=O, width=3)
    d.ellipse([dx-16, y+h-92, dx-4, y+h-80], fill=(240, 200, 110, 255), outline=O, width=2)
    d.ellipse([dx+4, y+h-92, dx+16, y+h-80], fill=(240, 200, 110, 255), outline=O, width=2)
    d.rectangle([dx-70, y+h, dx+70, y+h+16], fill=(150, 140, 128, 255), outline=O, width=3)
    for px in (x+42, x+w-42):
        d.polygon([(px-24, y+h), (px+24, y+h), (px+17, y+h-40), (px-17, y+h-40)],
                  fill=(176, 96, 66, 255), outline=O, width=3)
        for a in range(5):
            ang = -math.pi/2 + (a-2)*.5
            d.line([(px, y+h-38), (px+math.cos(ang)*40, y+h-38+math.sin(ang)*44)],
                   fill=(52, 128, 76, 255), width=6)
def ground(d, y=980, c=(74, 88, 84, 255)):
    d.rectangle([0, y, W, H], fill=c)
    for i in range(6):
        yy = y + 30 + i*46
        d.line([(0, yy), (W, yy)], fill=tuple(max(0, v-18) for v in c[:3])+(255,), width=3)
def road_persp(d, vx=520, vy=900, off=0, ybot=H):
    """Jalan perspektif satu titik; marka bergerak mendekat (off naik)."""
    poly(d, [(vx-70, vy), (vx+70, vy), (W+160, ybot), (-160, ybot)], (58, 60, 78, 255), 0)
    poly(d, [(-160, ybot), (vx-70, vy), (vx-118, vy), (-320, ybot)], (112, 116, 134, 255), 0)
    poly(d, [(W+160, ybot), (vx+70, vy), (vx+118, vy), (W+320, ybot)], (112, 116, 134, 255), 0)
    for i in range(7):
        t = ((i + (off % 1)) / 7) ** 1.7
        cx = lp((vx, vy), (360, ybot), t); wdt = 4 + t*46; ln = 8 + t*74
        d.rectangle([cx[0]-wdt/2, cx[1], cx[0]+wdt/2, cx[1]+ln], fill=(245, 220, 130, 255))
def road_flat(d, y=1000, off=0):
    d.rectangle([0, y, W, H], fill=(58, 60, 78, 255))
    d.rectangle([0, y, W, y+16], fill=(122, 126, 150, 255))
    for x in range(-150 - int(off) % 150, W, 150):
        d.rectangle([x, y+96, x+82, y+112], fill=(245, 220, 130, 255))
    for x in range(-90 - int(off*1.6) % 90, W, 90):
        d.line([(x, H-46), (x+44, H-46)], fill=(44, 46, 62, 255), width=6)
def lamp(d, x, y=1040, h=460, flip=1):
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([x-130, y-h-110, x+170, y-h+170], fill=(255, 205, 110, 66))
    glow = g.filter(ImageFilter.GaussianBlur(40))
    d.rectangle([x-7, y-h, x+7, y], fill=(52, 56, 78, 255), outline=O, width=3)
    d.line([(x, y-h), (x+58*flip, y-h-28)], fill=O, width=9)
    d.ellipse([x+38*flip-22, y-h-52, x+38*flip+22, y-h-8],
              fill=(255, 222, 136, 255), outline=O, width=4)
    return glow
def tree(d, x, y, s=1.0, dark=(34, 82, 60, 255)):
    d.polygon([(x-10*s, y), (x+10*s, y), (x+6*s, y-160*s), (x-6*s, y-160*s)],
              fill=(86, 60, 46, 255), outline=O, width=3)
    for dx, dy, r in [(0, -222, 84), (-62, -172, 60), (62, -172, 60), (0, -150, 66)]:
        d.ellipse([x+(dx-r)*s, y+(dy-r)*s, x+(dx+r)*s, y+(dy+r)*s], fill=dark, outline=O, width=4)
    for dx, dy in [(-40, -210), (30, -246), (58, -168)]:
        d.ellipse([x+(dx-14)*s, y+(dy-10)*s, x+(dx+14)*s, y+(dy+10)*s],
                  fill=(58, 118, 84, 160))
def fence(d, y=1010, gap=(300, 470)):
    for x in range(6, W, 42):
        if gap[0] < x < gap[1]: continue
        d.rectangle([x, y-128, x+11, y], fill=(58, 64, 88, 255), outline=O, width=2)
        d.polygon([(x-2, y-128), (x+13, y-128), (x+5, y-146)], fill=(58, 64, 88, 255), outline=O, width=2)
    d.rectangle([0, y-112, gap[0], y-98], fill=(58, 64, 88, 255))
    d.rectangle([gap[1], y-112, W, y-98], fill=(58, 64, 88, 255))
    for gx in (gap[0]-8, gap[1]):
        d.rectangle([gx, y-196, gx+18, y], fill=(96, 70, 54, 255), outline=O, width=3)
        d.ellipse([gx-4, y-222, gx+22, y-196], fill=(240, 200, 110, 255), outline=O, width=3)
def clock(d, cx, cy, r, hh, mm, face=(252, 248, 235, 255)):
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=face, outline=O, width=7)
    for i in range(12):
        a = i * math.pi / 6
        d.line([(cx+math.sin(a)*(r-16), cy-math.cos(a)*(r-16)),
                (cx+math.sin(a)*(r-4), cy-math.cos(a)*(r-4))], fill=O, width=5)
    for val, ln, wd in [((hh % 12 + mm/60) * math.pi/6, r*.52, 11),
                        (mm * math.pi/30, r*.78, 7)]:
        d.line([(cx, cy), (cx+math.sin(val)*ln, cy-math.cos(val)*ln)], fill=O, width=wd)
    d.ellipse([cx-10, cy-10, cx+10, cy+10], fill=(200, 70, 80, 255), outline=O, width=3)
def sign_board(d, x, y, w, lines, bg=(252, 248, 235, 255), fg=O, n=32):
    h = 30 + len(lines) * (n + 12)
    d.rectangle([x+w/2-8, y+h, x+w/2+8, y+h+170], fill=(110, 78, 52, 255), outline=O, width=3)
    rr(d, [x, y, x+w, y+h], 12, bg, width=5)
    for i, s in enumerate(lines):
        text(d, (x+w/2, y+32+i*(n+12)), s, n, fill=fg)
    return h
def student(d, x, feet, h, flip=False, bob=0, shirt=(240, 240, 246, 255)):
    """Siswa lain serapi karakter utama, tampak samping menghadap arah jalan."""
    s = h / 430.0; f = -1 if flip else 1
    feet -= bob
    # kaki melangkah berlawanan lengan
    for ph, c in [(1, (70, 78, 120, 255)), (-1, (56, 62, 100, 255))]:
        kx, ky = x + f*ph*34*s, feet - 108*s
        fx, fy = x + f*ph*58*s, feet - (6 if ph > 0 else 20)*s
        d.line([(x, feet-196*s), (kx, ky), (fx, fy)], fill=c, width=int(30*s))
        d.ellipse([min(fx-8*s, fx+30*s*f), fy-12*s, max(fx-8*s, fx+30*s*f), fy+4*s],
                  fill=(52, 48, 66, 255), outline=O, width=2)
    # ransel di punggung (berlawanan arah hadap)
    rr(d, [x-f*74*s-6, feet-330*s, x-f*16*s+6, feet-212*s], int(18*s),
       (70, 130, 170, 255), width=3)
    # badan seragam + dasi
    poly(d, [(x-40*s, feet-348*s), (x+40*s, feet-348*s), (x+48*s, feet-188*s),
             (x-48*s, feet-188*s)], shirt, 3)
    d.polygon([(x+f*8*s, feet-344*s), (x+f*26*s, feet-344*s), (x+f*17*s, feet-268*s)],
              fill=(178, 60, 70, 255), outline=O, width=2)
    # lengan berayun
    d.line([(x+f*18*s, feet-330*s), (x-f*30*s, feet-238*s)], fill=shirt, width=int(26*s))
    d.ellipse([x-44*s, feet-252*s, x-16*s, feet-224*s] if f>0 else [x+16*s, feet-252*s, x+44*s, feet-224*s],
              fill=(255, 222, 200, 255), outline=O, width=2)
    # kepala ngantuk: mata garis, mulut kecil
    hy = feet - 398*s
    d.ellipse([x-46*s, hy-52*s, x+46*s, hy+52*s], fill=(255, 222, 200, 255), outline=O, width=3)
    d.pieslice([x-50*s, hy-62*s, x+50*s, hy+34*s], 180, 360, fill=(52, 44, 62, 255), outline=O, width=3)
    d.arc([x+min(f*8,f*36)*s, hy-6*s, x+max(f*8,f*36)*s, hy+14*s], 10, 170, fill=O, width=3)
    d.arc([x+min(f*12,f*32)*s, hy+22*s, x+max(f*12,f*32)*s, hy+38*s], 200, 340, fill=(150, 80, 84, 255), width=3)
    d.ellipse([x+f*18*s-12*s, hy+12*s, x+f*18*s+12*s, hy+26*s], fill=(238, 120, 130, 130))
def adult(d, x, feet, h, female=False, cloth=(90, 130, 170, 255), bob=0, sign=None):
    """Orang tua tampak depan, detail setara karakter utama, memegang papan."""
    s = h / 520.0; feet -= bob
    for sg in (-1, 1):
        d.line([(x+sg*30*s, feet-190*s), (x+sg*36*s, feet-14*s)],
               fill=(66, 66, 84, 255), width=int(38*s))
        d.ellipse([x+sg*36*s-26*s, feet-20*s, x+sg*36*s+34*s, feet],
                  fill=(52, 48, 66, 255), outline=O, width=2)
    poly(d, [(x-62*s, feet-372*s), (x+62*s, feet-372*s), (x+74*s, feet-178*s),
             (x-74*s, feet-178*s)], cloth, 3)
    d.line([(x, feet-368*s), (x, feet-186*s)], fill=tuple(max(0, c-40) for c in cloth[:3])+(255,), width=int(5*s))
    for i in range(3):
        d.ellipse([x-7*s, feet-(330-i*44)*s, x+7*s, feet-(316-i*44)*s],
                  fill=(252, 248, 238, 255), outline=O, width=2)
    hy = feet - 436*s
    if female:
        poly(d, [(x-66*s, hy+66*s), (x-58*s, hy-58*s), (x, hy-84*s), (x+58*s, hy-58*s),
                 (x+66*s, hy+66*s), (x+40*s, hy+40*s), (x-40*s, hy+40*s)],
             (150, 104, 172, 255), 3)
    d.ellipse([x-48*s, hy-56*s, x+48*s, hy+56*s], fill=(255, 222, 200, 255), outline=O, width=3)
    if not female:
        d.pieslice([x-52*s, hy-68*s, x+52*s, hy+30*s], 180, 360,
                   fill=(58, 50, 66, 255), outline=O, width=3)
    for sg in (-1, 1):
        d.line([(x+sg*34*s, hy-16*s), (x+sg*12*s, hy-8*s)], fill=O, width=int(6*s))
        d.ellipse([x+sg*24*s-7*s, hy-2*s, x+sg*24*s+7*s, hy+12*s], fill=O)
        d.ellipse([x+sg*34*s-15*s, hy+20*s, x+sg*34*s+15*s, hy+36*s], fill=(238, 120, 130, 120))
    d.arc([x-18*s, hy+16*s, x+18*s, hy+44*s], 200, 340, fill=(150, 60, 70, 255), width=int(5*s))
    # lengan terangkat memegang tiang papan
    for sg in (-1, 1):
        hx, hyy = x+sg*86*s, feet-430*s
        d.line([(x+sg*56*s, feet-350*s), (x+sg*92*s, feet-300*s), (hx, hyy)],
               fill=cloth, width=int(30*s))
        d.ellipse([hx-16*s, hyy-16*s, hx+16*s, hyy+16*s],
                  fill=(255, 222, 200, 255), outline=O, width=2)
    if sign:
        sign_board(d, x-108*s, feet-640*s, 216*s, sign, n=int(34*s))
def mother(d, x, y):
    """Ibu berkerudung tampak samping menghadap kanan (arah motor)."""
    poly(d, [(x-58, y+6), (x-38, y-158), (x+48, y-158), (x+70, y+6)],
         (128, 84, 150, 255), 4)
    d.line([(x-20, y-140), (x-6, y-20)], fill=(104, 66, 126, 255), width=6)
    poly(d, [(x-52, y-150), (x-46, y-252), (x+6, y-284), (x+52, y-246), (x+56, y-150),
             (x+30, y-178), (x-28, y-178)], (150, 104, 172, 255), 4)
    d.ellipse([x-28, y-262, x+38, y-186], fill=(255, 222, 200, 255), outline=O, width=3)
    d.arc([x+8, y-238, x+32, y-220], 10, 170, fill=O, width=4)      # mata cemas
    d.line([(x+6, y-248), (x+32, y-240)], fill=O, width=5)          # alis
    d.arc([x+8, y-212, x+34, y-192], 200, 340, fill=(150, 60, 70, 255), width=4)
    d.ellipse([x+2, y-216, x+30, y-200], fill=(238, 120, 130, 130))
    # lengan ke setang + tangan menggenggam
    d.line([(x+38, y-138), (x+92, y-112), (x+132, y-104)], fill=(128, 84, 150, 255), width=32)
    d.ellipse([x+116, y-122, x+150, y-88], fill=(255, 222, 200, 255), outline=O, width=3)
    # kaki ke pijakan
    d.line([(x+22, y-6), (x+78, y+58)], fill=(90, 62, 110, 255), width=36)
    d.ellipse([x+62, y+50, x+116, y+76], fill=(52, 48, 66, 255), outline=O, width=3)
def motorbike(d, x, y=1060, wheel=0):
    for cx in (x, x+310):
        d.ellipse([cx-58, y-58, cx+58, y+58], fill=(38, 38, 50, 255), outline=O, width=5)
        for a in range(4):
            ang = wheel + a*math.pi/2
            d.line([(cx, y), (cx+math.cos(ang)*46, y+math.sin(ang)*46)],
                   fill=(170, 176, 194, 255), width=6)
        d.ellipse([cx-19, y-19, cx+19, y+19], fill=(205, 210, 224, 255), outline=O, width=3)
    poly(d, [(x+26, y-16), (x+98, y-132), (x+254, y-132), (x+298, y-26),
             (x+222, y-2), (x+92, y-2)], (178, 60, 70, 255), 5)
    d.line([(x, y), (x+112, y-120), (x+236, y-120), (x+310, y)], fill=(150, 48, 58, 255), width=18)
    d.line([(x+236, y-120), (x+272, y-214)], fill=O, width=12)
    d.line([(x+272, y-214), (x+234, y-232)], fill=O, width=10)
    rr(d, [x+60, y-164, x+242, y-120], 18, (52, 44, 60, 255), width=4)
    d.ellipse([x+286, y-202, x+328, y-160], fill=(255, 236, 160, 255), outline=O, width=4)
    d.ellipse([x+296, y-192, x+318, y-170], fill=(255, 252, 230, 255))
    beam = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(beam).polygon([(x+324, y-182), (x+580, y-118), (x+580, y-24)],
                                 fill=(255, 230, 150, 62))
    return beam.filter(ImageFilter.GaussianBlur(16))
def desk_persp(d, x, y, w, dep=70):
    poly(d, [(x, y), (x+w, y), (x+w-dep*.4, y-dep), (x+dep*.4, y-dep)],
         (204, 154, 102, 255), 4)
    d.rectangle([x+14, y, x+w-14, y+26], fill=(168, 118, 74, 255), outline=O, width=3)
    for lx in (x+26, x+w-46):
        d.rectangle([lx, y+26, lx+20, y+150], fill=(140, 100, 64, 255), outline=O, width=3)
    rr(d, [x+w/2-64, y-dep+12, x+w/2+64, y-dep+44], 6, (252, 250, 240, 255), width=3)
    for i in range(3):
        d.line([(x+w/2-46, y-dep+20+i*8), (x+w/2+46, y-dep+20+i*8)],
               fill=(150, 160, 190, 255), width=2)
def classroom(d, board="PELAJARAN PAGI", hh=5, mm=5):
    """Kelas perspektif satu titik: dinding samping, jendela, barisan meja."""
    poly(d, [(0, 0), (170, 120), (170, 760), (0, 980)], (232, 214, 188, 255), 0)
    poly(d, [(W, 0), (550, 120), (550, 760), (W, 980)], (224, 204, 176, 255), 0)
    d.rectangle([170, 120, 550, 760], fill=(242, 230, 206, 255), outline=O, width=4)
    poly(d, [(0, 980), (170, 760), (550, 760), (W, 980), (W, H), (0, H)],
         (178, 134, 94, 255), 0)
    for i in range(7):
        t = i/6
        d.line([lp((0, 980), (170, 760), t), lp((W, 980), (550, 760), t)],
               fill=(150, 110, 74, 255), width=3)
    for u in (0.12, 0.3, 0.5, 0.7, 0.88):
        d.line([lp((170, 760), (550, 760), u), lp((0, H), (W, H), u)],
               fill=(150, 110, 74, 255), width=3)
    # papan tulis di dinding jauh + jam + poster
    rr(d, [216, 196, 504, 452], 12, (44, 92, 76, 255), width=7)
    text(d, (360, 258), board, 27)
    for i, s in enumerate(["a + b = c", "Indonesia", "05.00 pagi"]):
        text(d, (360, 332 + i*48), s, 29, fill=(225, 240, 230, 255))
    clock(d, 500, 168, 42, hh, mm)
    rr(d, [196, 486, 272, 590], 8, (252, 244, 220, 255), width=3)
    text(d, (234, 522), "RAJIN", 22, fill=(178, 60, 70, 255))
    text(d, (234, 554), "PANGKAL", 20, fill=(46, 96, 140, 255))
    # jendela dinding kiri menyempit ke titik hilang, tirai + fajar
    for i in range(3):
        t0, t1 = i/3, i/3 + 0.24
        q = [lp((14, 210), (162, 250), t0), lp((14, 210), (162, 250), t1),
             lp((14, 620), (162, 640), t1), lp((14, 620), (162, 640), t0)]
        win(d, q, lit=True, curtain=(120, 160, 190, 255))
    # loker dinding kanan
    for i in range(3):
        t0, t1 = i/3, i/3 + 0.27
        q = [lp((706, 470), (558, 500), t0), lp((706, 470), (558, 500), t1),
             lp((706, 880), (558, 770), t1), lp((706, 880), (558, 770), t0)]
        poly(d, q, (110, 146, 178, 255), 3)
        c = lp(lp(q[0], q[1], .5), lp(q[3], q[2], .5), .5)
        d.ellipse([c[0]-6, c[1]-6, c[0]+6, c[1]+6], fill=(240, 220, 150, 255), outline=O, width=2)
def bubble(d, x, y, s, n=62):
    d.ellipse([x-56, y-56, x+56, y+56], fill=(255, 255, 255, 255), outline=O, width=5)
    d.polygon([(x-14, y+48), (x+10, y+48), (x-24, y+90)], fill=(255, 255, 255, 255), outline=O, width=4)
    text(d, (x, y), s, n, fill=(200, 70, 80, 255))
def flag(d, x, y, t, h=470):
    d.rectangle([x-6, y-h, x+6, y], fill=(120, 124, 140, 255), outline=O, width=3)
    d.ellipse([x-11, y-h-24, x+11, y-h-2], fill=(240, 200, 110, 255), outline=O, width=3)
    wv = [math.sin(t*5 + i*1.1)*9 for i in range(4)]
    pts_r = [(x+6, y-h+6), (x+64, y-h+14+wv[1]), (x+122, y-h+22+wv[2]), (x+122, y-h+66+wv[2]),
             (x+64, y-h+58+wv[1]), (x+6, y-h+52)]
    pts_w = [(x+6, y-h+52), (x+64, y-h+58+wv[1]), (x+122, y-h+66+wv[2]),
             (x+122, y-h+110+wv[2]), (x+64, y-h+102+wv[1]), (x+6, y-h+98)]
    poly(d, pts_r, (214, 60, 70, 255), 3)
    poly(d, pts_w, (252, 250, 244, 255), 3)

_cache = {}
def char(kind, t, expr='netral', pose='diam', flip=False):
    q = round((t % 2.4) * 12) / 12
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
def place(base, img, cx, feet, height, sh=True):
    if sh: shadow(base, cx, feet + 6, height*0.52)
    w = int(img.width * height / img.height)
    base.alpha_composite(img.resize((w, int(height)), Image.LANCZOS),
                         (int(cx - w/2), int(feet - height)))

def scene(idx, t, lt):
    """lt = detik lokal. Arah per adegan:
    0 jalan kanan hadap kanan ke gerbang | 1 close-up alarm | 2 close-up
    ngantuk | 3 jalan kanan ke papan angkot | 4 menunggu menatap kanan
    (arah angkot datang) | 5 motor kanan | 6 kelas menatap papan |
    7 close-up ngantuk di meja | 8 close-up terkejut | 9 wide bendera |
    10 orang tua protes | 11 jam bergeser | 12 wide matahari terbit |
    13 menyapa penonton (satu-satunya hadap penonton)."""
    if idx == 0:  # WIDE sekolah dua sisi, jalan kanan menuju gerbang
        im = sky((32, 38, 82), (104, 88, 124)); d = ImageDraw.Draw(im, 'RGBA')
        stars(d); moon(d, 92, 126, 38)
        building(d, 96, 400, 400, 520, 150, (238, 222, 196, 255), "SMA NEGERI")
        clock(d, 296, 330, 56, 5, 0)
        ground(d, 920, (66, 80, 76, 255)); road_flat(d, 1030, off=lt*300)
        fence(d, 1024, gap=(430, 610))
        tree(d, 664, 1010, .72)
        for i, (sx, sh_) in enumerate([(520, 300), (592, 330)]):
            shadow(im, sx, 1086, 130)
            student(d, sx, 1080, sh_, bob=abs(math.sin(t*7+i*2))*7)
        place(im, char('side', t, flip=True), 238, 1168, 392)
    elif idx == 1:  # CLOSE-UP kamar: weker 04.00 depan, karakter besar
        im = sky((54, 50, 94), (92, 76, 112)); d = ImageDraw.Draw(im, 'RGBA')
        wall(d, [(0, 0), (W, 0), (W, 940), (0, 940)], (104, 92, 128, 255), 12, 9)
        d.rectangle([0, 940, W, H], fill=(122, 90, 78, 255))
        for x in range(0, W, 96): d.line([(x, 940), (x-50, H)], fill=(102, 74, 64, 255), width=3)
        win(d, [(44, 96), (300, 96), (300, 440), (44, 440)], lit=False,
            curtain=(150, 110, 170, 255))
        stars(d, 120); moon(d, 226, 196, 30)
        # poster + rak buku kecil
        rr(d, [470, 110, 640, 300], 10, (252, 244, 220, 255), width=4)
        text(d, (555, 168), "SEMANGAT", 25, fill=(178, 60, 70, 255))
        text(d, (555, 214), "SEKOLAH!", 25, fill=(46, 96, 140, 255))
        d.rectangle([452, 470, 668, 492], fill=(110, 74, 50, 255), outline=O, width=3)
        for i, c in enumerate([(200, 90, 90), (90, 140, 190), (100, 170, 110), (230, 180, 80)]):
            d.rectangle([470+i*48, 392, 508+i*48, 470], fill=c+(255,), outline=O, width=3)
        # tempat tidur menyamping perspektif
        poly(d, [(24, 880), (430, 820), (520, 920), (60, 1010)], (96, 128, 188, 255), 4)
        rr(d, [36, 796, 238, 884], 30, (252, 248, 240, 255), width=5)
        d.rectangle([20, 720, 66, 1010], fill=(110, 74, 50, 255), outline=O, width=4)
        place(im, char('var', t, 'mengantuk'), 486, 1230, 820, sh=False)
        # weker besar latar depan kiri bergetar
        sh = math.sin(t * 40) * 5
        shadow(im, 196, 1136, 300)
        d.rectangle([86, 1010, 306, 1140], fill=(110, 74, 50, 255), outline=O, width=4)
        d.line([(86, 1075), (306, 1075)], fill=O, width=3)
        clock(d, 196+sh, 858, 138, 4, 0, face=(255, 244, 214, 255))
        d.ellipse([92+sh, 682, 176+sh, 766], fill=(220, 90, 90, 255), outline=O, width=5)
        d.ellipse([216+sh, 682, 300+sh, 766], fill=(220, 90, 90, 255), outline=O, width=5)
        for a in (-0.8, -0.3, 0.3, 0.8):
            d.arc([196+sh-196, 858-196, 196+sh+196, 858+196],
                  math.degrees(a)-22, math.degrees(a)+22, fill=(255, 220, 130, 255), width=8)
        text(d, (196, 1036), "04.00", 52, stroke=2)
    elif idx == 2:  # CLOSE-UP emosi ngantuk, jendela gelap, piring kosong
        im = sky((34, 40, 84), (86, 76, 114)); d = ImageDraw.Draw(im, 'RGBA')
        wall(d, [(0, 0), (W, 0), (W, 1000), (0, 1000)], (116, 100, 124, 255), 12, 9)
        d.rectangle([0, 1000, W, H], fill=(122, 90, 78, 255))
        win(d, [(430, 90), (680, 90), (680, 520), (430, 520)], lit=False)
        stars(d, 130); moon(d, 606, 190, 36)
        clock(d, 118, 170, 62, 4, 12)
        place(im, char('var', t, 'mengantuk'), 252, 1252, 880, sh=False)
        # meja + piring kosong latar depan kanan
        poly(d, [(392, 1080), (W, 1020), (W, H), (392, H)], (150, 104, 70, 255), 4)
        d.line([(392, 1080), (W, 1020)], fill=(196, 146, 96, 255), width=14)
        shadow(im, 566, 1128, 250)
        d.ellipse([446, 1052, 686, 1136], fill=(252, 250, 244, 255), outline=O, width=5)
        d.ellipse([486, 1070, 646, 1118], fill=(226, 230, 240, 255), outline=O, width=3)
        d.line([(470, 1010), (430, 1140)], fill=(190, 196, 210, 255), width=9)
        d.line([(664, 1000), (700, 1130)], fill=(190, 196, 210, 255), width=9)
    elif idx == 3:  # WIDE jalan perspektif, jalan kanan ke papan ANGKOT
        im = sky((36, 42, 88), (98, 84, 120)); d = ImageDraw.Draw(im, 'RGBA')
        stars(d); moon(d, 96, 128, 36)
        # rumah dua sisi menyempit ke titik hilang kanan
        building(d, -70, 470, 300, 430, 110, (206, 168, 146, 255), None, lit=True)
        building(d, 330, 560, 190, 340, 74, (196, 158, 140, 255), None, lit=False)
        tree(d, 586, 920, .55)
        ground(d, 900, (64, 78, 74, 255))
        road_persp(d, vx=560, vy=900, off=lt*1.15)
        im.alpha_composite(lamp(d, 118, 1100, 520)); d = ImageDraw.Draw(im, 'RGBA')
        lamp(d, 118, 1100, 520)
        sign_board(d, 512, 640, 186, ["ANGKOT"], n=34)
        place(im, char('side', t, flip=True), 268, 1196, 470)
    elif idx == 4:  # MEDIUM menunggu, menatap kanan arah angkot datang
        im = sky((38, 44, 90), (110, 92, 126)); d = ImageDraw.Draw(im, 'RGBA')
        stars(d, 140); moon(d, 622, 132, 38)
        building(d, -90, 500, 280, 420, 100, (200, 162, 142, 255), None, lit=False)
        tree(d, 300, 930, .62)
        ground(d, 920, (66, 80, 76, 255))
        road_persp(d, vx=600, vy=920, off=0)
        im.alpha_composite(lamp(d, 648, 1080, 500, flip=-1)); d = ImageDraw.Draw(im, 'RGBA')
        lamp(d, 648, 1080, 500, flip=-1)
        sign_board(d, 500, 660, 176, ["ANGKOT"], n=32)
        # gelisah kecil: geser berat badan, menengok ke kanan
        sway = math.sin(t*1.7)*7
        place(im, char('side', t, flip=True), 232+sway, 1190, 560)
        # jam kecil menunjukkan waktu berlalu 04.20 -> 04.40
        clock(d, 128, 300, 74, 4, 20 + min(20, lt*4))
        label = "5 menit" if lt < 2.4 else "10 menit"
        rr(d, [66, 404, 232, 466], 16, (255, 255, 255, 235), width=4)
        text(d, (149, 435), label, 34, fill=O)
    elif idx == 5:  # MEDIUM-WIDE motor ke kanan, rumah parallax ke kiri
        im = sky((36, 42, 88), (104, 88, 122)); d = ImageDraw.Draw(im, 'RGBA')
        stars(d, 120); moon(d, 96, 126, 36)
        off = (lt * 300) % 780
        for bx in (-off, 780-off):
            building(d, bx+30, 540, 250, 400, 92, (196, 158, 140, 255), None, lit=False)
            tree(d, bx+470, 940, .66)
            # kabel listrik ikut bergerak
            d.line([(bx-40, 430), (bx+360, 486), (bx+780, 430)], fill=(30, 30, 44, 200), width=4)
        ground(d, 940, (64, 78, 74, 255)); road_flat(d, 1006, off=lt*300)
        shadow(im, 352, 1132, 470)
        beam = motorbike(d, 168, 1072, wheel=t*9)
        im.alpha_composite(beam); d = ImageDraw.Draw(im, 'RGBA')
        motorbike(d, 168, 1072, wheel=t*9)
        place(im, char('sit', t), 212, 1046, 386, sh=False)
        mother(d, 330, 952)
    elif idx == 6:  # MEDIUM kelas perspektif, menatap papan, siswa lain
        im = Image.new('RGBA', (W, H), (240, 228, 204, 255)); d = ImageDraw.Draw(im, 'RGBA')
        classroom(d)
        for i, (sx, sy, sh_) in enumerate([(196, 1010, 300), (300, 950, 258)]):
            shadow(im, sx, sy+8, 150)
            student(d, sx, sy, sh_, flip=True, bob=0)
            desk_persp(d, sx-96, sy-96, 200, 46)
        place(im, char('sit', t, flip=True), 512, 1178, 540)
        desk_persp(d, 330, 1086, 330, 84)
    elif idx == 7:  # CLOSE-UP ngantuk di meja, gelembung bantal
        im = Image.new('RGBA', (W, H), (240, 228, 204, 255)); d = ImageDraw.Draw(im, 'RGBA')
        classroom(d, board="PELAJARAN", mm=9)
        place(im, char('var', t, 'mengantuk', 'duduk'), 300, 1210, 800, sh=False)
        desk_persp(d, 120, 1096, 470, 110)
        for (x, y, r) in [(470, 650, 16), (508, 596, 26), (566, 522, 62)]:
            d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 255, 255, 245), outline=O, width=4)
        rr(d, [508, 486, 624, 558], 34, (252, 248, 240, 255), width=5)
        d.line([(528, 522), (604, 522)], fill=(210, 200, 190, 255), width=4)
        text(d, (586, 630), "Z z z", 36, fill=(90, 110, 180, 255), stroke=1)
    elif idx == 8:  # CLOSE-UP terkejut di gerbang fajar
        im = sky((54, 58, 106), (150, 110, 128)); d = ImageDraw.Draw(im, 'RGBA')
        stars(d, 80)
        building(d, 150, 360, 420, 560, 150, (238, 222, 196, 255), "SMA NEGERI", lit=True)
        ground(d, 920, (70, 84, 78, 255)); road_flat(d, 1060)
        fence(d, 1040, gap=(250, 470))
        place(im, char('var', t, 'terkejut'), 272, 1256, 840, sh=False)
        bubble(d, 560, 330 + math.sin(t*3)*8, "?")
    elif idx == 9:  # WIDE bendera berkibar + spanduk + barisan siswa
        im = sky((72, 78, 130), (196, 134, 122)); d = ImageDraw.Draw(im, 'RGBA')
        building(d, 190, 420, 380, 500, 140, (238, 222, 196, 255), "SMA NEGERI", lit=False)
        ground(d, 920, (76, 96, 80, 255)); road_flat(d, 1080)
        flag(d, 116, 1010, t, 560)
        rr(d, [250, 624, 692, 710], 16, (252, 248, 235, 255), width=5)
        text(d, (471, 668), "DISIPLIN • UNGGULAN", 31, fill=(46, 96, 140, 255))
        for i, sx in enumerate([330, 430, 530, 622]):
            shadow(im, sx, 1086, 120)
            student(d, sx, 1080, 300, bob=abs(math.sin(t*6+i*1.6))*6)
        place(im, char('var', t, 'senang', 'lambai'), 168, 1170, 470)
    elif idx == 10:  # MEDIUM orang tua protes di gedung Ombudsman dua sisi
        im = sky((98, 112, 162), (224, 174, 142)); d = ImageDraw.Draw(im, 'RGBA')
        building(d, 110, 380, 410, 540, 150, (226, 232, 240, 255), "OMBUDSMAN",
                 lit=False, signbg=(46, 96, 140, 255))
        ground(d, 920, (80, 98, 84, 255)); road_flat(d, 1090)
        tree(d, 664, 1000, .7)
        shadow(im, 150, 1146, 210); shadow(im, 586, 1146, 210)
        adult(d, 150, 1140, 500, female=True, cloth=(170, 90, 110, 255),
              bob=abs(math.sin(t*4))*13, sign=["TERLALU", "PAGI!"])
        adult(d, 586, 1140, 520, female=False, cloth=(90, 130, 170, 255),
              bob=abs(math.sin(t*4+2))*13, sign=["KAJI", "ULANG!"])
        place(im, char('var', t, 'netral'), 368, 1180, 470)
    elif idx == 11:  # MEDIUM jam besar bergeser 05.00 -> 05.30
        im = sky((112, 132, 182), (250, 198, 150)); d = ImageDraw.Draw(im, 'RGBA')
        d.ellipse([540, 84, 672, 216], fill=(255, 214, 110, 255), outline=O, width=5)
        building(d, 210, 460, 360, 470, 130, (238, 222, 196, 255), None, lit=False)
        ground(d, 930, (80, 100, 84, 255)); road_flat(d, 1090)
        p = min(1, max(0, (lt - .8) / 2.2))
        shadow(im, 452, 806, 330)
        clock(d, 452, 560, 168, 5, p*30, face=(255, 248, 230, 255))
        rr(d, [340, 756, 564, 842], 18, (255, 255, 255, 242), width=5)
        text(d, (452, 800), "05.00" if p < .5 else "05.30", 58, fill=O)
        place(im, char('side', t, flip=True), 196, 1180, 500)
    elif idx == 12:  # WIDE matahari terbit, aturan dihentikan
        im = sky((132, 172, 222), (255, 216, 162)); d = ImageDraw.Draw(im, 'RGBA')
        d.ellipse([64, 74, 228, 238], fill=(255, 220, 120, 255), outline=O, width=5)
        for a in range(8):
            ang = a * math.pi/4 + t*.15
            d.line([(146+math.cos(ang)*98, 156+math.sin(ang)*98),
                    (146+math.cos(ang)*130, 156+math.sin(ang)*130)],
                   fill=(255, 190, 80, 255), width=8)
        building(d, 190, 420, 380, 500, 140, (240, 226, 202, 255), "SMA NEGERI", lit=False)
        ground(d, 920, (84, 106, 86, 255)); road_flat(d, 1080)
        flag(d, 660, 1010, t, 500)
        rr(d, [238, 624, 668, 710], 16, (70, 150, 100, 255), width=5)
        text(d, (453, 668), "ATURAN DIHENTIKAN", 33)
        for i, sx in enumerate([360, 466, 566]):
            shadow(im, sx, 1086, 120)
            student(d, sx, 1080, 302, bob=abs(math.sin(t*6+i*1.7))*7)
        place(im, char('var', t, 'senang', 'lambai'), 160, 1174, 486)
    else:  # MEDIUM penutup menyapa penonton, dua pilihan
        im = sky((122, 162, 216), (255, 208, 160)); d = ImageDraw.Draw(im, 'RGBA')
        d.ellipse([512, 84, 646, 218], fill=(255, 220, 120, 255), outline=O, width=5)
        building(d, 150, 440, 380, 490, 140, (240, 226, 202, 255), "SMA NEGERI", lit=False)
        ground(d, 930, (84, 106, 86, 255)); road_flat(d, 1090)
        rr(d, [16, 560, 252, 690], 20, (255, 255, 255, 240), width=5)
        text(d, (134, 604), "LEBIH", 36, fill=O)
        text(d, (134, 650), "PINTAR?", 40, fill=(46, 130, 90, 255))
        rr(d, [468, 560, 704, 690], 20, (255, 255, 255, 240), width=5)
        text(d, (586, 604), "CUMA LEBIH", 30, fill=O)
        text(d, (586, 650), "NGANTUK?", 38, fill=(170, 80, 90, 255))
        place(im, char('var', t, 'netral'), 360, 1196, 600)
        bubble(d, 360, 330 + math.sin(t*3)*8, "?")
    return im

def subtitle(im, t):
    """Subtitle putih tebal bergaris tepi gelap di atas gambar."""
    d = ImageDraw.Draw(im, 'RGBA')
    word = ""
    for start, sent, times in ADEGAN:
        for w, wt in zip(sent.split(), times):
            if t >= wt: word = w
    if word:
        w = word.strip('.,:')
        n = 62 if len(w) <= 9 else 50
        text(d, (360, 1186), w, n, stroke=7)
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
