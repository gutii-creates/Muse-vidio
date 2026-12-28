# Muse-vidio

Video animasi adegan salju yang dibuat dengan Python (Pillow + NumPy + ffmpeg).

Jalankan lokal:

```bash
pip install pillow numpy
python adegan_salju.py
```

Hasilnya `contoh-adegan-salju.mp4` (720x1280, 6 detik, 24 fps).
Workflow GitHub Actions di `.github/workflows/render-video.yml` juga merender video ini dan mengunggah MP4-nya sebagai artifact.

## Perpustakaan pose & kegiatan (`pose.py`)

Karakter tidak perlu digambar ulang untuk adegan baru. Panggil pose atau
kegiatan dari `pose.py`, hasilnya layer RGBA 720x1280 siap ditempel ke latar:

```python
from pose import pose, kegiatan, POSE_TERSEDIA, KEGIATAN

layer = pose('duduk_minum', expr='senang', facing='kanan', t=1.2)
layer = kegiatan('naik_bus', t=1.2)
latar.alpha_composite(layer)
```

- `pose(nama, expr, facing, t)`: pose dasar. Ekspresi terpisah dari pose
  (`senang`, `sedih`, `terkejut`, `mengantuk`, `kedinginan`, `senyum_tipis`,
  `netral`) dan arah hadap `depan`, `kiri`, `kanan`, `tiga_perempat`.
- Pose tersedia: menunggu, melambai, terkejut, mengantuk, senang, sedih,
  berjalan_kiri, berjalan_kanan, berlari_kecil, duduk_minum, duduk_membaca,
  duduk_bangku, bola_salju (membungkuk), ambil_tas, ikat_sepatu, payung,
  buku, cangkir, tas, bola_salju_berdiri.
- `kegiatan(nama, t)`: kegiatan harian lengkap dengan propertinya,
  dikelompokkan di `KEGIATAN`:
  - `pagi_rumah`: bangun_tidur, menguap, sikat_gigi, cuci_muka, sarapan,
    memakai_jaket, memakai_ransel, membuka_pintu, keluar_rumah
  - `perjalanan`: berjalan, berlari, menunggu_bus, naik_bus, duduk_bus,
    turun_bus
  - `sekolah`: masuk_gerbang, duduk_kelas, menulis, membaca,
    angkat_tangan, makan_siang, bermain_salju, manusia_salju
  - `sore_pulang`: pulang_berjalan, masuk_rumah, minum_hangat,
    mengerjakan_pr, menatap_jendela, melambai_perpisahan
  - `malam`: tidur

Saat narasi datang, petakan tiap kalimat ke satu kegiatan/pose di atas,
pilih ekspresi dan arah hadapnya, lalu tempel di latar adegan yang sesuai.

## Video dari narasi (`video_pose.py` + `cerita.json`)

`pose.py` di repo ini sekarang versi Claude yang dikirim Yandra
(18 pose, 30 kegiatan, ekspresi dan arah hadap terpisah, parameter
waktu untuk kedip/menggigil/langkah/uap napas). Desain karakternya
tidak diubah.

`video_pose.py` mengimpor `pose.py`. Untuk tiap kalimat VO di
`cerita.json` ia memilih pose/kegiatan yang sesuai isinya (pilihan
eksplisit `pose`/`kegiatan`/`latar` di JSON mengalahkan tebakan kata
kunci), merender 12 fps ukuran 720x1280 dengan latar adegan dan
subtitle satu kata yang muncul bergantian, lalu menggabungkannya
jadi `video.mp4` pakai ffmpeg. Kalau `cerita.json` belum ada, contoh
bawaan ditulis dan dipakai.

```bash
python video_pose.py            # hasil: video.mp4 + frame_pose/adegan-N.png
```

Format `cerita.json`: `{"judul": ..., "fps": 12, "adegan": [{"vo":
"kalimat", "durasi_detik": 3.0, "kegiatan": "naik_bus", "latar":
"halte"}]}`. Latar tersedia: kamar, kamar_malam, rumah_dalam,
rumah_luar, jalan_kota, halte, kelas, halaman, kafe.
Workflow GitHub Actions menjalankan `video_pose.py` dan mengunggah
`video.mp4` sebagai artifact `video-pose`.
