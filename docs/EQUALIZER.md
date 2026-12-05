# CayberEQ — Panduan Mode Equalizer DSP

Dokumen ini menjelaskan cara kerja mode **Equalizer DSP** pada CayberEQ:
band yang dipakai, routing audio, volume, preset, dan cara mengatasi masalah.
Untuk mode visualizer, lihat [README](../README.md).

---

## Ringkasan

CayberEQ punya dua mode:

| Mode | Mengubah suara? | Teknologi | Beban |
|---|---|---|---|
| **Visualizer** | tidak | `parec` + FFT numpy + cairo | ±3–5% satu core |
| **Equalizer DSP** | **ya** | PipeWire `libpipewire-module-filter-chain` | ±1–3% satu core |

Mode DSP membuat equalizer **sungguhan**: audio sistem benar-benar difilter,
bukan sekadar tampilan. Cocok untuk menambah bass di speaker laptop, menyeimbangkan
headphone, atau mengurangi mid yang terlalu tajam.

> Mode DSP butuh **PipeWire**. Visualizer tetap jalan di PulseAudio murni,
> tetapi filter-chain memerlukan PipeWire (Ubuntu 22.04+/Mint 21+ umumnya sudah).

---

## 10 Band

| # | Frekuensi | Kegunaan umum |
|---|---|---|
| 1 | 31 Hz | sub-bass / getaran rendah |
| 2 | 62 Hz | bass dalam |
| 3 | 125 Hz | bass / kick drum |
| 4 | 250 Hz | rendah-mid, tubuh suara |
| 5 | 500 Hz | mid, "kotak" |
| 6 | 1 kHz | vokal, kejelasan |
| 7 | 2 kHz | konsonan, serangan |
| 8 | 4 kHz | presence |
| 9 | 8 kHz | treble / sibilance |
| 10 | 16 kHz | udara / kilau |

Setiap band memakai `bq_peaking` dengan **Q = 1.4**, gain **−12 … +12 dB**.
Sebelum band pertama ada **preamp** (`bq_highshelf` pada 0 Hz, Q 1.0) dengan
rentang **−24 … 0 dB**.

### Preamp & clipping

Kalau Anda menaikkan beberapa band, sinyal bisa melebihi 0 dBFS dan pecah.
Karena itu CayberEQ menyediakan preamp:

- Saat memilih **preset**, preamp otomatis diset `-max(0, gain tertinggi)`.
  Contoh: Bass Boost dengan gain tertinggi +6 dB → preamp −6 dB.
- Anda tetap bisa menggeser preamp manual di Settings.
- Tombol **Reset flat** menyetel semua gain dan preamp ke 0.

Aturan praktis: jangan biarkan jumlah boost besar tanpa menurunkan preamp.
Kalau suara pecah, turunkan preamp 3–6 dB lagi.

---

## Preset

| Preset | Gain (31 Hz → 16 kHz, dB) |
|---|---|
| **Flat** | 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 |
| **Bass Boost** | +6, +5, +4, +2, 0, 0, 0, 0, 0, 0 |
| **Vocal** | −2, −1, 0, +2, +4, +4, +3, +1, 0, 0 |
| **Treble** | 0, 0, 0, 0, 0, +1, +2, +4, +5, +5 |
| **V-Shape** | +5, +4, +2, 0, −2, −2, 0, +2, +4, +5 |
| **Loudness** | +4, +3, +1, 0, −1, −1, 0, +1, +3, +4 |

Preset hanya mengisi slider; setelah digeser manual, combo berubah ke **Custom**.

---

## Routing audio

Saat mode DSP dinyalakan, CayberEQ melakukan ini secara otomatis:

```
aplikasi (musik, browser, game)
        │
        ▼
  cayber_eq_sink          ← sink virtual, menjadi default sementara
        │
        ▼
  filter-chain (preamp + 10 band)
        │
        ▼
  cayber_eq_output        ← node playback (passive)
        │
        ▼
  sink hardware (speaker / headphone / HDMI / Bluetooth)
```

Detail teknis:

- Filter-chain dijalankan oleh **`cayber-eq-dsp.service`** (systemd user)
  dengan `PIPEWIRE_CONFIG_DIR=~/.config/cayber-eq` dan
  `pipewire -c filter-chain.conf`.
- Config filter di-generate oleh **`cayber-eq-dsp`** dari `config.conf`:
  - `~/.config/cayber-eq/filter-chain.conf` — konfigurasi lengkap
  - `~/.config/cayber-eq/eq-target` — nama sink hardware tujuan
- Node playback memakai `node.passive = true` dan `target.object` ke sink
  hardware, sehingga routing tidak bergantung pada kebijakan default sesi.
- Karena WirePlumber di banyak distro masih 0.4.x (tanpa *Smart Filters*),
  CayberEQ memakai pendekatan **sink virtual + ganti default sink**. Ini
  berfungsi di PipeWire 1.x dengan WirePlumber 0.4 maupun 0.5.

### Kenapa default sink diganti?

Supaya aplikasi baru otomatis masuk ke EQ tanpa perlu dipindah manual. Saat
DSP dimatikan, default sink dikembalikan ke hardware.

---

## Volume & mute

Supaya volume tidak turun dua kali (sink virtual × hardware):

1. Saat ON, CayberEQ menyimpan volume/mute hardware ke
   `~/.config/cayber-eq/eq-saved`.
2. Hardware diset **100%** dan unmute.
3. Volume/mute asli dipindah ke `cayber_eq_sink`.
4. Saat OFF, volume/mute dipulihkan ke hardware dan `eq-saved` dihapus.

Kalau terjadi hal aneh (mis. volume nyangkut), matikan lalu nyalakan lagi —
proses ini mengulang penyimpanan/pemulihan dengan bersih.

---

## Output berubah (HDMI / Bluetooth / headphone)

Sink hardware tujuan disimpan di `eq-target`. Kalau Anda menyambungkan perangkat
baru atau mengganti profil output:

- Klik **Deteksi ulang output** di Settings, **atau**
- Toggle CayberEQ OFF lalu ON.

Keduanya akan menghapus target lama, memilih sink hardware aktif, menulis ulang
`filter-chain.conf`, dan me-restart layanan DSP. Stream yang sedang diputar
dipindahkan ke sink yang benar.

---

## File & perintah

| Path / perintah | Fungsi |
|---|---|
| `~/.config/cayber-eq/config.conf` | sumber kebenaran (mode, preamp, gain) |
| `~/.config/cayber-eq/filter-chain.conf` | di-generate otomatis, jangan edit manual |
| `~/.config/cayber-eq/eq-target` | sink hardware tujuan |
| `~/.config/cayber-eq/eq-saved` | volume/mute tersimpan selama DSP ON |
| `~/.config/systemd/user/cayber-eq-dsp.service` | layanan filter-chain |
| `cayber-eq-dsp generate` | tulis ulang filter-chain + deteksi target |
| `cayber-eq-dsp target` | cetak target saat ini |
| `cayber-eq-dsp reset-target` | lupakan target (deteksi ulang) |
| `cayber-eq-dsp restore` | kembalikan default sink ke hardware |
| `cayber-eq-toggle restart` | terapkan config / mode baru |

---

## Troubleshooting

### DSP ON tapi tidak ada suara

```bash
systemctl --user status cayber-eq-dsp.service
journalctl --user -u cayber-eq-dsp.service -b --no-pager | tail -40
pactl get-default-sink        # harus cayber_eq_sink saat DSP ON
pactl list short sinks        # cayber_eq_sink harus muncul
~/.local/bin/cayber-eq-toggle off && ~/.local/bin/cayber-eq-toggle on
```

Penyebab umum:

- **Bukan PipeWire** → filter-chain tidak bisa jalan. Pasang/aktifkan PipeWire.
- **Target salah** → klik **Deteksi ulang output**.
- **Service gagal start** → cek log; biasanya config filter-chain invalid
  (jarang, karena di-generate).

### Suara pecah / clipping

Turunkan **Preamp** 3–6 dB, atau **Reset flat**. Boost bass besar memang butuh
headroom.

### Volume terasa aneh setelah OFF

Toggle OFF/ON sekali lagi. Bila masih, set volume manual:

```bash
pactl set-sink-volume @DEFAULT_SINK@ 60%
```

### Default sink tertinggal di `cayber_eq_sink` padahal DSP mati

```bash
~/.local/bin/cayber-eq-dsp restore
# atau
pactl set-default-sink "$(cat ~/.config/cayber-eq/eq-target)"
```

### Ganti perangkat tapi EQ tetap di perangkat lama

Klik **Deteksi ulang output** di Settings atau toggle OFF/ON.

---

## Kompatibilitas

| Lingkungan | Status |
|---|---|
| PipeWire 1.x + WirePlumber 0.4.x | ✅ diuji (pendekatan virtual sink) |
| PipeWire 1.x + WirePlumber 0.5.x | ✅ (tanpa bergantung Smart Filters) |
| PulseAudio murni | ⚠️ visualizer OK, DSP tidak |
| Wayland | ⚠️ visualizer jalan, posisi window tidak menempel |
| X11 (XFCE) | ✅ didukung penuh |

Dikembangkan dan diuji oleh **CayberMods** di laptop Intel Cherry Trail
(Celeron N3060, 3.8 GB RAM) dengan PipeWire 1.0.5 dan WirePlumber 0.4.17.
