# CayberEQ

<p align="center">
  <img src="screenshots/banner.png" alt="CayberEQ - visualizer + DSP equalizer" width="100%">
</p>

<p align="center">
  <b>Featherweight visualizer + DSP equalizer for Linux</b><br>
  Two modes: a CPU-friendly spectrum visualizer, or a real 10-band equalizer
  through PipeWire filter-chain. Click-through overlay, a desktop ON/OFF
  button, and a settings GUI. Built for low-end laptops.
</p>

<p align="center">
  <img alt="platform" src="https://img.shields.io/badge/platform-Linux%20%7C%20X11-informational">
  <img alt="gtk" src="https://img.shields.io/badge/GTK-3-blueviolet">
  <img alt="python" src="https://img.shields.io/badge/python-3.8%2B-yellow">
  <img alt="pipewire" src="https://img.shields.io/badge/PipeWire-filter--chain-orange">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-purple">
</p>

<p align="center">
  <img alt="English" src="https://img.shields.io/badge/lang-English-2f81f7?style=flat-square">
  <a href="README.id.md"><img alt="Bahasa Indonesia" src="https://img.shields.io/badge/lang-Bahasa%20Indonesia-e11d48?style=flat-square"></a>
</p>

<p align="center">
  <img src="screenshots/preview.gif" alt="Equalizer animation preview" width="720">
</p>

---

## Why CayberEQ?

Most visualizers (cava, glava, etc.) rebuild the whole frame on every tick and
use **13-15% CPU**. CayberEQ only redraws when a bar value changes, using
`parec` + numpy FFT + cairo, so on low-power laptops (Cherry Trail / Atom /
Celeron) it uses only **±3-5% of one core**.

CayberEQ has **two modes**:

- **Visualizer** - lightweight spectrum, draw only, **does not change audio**.
- **Equalizer DSP** - a 10-band filter that **actually changes** system audio
  through PipeWire filter-chain, plus preamp and presets.

| | cava (local build) | **CayberEQ** |
|---|---|---|
| Visualizer CPU (1 core) | 13-15% | **3-5%** |
| Changes audio (DSP) | - | **yes, 10 band** |
| Configuration | text file | **GUI + text file** |
| ON/OFF button | - | **desktop icon** |
| Autostart | manual | **automatic on install** |
| Click-through | optional | **yes** |

## Features

- **Two modes** - lightweight visualizer or a real DSP equalizer
- **Real-time** follows any audio (YouTube, Spotify, local players)
- **Lightweight visualizer** - only ±3-5% of one core, RAM < 40 MB
- **10-band EQ DSP** - 31 Hz … 16 kHz, `bq_peaking` + preamp, no extra apps
- **EQ presets** - Flat, Bass Boost, Vocal, Treble, V-Shape, Loudness
- **Automatic preamp** - headroom so boosted bass/treble does not clip
- **Safe routing** - all audio goes through a virtual sink, volume stays in sync
- **Full-width** at the bottom of the screen, adapts to the resolution
- **Click-through** - does not block desktop icons or the dock below it
- **Desktop ON/OFF button** - state is remembered and applied at login
- **Automatic Settings button** - appears while CayberEQ is ON, hides when OFF
- **6 color presets** + free color picker
- **Bilingual** - English and Indonesian (follows the system by default)
- **One-command installer** + automatic autostart
- Restarts automatically when the config changes; one-click output redetection
- Noise gate: bars stay quiet when there is no sound

## Requirements

| Component | Package (Debian/Ubuntu/Mint) |
|---|---|
| Python 3 | `python3` |
| numpy | `python3-numpy` |
| GTK3 + PyGObject | `python3-gi` `gir1.2-gtk-3.0` |
| PulseAudio / PipeWire tools | `pulseaudio-utils` |
| PipeWire (DSP mode) | `pipewire` |
| (optional, for screenshots) | `imagemagick` `wmctrl` |

> **Note:** window positioning is supported on **X11** only. On Wayland the
> visualizer still runs but cannot stick to the bottom of the screen. Log in
> to an **XFCE (X11)** session.
>
> **Equalizer DSP** mode requires **PipeWire** (not plain PulseAudio) because it
> uses `libpipewire-module-filter-chain`. The visualizer works on both.

## Installation

```bash
git clone https://github.com/CayberMods/CayberEQ.git
cd CayberEQ
./install.sh
```

The installer will:

1. check and offer to install dependencies (including PipeWire),
2. copy the programs to `~/.local/bin` (including `cayber-eq-dsp`),
3. create the config at `~/.config/cayber-eq/config.conf`,
4. install the `cayber-eq-dsp.service` user service for filter-chain,
5. register autostart (`~/.config/autostart/cayber-eq.desktop`),
6. create the **CayberEQ ON/OFF** desktop button,
7. add an **EQ Settings** button (visible while CayberEQ is ON),
8. add a **CayberEQ Settings** application menu entry,
9. start CayberEQ according to the mode in the config.

Other options:

```bash
./install.sh --yes        # non-interactive
./install.sh --no-start   # install only, do not start
./install.sh --uninstall  # remove (same as ./uninstall.sh)
```

## Usage

### Two modes

Choose in **CayberEQ Settings → Mode**:

| Mode | What happens |
|---|---|
| **Spectrum visualizer** | Draws bars only. Audio is **not** changed. Lightest. |
| **Equalizer DSP** | System audio passes through a real 10-band EQ. The visualizer can stay on or be disabled. |

When DSP mode is active:

- CayberEQ creates the virtual sink **`cayber_eq_sink`** and makes it the
  temporary main output. All sound goes through the EQ and then to the speakers.
- Your volume is moved to the virtual sink; hardware volume is set to 100% to
  avoid double attenuation. When turned off, everything is restored.
- The `cayber-eq-dsp.service` (systemd user) runs the filter-chain.

> While DSP is active, if you **change output (HDMI/Bluetooth/headphones)**,
> click **Redetect output** in Settings - or toggle OFF/ON - so the EQ follows
> the new device.

### Desktop button

Click the **CayberEQ ON/OFF** icon on the desktop:

- **ON** (purple bars lit) → CayberEQ runs in the configured mode, the
  **EQ Settings** button appears
- **OFF** (gray bars) → everything stops, output & volume are restored, the
  **EQ Settings** button disappears, and it does **not** start at login

So the desktop stays clean when CayberEQ is off - only one button remains.

### Settings GUI

```bash
cayber-eq-settings
```

or via the application menu → **CayberEQ Settings**.

<p align="center">
  <img src="screenshots/settings.png" alt="CayberEQ settings GUI" width="640">
</p>

What you can configure:

- **Mode**: visualizer or DSP equalizer, plus show the visualizer in DSP mode.
- **Equalizer DSP**: preamp, presets, and 10 band sliders (31 Hz-16 kHz),
  **Reset flat** and **Redetect output** buttons.
- **Appearance**: number of bars, height, spacing, opacity, X/Y position,
  full width / stick to bottom.
- **Animation**: FPS, sensitivity, frequency range.
- **Colors**: base & tip colors, presets, color picker.
- **Behavior**: autostart.
- **Language**: automatic (system), Indonesian, or English.

The **Play sample** button plays a 3-second test tone so you can see the bars
move without opening music.

### Terminal

```bash
cayber-eq-toggle            # toggle ON/OFF
cayber-eq-toggle on
cayber-eq-toggle off
cayber-eq-toggle restart    # reload config / apply a new mode
cayber-eq-toggle status     # print ON / OFF
cayber-eq-toggle launcher   # rewrite the desktop button
```

DSP helper (usually called automatically):

```bash
cayber-eq-dsp generate      # write filter-chain.conf + detect output
cayber-eq-dsp target        # print the target hardware output
cayber-eq-dsp reset-target  # forget the saved output (redetect)
cayber-eq-dsp restore       # restore the default sink to hardware
```

## Language

The application and docs are available in **English** and **Indonesian**.

- GUI: **CayberEQ Settings → Language → Interface language**.
- Default: **Automatic (system)**.
- Config value: `LANGUAGE=auto|id|en`.
- Environment override: `CAYBER_EQ_LANG=id cayber-eq-settings`.
- Language changes take effect after restarting the apps.

## Configuration

File: `~/.config/cayber-eq/config.conf`

```ini
# --- Language ---
LANGUAGE=auto        # auto | id | en

# --- Appearance ---
BARS=64              # number of bars (8-160)
GAP=3                # bar spacing (px)
WIDTH=1366           # window width (used when FULL_WIDTH=0)
HEIGHT=90            # window height
X=0                  # left position (used when FULL_WIDTH=0)
Y=678                # top position (used when STICK_BOTTOM=0)
MIN_HEIGHT=2         # minimum bar height when silent
OPACITY=0.92         # bar opacity (0.05-1.0)

# --- Animation & sensitivity ---
FPS=20               # frames per second (5-60)
SENSITIVITY=48       # dynamic range in dB - SMALLER = more sensitive
FREQ_MIN=60          # leftmost bar frequency (Hz)
FREQ_MAX=10000       # rightmost bar frequency (Hz)

# --- Colors ---
COLOR_BOTTOM=#BD00FF # bar base color
COLOR_TOP=#FF4FD8    # bar tip color

# --- Behavior ---
FULL_WIDTH=1         # 1 = automatically full screen width
STICK_BOTTOM=1       # 1 = automatically stick to the bottom

# --- Mode ---
MODE=visual          # visual | eq
EQ_VISUAL=1          # 1 = keep showing the visualizer in eq mode

# --- Equalizer (DSP) ---
PREAMP=-3            # headroom (usually 0 to -12)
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

After editing manually, apply with:

```bash
cayber-eq-toggle restart
```

### EQ presets

| Preset | Character |
|---|---|
| Flat | all 0 dB |
| Bass Boost | thick bass, neutral treble |
| Vocal | forward vocals around 500 Hz-2 kHz |
| Treble | bright treble |
| V-Shape | bass & treble up, mids down |
| Loudness | loudness-style loud-soft balance |

When a preset is selected, the preamp is automatically set to
`-max(0, highest gain)` to avoid clipping. You can still move the preamp
manually.

## How it works

### Visualizer

```
system audio
   │  PulseAudio/PipeWire monitor sink
   ▼
 parec  ──►  2048-sample buffer
                 │
                 ▼
        numpy FFT (Hann window)
                 │
                 ▼
   30-160 logarithmic bands 60 Hz-10 kHz
                 │
                 ▼
   peak-relative normalization (48 dB) + noise gate
                 │
                 ▼
     GTK3 transparent window + cairo
```

- The **window** is `keep_below`, transparent, undecorated, with an empty
  *input shape* → clicks pass through to the desktop/dock.
- **Bars** are only redrawn when a value changes, so during silence CPU is
  almost 0%.

### Equalizer DSP

```
apps ──► cayber_eq_sink (virtual, default)
                     │
                     ▼
        libpipewire-module-filter-chain
        preamp (highshelf) ──► 10× bq_peaking (31 Hz-16 kHz)
                     │
                     ▼
        cayber_eq_output ──► hardware sink
```

- The filter-chain runs as a separate PipeWire process under
  `cayber-eq-dsp.service`.
- The filter config is generated by `cayber-eq-dsp` from `config.conf`, so the
  GUI and the text file remain the source of truth.
- The virtual sink becomes the default while DSP is active; volume is moved to
  it and the hardware is set to 100%, then restored when OFF.

## Performance

Measured on an Intel Cherry Trail laptop (1366×768, 64 bars, 20 FPS):

| Component | CPU |
|---|---|
| `cayber-eq` visualizer (render + FFT) | ±3-5% of 1 core |
| `parec` | ±0.1% |
| Filter-chain DSP (10 band) | ±1-3% of 1 core |
| **Visualizer only, total** | **±3-5%** |

Want it even lighter? Lower `FPS`/`BARS`, or in DSP mode turn off
**Show the visualizer in EQ mode too**.

## Troubleshooting

**Bars do not move / stay flat at the bottom**

```bash
pactl get-default-sink          # make sure the sink is correct
pactl list short sink-inputs    # make sure audio is playing
parec --device="$(pactl get-default-sink).monitor" | head -c 1000 > /dev/null
```

**DSP mode ON but there is no sound**

```bash
systemctl --user status cayber-eq-dsp.service
pactl get-default-sink          # should be cayber_eq_sink while DSP is ON
~/.local/bin/cayber-eq-toggle off && ~/.local/bin/cayber-eq-toggle on
```

Make sure you are using **PipeWire** (`pipewire --version`), not plain
PulseAudio. Check the error log:
`journalctl --user -u cayber-eq-dsp.service -b`.

**Crackling / clipping in DSP mode**

Lower **Preamp** (e.g. -6 dB) in Settings, or choose **Reset flat**.

**Switched to HDMI/Bluetooth but the EQ did not follow**

Click **Redetect output** in Settings, or toggle OFF then ON.

**Desktop icon does not appear**

```bash
xfdesktop --reload
```

**Position does not stick to the bottom (Wayland)**

CayberEQ needs X11 to position the window. Log out and choose an
**Xorg/X11** session.

**It is OFF but starts again after login**

Check `~/.cache/cayber-eq/disabled` - if present, CayberEQ will not autostart.
This file is created automatically when the button is turned off.

## Uninstall

```bash
./uninstall.sh           # remove the app, keep the config
./uninstall.sh --purge   # remove everything
```

The uninstaller stops and removes `cayber-eq-dsp.service`, restores the default
sink to hardware if `cayber_eq_sink` is in use, then removes the program files
and generated DSP config.

## Documentation

- [docs/EQUALIZER.md](docs/EQUALIZER.md) - full guide to DSP mode, bands,
  presets, routing, and troubleshooting.
- [docs/EQUALIZER.id.md](docs/EQUALIZER.id.md) - Indonesian version.
- [README.id.md](README.id.md) - Indonesian version.

## Regenerate screenshots

```bash
./tools/capture-screenshots.sh
```

Produces `screenshots/banner.png`, `social-preview.png`, `desktop.png`,
`settings.png`, `settings-id.png`, and `preview.gif`. Requires `imagemagick`,
`wmctrl`, `xdpyinfo`, `paplay`.

`social-preview.png` (1280×640) is meant for **GitHub → Settings → Social
preview**.

## License

MIT © [CayberMods](https://github.com/CayberMods)

Made with care and curiosity - fork it, modify it, share it.
If this project helps you, give it a star!
