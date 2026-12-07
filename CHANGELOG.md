# Changelog

## loadguard-2026-12-07.1 — 2026-12-07

- Memperbaiki updater saat checkout berasal dari clone dangkal pada tag rilis.
- Memverifikasi pembaruan dari clone dangkal melalui pengujian otomatis.

## loadguard-2026-12-07 — 2026-12-07

### Perubahan

- Membatasi pemulihan publisher video menjadi 5 siklus gagal per kamera. Kamera yang mencapai batas masuk status gagal dan menunggu layanan video dijalankan ulang.
- Mereset penghitung kegagalan setelah streaming stabil selama 30 detik.
- Mengurangi frekuensi laporan progres FFmpeg dari 1 menjadi 3 detik dan tidak mencatat field progres sebagai pesan diagnostik.
- Membatasi log subprocess menjadi 20 pesan per 30 detik dan merangkum pesan yang diabaikan dalam satu baris.
- Menampilkan jumlah kamera yang mencapai batas retry pada panel video.
- Menyediakan mode kamera utama Auto, MT11, dan Viewpro. Mode Auto mencoba URL cadangan; mode tetap hanya memakai URL yang dipilih.
- Menambahkan dokumentasi instalasi dari tag Git, build AppImage, dan pembaruan dari branch master untuk perangkat lain.
- Menambahkan skrip pembaruan dari Git dengan build AppImage, penggantian atomik, cadangan AppImage lama, dan konfigurasi perangkat di luar repository.

### Verifikasi

- 80 pengujian otomatis lulus sebelum rilis.
- Pemeriksaan Ruff pada berkas yang berubah lulus.
- AppImage x86_64 berhasil dibuat dari source rilis.

### Batasan

- Perubahan ini mengurangi beban retry dan logging saat sumber video gagal. Hang GPU `i915` perlu diverifikasi terpisah pada perangkat tujuan.
