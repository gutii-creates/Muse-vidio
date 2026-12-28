# Frame pratinjau 3 adegan baru: rumah pagi, halte, ruang kelas.
# Karakter dan helper gambar diimpor dari karakter.py (salinan apa adanya
# dari file asli), jadi gadisnya sama persis. Ini hanya membuat PNG frame,
# bukan video.
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import numpy as np
from karakter import W, H, S, O, layer, k, smooth, grad, shape, rect, ell, girl

random.seed(7)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def selesai(bg, teks, salju=False):
    im = bg.copy()
    im.alpha_composite(girl(1.2))
    im = im.convert('RGB').resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im, 'RGBA')
    if salju:
        for _ in range(110):
            x, y, r = random.random()*720, random.random()*1280, random.uniform(2, 6)
            d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 255, 255, int(80+r*22)))
    grain = Image.fromarray(np.random.normal(128, 9, (H, W)).clip(0, 255).astype(np.uint8)).convert('RGB')
    im = ImageChops.overlay(im, grain)
    ImageDraw.Draw(im).text((360, 1185), teks, font=ImageFont.truetype(FONT, 42),
                             fill='white', anchor='mm', stroke_width=7, stroke_fill=(40, 28, 40))
    return im

def jendela_salju(L, x, y, w, h, langit1=(150, 180, 225), langit2=(245, 205, 180)):
    rect(L, x-12, y-12, w+24, h+24, (120, 82, 58), (84, 54, 40))
    rect(L, x, y, w, h, langit1, langit2, 0)
    shape(L, [(x, y+h-70), (x+w*0.45, y+h-120), (x+w, y+h-60), (x+w, y+h), (x, y+h)],
          (245, 246, 255), (195, 205, 235), 0)
    d = ImageDraw.Draw(L)
    for _ in range(45):
        fx, fy, r = x+random.random()*w, y+random.random()*h, random.uniform(2, 5)
        d.ellipse([(fx-r)*S, (fy-r)*S, (fx+r)*S, (fy+r)*S], fill=(255, 255, 255, 220))
    rect(L, x+w/2-6, y, 12, h, (120, 82, 58), (84, 54, 40), 0)
    rect(L, x, y+h/2-6, w, 12, (120, 82, 58), (84, 54, 40), 0)
    rect(L, x-20, y+h+8, w+40, 18, (240, 244, 255), (200, 205, 235))

def rumah():
    bg = grad(W*S, H*S, (252, 222, 182), (238, 178, 140))
    rect(bg, -10, 900, 740, 390, (176, 118, 78), (128, 80, 52), 0)
    d = ImageDraw.Draw(bg)
    for i in range(6):
        d.line(k([(-10, 950+i*58), (730, 930+i*58)]), fill=(110, 70, 44, 160), width=3*S)
    # jendela pagi di kanan, salju di luar
    jendela_salju(bg, 492, 170, 196, 330)
    shape(bg, [(482, 150), (528, 150), (516, 520), (490, 520)], (196, 84, 92), (140, 52, 66))
    shape(bg, [(652, 150), (698, 150), (690, 520), (664, 520)], (196, 84, 92), (140, 52, 66))
    # lukisan kecil di dinding kiri
    rect(bg, 42, 210, 150, 190, (255, 246, 226), (240, 220, 190))
    shape(bg, ell(117, 285, 42, 42), (255, 205, 92), (240, 160, 70))
    shape(bg, [(52, 390), (117, 320), (182, 390)], (110, 170, 120), (70, 125, 88))
    # lampu gantung
    d = ImageDraw.Draw(bg)
    d.line(k([(150, 0), (150, 105)]), fill=O, width=4*S)
    shape(bg, [(96, 160), (150, 100), (204, 160)], (240, 178, 60), (190, 112, 32))
    shape(bg, ell(150, 168, 26, 18), (255, 232, 160), (245, 190, 100))
    # meja sarapan kiri bawah
    rect(bg, 18, 838, 252, 26, (150, 96, 60), (104, 62, 38))
    rect(bg, 42, 864, 22, 190, (120, 76, 48), (84, 50, 32))
    rect(bg, 222, 864, 22, 190, (120, 76, 48), (84, 50, 32))
    shape(bg, ell(105, 830, 58, 17), (255, 255, 255), (215, 220, 235))
    shape(bg, ell(105, 824, 40, 12), (250, 214, 150), (230, 175, 105))
    rect(bg, 176, 790, 42, 48, (196, 84, 92), (140, 52, 66))
    d = ImageDraw.Draw(bg)
    d.arc([214*S, 798*S, 240*S, 832*S], -70, 70, fill=O, width=5*S)
    for sx in (190, 206):
        d.line(k(smooth([(sx, 772), (sx-8, 742), (sx+6, 714)])), fill=(255, 255, 255, 200), width=5*S)
    # ransel di lantai kanan gadis
    shape(bg, [(508, 930), (560, 898), (614, 930), (622, 1052), (500, 1052)],
          (86, 110, 190), (48, 62, 130))
    rect(bg, 524, 972, 74, 62, (240, 178, 60), (190, 112, 32))
    d = ImageDraw.Draw(bg)
    d.arc([528*S, 884*S, 594*S, 940*S], 180, 360, fill=O, width=7*S)
    # karpet
    shape(bg, ell(360, 1108, 300, 52), (206, 110, 104), (160, 74, 72), 2)
    return selesai(bg, "Pagi itu dimulai di rumah.")

def halte():
    bg = grad(W*S, H*S, (120, 160, 220), (250, 205, 170))
    L = bg
    for x, y, w, h in [(-30, 420, 250, 500), (250, 500, 230, 420), (500, 380, 260, 540)]:
        rect(L, x, y, w, h, (165, 105, 105), (120, 76, 88))
        shape(L, [(x-20, y), (x+w/2, y-110), (x+w+20, y)], (245, 246, 255), (190, 196, 230), 2, False)
        for i in range(3):
            for j in range(3):
                wx, wy = x+25+i*75, y+40+j*110
                if wx < x+w-50:
                    rect(L, wx, wy, 48, 66, (255, 226, 150), (240, 160, 90))
                    rect(L, wx-5, wy+66, 58, 9, (240, 244, 255), (200, 205, 235), 0)
    bg = bg.filter(ImageFilter.GaussianBlur(5*S))
    rect(bg, -10, 880, 740, 410, (232, 236, 250), (165, 175, 210), 0)
    for _ in range(60):
        x, y = random.randint(0, 720), random.randint(900, 1270)
        ImageDraw.Draw(bg).ellipse([x*S, y*S, (x+random.randint(20, 70))*S, (y+6)*S],
                                   fill=(200, 210, 238, 255))
    # atap halte dan tiang
    rect(bg, 28, 300, 14, 700, (90, 100, 130), (55, 60, 88), 2, False)
    shape(bg, [(-16, 312), (360, 238), (736, 312), (736, 344), (-16, 344)],
          (70, 150, 100), (40, 100, 72))
    shape(bg, [(-16, 312), (360, 238), (736, 312), (700, 312), (360, 256), (20, 312)],
          (248, 250, 255), (205, 215, 240), 2)
    # bangku halte kiri
    for i, by in enumerate((806, 846)):
        rect(bg, 8, by, 216, 20, (150, 96, 60), (104, 62, 38))
    rect(bg, 8, 884, 216, 22, (150, 96, 60), (104, 62, 38))
    rect(bg, 30, 906, 18, 120, (90, 100, 130), (55, 60, 88))
    rect(bg, 182, 906, 18, 120, (90, 100, 130), (55, 60, 88))
    shape(bg, [(52, 884), (96, 852), (140, 884)], (245, 246, 255), (200, 210, 238), 2)
    # papan BUS seperti aslinya
    rect(bg, 598, 520, 16, 470, (110, 116, 140), (60, 62, 88), 2, False)
    shape(bg, ell(606, 510, 62, 62), (255, 214, 90), (226, 150, 50))
    ImageDraw.Draw(bg).text((606*S, 510*S), "BUS", fill=O, anchor='mm',
                            font=ImageFont.truetype(FONT, 34*S))
    return selesai(bg, "Ia menunggu di halte.", salju=True)

def kelas():
    bg = grad(W*S, H*S, (238, 230, 205), (222, 200, 165))
    rect(bg, -10, 930, 740, 360, (190, 140, 92), (140, 98, 62), 0)
    d = ImageDraw.Draw(bg)
    for i in range(6):
        d.line(k([(-10, 982+i*52), (730, 962+i*52)]), fill=(120, 84, 52, 150), width=3*S)
    # papan tulis besar di belakang
    rect(bg, 118, 132, 560, 392, (120, 82, 58), (84, 54, 40))
    rect(bg, 136, 150, 524, 356, (52, 96, 82), (36, 74, 64), 0)
    d = ImageDraw.Draw(bg)
    d.text((168*S, 205*S), "Selamat pagi!", fill=(245, 248, 240, 255),
           font=ImageFont.truetype(FONT, 40*S))
    for i, wy in enumerate((300, 348, 396)):
        d.line(k([(170, wy), (170+150-i*28, wy)]), fill=(235, 242, 235, 190), width=5*S)
    d.arc([520*S, 300*S, 612*S, 392*S], 0, 360, fill=(245, 248, 240, 220), width=5*S)
    d.line(k([(566, 346), (566, 318)]), fill=(245, 248, 240, 220), width=5*S)
    d.line(k([(566, 346), (590, 356)]), fill=(245, 248, 240, 220), width=5*S)
    rect(bg, 150, 492, 90, 14, (255, 255, 255), (220, 225, 235))
    # jendela bersalju kiri
    jendela_salju(bg, 18, 180, 84, 300)
    # jam dinding kanan atas
    shape(bg, ell(640, 84, 44, 44), (255, 252, 244), (228, 220, 200))
    d = ImageDraw.Draw(bg)
    d.line(k([(640, 84), (640, 58)]), fill=O, width=5*S)
    d.line(k([(640, 84), (659, 94)]), fill=O, width=5*S)
    # meja-kursi kelas kiri dan kanan bawah
    for x in (6, 486):
        rect(bg, x, 918, 228, 26, (196, 148, 92), (150, 106, 62))
        rect(bg, x+22, 944, 20, 132, (130, 96, 64), (96, 68, 44))
        rect(bg, x+186, 944, 20, 132, (130, 96, 64), (96, 68, 44))
        rect(bg, x+58, 884, 104, 16, (250, 246, 236), (224, 214, 192))
        rect(bg, x+58, 868, 104, 16, (196, 84, 92), (140, 52, 66))
    # tas di lantai dekat meja kanan
    shape(bg, [(560, 1010), (600, 986), (642, 1010), (648, 1096), (554, 1096)],
          (86, 110, 190), (48, 62, 130))
    rect(bg, 576, 1038, 52, 42, (240, 178, 60), (190, 112, 32))
    return selesai(bg, "Sampai juga di kelas.")

if __name__ == '__main__':
    rumah().save('frame-rumah.png')
    halte().save('frame-halte.png')
    kelas().save('frame-kelas.png')
    print('3 frame selesai')
