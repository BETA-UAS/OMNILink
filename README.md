# OMNILink

OMNILink adalah aplikasi desktop Linux untuk menyalurkan video RTSP dan telemetri. Kode sumber didistribusikan melalui Git. AppImage dibuat pada perangkat tujuan dan tidak disimpan di repository.

## Persyaratan

- Linux dengan desktop grafis; build dan pengujian rilis ini dilakukan pada x86_64.
- Git, Python 3 dengan `venv`, koneksi internet saat instalasi, dan hak `sudo` jika dependensi sistem belum tersedia.
- FFmpeg, MediaMTX, `mavlink-routerd`, `ip`, `ping`, dan `ss`. `setup.sh` memeriksa semuanya.
- Kamera dan alamat jaringan sesuai lingkungan perangkat. Konfigurasi awal ada di `config/settings.json`; alamat sumber video bawaan ada di `core/video_config.py` dan `ui/components/video_panel.py`.

## Pasang dari Git pada perangkat lain

Gunakan tag rilis agar setiap perangkat memakai revisi yang sama:

```bash
git clone --branch loadguard-2026-12-07.1 --depth 1 https://github.com/BETA-UAS/OMNILink.git omnilink
cd omnilink
ALLOW_SYSTEM_CHANGES=1 ./setup.sh
./.venv/bin/python main.py
```

`ALLOW_SYSTEM_CHANGES=1` mengizinkan `setup.sh` memasang paket sistem yang belum ada, MediaMTX, dan `mavlink-routerd`. Skrip memakai APT dengan larangan menghapus atau meng-upgrade paket yang sudah terpasang. Jika semua dependensi sistem sudah tersedia, jalankan `./setup.sh` tanpa flag tersebut.

Periksa `config/settings.json` sebelum menjalankan aplikasi pada jaringan yang berbeda. Jangan jalankan dua instans yang memakai port RTSP keluaran yang sama.

## Build AppImage dari source Git

Setelah `setup.sh` selesai, jalankan:

```bash
./scripts/build_appimage.sh
```

Hasil build berada di `dist/OMNILink-<versi>-<arsitektur>.AppImage`. AppImage menyertakan FFmpeg dan `mavlink-routerd` jika kedua program ditemukan di perangkat pembangun. MediaMTX tetap harus tersedia pada path yang dikonfigurasi, secara bawaan `/usr/local/bin/mediamtx`. Build pada keluarga distribusi Linux yang sesuai dengan perangkat tujuan agar dependensi binernya cocok.

## Perbarui instalasi dari Git

Jalankan skrip berikut dari checkout Git yang sudah berisi skrip ini:

```bash
./scripts/update_from_git.sh
```

Skrip mengambil `origin/master` dengan fast-forward, menjalankan `setup.sh`, membuat AppImage, lalu memasang hasilnya secara atomik ke `~/Desktop/OMNILInk.AppImage`. AppImage sebelumnya disimpan sebagai `~/Desktop/OMNILInk.AppImage.previous`. Aplikasi yang sedang berjalan perlu ditutup dan dibuka lagi untuk memakai versi baru. Jika lokasi AppImage berbeda, tentukan `OMNILINK_APPIMAGE_TARGET=/path/ke/OMNILink.AppImage` saat menjalankan skrip. Jika ada dependensi sistem baru yang perlu dipasang, jalankan dengan `ALLOW_SYSTEM_CHANGES=1`.

Pada pembaruan pertama, skrip menyalin konfigurasi ke `~/.config/omnilink/settings.json`. Selanjutnya aplikasi membaca file ini agar pengaturan perangkat tetap tersimpan di luar Git. Jika `config/settings.json` sudah dimodifikasi, skrip memindahkannya ke lokasi tersebut hanya bila belum ada konfigurasi pengguna. Perubahan source lain akan menghentikan pembaruan supaya tidak tertimpa. Untuk instalasi lama yang belum memiliki skrip, lakukan `git pull --ff-only` sekali sebelum menjalankannya.

## Perilaku pemulihan video

Kamera yang gagal akan dicoba ulang dengan jeda 2, 5, 10, lalu 30 detik. Setelah 5 siklus gagal, retry kamera tersebut berhenti; jalankan ulang layanan video dari aplikasi untuk mencoba lagi. Kamera utama dalam mode Auto mencoba MT11 dan Viewpro dalam setiap siklus. Setelah streaming stabil selama 30 detik, penghitung kegagalan direset. Keluaran progres FFmpeg dibaca tiap 3 detik; log subprocess dibatasi 20 pesan per 30 detik dan sisanya dirangkum. Log aplikasi berada di `~/.local/state/omnilink/omnilink.log` dengan rotasi otomatis.

Pembatasan beban aplikasi ini tidak menggantikan pemeriksaan driver atau perangkat keras jika kernel melaporkan hang GPU.

## Pengujian pengembang

```bash
./.venv/bin/python -m pytest -q
./.venv/bin/ruff check main.py core/config_models.py core/diagnostics.py core/video_config.py core/video_manager.py ui/components/video_panel.py tests/test_config_loading.py tests/test_update_from_git.py tests/test_video_panel.py tests/test_video_recovery.py
```
