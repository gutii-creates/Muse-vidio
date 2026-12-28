"""Video cerita salju dari perpustakaan pose Claude (pose.py).

Untuk tiap kalimat VO di cerita.json, pilih pose/kegiatan yang sesuai
isinya (pilihan eksplisit di JSON mengalahkan tebakan kata kunci),
render 12 fps ukuran 720x1280 dengan latar adegan dan subtitle satu
kata yang muncul bergantian mengikuti waktu, lalu gabungkan jadi
video.mp4 pakai ffmpeg.

Jalankan:  python video_pose.py [--cerita cerita.json] [--output video.mp4]
Kalau cerita.json belum ada, contoh bawaan di bawah ditulis dan dipakai.
Desain karakter tidak diubah: karakter hanya diambil dari pose.py.
"""
import argparse, json, math, os, random, shutil, subprocess, sys, tempfile
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
import pose as _pose_modul
from pose import pose, kegiatan, POSE, KEGIATAN


def _optimalkan_pose():
    """Percepat render pose.py tanpa mengubah desain/keluarannya.

    pose.py menggambar kepala di kanvas penuh 1440x2560 lalu memutar
    seluruh kanvas itu, dan fill() menempel gradasi lewat kanvas penuh.
    Di sini fill ditempel langsung di kotaknya dan kepala dipotong
    dulu sebelum diputar/ditempel. Hasil terukur beda piksel maks 2
    dari aslinya, kecepatan naik lebih dari 2x. pose.py tidak diubah.
    """
    P = _pose_modul

    def fill_cepat(L, pts, c, line=3):
        pts = P.P(pts); xs, ys = zip(*pts)
        x0, y0 = int(min(xs)), int(min(ys))
        x1, y1 = int(max(xs)) + 1, int(max(ys)) + 1
        w, h = max(1, x1 - x0), max(1, y1 - y0)
        u = np.linspace(0, 1, w)[None, :] * .5 + np.linspace(0, 1, h)[:, None] * .5
        g = np.array(c[0]) * (1 - u[..., None]) + np.array(c[1]) * u[..., None]
        g = Image.fromarray(g.astype(np.uint8), 'RGB').convert('RGBA')
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in pts], fill=255)
        L.paste(g, (x0, y0), m)
        if line:
            ImageDraw.Draw(L).line(pts + pts[:2], fill=P.O,
                                   width=line * P.S, joint='curve')

    def place_head_cepat(img, part, neck, tilt):
        bb = part.getbbox()
        if not bb:
            return
        pad = 6
        x0, y0 = max(0, bb[0] - pad), max(0, bb[1] - pad)
        x1 = min(part.width, bb[2] + pad); y1 = min(part.height, bb[3] + pad)
        crop = part.crop((x0, y0, x1, y1))
        if tilt:
            crop = crop.rotate(tilt, center=(360 * P.S - x0, 566 * P.S - y0),
                               resample=Image.BICUBIC)
        img.alpha_composite(crop, (int(x0 + (neck[0] - 360) * P.S),
                                   int(y0 + (neck[1] - 24 - 542) * P.S)))

    P.fill = fill_cepat
    P.place_head = place_head_cepat


_optimalkan_pose()

W, H, FPS = 720, 1280, 12
B = 2  # supersampling latar
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
O = (50, 34, 44)
DI_LUAR = {'rumah_luar', 'jalan_kota', 'halte', 'halaman'}

CERITA_BAWAAN = {
    'judul': 'Pagi Bersalju', 'fps': 12,
    'adegan': [
        {'vo': 'Pagi-pagi, ia bangun dan menguap pelan.', 'durasi_detik': 3.0,
         'kegiatan': 'menguap', 'latar': 'kamar'},
        {'vo': 'Ia sarapan roti hangat sebelum berangkat sekolah.', 'durasi_detik': 3.5,
         'kegiatan': 'sarapan', 'latar': 'rumah_dalam'},
        {'vo': 'Di luar rumah, jalanan putih tertutup salju.', 'durasi_detik': 3.5,
         'kegiatan': 'keluar_rumah', 'latar': 'rumah_luar'},
        {'vo': 'Ia berjalan ke halte sambil menggigil kedinginan.', 'durasi_detik': 3.5,
         'pose': 'berjalan_kiri', 'expr': 'kedinginan', 'latar': 'jalan_kota'},
        {'vo': 'Bus kuning akhirnya datang, ia pun naik.', 'durasi_detik': 3.0,
         'kegiatan': 'naik_bus', 'latar': 'halte'},
        {'vo': 'Di kelas, ia menulis dengan rajin dan tenang.', 'durasi_detik': 3.5,
         'kegiatan': 'menulis', 'latar': 'kelas'},
        {'vo': 'Sore hari, ia membuat manusia salju kecil.', 'durasi_detik': 3.5,
         'kegiatan': 'manusia_salju', 'latar': 'halaman'},
        {'vo': 'Malamnya, ia minum cokelat hangat di kafe kecil.', 'durasi_detik': 3.5,
         'kegiatan': 'minum_hangat', 'latar': 'kafe'},
        {'vo': 'Selamat tidur, sampai jumpa besok pagi.', 'durasi_detik': 3.0,
         'kegiatan': 'tidur', 'latar': 'kamar_malam'},
    ],
}

# ---------- pemetaan kalimat VO -> pose/kegiatan ----------
# Urutan penting: aturan yang lebih spesifik di atas.
ATURAN = [
    (('selamat tidur', 'tidur nyenyak', 'pergi tidur'), ('kegiatan', 'tidur')),
    (('manusia salju',), ('kegiatan', 'manusia_salju')),
    (('bola salju', 'bermain salju', 'main salju'), ('kegiatan', 'bermain_salju')),
    (('naik bus', 'bus datang', 'bus kuning'), ('kegiatan', 'naik_bus')),
    (('turun dari bus', 'turun bus'), ('kegiatan', 'turun_bus')),
    (('di dalam bus', 'duduk di bus'), ('kegiatan', 'duduk_bus')),
    (('menunggu bus', 'menanti bus'), ('kegiatan', 'menunggu_bus')),
    (('gerbang sekolah', 'masuk gerbang'), ('kegiatan', 'masuk_gerbang')),
    (('angkat tangan', 'mengangkat tangan'), ('kegiatan', 'angkat_tangan')),
    (('mengerjakan pr', 'pekerjaan rumah', ' pr '), ('kegiatan', 'mengerjakan_pr')),
    (('menulis',), ('kegiatan', 'menulis')),
    (('membaca',), ('kegiatan', 'membaca')),
    (('makan siang',), ('kegiatan', 'makan_siang')),
    (('sarapan',), ('kegiatan', 'sarapan')),
    (('sikat gigi',), ('kegiatan', 'sikat_gigi')),
    (('cuci muka',), ('kegiatan', 'cuci_muka')),
    (('menguap',), ('kegiatan', 'menguap')),
    (('bangun',), ('kegiatan', 'bangun_tidur')),
    (('memakai jaket', 'pakai jaket'), ('kegiatan', 'memakai_jaket')),
    (('memakai ransel', 'pakai ransel', 'memakai tas'), ('kegiatan', 'memakai_ransel')),
    (('membuka pintu',), ('kegiatan', 'membuka_pintu')),
    (('keluar rumah', 'di luar rumah'), ('kegiatan', 'keluar_rumah')),
    (('masuk rumah', 'pulang ke rumah', 'tiba di rumah'), ('kegiatan', 'masuk_rumah')),
    (('minum', 'cokelat hangat', 'teh hangat'), ('kegiatan', 'minum_hangat')),
    (('menatap jendela', 'melihat jendela', 'di jendela'), ('kegiatan', 'menatap_jendela')),
    (('melambai', 'dadah', 'sampai jumpa'), ('kegiatan', 'melambai_perpisahan')),
    (('berlari', 'lari'), ('kegiatan', 'berlari')),
    (('berjalan pulang', 'pulang berjalan'), ('kegiatan', 'pulang_berjalan')),
    (('berjalan', 'jalan kaki'), ('kegiatan', 'berjalan')),
    (('payung',), ('pose', 'payung')),
    (('terkejut', 'kaget'), ('pose', 'terkejut')),
    (('mengantuk', 'ngantuk'), ('pose', 'mengantuk')),
    (('menunggu',), ('pose', 'menunggu')),
    (('duduk',), ('pose', 'duduk_halte')),
]
LATAR_BAWAAN = {
    'tidur': 'kamar_malam', 'bangun_tidur': 'kamar', 'menguap': 'kamar',
    'sikat_gigi': 'kamar', 'cuci_muka': 'kamar', 'sarapan': 'rumah_dalam',
    'memakai_jaket': 'rumah_dalam', 'memakai_ransel': 'rumah_dalam',
    'membuka_pintu': 'rumah_dalam', 'keluar_rumah': 'rumah_luar',
    'masuk_rumah': 'rumah_luar', 'berjalan': 'jalan_kota', 'berlari': 'jalan_kota',
    'pulang_berjalan': 'jalan_kota', 'menunggu_bus': 'halte', 'naik_bus': 'halte',
    'turun_bus': 'halte', 'duduk_bus': 'halte', 'masuk_gerbang': 'halaman',
    'duduk_kelas': 'kelas', 'menulis': 'kelas', 'membaca': 'kelas',
    'angkat_tangan': 'kelas', 'makan_siang': 'kelas', 'mengerjakan_pr': 'rumah_dalam',
    'bermain_salju': 'halaman', 'manusia_salju': 'halaman',
    'minum_hangat': 'kafe', 'menatap_jendela': 'kamar',
    'melambai_perpisahan': 'halaman',
}


def pilih(adegan):
    """Kembalikan (jenis, nama, latar). Pilihan eksplisit JSON menang."""
    if adegan.get('kegiatan'):
        jenis, nama = 'kegiatan', adegan['kegiatan']
    elif adegan.get('pose'):
        jenis, nama = 'pose', adegan['pose']
    else:
        teks = ' ' + adegan.get('vo', '').lower() + ' '
        jenis, nama = 'pose', 'menunggu'
        for kata, pilihan in ATURAN:
            if any(k in teks for k in kata):
                jenis, nama = pilihan
                break
    latar = adegan.get('latar') or LATAR_BAWAAN.get(nama, 'jalan_kota')
    return jenis, nama, latar


# ---------- alat gambar latar (supersampling 2x) ----------
def grad(a, b):
    t = np.linspace(0, 1, H * B)[:, None]
    g = (np.array(a) * (1 - t) + np.array(b) * t).astype(np.uint8)
    return Image.fromarray(np.repeat(g[:, None, :], W * B, 1), 'RGB').convert('RGBA')


def poly(L, pts, c, line=3):
    p = [(x * B, y * B) for x, y in pts]
    ImageDraw.Draw(L).polygon(p, fill=c + (255,))
    if line:
        ImageDraw.Draw(L).line(p + p[:1], fill=O + (255,), width=line * B, joint='curve')


def rect(L, x, y, w, h, c, line=3):
    poly(L, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c, line)


def ln(L, pts, c, w=3):
    ImageDraw.Draw(L).line([(x * B, y * B) for x, y in pts],
                           fill=c + (255,), width=int(w * B), joint='curve')


def ell(L, x, y, rx, ry, c, line=3):
    d = ImageDraw.Draw(L)
    d.ellipse([(x - rx) * B, (y - ry) * B, (x + rx) * B, (y + ry) * B],
              fill=c + (255,), outline=O + (255,) if line else None, width=line * B)


def teks(L, x, y, s, ukuran, c=(255, 255, 255)):
    ImageDraw.Draw(L).text((x * B, y * B), s,
                           font=ImageFont.truetype(FONT, ukuran * B),
                           fill=c + (255,), anchor='mm')


def bata(L, x, y, w, h, baris=9, kolom=5):
    for j in range(1, baris):
        ln(L, [(x, y + h * j / baris), (x + w, y + h * j / baris)], (120, 70, 66), 2)
    for j in range(baris):
        off = w / kolom / 2 if j % 2 else 0
        for i in range(kolom + 1):
            xx = x + off + i * w / kolom
            if x < xx < x + w:
                ln(L, [(xx, y + h * j / baris), (xx, y + h * (j + 1) / baris)], (120, 70, 66), 2)


def jendela(L, x, y, w, h, hangat=True, salju_luar=False):
    rect(L, x - 8, y - 8, w + 16, h + 16, (250, 246, 238))
    rect(L, x, y, w, h, (255, 226, 158) if hangat else (198, 216, 240))
    if salju_luar:
        poly(L, [(x, y + h), (x + w * .4, y + h * .72), (x + w * .7, y + h * .84),
                 (x + w, y + h * .68), (x + w, y + h)], (250, 251, 255), 2)
    rect(L, x, y, w, h * .26, (196, 96, 110), 2)          # gorden atas
    ln(L, [(x + w / 2, y), (x + w / 2, y + h)], (96, 70, 66), 3)
    ln(L, [(x, y + h * .55), (x + w, y + h * .55)], (96, 70, 66), 3)
    rect(L, x - 12, y + h + 6, w + 24, 14, (250, 251, 255), 2)  # ambang salju


def pohon(L, x, y, s=1.0):
    ln(L, [(x, y), (x - 4 * s, y - 170 * s)], (82, 60, 58), 12 * s)
    for dx, dy in ((-64, -248), (0, -300), (62, -258)):
        ln(L, [(x - 4 * s, y - 160 * s), (x + dx * s, y + dy * s)], (82, 60, 58), 6 * s)
        ln(L, [(x + dx * s, y + dy * s - 4), (x + (dx + 10) * s, y + (dy - 34) * s)],
           (248, 250, 255), 4 * s)


def lampu_jalan(L, x, y, arah=1):
    ln(L, [(x, y), (x, y - 300)], (56, 54, 76), 7)
    ln(L, [(x, y - 300), (x + arah * 52, y - 320)], (56, 54, 76), 6)
    gx, gy = x + arah * 60, y - 312
    glow = Image.new('RGBA', L.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([(gx - 58) * B, (gy - 58) * B, (gx + 58) * B, (gy + 58) * B],
                                 fill=(255, 216, 130, 95))
    L.alpha_composite(glow.filter(ImageFilter.GaussianBlur(15 * B)))
    ell(L, gx, gy, 18, 22, (255, 240, 190))
    poly(L, [(gx - 28, gy - 22), (gx + 28, gy - 22), (gx + 15, gy - 42), (gx - 15, gy - 42)],
         (62, 60, 86))
    poly(L, [(gx - 30, gy - 40), (gx + 30, gy - 40), (gx + 17, gy - 52), (gx - 17, gy - 52)],
         (250, 251, 255), 2)


def asap(L, x, y):
    b = Image.new('RGBA', L.size, (0, 0, 0, 0))
    for i in range(3):
        r = 15 + i * 11
        ImageDraw.Draw(b).ellipse([(x + i * 14 - r) * B, (y - i * 28 - r * .72) * B,
                                   (x + i * 14 + r) * B, (y - i * 28 + r * .72) * B],
                                  fill=(255, 255, 255, 105 - i * 22))
    L.alpha_composite(b.filter(ImageFilter.GaussianBlur(6 * B)))


def tanah_salju(L, y=1000):
    poly(L, [(0, y), (240, y - 26), (480, y - 8), (720, y - 30), (720, H), (0, H)],
         (240, 244, 252), 0)
    ln(L, [(0, y), (240, y - 26), (480, y - 8), (720, y - 30)], (196, 208, 236), 3)


def lantai_kayu(L, y=1010):
    rect(L, 0, y, W, H - y, (196, 150, 106), 0)
    for i in range(1, 7):
        ln(L, [(0, y + i * 40), (W, y + i * 40)], (160, 116, 78), 2)


# ---------- latar per tempat ----------
def latar_kamar(malam=False):
    L = grad((70, 74, 120) if malam else (250, 232, 204),
             (44, 48, 92) if malam else (238, 206, 178))
    for i in range(6):  # garis dinding papan teratur
        ln(L, [(0, 180 + i * 150), (W, 180 + i * 150)], (120, 110, 140) if malam else (226, 196, 166), 2)
    jendela(L, 470, 190, 190, 260, hangat=False, salju_luar=True)
    if malam:
        ell(L, 600, 255, 30, 30, (250, 246, 210), 2)
        for x, y in ((510, 240), (545, 300), (625, 340)):
            ell(L, x, y, 5, 5, (255, 255, 255), 0)
    rect(L, 60, 210, 150, 110, (250, 246, 238))           # bingkai gambar
    poly(L, [(75, 300), (130, 240), (175, 285), (200, 255), (200, 305), (75, 305)],
         (150, 180, 225), 2)
    ell(L, 100, 240, 14, 14, (255, 220, 120), 2)
    lantai_kayu(L)
    return L


def latar_rumah_dalam():
    L = grad((252, 236, 210), (240, 210, 180))
    for i in range(6):
        ln(L, [(0, 180 + i * 150), (W, 180 + i * 150)], (230, 202, 170), 2)
    jendela(L, 60, 180, 180, 240, hangat=False, salju_luar=True)
    rect(L, 470, 200, 190, 16, (160, 116, 78))            # rak
    for i, c in enumerate(((230, 94, 108), (96, 124, 200), (74, 156, 104))):
        rect(L, 492 + i * 56, 152, 40, 48, c, 2)
    ell(L, 565, 330, 42, 42, (250, 246, 238))             # jam dinding
    ln(L, [(565, 330), (565, 302)], O, 4); ln(L, [(565, 330), (586, 342)], O, 4)
    lantai_kayu(L)
    return L


def latar_rumah_luar():
    L = grad((150, 170, 220), (248, 205, 175))
    ell(L, 620, 150, 46, 46, (255, 232, 170), 2)
    rect(L, 90, 430, 530, 570, (246, 226, 196))           # dinding rumah
    for i in range(1, 8):
        ln(L, [(90, 430 + i * 71), (620, 430 + i * 71)], (222, 196, 162), 2)
    poly(L, [(60, 440), (355, 250), (650, 440)], (150, 84, 80))       # atap
    poly(L, [(60, 440), (355, 250), (650, 440), (620, 440), (355, 285), (90, 440)],
         (250, 251, 255), 2)                                          # salju atap
    rect(L, 520, 270, 52, 110, (176, 96, 88)); bata(L, 520, 270, 52, 110, 5, 2)
    asap(L, 546, 250)
    jendela(L, 478, 520, 118, 160)
    tanah_salju(L, 1000)
    return L


def latar_jalan_kota():
    L = grad((96, 92, 148), (248, 196, 168))
    gedung = [(0, 230, 200, 780, (186, 112, 100), 'ROTI'),
              (520, 230, 200, 780, (120, 140, 190), 'BUKU')]
    for x, y, w, h, c, nama in gedung:
        rect(L, x, y, w, h, c); bata(L, x, y, w, h, 12, 4)
        poly(L, [(x - 6, y), (x + w + 6, y), (x + w - 14, y - 34), (x + 14, y - 34)],
             (250, 251, 255), 2)
        for r in range(3):
            for q in range(2):
                jendela(L, x + 28 + q * 92, y + 60 + r * 190, 62, 96)
        rect(L, x + 22, y + 640, w - 44, 52, (250, 244, 230), 2)
        teks(L, x + w / 2, y + 666, nama, 30, O)
    tanah_salju(L, 1010)
    lampu_jalan(L, 208, 1040, 1); lampu_jalan(L, 512, 1040, -1)
    return L


def latar_halte():
    L = grad((130, 155, 210), (246, 205, 180))
    rect(L, 40, 330, 300, 680, (170, 110, 100)); bata(L, 40, 330, 300, 680, 12, 5)
    jendela(L, 222, 420, 90, 120)
    poly(L, [(30, 330), (350, 330), (330, 292), (50, 292)], (250, 251, 255), 2)
    pohon(L, 655, 1010, 0.85)
    tanah_salju(L, 1010)
    ln(L, [(120, 1010), (120, 560)], (56, 54, 76), 8)     # tiang halte
    rect(L, 52, 470, 136, 86, (96, 124, 200))
    teks(L, 120, 513, 'BUS', 40)
    poly(L, [(40, 452), (200, 452), (188, 428), (52, 428)], (250, 251, 255), 2)
    return L


def latar_kelas():
    L = grad((238, 240, 226), (222, 226, 204))
    rect(L, 70, 170, 580, 330, (74, 110, 96))             # papan tulis
    rect(L, 86, 186, 548, 298, (88, 128, 110), 2)
    teks(L, 360, 260, 'PAGI BERSALJU', 40)
    for i, w in enumerate((420, 340, 460)):
        ln(L, [(150, 340 + i * 48), (150 + w, 340 + i * 48)], (235, 242, 238), 4)
    jendela(L, 560, 560, 120, 170, hangat=False, salju_luar=True)
    ell(L, 120, 600, 38, 38, (250, 246, 238))
    ln(L, [(120, 600), (120, 574)], O, 4); ln(L, [(120, 600), (140, 612)], O, 4)
    lantai_kayu(L)
    return L


def latar_halaman():
    L = grad((140, 165, 215), (248, 210, 185))
    rect(L, 60, 360, 600, 650, (190, 116, 102)); bata(L, 60, 360, 600, 650, 11, 9)
    poly(L, [(40, 360), (680, 360), (640, 300), (80, 300)], (250, 251, 255), 2)
    for r in range(2):
        for q in range(4):
            jendela(L, 105 + q * 140, 430 + r * 210, 84, 118)
    rect(L, 285, 240, 150, 54, (250, 244, 230), 2)
    teks(L, 360, 267, 'SEKOLAH', 28, O)
    pohon(L, 80, 1020, 0.8)
    tanah_salju(L, 1010)
    return L


def latar_kafe():
    L = grad((250, 230, 202), (236, 202, 172))
    for i in range(6):
        ln(L, [(0, 180 + i * 150), (W, 180 + i * 150)], (228, 198, 166), 2)
    jendela(L, 470, 190, 190, 270, hangat=False, salju_luar=True)
    rect(L, 60, 190, 190, 240, (70, 60, 66))              # papan menu
    teks(L, 155, 232, 'MENU', 34)
    for i, w in enumerate((130, 105, 140, 95)):
        ln(L, [(88, 285 + i * 38), (88 + w, 285 + i * 38)], (245, 238, 226), 4)
    ln(L, [(360, 0), (360, 150)], O, 4)                   # lampu gantung
    poly(L, [(312, 205), (408, 205), (382, 148), (338, 148)], (230, 150, 70))
    ell(L, 360, 212, 20, 16, (255, 240, 190), 2)
    rect(L, 60, 560, 180, 14, (160, 116, 78))             # rak cangkir
    for i, c in enumerate(((230, 94, 108), (96, 124, 200), (74, 156, 104), (248, 190, 72))):
        rect(L, 76 + i * 44, 522, 32, 38, c, 2)
    lantai_kayu(L)
    return L


LATAR = {
    'kamar': lambda: latar_kamar(False), 'kamar_malam': lambda: latar_kamar(True),
    'rumah_dalam': latar_rumah_dalam, 'rumah_luar': latar_rumah_luar,
    'jalan_kota': latar_jalan_kota, 'halte': latar_halte, 'kelas': latar_kelas,
    'halaman': latar_halaman, 'kafe': latar_kafe,
}
_cache = {}


def latar(nama):
    if nama not in _cache:
        fn = LATAR.get(nama, latar_jalan_kota)
        _cache[nama] = fn().resize((W, H), Image.LANCZOS).convert('RGBA')
    return _cache[nama].copy()


def salju_turun(img, t, benih=7):
    rng = random.Random(benih)
    d = ImageDraw.Draw(img, 'RGBA')
    for _ in range(90):
        x0, y0 = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(2, 4.5); v = rng.uniform(55, 115)
        y = (y0 + t * v) % 1140
        x = x0 + math.sin(t * 1.6 + y0) * 14
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(110 + r * 20)))


def subtitle(img, vo, kemajuan):
    kata = vo.replace(',', '').replace('.', '').split()
    if not kata:
        return
    i = min(len(kata) - 1, int(kemajuan * len(kata)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1140, W, H], fill=(38, 32, 48))
    d.rectangle([0, 1140, W, 1146], fill=(248, 190, 72))
    d.text((W / 2, 1212), kata[i], font=ImageFont.truetype(FONT, 58),
           fill='white', anchor='mm')


def frame_adegan(adegan, t_lokal, durasi):
    jenis, nama, nama_latar = pilih(adegan)
    img = latar(nama_latar)
    if jenis == 'kegiatan':
        layer = kegiatan(nama, t=t_lokal, expr=adegan.get('expr'))
    else:
        layer = pose(nama, expr=adegan.get('expr'),
                     facing=adegan.get('facing'), t=t_lokal)
    img.alpha_composite(layer)
    if nama_latar in DI_LUAR:
        salju_turun(img, t_lokal)
    subtitle(img, adegan.get('vo', ''), t_lokal / durasi if durasi else 0)
    return img.convert('RGB')


def muat_cerita(path):
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(CERITA_BAWAAN, f, ensure_ascii=False, indent=2)
        print(f'{path} belum ada, contoh bawaan ditulis dan dipakai.')
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def _render_satu(tugas):
    idx, adegan, t_lokal, durasi, path = tugas
    frame_adegan(adegan, t_lokal, durasi).save(path)
    return idx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cerita', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cerita.json'))
    ap.add_argument('--output', default='video.mp4')
    ap.add_argument('--frame-dir', default='frame_pose')
    a = ap.parse_args()
    cerita = muat_cerita(a.cerita)
    fps = int(cerita.get('fps', FPS))
    os.makedirs(a.frame_dir, exist_ok=True)
    tugas, contoh = [], {}
    idx = 0
    tmp = tempfile.mkdtemp(prefix='frame_pose_')
    for i, adegan in enumerate(cerita['adegan'], 1):
        durasi = float(adegan.get('durasi_detik', 3.0))
        n = max(1, round(durasi * fps))
        jenis, nama, nama_latar = pilih(adegan)
        print(f"Adegan {i}: {adegan.get('vo','')} -> {jenis} {nama}, latar {nama_latar}")
        for f in range(n):
            path = os.path.join(tmp, f'{idx:05d}.png')
            tugas.append((idx, adegan, f / fps, durasi, path))
            if f == n // 2:
                contoh[i] = path
            idx += 1
    # pose.py menggambar di kanvas 2x, jadi frame dirender paralel
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        for _ in pool.imap_unordered(_render_satu, tugas, chunksize=4):
            pass
    for i, path in contoh.items():
        shutil.copy(path, os.path.join(a.frame_dir, f'adegan-{i}.png'))
    r = subprocess.run(
        ['ffmpeg', '-y', '-framerate', str(fps), '-i', os.path.join(tmp, '%05d.png'),
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', a.output],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0:
        sys.exit(f'ffmpeg gagal dengan kode {r.returncode}')
    print(f'Selesai: {a.output} ({idx} frame, {idx / fps:.1f} detik, {fps} fps)')


if __name__ == '__main__':
    main()
