# CayberEQ

<p align="center">
  <img src="screenshots/banner.png" alt="CayberEQ — equalizer desktop ringan" width="100%">
</p>

<p align="center">
  <b>Equalizer desktop super ringan untuk Linux</b><br>
  Mengikuti musik secara real-time, tembus klik, punya tombol ON/OFF di desktop,
  dan GUI pengaturan. Cocok untuk laptop kentang.
</p>

<p align="center">
  <img alt="platform" src="https://img.shields.io/badge/platform-Linux%20%7C%20X11-informational">
  <img alt="gtk" src="https://img.shields.io/badge/GTK-3-blueviolet">
  <img alt="python" src="https://img.shields.io/badge/python-3.8%2B-yellow">
  <img alt="cpu" src="https://img.shields.io/badge/CPU-~3--5%25%20of%20one%20core-brightgreen">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-purple">
</p>

<p align="center">
  <img src="screenshots/preview.gif" alt="Preview animasi equalizer" width="720">
</p>

---

## Kenapa CayberEQ?

Kebanyakan visualizer (cava, glava, dsb.) membangun ulang seluruh frame di setiap
tick dan memakai **13–15% CPU**. CayberEQ hanya menggambar ulang saat nilai bar
berubah, memakai `parec` + FFT numpy + cairo, sehingga di laptop hemat daya
(Cherry Trail / Atom / Celeron) hanya memakai **±3–5% dari satu core**.

| | cava (build lokal) | **CayberEQ** |
|---|---|---|
| CPU (1 core) | 13–15% | **3–5%** |
| Konfigurasi | file teks | **GUI + file teks** |
| Tombol ON/OFF | – | **ikon di desktop** |
| Autostart | manual | **otomatis saat install** |
| Tembus klik | opsional | **ya** |

## Fitur

- 🎵 **Real-time** mengikuti audio apa pun (YouTube, Spotify, pemutar musik lokal)
- 🪶 **Ringan** — hanya ±3–5% satu core, RAM < 40 MB
- 🖥️ **Full-width** di dasar layar, otomatis menyesuaikan resolusi
- 🖱️ **Klik tembus** — tidak menghalangi ikon desktop / dock di bawahnya
- 🔘 **Tombol ON/OFF di desktop** — status tersimpan, ikut saat login
- ⚙️ **Tombol Settings otomatis** — muncul saat equalizer ON, hilang saat OFF
- 🎛️ **GUI pengaturan** (`cayber-eq-settings`) — atur bar, tinggi, warna, sensitivitas
- 🎨 **6 preset warna** + color picker bebas
- 🚀 **Installer satu perintah** + autostart otomatis
- 🔁 Otomatis restart kalau perangkat audio berubah
- 🤫 Noise gate: bar diam saat tidak ada suara

## Kebutuhan

| Komponen | Paket (Debian/Ubuntu/Mint) |
|---|---|
| Python 3 | `python3` |
| numpy | `python3-numpy` |
| GTK3 + PyGObject | `python3-gi` `gir1.2-gtk-3.0` |
| PulseAudio / PipeWire tools | `pulseaudio-utils` |
| (opsional, untuk screenshot) | `imagemagick` `wmctrl` |

> **Catatan:** posisi window hanya didukung di **X11**. Di Wayland equalizer tetap
> jalan tapi tidak bisa menempel di dasar layar. Login sesi **XFCE (X11)**.

## Instalasi

```bash
git clone https://github.com/CayberMods/CayberEQ.git
cd CayberEQ
./install.sh
```

Installer akan:

1. mengecek & menawarkan pemasangan dependensi,
2. menyalin program ke `~/.local/bin`,
3. membuat config di `~/.config/cayber-eq/config.conf`,
4. mendaftarkan autostart (`~/.config/autostart/cayber-eq.desktop`),
5. membuat tombol **CayberEQ ON/OFF** di desktop,
6. menambahkan tombol **EQ Settings** (muncul selama equalizer ON),
7. menambahkan menu **CayberEQ Settings**,
8. langsung menjalankan equalizer.

Opsi lain:

```bash
./install.sh --yes        # non-interaktif
./install.sh --no-start   # instal saja, jangan jalankan
./install.sh --uninstall  # hapus (sama dengan ./uninstall.sh)
```

## Pemakaian

### Tombol desktop

Klik ikon **CayberEQ ON/OFF** di desktop:

- **ON** (bar ungu menyala) → equalizer jalan, dan tombol **EQ Settings** muncul
- **OFF** (bar abu-abu) → equalizer berhenti, tombol **EQ Settings** hilang,
  dan **tidak** menyala saat login

Jadi desktop tetap bersih saat equalizer mati — hanya ada satu tombol.

### GUI pengaturan

```bash
cayber-eq-settings
```

atau lewat menu aplikasi → **CayberEQ Settings**.

<p align="center">
  <img src="screenshots/settings.png" alt="GUI pengaturan CayberEQ" width="640">
</p>

Yang bisa diatur: jumlah batang, tinggi, jarak, opasitas, posisi X/Y,
selebar layar / mentok bawah, FPS, sensitivitas, rentang frekuensi,
warna dasar & ujung, preset, dan autostart.

Tombol **Putar contoh** memutar nada tes 3 detik supaya bisa langsung
melihat bar bergerak tanpa membuka musik.

### Terminal

```bash
cayber-eq-toggle            # toggle ON/OFF
cayber-eq-toggle on
cayber-eq-toggle off
cayber-eq-toggle restart    # muat ulang config
cayber-eq-toggle status     # cetak ON / OFF
cayber-eq-toggle launcher   # tulis ulang tombol desktop
```

## Konfigurasi

File: `~/.config/cayber-eq/config.conf`

```ini
# --- Tampilan ---
BARS=64              # jumlah batang (8–160)
GAP=3                # jarak antar batang (px)
WIDTH=1366           # lebar window (dipakai kalau FULL_WIDTH=0)
HEIGHT=90            # tinggi window
X=0                  # posisi kiri (dipakai kalau FULL_WIDTH=0)
Y=678                # posisi atas (dipakai kalau STICK_BOTTOM=0)
MIN_HEIGHT=2         # tinggi minimal batang saat senyap
OPACITY=0.92         # opasitas batang (0.05–1.0)

# --- Animasi & sensitivitas ---
FPS=20               # frame per detik (5–60)
SENSITIVITY=48       # rentang dinamis dB — KECIL = lebih sensitif
FREQ_MIN=60          # frekuensi batang paling kiri (Hz)
FREQ_MAX=10000       # frekuensi batang paling kanan (Hz)

# --- Warna ---
COLOR_BOTTOM=#BD00FF # warna dasar batang
COLOR_TOP=#FF4FD8    # warna ujung batang

# --- Perilaku ---
FULL_WIDTH=1         # 1 = otomatis selebar layar
STICK_BOTTOM=1       # 1 = otomatis mentok dasar layar
```

Setelah mengedit manual, terapkan dengan:

```bash
cayber-eq-toggle restart
```

### Preset warna

| Preset | Bawah | Ujung |
|---|---|---|
| Sweet (ungu–pink) | `#BD00FF` | `#FF4FD8` |
| Neon (hijau–cyan) | `#00FF9C` | `#00E5FF` |
| Ice (biru–lavender) | `#4FC3FF` | `#B388FF` |
| Fire (merah–kuning) | `#FF2D00` | `#FFD200` |
| Matrix (hijau) | `#00FF41` | `#00B32D` |
| Mono (putih–abu) | `#FFFFFF` | `#8A8A8A` |

## Cara kerja

```
audio sistem
   │  PulseAudio/PipeWire monitor sink
   ▼
 parec  ──►  buffer 2048 sample
                 │
                 ▼
        FFT numpy (Hann window)
                 │
                 ▼
   30–160 band logaritmik 60 Hz–10 kHz
                 │
                 ▼
   normalisasi relatif puncak (48 dB) + noise gate
                 │
                 ▼
     GTK3 window transparan + cairo
```

- **Window** dibuat `keep_below`, transparan, tanpa dekorasi, dan *input shape*
  kosong → klik tembus ke desktop/dock.
- **Bar** hanya digambar ulang kalau ada perubahan nilai (`queue_draw`), jadi
  saat senyap CPU hampir 0%.
- **Puncak referensi** naik instan dan turun 0,6 dB/frame → spektrum terlihat
  natural, tidak "pompa".

## Performa

Diukur di laptop Intel Cherry Trail (1366×768, 64 bar, 20 FPS):

| Komponen | CPU |
|---|---|
| `cayber-eq` (render + FFT) | ±3–5% dari 1 core |
| `parec` | ±0,1% |
| **Total** | **±3–5%** |

Mau lebih ringan lagi? Turunkan `FPS` (mis. 12) dan `BARS` (mis. 32).

## Troubleshooting

**Bar tidak bergerak / rata di bawah**

```bash
pactl get-default-sink          # pastikan sink benar
pactl list short sink-inputs    # pastikan ada audio yang diputar
parec --device="$(pactl get-default-sink).monitor" | head -c 1000 > /dev/null
```

Kalau `parec` error, pastikan paket `pulseaudio-utils` terpasang.

**Ikon desktop tidak muncul**

```bash
xfdesktop --reload
```

**Posisi tidak menempel di bawah (Wayland)**

CayberEQ butuh X11 untuk memposisikan window. Logout lalu pilih sesi **Xorg/X11**.

**CPU tinggi**

Turunkan `FPS` dan/atau `BARS` lewat GUI.

**Sudah OFF tapi nyala lagi setelah login**

Cek `~/.cache/cayber-eq/disabled` — kalau ada, equalizer tidak akan autostart.
File ini dibuat otomatis saat tombol dimatikan.

## Uninstall

```bash
./uninstall.sh           # hapus program, config disimpan
./uninstall.sh --purge   # hapus semuanya
```

## Regenerate screenshot

```bash
./tools/capture-screenshots.sh
```

Menghasilkan `screenshots/banner.png`, `desktop.png`, `settings.png`, dan
`preview.gif`. Butuh `imagemagick`, `wmctrl`, `xdpyinfo`, `paplay`.

---

## English quick start

CayberEQ is a featherweight desktop audio equalizer for Linux (X11/GTK3).
It captures the PulseAudio/PipeWire monitor with `parec`, runs a numpy FFT,
and paints translucent bars with cairo — around **3–5% of one CPU core**.

```bash
git clone https://github.com/CayberMods/CayberEQ.git
cd CayberEQ
./install.sh          # installs deps, autostart, desktop ON/OFF button
cayber-eq-settings    # GUI: bars, height, colors, sensitivity, position
```

Toggle from terminal: `cayber-eq-toggle on|off|toggle|restart|status`.

Config: `~/.config/cayber-eq/config.conf` — see the table above.

Requires X11 (window positioning), Python 3, numpy, PyGObject/GTK3,
and `pulseaudio-utils` (`parec`, `pactl`).

## Lisensi

MIT © [CayberMods](https://github.com/CayberMods)

Dibuat dengan ☕ dan rasa penasaran — silakan fork, modifikasi, dan bagikan.
Kalau project ini membantu, kasih ⭐ ya!
