# CayberEQ

<p align="center">
  <img src="screenshots/banner.png" alt="CayberEQ - visualizer + equalizer DSP" width="100%">
</p>

<p align="center">
  <b>Visualizer ringan + equalizer DSP untuk Linux</b><br>
  Dua mode: spektrum visual yang hemat CPU, atau equalizer 10 band sungguhan
  lewat PipeWire filter-chain. Tembus klik, tombol ON/OFF di desktop,
  dan GUI pengaturan. Cocok untuk laptop kentang.
</p>

<p align="center">
  <img alt="platform" src="https://img.shields.io/badge/platform-Linux%20%7C%20X11-informational">
  <img alt="gtk" src="https://img.shields.io/badge/GTK-3-blueviolet">
  <img alt="python" src="https://img.shields.io/badge/python-3.8%2B-yellow">
  <img alt="pipewire" src="https://img.shields.io/badge/PipeWire-filter--chain-orange">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-purple">
</p>

<p align="center">
  <a href="README.md"><img alt="English" src="https://img.shields.io/badge/lang-English-2f81f7?style=flat-square"></a>
  <img alt="Bahasa Indonesia" src="https://img.shields.io/badge/lang-Bahasa%20Indonesia-e11d48?style=flat-square">
</p>

<p align="center">
  <img src="screenshots/preview.gif" alt="Preview animasi equalizer" width="720">
</p>

---

## Kenapa CayberEQ?

Kebanyakan visualizer (cava, glava, dsb.) membangun ulang seluruh frame di setiap
tick dan memakai **13-15% CPU**. CayberEQ hanya menggambar ulang saat nilai bar
berubah, memakai `parec` + FFT numpy + cairo, sehingga di laptop hemat daya
(Cherry Trail / Atom / Celeron) hanya memakai **±3-5% dari satu core**.

CayberEQ punya **dua mode**:

- **Visualizer** - spektrum ringan, hanya menggambar, **tidak mengubah suara**.
- **Equalizer DSP** - filter 10 band yang **benar-benar mengubah audio** sistem
  lewat PipeWire filter-chain, plus preamp dan preset.

| | cava (build lokal) | **CayberEQ** |
|---|---|---|
| CPU visualizer (1 core) | 13-15% | **3-5%** |
| Mengubah suara (DSP) | - | **ya, 10 band** |
| Konfigurasi | file teks | **GUI + file teks** |
| Tombol ON/OFF | - | **ikon di desktop** |
| Autostart | manual | **otomatis saat install** |
| Tembus klik | opsional | **ya** |

## Fitur

- **Dua mode** - visualizer ringan atau equalizer DSP sungguhan
- **Real-time** mengikuti audio apa pun (YouTube, Spotify, pemutar musik lokal)
- **Visualizer ringan** - hanya ±3-5% satu core, RAM < 40 MB
- **EQ DSP 10 band** - 31 Hz … 16 kHz, `bq_peaking` + preamp, tanpa aplikasi tambahan
- **Preset EQ** - Flat, Bass Boost, Vocal, Treble, V-Shape, Loudness
- **Preamp otomatis** - headroom supaya tidak clipping saat bass/treble dinaikkan
- **Routing aman** - semua audio otomatis lewat sink virtual, volume tetap sinkron
- **Full-width** di dasar layar, otomatis menyesuaikan resolusi
- **Klik tembus** - tidak menghalangi ikon desktop / dock di bawahnya
- **Tombol ON/OFF di desktop** - status tersimpan, ikut saat login
- **Tombol Settings otomatis** - muncul saat CayberEQ ON, hilang saat OFF
- **6 preset warna** + color picker bebas
- **Dua bahasa** - Inggris dan Indonesia (otomatis mengikuti sistem)
- **Installer satu perintah** + autostart otomatis
- Otomatis restart kalau config diubah; deteksi ulang output dengan satu klik
- Noise gate: bar diam saat tidak ada suara

## Kebutuhan

| Komponen | Paket (Debian/Ubuntu/Mint) |
|---|---|
| Python 3 | `python3` |
| numpy | `python3-numpy` |
| GTK3 + PyGObject | `python3-gi` `gir1.2-gtk-3.0` |
| PulseAudio / PipeWire tools | `pulseaudio-utils` |
| PipeWire (mode DSP) | `pipewire` |
| (opsional, untuk screenshot) | `imagemagick` `wmctrl` |

> **Catatan:** posisi window hanya didukung di **X11**. Di Wayland visualizer
> tetap jalan tapi tidak bisa menempel di dasar layar. Login sesi **XFCE (X11)**.
>
> Mode **Equalizer DSP** membutuhkan **PipeWire** (bukan PulseAudio murni) karena
> memakai `libpipewire-module-filter-chain`. Visualizer tetap jalan di keduanya.

## Instalasi

```bash
git clone https://github.com/CayberMods/CayberEQ.git
cd CayberEQ
./install.sh
```

Installer akan:

1. mengecek & menawarkan pemasangan dependensi (termasuk PipeWire),
2. menyalin program ke `~/.local/bin` (termasuk `cayber-eq-dsp`),
3. membuat config di `~/.config/cayber-eq/config.conf`,
4. memasang layanan user `cayber-eq-dsp.service` untuk filter-chain,
5. mendaftarkan autostart (`~/.config/autostart/cayber-eq.desktop`),
6. membuat tombol **CayberEQ ON/OFF** di desktop,
7. menambahkan tombol **EQ Settings** (muncul selama CayberEQ ON),
8. menambahkan menu **CayberEQ Settings**,
9. langsung menjalankan CayberEQ sesuai mode di config.

Opsi lain:

```bash
./install.sh --yes        # non-interaktif
./install.sh --no-start   # instal saja, jangan jalankan
./install.sh --uninstall  # hapus (sama dengan ./uninstall.sh)
```

## Pemakaian

### Dua mode

Pilih di **CayberEQ Settings → Mode**:

| Mode | Yang terjadi |
|---|---|
| **Visualizer spektrum** | Hanya menampilkan bar. Suara **tidak** diubah. Paling ringan. |
| **Equalizer DSP** | Audio sistem melewati 10 band EQ sungguhan. Visualizer bisa ikut tampil atau dimatikan. |

Saat mode DSP aktif:

- CayberEQ membuat sink virtual **`cayber_eq_sink`** dan menjadikannya output
  utama sementara. Semua suara otomatis lewat EQ lalu diteruskan ke speaker.
- Volume Anda dipindah ke sink virtual; volume hardware diset 100% supaya
  tidak ada pengurangan ganda. Saat dimatikan, semuanya dipulihkan.
- Layanan `cayber-eq-dsp.service` (systemd user) menjalankan filter-chain.

> Saat DSP aktif, **ganti output (HDMI/Bluetooth/headphone)** lalu klik
> **Deteksi ulang output** di Settings - atau toggle OFF/ON - agar EQ mengikuti
> perangkat baru.

### Tombol desktop

Klik ikon **CayberEQ ON/OFF** di desktop:

- **ON** (bar ungu menyala) → CayberEQ jalan sesuai mode, tombol **EQ Settings** muncul
- **OFF** (bar abu-abu) → semua berhenti, output & volume dipulihkan,
  tombol **EQ Settings** hilang, dan **tidak** menyala saat login

Jadi desktop tetap bersih saat CayberEQ mati - hanya ada satu tombol.

### GUI pengaturan

```bash
cayber-eq-settings
```

atau lewat menu aplikasi → **CayberEQ Settings**.

<p align="center">
  <img src="screenshots/settings-id.png" alt="GUI pengaturan CayberEQ" width="640">
</p>

Yang bisa diatur:

- **Mode**: visualizer atau equalizer DSP, plus tampilkan visualizer saat DSP.
- **Equalizer DSP**: preamp, preset, dan 10 slider band (31 Hz-16 kHz),
  tombol **Reset flat** dan **Deteksi ulang output**.
- **Tampilan**: jumlah batang, tinggi, jarak, opasitas, posisi X/Y,
  selebar layar / mentok bawah.
- **Animasi**: FPS, sensitivitas, rentang frekuensi.
- **Warna**: warna dasar & ujung, preset, color picker.
- **Perilaku**: autostart.
- **Bahasa**: otomatis (sistem), Indonesia, atau Inggris.

Tombol **Putar contoh** memutar nada tes 3 detik supaya bisa langsung
melihat bar bergerak tanpa membuka musik.

### Terminal

```bash
cayber-eq-toggle            # toggle ON/OFF
cayber-eq-toggle on
cayber-eq-toggle off
cayber-eq-toggle restart    # muat ulang config / terapkan mode baru
cayber-eq-toggle status     # cetak ON / OFF
cayber-eq-toggle launcher   # tulis ulang tombol desktop
```

Helper DSP (biasanya dipanggil otomatis):

```bash
cayber-eq-dsp generate      # tulis filter-chain.conf + deteksi output
cayber-eq-dsp target        # tampilkan output hardware tujuan
cayber-eq-dsp reset-target  # lupakan output tersimpan (deteksi ulang)
cayber-eq-dsp restore       # kembalikan default sink ke hardware
```

## Bahasa

Aplikasi dan dokumentasi tersedia dalam **Inggris** dan **Indonesia**.

- GUI: **CayberEQ Settings → Bahasa → Bahasa antarmuka**.
- Default: **Otomatis (sistem)**.
- Nilai config: `LANGUAGE=auto|id|en`.
- Override lewat environment: `CAYBER_EQ_LANG=id cayber-eq-settings`.
- Perubahan bahasa berlaku setelah aplikasi dijalankan ulang.

## Konfigurasi

File: `~/.config/cayber-eq/config.conf`

```ini
# --- Language ---
LANGUAGE=auto        # auto | id | en

# --- Appearance ---
BARS=64              # jumlah batang (8-160)
GAP=3                # jarak antar batang (px)
WIDTH=1366           # lebar window (dipakai kalau FULL_WIDTH=0)
HEIGHT=90            # tinggi window
X=0                  # posisi kiri (dipakai kalau FULL_WIDTH=0)
Y=678                # posisi atas (dipakai kalau STICK_BOTTOM=0)
MIN_HEIGHT=2         # tinggi minimal batang saat senyap
OPACITY=0.92         # opasitas batang (0.05-1.0)

# --- Animation & sensitivity ---
FPS=20               # frame per detik (5-60)
SENSITIVITY=48       # rentang dinamis dB - KECIL = lebih sensitif
FREQ_MIN=60          # frekuensi batang paling kiri (Hz)
FREQ_MAX=10000       # frekuensi batang paling kanan (Hz)

# --- Colors ---
COLOR_BOTTOM=#BD00FF # warna dasar batang
COLOR_TOP=#FF4FD8    # warna ujung batang

# --- Behavior ---
FULL_WIDTH=1         # 1 = otomatis selebar layar
STICK_BOTTOM=1       # 1 = otomatis mentok dasar layar

# --- Mode ---
MODE=visual          # visual | eq
EQ_VISUAL=1          # 1 = visualizer tetap tampil saat mode eq

# --- Equalizer (DSP) ---
PREAMP=-3            # headroom (biasanya 0 sampai -12)
EQ_GAIN_31=0
EQ_GAIN_62=0
EQ_GAIN_125=0
EQ_GAIN_250=0
EQ_GAIN_500=0
EQ_GAIN_1000=0
EQ_GAIN_2000=0
EQ_GAIN_4000=0
EQ_GAIN_8000=0
EQ_GAIN_16000=0
```

Setelah mengedit manual, terapkan dengan:

```bash
cayber-eq-toggle restart
```

### Preset EQ

| Preset | Karakter |
|---|---|
| Flat | semua 0 dB |
| Bass Boost | bass tebal, treble netral |
| Vocal | vokal maju di 500 Hz-2 kHz |
| Treble | treble terang |
| V-Shape | bass & treble naik, mid turun |
| Loudness | keseimbangan keras-lembut ala loudness |

Saat preset dipilih, preamp otomatis diset `-max(0, gain tertinggi)` supaya
tidak clipping. Anda tetap bisa menggeser preamp manual.

## Cara kerja

### Visualizer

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
   30-160 band logaritmik 60 Hz-10 kHz
                 │
                 ▼
   normalisasi relatif puncak (48 dB) + noise gate
                 │
                 ▼
     GTK3 window transparan + cairo
```

- **Window** dibuat `keep_below`, transparan, tanpa dekorasi, dan *input shape*
  kosong → klik tembus ke desktop/dock.
- **Bar** hanya digambar ulang kalau ada perubahan nilai, jadi saat senyap CPU
  hampir 0%.

### Equalizer DSP

```
aplikasi ──► cayber_eq_sink (virtual, default)
                     │
                     ▼
        libpipewire-module-filter-chain
        preamp (highshelf) ──► 10× bq_peaking (31 Hz-16 kHz)
                     │
                     ▼
        cayber_eq_output ──► sink hardware
```

- Filter-chain dijalankan sebagai proses PipeWire terpisah oleh
  `cayber-eq-dsp.service`.
- Config filter di-generate oleh `cayber-eq-dsp` dari `config.conf`, jadi GUI
  dan file teks tetap menjadi sumber kebenaran.
- Sink virtual menjadi default selama DSP aktif; volume dipindah ke sana dan
  hardware diset 100%, lalu dipulihkan saat OFF.

## Performa

Diukur di laptop Intel Cherry Trail (1366×768, 64 bar, 20 FPS):

| Komponen | CPU |
|---|---|
| `cayber-eq` visualizer (render + FFT) | ±3-5% dari 1 core |
| `parec` | ±0,1% |
| Filter-chain DSP (10 band) | ±1-3% dari 1 core |
| **Total visualizer saja** | **±3-5%** |

Mau lebih ringan lagi? Turunkan `FPS`/`BARS`, atau di mode DSP matikan
**Tampilkan visualizer saat mode EQ**.

## Troubleshooting

**Bar tidak bergerak / rata di bawah**

```bash
pactl get-default-sink          # pastikan sink benar
pactl list short sink-inputs    # pastikan ada audio yang diputar
parec --device="$(pactl get-default-sink).monitor" | head -c 1000 > /dev/null
```

**Mode DSP ON tapi tidak ada suara**

```bash
systemctl --user status cayber-eq-dsp.service
pactl get-default-sink          # seharusnya cayber_eq_sink saat DSP ON
~/.local/bin/cayber-eq-toggle off && ~/.local/bin/cayber-eq-toggle on
```

Pastikan memakai **PipeWire** (`pipewire --version`), bukan PulseAudio murni.
Cek juga pesan error: `journalctl --user -u cayber-eq-dsp.service -b`.

**Suara pecah / clipping di mode DSP**

Turunkan **Preamp** (mis. -6 dB) di Settings, atau pilih **Reset flat**.

**Ganti ke HDMI/Bluetooth tapi EQ tidak ikut**

Klik **Deteksi ulang output** di Settings, atau toggle OFF lalu ON.

**Ikon desktop tidak muncul**

```bash
xfdesktop --reload
```

**Posisi tidak menempel di bawah (Wayland)**

CayberEQ butuh X11 untuk memposisikan window. Logout lalu pilih sesi **Xorg/X11**.

**Sudah OFF tapi nyala lagi setelah login**

Cek `~/.cache/cayber-eq/disabled` - kalau ada, CayberEQ tidak akan autostart.
File ini dibuat otomatis saat tombol dimatikan.

## Uninstall

```bash
./uninstall.sh           # hapus program, config disimpan
./uninstall.sh --purge   # hapus semuanya
```

Uninstaller menghentikan & menghapus `cayber-eq-dsp.service`, mengembalikan
default sink ke hardware bila sedang memakai `cayber_eq_sink`, lalu menghapus
file program dan config DSP yang di-generate.

## Dokumentasi

- [docs/EQUALIZER.id.md](docs/EQUALIZER.id.md) - penjelasan lengkap mode DSP,
  band, preset, routing, dan troubleshooting.
- [docs/EQUALIZER.md](docs/EQUALIZER.md) - versi bahasa Inggris.
- [README.md](README.md) - versi bahasa Inggris.

## Regenerate screenshot

```bash
./tools/capture-screenshots.sh
```

Menghasilkan `screenshots/banner.png`, `social-preview.png`, `desktop.png`,
`settings.png`, `settings-id.png`, dan `preview.gif`. Butuh `imagemagick`,
`wmctrl`, `xdpyinfo`, `paplay`.

`social-preview.png` (1280×640) dipakai untuk **GitHub → Settings → Social
preview**.

## Lisensi

MIT © [CayberMods](https://github.com/CayberMods)

Dibuat dengan sepenuh hati dan rasa penasaran - silakan fork, modifikasi, dan bagikan.
Kalau project ini membantu, kasih bintang ya!
