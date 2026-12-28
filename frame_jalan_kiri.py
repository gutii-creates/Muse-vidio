# Frame pratinjau: karakter menghadap kiri, pose berjalan, di halte bersalju.
# Karakter dari girl_side() di karakter.py. Ini hanya PNG, bukan video.
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import numpy as np
from karakter import W, H, S, O, grad, shape, rect, ell, girl_side

random.seed(11)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def halte_bg():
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
    rect(bg, 28, 300, 14, 700, (90, 100, 130), (55, 60, 88), 2, False)
    shape(bg, [(-16, 312), (360, 238), (736, 312), (736, 344), (-16, 344)],
          (70, 150, 100), (40, 100, 72))
    shape(bg, [(-16, 312), (360, 238), (736, 312), (700, 312), (360, 256), (20, 312)],
          (248, 250, 255), (205, 215, 240), 2)
    for by in (806, 846):
        rect(bg, 8, by, 216, 20, (150, 96, 60), (104, 62, 38))
    rect(bg, 8, 884, 216, 22, (150, 96, 60), (104, 62, 38))
    rect(bg, 30, 906, 18, 120, (90, 100, 130), (55, 60, 88))
    rect(bg, 182, 906, 18, 120, (90, 100, 130), (55, 60, 88))
    shape(bg, [(52, 884), (96, 852), (140, 884)], (245, 246, 255), (200, 210, 238), 2)
    rect(bg, 598, 520, 16, 470, (110, 116, 140), (60, 62, 88), 2, False)
    shape(bg, ell(606, 510, 62, 62), (255, 214, 90), (226, 150, 50))
    ImageDraw.Draw(bg).text((606*S, 510*S), "BUS", fill=O, anchor='mm',
                            font=ImageFont.truetype(FONT, 34*S))
    return bg

if __name__ == '__main__':
    im = halte_bg()
    im.alpha_composite(girl_side(0.2))  # fase langkah maksimum, terbaca berjalan
    im = im.convert('RGB').resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(110):
        x, y, r = random.random()*720, random.random()*1280, random.uniform(2, 6)
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 255, 255, int(80+r*22)))
    grain = Image.fromarray(np.random.normal(128, 9, (H, W)).clip(0, 255).astype(np.uint8)).convert('RGB')
    im = ImageChops.overlay(im, grain)
    ImageDraw.Draw(im).text((360, 1185), "Ia berjalan pulang.",
                             font=ImageFont.truetype(FONT, 42), fill='white',
                             anchor='mm', stroke_width=7, stroke_fill=(40, 28, 40))
    im.save('frame-jalan-kiri.png')
    print('frame jalan kiri selesai')
