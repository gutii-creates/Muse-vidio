# Video: karakter menghadap kiri berjalan pulang melewati halte bersalju.
# Karakter dari girl_side() di karakter.py. Latar bergerak ke kanan dengan
# parallax supaya terasa dia benar-benar berjalan ke kiri.
import math, random, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import numpy as np
from karakter import W, H, S, F, O, grad, shape, rect, ell, layer, girl_side

random.seed(11)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

# tekstur tanah tetap (bintik salju + jejak kaki), digeser tiap frame
spots = [(random.randint(0, 1440), random.randint(900, 1270), random.randint(20, 70))
         for _ in range(110)]
prints = [(i * 92 + (18 if i % 2 else -6), 1086 + (26 if i % 2 else 0)) for i in range(18)]
flakes = [(random.random()*720, random.random()*1280, random.uniform(2, 6.5),
           random.random()*6) for _ in range(130)]


def buildings(L, off):
    # bangunan jauh, bergerak lambat; pola berulang tiap 780 px
    for base in range(-780, 1500, 780):
        for x, y, w, h in [(-30, 420, 250, 500), (250, 500, 230, 420), (500, 380, 260, 540)]:
            x = x + base + off
            if x + w < 2 or x > 1498:
                continue
            rect(L, x, y, w, h, (165, 105, 105), (120, 76, 88))
            shape(L, [(x-20, y), (x+w/2, y-110), (x+w+20, y)],
                  (245, 246, 255), (190, 196, 230), 2, False)
            for i in range(3):
                for j in range(3):
                    wx, wy = x+25+i*75, y+40+j*110
                    if wx < x+w-50 and -40 < wx < 1498:
                        rect(L, wx, wy, 48, 66, (255, 226, 150), (240, 160, 90))
                        rect(L, wx-5, wy+66, 58, 9, (240, 244, 255), (200, 205, 235), 0)


def shelter(L, off):
    # elemen halte (atap, bangku, papan BUS) lewat tiap 1150 px, secepat tanah
    for base in range(-1150, 1900, 1150):
        ox = base + off
        if ox > 1910 or ox < -760:
            continue
        if -40 < ox < 1840:
            rect(L, 28+ox, 300, 14, 700, (90, 100, 130), (55, 60, 88), 2, False)
        shape(L, [(-16+ox, 312), (360+ox, 238), (736+ox, 312), (736+ox, 344), (-16+ox, 344)],
              (70, 150, 100), (40, 100, 72))
        shape(L, [(-16+ox, 312), (360+ox, 238), (736+ox, 312), (700+ox, 312),
                  (360+ox, 256), (20+ox, 312)], (248, 250, 255), (205, 215, 240), 2)
        if -230 < ox < 1868:
            for by in (806, 846):
                rect(L, 8+ox, by, 216, 20, (150, 96, 60), (104, 62, 38))
            rect(L, 8+ox, 884, 216, 22, (150, 96, 60), (104, 62, 38))
            if 30+ox > -16:
                rect(L, 30+ox, 906, 18, 120, (90, 100, 130), (55, 60, 88))
            if 182+ox < 1868:
                rect(L, 182+ox, 906, 18, 120, (90, 100, 130), (55, 60, 88))
            if -140 < ox < 1868:
                shape(L, [(52+ox, 884), (96+ox, 852), (140+ox, 884)],
                      (245, 246, 255), (200, 210, 238), 2)
        if -610 < ox < 1268:
            rect(L, 598+ox, 520, 16, 470, (110, 116, 140), (60, 62, 88), 2, False)
            shape(L, ell(606+ox, 510, 62, 62), (255, 214, 90), (226, 150, 50))
            ImageDraw.Draw(L).text(((606+ox)*S, 510*S), "BUS", fill=O, anchor='mm',
                                   font=ImageFont.truetype(FONT, 34*S))


_strips = {}
def strip(name, draw, period):
    # kanvas lebar period+W, digambar sekali; frame mengambil crop bergeser
    if name not in _strips:
        img = Image.new('RGBA', ((period+W)*S, H*S), (0, 0, 0, 0))
        draw(img)
        _strips[name] = img
    return _strips[name]

def shifted(img, off):
    x = int(off*S)
    return img.crop((x, 0, x+W*S, H*S))

def frame(t):
    bg = grad(W*S, H*S, (120, 160, 220), (250, 205, 170))
    far = strip('far', lambda L: buildings(L, 780), 780)
    bg.alpha_composite(shifted(far, 780 - (t*34) % 780).filter(ImageFilter.GaussianBlur(5*S)))
    rect(bg, -10, 880, 740, 410, (232, 236, 250), (165, 175, 210), 0)
    goff = (t*150) % 1440
    d = ImageDraw.Draw(bg)
    for x, y, w in spots:
        xx = (x + goff) % 1440 - 360
        d.ellipse([xx*S, y*S, (xx+w)*S, (y+6)*S], fill=(200, 210, 238, 255))
    poff = (t*150) % 1656
    for x, y in prints:
        xx = (x + poff) % 1656 - 460
        d.ellipse([xx*S, y*S, (xx+34)*S, (y+11)*S], fill=(178, 190, 224, 255))
    sh = strip('shelter', lambda L: shelter(L, 1150), 1150)
    bg.alpha_composite(shifted(sh, 1150 - (t*150) % 1150))
    bg.alpha_composite(girl_side(t))
    im = bg.convert('RGB').resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im, 'RGBA')
    for x, y, r, ph in flakes:
        xx = (x + t*46 + math.sin(t*1.5+ph)*16) % 720
        yy = (y + t*r*24) % 1280
        d.ellipse([xx-r, yy-r, xx+r, yy+r], fill=(255, 255, 255, int(80+r*22)))
    return im


if __name__ == '__main__':
    grain = Image.fromarray(
        np.random.normal(128, 9, (H, W)).clip(0, 255).astype(np.uint8)).convert('RGB')
    font = ImageFont.truetype(FONT, 44)
    words = ["Ia", "Ia berjalan", "Ia berjalan pulang."]
    p = subprocess.Popen(
        f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} '
        f'-i - -c:v libx264 -pix_fmt yuv420p -crf 20 video-jalan-kiri.mp4'.split(),
        stdin=subprocess.PIPE)
    N = 6 * F
    for i in range(N):
        t = i / F
        im = ImageChops.overlay(frame(t), grain)
        ImageDraw.Draw(im).text((360, 1185), words[min(2, i*3//N)], font=font,
                                fill='white', anchor='mm', stroke_width=7,
                                stroke_fill=(40, 28, 40))
        if i == N // 2:
            im.save('frame-tengah-jalan.png')
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    print('video jalan kiri selesai')
