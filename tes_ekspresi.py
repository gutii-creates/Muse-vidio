# Lembar tes 8 frame: berbagai tempat, ekspresi, kegiatan.
# Karakter dari karakter.py (girl_var, varian girl asli). Hanya PNG frame,
# bukan video. Letak kamera divariasikan per adegan:
# close-up ekspresi, medium kegiatan, wide tempat, low angle main salju.
import math, random, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import numpy as np
from karakter import W, H, S, O, layer, k, smooth, grad, shape, rect, ell, girl_var, girl_sit

random.seed(11)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
OUT = os.environ.get('TES_OUT', '.')

def pohon_salju(L, x, y, s=1.0):
    rect(L, x-10*s, y, 20*s, 120*s, (110, 76, 52), (80, 52, 36))
    for i, (w, yy) in enumerate([(150, 0), (118, -78), (82, -148)]):
        shape(L, [(x-w*s, y+yy*s), (x, y+(yy-105)*s), (x+w*s, y+yy*s)],
              (58, 128, 88), (34, 92, 66), 2, False)
        shape(L, [(x-w*0.62*s, y+(yy-52)*s), (x, y+(yy-105)*s), (x+w*0.62*s, y+(yy-52)*s)],
              (246, 248, 255), (205, 215, 240), 0, False)

def rumah_kecil(L, x, y, w, h, c1, c2):
    rect(L, x, y, w, h, c1, c2)
    shape(L, [(x-18, y), (x+w/2, y-95), (x+w+18, y)], (246, 248, 255), (195, 205, 235), 2, False)
    for wx in (x+28, x+w-76):
        rect(L, wx, y+52, 48, 64, (255, 226, 150), (240, 160, 90))
    rect(L, x+w/2-27, y+h-118, 54, 118, (110, 76, 52), (80, 52, 36))

def tanah_salju(L, y=880):
    rect(L, -10, y, 740, 1280-y+10, (234, 238, 252), (168, 178, 214), 0)
    for _ in range(46):
        x, yy = random.randint(0, 720), random.randint(y+24, 1260)
        ImageDraw.Draw(L).ellipse([x*S, yy*S, (x+random.randint(24, 76))*S, (yy+7)*S],
                                  fill=(202, 212, 240, 255))

def jendela(L, x, y, w, h):
    rect(L, x-12, y-12, w+24, h+24, (120, 82, 58), (84, 54, 40))
    rect(L, x, y, w, h, (150, 180, 225), (245, 205, 180), 0)
    shape(L, [(x, y+h-64), (x+w*0.45, y+h-112), (x+w, y+h-56), (x+w, y+h), (x, y+h)],
          (245, 246, 255), (195, 205, 235), 0)
    d = ImageDraw.Draw(L)
    for _ in range(36):
        fx, fy, r = x+random.random()*w, y+random.random()*h, random.uniform(2, 5)
        d.ellipse([(fx-r)*S, (fy-r)*S, (fx+r)*S, (fy+r)*S], fill=(255, 255, 255, 220))
    rect(L, x+w/2-6, y, 12, h, (120, 82, 58), (84, 54, 40), 0)
    rect(L, x-18, y+h+8, w+36, 16, (240, 244, 255), (200, 205, 235))

# ---------- latar ----------
def bg_taman():
    bg = grad(W*S, H*S, (140, 185, 235), (252, 214, 178))
    shape(bg, ell(612, 168, 62, 62), (255, 226, 140), (245, 185, 90))
    pohon_salju(bg, 92, 700, 1.25); pohon_salju(bg, 648, 660, 1.05); pohon_salju(bg, 540, 760, 0.8)
    tanah_salju(bg, 850)
    # bangku taman kanan
    for by in (918, 956):
        rect(bg, 468, by, 238, 20, (150, 96, 60), (104, 62, 38))
    rect(bg, 492, 976, 18, 96, (90, 100, 130), (55, 60, 88))
    rect(bg, 664, 976, 18, 96, (90, 100, 130), (55, 60, 88))
    shape(bg, ell(120, 1010, 86, 54), (246, 248, 255), (200, 212, 240))
    shape(bg, ell(120, 958, 52, 40), (246, 248, 255), (200, 212, 240))
    return bg

def bg_gerbang():
    bg = grad(W*S, H*S, (126, 168, 226), (250, 208, 174))
    rect(bg, 60, 300, 600, 560, (238, 214, 188), (206, 172, 150))
    shape(bg, [(30, 306), (360, 176), (690, 306)], (176, 92, 88), (140, 64, 70), 2, False)
    shape(bg, [(30, 306), (360, 176), (690, 306), (640, 306), (360, 214), (80, 306)],
          (246, 248, 255), (205, 215, 240), 2, False)
    for wx in (110, 250, 420, 540):
        rect(bg, wx, 380, 64, 88, (255, 226, 150), (240, 160, 90))
    # papan nama sekolah
    rect(bg, 196, 520, 328, 74, (70, 120, 96), (44, 92, 70))
    ImageDraw.Draw(bg).text((360*S, 558*S), 'SEKOLAH', anchor='mm', fill='white',
                            font=ImageFont.truetype(FONT, 44*S))
    tanah_salju(bg, 900)
    # pagar dan tiang gerbang
    for gx in (36, 636):
        rect(bg, gx, 640, 48, 330, (196, 120, 104), (156, 88, 76))
        shape(bg, ell(gx+24, 624, 40, 30), (246, 248, 255), (205, 215, 240))
    d = ImageDraw.Draw(bg)
    for fx in range(96, 640, 44):
        if 250 < fx < 470:
            continue
        d.line(k([(fx, 730), (fx, 940)]), fill=(70, 84, 110, 255), width=7*S)
    d.line(k([(84, 790), (636, 790)]), fill=(70, 84, 110, 255), width=7*S)
    return bg

def bg_kamar():
    bg = grad(W*S, H*S, (250, 224, 196), (236, 186, 152))
    rect(bg, -10, 920, 740, 370, (182, 126, 84), (134, 88, 56), 0)
    jendela(bg, 452, 150, 208, 340)
    rect(bg, 442, 132, 44, 380, (150, 170, 220), (104, 128, 186))
    rect(bg, 632, 132, 44, 380, (150, 170, 220), (104, 128, 186))
    # tempat tidur kiri
    rect(bg, -8, 760, 330, 190, (120, 82, 58), (84, 54, 40))
    rect(bg, -8, 700, 330, 86, (150, 180, 226), (110, 142, 196))
    shape(bg, [(2, 786), (322, 786), (322, 950), (2, 950)], (196, 110, 140), (156, 76, 110), 2, False)
    shape(bg, ell(92, 722, 82, 36), (255, 250, 240), (232, 222, 205))
    # jam dinding dan poster bintang
    shape(bg, ell(150, 300, 74, 74), (255, 250, 240), (228, 218, 200))
    d = ImageDraw.Draw(bg)
    d.line(k([(150, 300), (150, 252)]), fill=O, width=6*S)
    d.line(k([(150, 300), (186, 318)]), fill=O, width=6*S)
    rect(bg, 268, 196, 120, 150, (70, 84, 140), (44, 56, 104))
    shape(bg, ell(328, 258, 30, 30), (255, 226, 140), (245, 185, 90), 0)
    # lampu meja kanan bawah
    rect(bg, 596, 900, 104, 18, (150, 96, 60), (104, 62, 38))
    rect(bg, 612, 918, 16, 130, (120, 76, 48), (84, 50, 32))
    rect(bg, 668, 918, 16, 130, (120, 76, 48), (84, 50, 32))
    d.line(k([(648, 900), (648, 822)]), fill=O, width=6*S)
    shape(bg, [(600, 828), (648, 764), (696, 828)], (240, 178, 60), (190, 112, 32))
    shape(bg, ell(648, 836, 24, 16), (255, 232, 160), (245, 190, 100))
    shape(bg, ell(360, 1120, 300, 50), (150, 170, 220), (110, 132, 190), 2)
    return bg

def bg_perpus():
    bg = grad(W*S, H*S, (246, 222, 190), (228, 188, 152))
    rect(bg, -10, 940, 740, 350, (176, 118, 78), (128, 80, 52), 0)
    warna = [(196, 84, 92), (70, 130, 170), (70, 150, 100), (240, 178, 60), (150, 110, 190), (220, 130, 80)]
    for rak_x in (18, 516):
        rect(bg, rak_x, 150, 188, 760, (130, 88, 56), (96, 60, 38))
        for tingkat in range(4):
            y = 196 + tingkat*188
            bx = rak_x + 16
            while bx < rak_x + 158:
                bw = random.randint(20, 34)
                rect(bg, bx, y, bw, 128, warna[random.randrange(len(warna))], (60, 44, 52), 1)
                bx += bw + 5
            rect(bg, rak_x+8, y+132, 172, 14, (104, 68, 42), (76, 48, 30), 0)
    jendela(bg, 272, 140, 176, 280)
    shape(bg, ell(360, 1130, 290, 48), (176, 96, 96), (138, 68, 72), 2)
    return bg

def bg_jalan():
    bg = grad(W*S, H*S, (116, 150, 205), (238, 196, 176))
    rumah_kecil(bg, -40, 470, 250, 430, (196, 130, 120), (160, 96, 96))
    rumah_kecil(bg, 512, 430, 250, 470, (150, 170, 205), (112, 134, 178))
    pohon_salju(bg, 268, 760, 0.85)
    tanah_salju(bg, 880)
    # jalan dan jejak kaki
    shape(bg, [(180, 1280), (330, 900), (470, 900), (640, 1280)], (196, 204, 230), (160, 172, 206), 0, False)
    d = ImageDraw.Draw(bg)
    for i in range(6):
        fx, fy = 330+i*36, 1220-i*52
        d.ellipse([(fx-16)*S, (fy-7)*S, (fx+16)*S, (fy+7)*S], fill=(170, 182, 218, 255))
        d.ellipse([(fx+34)*S, (fy-34)*S, (fx+66)*S, (fy-20)*S], fill=(170, 182, 218, 255))
    # lampu jalan
    rect(bg, 96, 560, 12, 360, (70, 80, 104), (44, 52, 76), 2, False)
    shape(bg, ell(102, 536, 34, 40), (255, 232, 160), (245, 190, 100))
    shape(bg, [(62, 512), (102, 478), (142, 512)], (70, 80, 104), (44, 52, 76), 2, False)
    return bg

def bg_kafe():
    bg = grad(W*S, H*S, (252, 226, 196), (240, 190, 152))
    rect(bg, -10, 930, 740, 360, (182, 126, 84), (134, 88, 56), 0)
    jendela(bg, 58, 170, 210, 330)
    # papan menu
    rect(bg, 452, 180, 214, 270, (64, 74, 70), (42, 52, 50))
    d = ImageDraw.Draw(bg)
    d.text((559*S, 224*S), 'MENU', anchor='mm', fill=(255, 232, 170),
           font=ImageFont.truetype(FONT, 40*S))
    for i in range(4):
        d.line(k([(486, 286+i*42), (632, 286+i*42)]), fill=(240, 240, 230, 220), width=5*S)
    # lampu gantung
    for lx in (180, 540):
        d.line(k([(lx, 0), (lx, 92)]), fill=O, width=4*S)
        shape(bg, [(lx-52, 146), (lx, 90), (lx+52, 146)], (196, 84, 92), (140, 52, 66))
        shape(bg, ell(lx, 154, 24, 16), (255, 232, 160), (245, 190, 100))
    # etalase kue kanan
    rect(bg, 520, 760, 196, 190, (150, 96, 60), (104, 62, 38))
    rect(bg, 534, 716, 168, 52, (214, 232, 246), (176, 202, 230))
    for cx in (566, 618, 668):
        shape(bg, ell(cx, 742, 24, 16), (250, 214, 150), (230, 175, 105))
    return bg

def bg_halaman():
    bg = grad(W*S, H*S, (132, 178, 232), (250, 212, 176))
    rumah_kecil(bg, 430, 380, 300, 470, (238, 206, 172), (206, 168, 136))
    pohon_salju(bg, 96, 720, 1.15)
    tanah_salju(bg, 830)
    # manusia salju kiri
    shape(bg, ell(128, 1006, 92, 72), (248, 250, 255), (205, 215, 240))
    shape(bg, ell(128, 908, 62, 56), (248, 250, 255), (205, 215, 240))
    shape(bg, ell(128, 828, 44, 42), (248, 250, 255), (205, 215, 240))
    d = ImageDraw.Draw(bg)
    for ex in (112, 144):
        d.ellipse([(ex-6)*S, 814*S, (ex+6)*S, 826*S], fill=O)
    shape(bg, [(128, 832), (176, 842), (128, 850)], (240, 140, 60), (210, 104, 36), 2, False)
    d.line(k([(76, 900), (18, 838)]), fill=(110, 76, 52, 255), width=8*S)
    d.line(k([(180, 900), (240, 846)]), fill=(110, 76, 52, 255), width=8*S)
    rect(bg, 92, 856, 72, 20, (196, 84, 92), (140, 52, 66), 1)
    # tumpukan bola salju kanan bawah
    for cx, cy, r in [(596, 1052, 44), (664, 1064, 36), (628, 1008, 34)]:
        shape(bg, ell(cx, cy, r, r*0.82), (248, 250, 255), (205, 215, 240))
    return bg

def bg_halte():
    bg = grad(W*S, H*S, (120, 160, 220), (250, 205, 170))
    for x, y, w, h in [(-30, 420, 250, 500), (250, 500, 230, 420), (500, 380, 260, 540)]:
        rect(bg, x, y, w, h, (165, 105, 105), (120, 76, 88))
        shape(bg, [(x-20, y), (x+w/2, y-110), (x+w+20, y)], (245, 246, 255), (190, 196, 230), 2, False)
        for i in range(3):
            for j in range(3):
                wx, wy = x+25+i*75, y+40+j*110
                if wx < x+w-50:
                    rect(bg, wx, wy, 48, 66, (255, 226, 150), (240, 160, 90))
    bg = bg.filter(ImageFilter.GaussianBlur(5*S))
    tanah_salju(bg, 880)
    rect(bg, 598, 520, 16, 470, (110, 116, 140), (60, 62, 88), 2, False)
    shape(bg, ell(606, 510, 62, 62), (255, 214, 90), (226, 150, 50))
    ImageDraw.Draw(bg).text((606*S, 510*S), 'BUS', anchor='mm', fill=O,
                            font=ImageFont.truetype(FONT, 34*S))
    return bg

# ---------- properti di depan karakter ----------
def prop_buku(L, dx):
    x = 330 + dx
    shape(L, [(x-118, 700), (x, 668), (x, 812), (x-118, 844)], (255, 250, 238), (232, 222, 200), 3, False)
    shape(L, [(x+118, 700), (x, 668), (x, 812), (x+118, 844)], (255, 246, 226), (226, 214, 190), 3, False)
    shape(L, [(x-132, 692), (x-118, 700), (x-118, 844), (x-132, 852)], (196, 84, 92), (140, 52, 66), 2, False)
    shape(L, [(x+132, 692), (x+118, 700), (x+118, 844), (x+132, 852)], (196, 84, 92), (140, 52, 66), 2, False)
    d = ImageDraw.Draw(L)
    for i in range(4):
        d.line(k([(x-96, 722+i*28), (x-18, 706+i*28)]), fill=(120, 110, 120, 255), width=4*S)
        d.line(k([(x+18, 706+i*28), (x+96, 722+i*28)]), fill=(120, 110, 120, 255), width=4*S)
    for sgn in (-1, 1):
        shape(L, ell(x+sgn*104, 818, 29, 25), (86, 110, 190), (48, 62, 130))

def prop_payung(L, dx):
    x = 330 + dx
    d = ImageDraw.Draw(L)
    d.line(k([(x+118, 522), (x+104, 252)]), fill=O, width=8*S)
    d.arc([(x+84)*S, 500*S, (x+126)*S, 552*S], 0, 180, fill=O, width=8*S)
    shape(L, ell(x+118, 502, 29, 25), (86, 110, 190), (48, 62, 130))
    # kubah payung merah di atas kepala
    pts = [(x-238, 300)]
    for a in np.linspace(math.pi, 0, 25):
        pts.append((x+104+342*math.cos(a), 300-168*math.sin(a)))
    pts.append((x+446, 300))
    for i in range(6):
        cx = x-238 + i*137
        pts.append((cx+68, 268))
        pts.append((cx+137, 300))
    shape(L, pts, (216, 84, 96), (160, 52, 70))
    d = ImageDraw.Draw(L)
    for i in range(1, 5):
        d.line(k([(x+104, 140), (x-238+i*137, 300)]), fill=(140, 44, 58, 255), width=4*S)
    shape(L, ell(x+104, 128, 14, 22), (255, 214, 90), (226, 150, 50), 2)
    for _ in range(26):
        fx, fy = x-210+random.random()*620, 150+random.random()*130
        d.ellipse([(fx-5)*S, (fy-5)*S, (fx+5)*S, (fy+5)*S], fill=(255, 255, 255, 200))

def prop_meja_cangkir(L, dx):
    x = 330 + dx
    # meja di depan, cangkir hangat di tengah
    rect(L, x-216, 884, 432, 30, (150, 96, 60), (104, 62, 38))
    rect(L, x-190, 914, 24, 168, (120, 76, 48), (84, 50, 32))
    rect(L, x+166, 914, 24, 168, (120, 76, 48), (84, 50, 32))
    shape(L, ell(x, 892, 76, 18), (255, 255, 255), (215, 220, 235))
    rect(L, x-52, 800, 104, 84, (196, 84, 92), (140, 52, 66))
    shape(L, ell(x, 802, 52, 15), (150, 96, 60), (110, 66, 40), 2)
    d = ImageDraw.Draw(L)
    d.arc([(x+48)*S, 816*S, (x+104)*S, 872*S], -75, 75, fill=O, width=8*S)
    for sx in (x-24, x+2, x+28):
        d.line(k(smooth([(sx, 776), (sx-10, 740), (sx+8, 706), (sx-4, 672)])),
               fill=(255, 255, 255, 215), width=6*S)
    # kue kecil di piring samping
    shape(L, ell(x-140, 884, 46, 13), (255, 255, 255), (215, 220, 235))
    shape(L, [(x-172, 884), (x-140, 838), (x-108, 884)], (250, 214, 150), (230, 175, 105), 2, False)

def prop_bola(L, dx):
    x = 330 + dx
    shape(L, ell(x, 756, 58, 52), (250, 252, 255), (208, 218, 242))
    d = ImageDraw.Draw(L)
    for fx, fy in [(x-26, 736), (x+14, 724), (x+30, 758), (x-8, 776)]:
        d.ellipse([(fx-6)*S, (fy-6)*S, (fx+6)*S, (fy+6)*S], fill=(255, 255, 255, 255))
    for sgn in (-1, 1):
        shape(L, ell(x+sgn*60, 792, 29, 25), (86, 110, 190), (48, 62, 130))

# ---------- komposisi + kamera ----------
def selesai(bg, expr, pose, label, dx=0, crop=None, salju=False, prop=None, t=1.2):
    im = bg.copy()
    g = girl_var(t, expr, pose)
    if dx:
        geser = layer()
        geser.alpha_composite(g, (int(dx*S), 0))
        g = geser
    im.alpha_composite(g)
    if prop:
        prop(im, dx)
    im = im.convert('RGB').resize((W, H), Image.LANCZOS)
    if crop:  # (x0, y0, lebar) dengan rasio 720:1280
        x0, y0, cw = crop
        ch = int(cw * H / W)
        im = im.crop((x0, y0, x0+cw, y0+ch)).resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im, 'RGBA')
    if salju:
        for _ in range(120):
            x, y, r = random.random()*720, random.random()*1280, random.uniform(2, 6)
            d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 255, 255, int(80+r*22)))
    grain = Image.fromarray(np.random.normal(128, 9, (H, W)).clip(0, 255).astype(np.uint8)).convert('RGB')
    im = ImageChops.overlay(im, grain)
    # label kecil di bawah, tidak menutupi karakter
    d = ImageDraw.Draw(im, 'RGBA')
    font = ImageFont.truetype(FONT, 34)
    tw = d.textlength(label, font=font)
    d.rounded_rectangle([(360-tw/2-22, 1196), (360+tw/2+22, 1256)], 26, fill=(30, 24, 38, 190))
    d.text((360, 1227), label, font=font, fill='white', anchor='mm')
    return im


def selesai_duduk():
    im = bg_kafe()
    # kursi di belakang karakter: sandaran, dudukan, kaki kursi
    shape(im, [(150, 690), (216, 682), (222, 920), (158, 928)], (138, 94, 64), (100, 66, 46), 3, False)
    shape(im, [(150, 916), (452, 906), (458, 944), (158, 954)], (156, 108, 74), (110, 74, 50), 3, False)
    d = ImageDraw.Draw(im)
    d.line(k([(186, 950), (178, 1136)]), fill=(102, 68, 46, 255), width=12*S)
    d.line(k([(428, 942), (436, 1128)]), fill=(102, 68, 46, 255), width=12*S)
    im.alpha_composite(girl_sit(1.2, 292))
    # meja di kanan, tidak menutupi kaki: kaki meja jauh di kanan
    shape(im, [(478, 836), (712, 822), (720, 868), (492, 884)], (172, 118, 80), (122, 80, 54), 3, False)
    d = ImageDraw.Draw(im)
    d.line(k([(676, 866), (684, 1132)]), fill=(102, 68, 46, 255), width=12*S)
    # cangkir di meja, dipegang tangan kanan karakter (tangan di 536,850)
    rect(im, 500, 786, 62, 52, (196, 84, 92), (140, 52, 66), 3)
    shape(im, ell(531, 788, 31, 10), (150, 96, 60), (110, 66, 40), 2)
    d.arc([556*S, 798*S, 600*S, 836*S], -75, 75, fill=O, width=7*S)
    shape(im, ell(536, 850, 28, 23), (86, 110, 190), (48, 62, 130))
    for sx in (516, 540):
        d.line(k(smooth([(sx, 766), (sx-8, 734), (sx+6, 704)])), fill=(255, 255, 255, 215), width=6*S)
    # piring roti di meja
    shape(im, ell(636, 840, 52, 15), (255, 255, 255), (215, 220, 235), 2)
    shape(im, ell(636, 830, 38, 20), (234, 182, 112), (194, 134, 74), 2)
    im = im.convert('RGB').resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im, 'RGBA')
    font = ImageFont.truetype(FONT, 34)
    label = '6. Minum hangat - kafe'
    tw = d.textlength(label, font=font)
    d.rounded_rectangle([(360-tw/2-22, 1196), (360+tw/2+22, 1256)], 26, fill=(30, 24, 38, 190))
    d.text((360, 1227), label, font=font, fill='white', anchor='mm')
    return im

# kamera: close-up wajah (crop 430), medium (crop 580), wide (penuh),
# low angle main salju (crop bawah, karakter besar dari bawah)
ADEGAN = [
    ('tes-1-senang-taman.png',      lambda: selesai(bg_taman(), 'senang', 'lambai',
        '1. Senang - taman', dx=-120, crop=(8, 60, 470), salju=True)),
    ('tes-2-terkejut-sekolah.png',  lambda: selesai(bg_gerbang(), 'terkejut', 'diam',
        '2. Terkejut - gerbang sekolah', dx=110, crop=(190, 30, 520), salju=True)),
    ('tes-3-mengantuk-kamar.png',   lambda: selesai(bg_kamar(), 'mengantuk', 'diam',
        '3. Mengantuk - kamar pagi', dx=-40, crop=(90, 70, 500))),
    ('tes-4-membaca-perpus.png',    lambda: selesai(bg_perpus(), 'netral', 'baca',
        '4. Membaca - perpustakaan', dx=40, crop=(104, 150, 580), prop=prop_buku)),
    ('tes-5-payung-jalan.png',      lambda: selesai(bg_jalan(), 'netral', 'payung',
        '5. Berpayung - jalan salju', dx=-150, salju=True, prop=prop_payung)),
    ('tes-6-minum-kafe.png',        selesai_duduk),
    ('tes-7-bola-salju.png',        lambda: selesai(bg_halaman(), 'senang', 'bola',
        '7. Bermain bola salju', dx=90, crop=(140, 240, 560), salju=True, prop=prop_bola)),
    ('tes-8-sedih-halte.png',       lambda: selesai(bg_halte(), 'sedih', 'diam',
        '8. Sedih asli - halte', salju=True)),
]

if __name__ == '__main__':
    frames = []
    for nama, buat in ADEGAN:
        im = buat()
        im.save(os.path.join(OUT, nama))
        frames.append(im)
        print(nama)
    # contact sheet grid 2 kolom x 4 baris
    cw, ch = 360, 640
    sheet = Image.new('RGB', (cw*2, ch*4), (24, 20, 32))
    for i, im in enumerate(frames):
        sheet.paste(im.resize((cw, ch), Image.LANCZOS), ((i % 2)*cw, (i//2)*ch))
    sheet.save(os.path.join(OUT, 'tes-semua.png'))
    print('tes-semua.png')
