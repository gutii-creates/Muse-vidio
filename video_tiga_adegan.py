# Video 3 adegan: rumah pagi, halte, ruang kelas.
# Karakter dari karakter.py (fungsi girl asli), latar dari frame_adegan.py.
# Tiap adegan 6 detik, 720x1280, 24 fps, total 18 detik.
import math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageChops
import numpy as np
from karakter import W, H, S, F, girl
import frame_adegan

random.seed(11)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
font = ImageFont.truetype(FONT, 42)

# Ambil latar mentah dari frame_adegan tanpa teks/karakter statisnya:
# ganti selesai() jadi pengembali bg apa adanya.
frame_adegan.selesai = lambda bg, teks, salju=False: bg

ADEGAN = [
    (frame_adegan.rumah, "Pagi itu dimulai di rumah.", [(492, 170, 196, 330)]),
    (frame_adegan.halte, "Ia menunggu di halte.", None),          # salju di seluruh layar
    (frame_adegan.kelas, "Sampai juga di kelas.", [(18, 180, 84, 300)]),
]

flakes = [(random.random()*720, random.random()*1280,
           random.uniform(2, 7), random.random()*6) for _ in range(150)]
grain = Image.fromarray(
    np.random.normal(128, 9, (H, W)).clip(0, 255).astype(np.uint8)).convert('RGB')

N = 6 * F          # frame per adegan
FADE = 12          # frame transisi fade antar adegan

p = subprocess.Popen(
    f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} '
    f'-i - -c:v libx264 -pix_fmt yuv420p -crf 20 video-tiga-adegan.mp4'.split(),
    stdin=subprocess.PIPE)

prev_last = None
for idx, (buat_bg, teks, jendela) in enumerate(ADEGAN):
    bg = buat_bg()
    kata = teks.split()
    for i in range(N):
        t = i / F
        im = bg.copy()
        im.alpha_composite(girl(t + idx * 6))
        im = im.convert('RGB').resize((W, H), Image.LANCZOS)
        # zoom kamera perlahan seperti adegan asli
        z = 1 + .08 * i / N
        cw, ch = int(W / z), int(H / z)
        im = im.crop(((W-cw)//2, (H-ch)//2, (W+cw)//2, (H+ch)//2)).resize((W, H), Image.LANCZOS)
        # salju turun: seluruh layar di halte, di dalam jendela di rumah/kelas
        d = ImageDraw.Draw(im, 'RGBA')
        for x, y, r, ph in flakes:
            xx = (x + math.sin(t*1.5 + ph) * 18) % 720
            yy = (y + t * r * 22) % 1280
            if jendela is None or any(jx <= xx <= jx+jw and jy <= yy <= jy+jh
                                     for jx, jy, jw, jh in jendela):
                d.ellipse([xx-r, yy-r, xx+r, yy+r],
                          fill=(255, 255, 255, int(90 + r*20)))
        im = ImageChops.overlay(im, grain)
        # teks muncul kata per kata
        tampil = ' '.join(kata[:min(len(kata), 1 + i * len(kata) // N)])
        ImageDraw.Draw(im).text((360, 1185), tampil, font=font, fill='white',
                                anchor='mm', stroke_width=7, stroke_fill=(40, 28, 40))
        # fade singkat dari adegan sebelumnya
        if prev_last is not None and i < FADE:
            im = Image.blend(prev_last, im, (i + 1) / (FADE + 1))
        if i == N - 1:
            prev_last = im.copy()
        p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
print('video-tiga-adegan.mp4 selesai')
