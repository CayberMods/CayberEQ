#!/usr/bin/env python3
"""
CayberEQ - modul konfigurasi bersama.

Dipakai oleh:
  - bin/cayber-eq          (renderer)
  - bin/cayber-eq-settings (GUI pengaturan)
  - bin/cayber-eq-toggle   (lewat helper CLI kecil)

Format file: ~/.config/cayber-eq/config.conf
  KEY=VALUE   satu per baris, '#' untuk komentar
"""

import os

CONFIG_DIR = os.path.expanduser('~/.config/cayber-eq')
CONFIG_PATH = os.path.join(CONFIG_DIR, 'config.conf')

# ---------------------------------------------------------------- defaults --
DEFAULTS = {
    # --- tampilan ---
    'BARS':           64,        # jumlah batang
    'GAP':            3.0,       # jarak antar batang (px)
    'WIDTH':          1366,      # lebar window (px)
    'HEIGHT':         90,        # tinggi window (px)
    'X':              0,         # posisi kiri
    'Y':              678,       # posisi atas
    'MIN_HEIGHT':     2.0,       # tinggi minimal batang (garis tipis saat senyap)
    'OPACITY':        0.92,      # opasitas batang 0.05 - 1.0

    # --- animasi / sensitivitas ---
    'FPS':            20,        # frame per detik
    'SENSITIVITY':    48.0,      # rentang dinamis dB (kecil = makin sensitif)
    'FREQ_MIN':       60.0,      # batang paling kiri (Hz)
    'FREQ_MAX':       10000.0,   # batang paling kanan (Hz)

    # --- warna ---
    'COLOR_BOTTOM':   '#BD00FF',  # warna dasar batang (ungu Sweet)
    'COLOR_TOP':      '#FF4FD8',  # warna ujung batang (pink Sweet)

    # --- perilaku ---
    'FULL_WIDTH':     1,         # 1 = otomatis selebar layar (abaikan WIDTH/X)
    'STICK_BOTTOM':   1,         # 1 = otomatis mentok dasar layar (abaikan Y)
}

INT_KEYS = {'BARS', 'WIDTH', 'HEIGHT', 'X', 'Y', 'FPS',
            'FULL_WIDTH', 'STICK_BOTTOM'}
FLOAT_KEYS = {'GAP', 'MIN_HEIGHT', 'OPACITY', 'SENSITIVITY',
              'FREQ_MIN', 'FREQ_MAX'}
COLOR_KEYS = {'COLOR_BOTTOM', 'COLOR_TOP'}

PRESETS = {
    'Sweet (ungu-pink)':  ('#BD00FF', '#FF4FD8'),
    'Neon (hijau-cyan)':  ('#00FF9C', '#00E5FF'),
    'Ice (biru-lavender)': ('#4FC3FF', '#B388FF'),
    'Fire (merah-kuning)': ('#FF2D00', '#FFD200'),
    'Matrix (hijau)':     ('#00FF41', '#00B32D'),
    'Mono (putih-abu)':   ('#FFFFFF', '#8A8A8A'),
}


# ------------------------------------------------------------------ utils --
def hex_to_rgb(value):
    """'#BD00FF' -> (0.741, 0.0, 1.0)"""
    v = str(value).strip().lstrip('#')
    if len(v) == 3:
        v = ''.join(c * 2 for c in v)
    if len(v) != 6:
        return (0.741, 0.0, 1.0)
    try:
        return tuple(int(v[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    except ValueError:
        return (0.741, 0.0, 1.0)


def rgb_to_hex(rgb):
    r, g, b = [max(0, min(255, int(round(c * 255)))) for c in rgb[:3]]
    return '#%02X%02X%02X' % (r, g, b)


def screen_geometry():
    """(width, height, x, y) monitor utama. Fallback 1366x768."""
    try:
        import gi
        gi.require_version('Gdk', '3.0')
        from gi.repository import Gdk
        display = Gdk.Display.get_default()
        if display is not None:
            mon = display.get_primary_monitor() or display.get_monitor(0)
            if mon is not None:
                g = mon.get_geometry()
                return int(g.width), int(g.height), int(g.x), int(g.y)
    except Exception:
        pass
    try:
        import subprocess
        out = subprocess.run(['xrandr', '--query'], capture_output=True,
                             text=True, timeout=3).stdout
        for line in out.splitlines():
            if ' connected ' in line and 'x' in line:
                token = line.split()[2]
                w, h = token.split('x')
                return int(w), int(h), 0, 0
    except Exception:
        pass
    return 1366, 768, 0, 0


def _coerce(key, raw):
    raw = raw.strip()
    if key in INT_KEYS:
        try:
            return int(float(raw))
        except ValueError:
            return DEFAULTS[key]
    if key in FLOAT_KEYS:
        try:
            return float(raw)
        except ValueError:
            return DEFAULTS[key]
    if key in COLOR_KEYS:
        return rgb_to_hex(hex_to_rgb(raw))
    return raw


# ------------------------------------------------------------------- API ---
def load_config(path=None):
    """Baca config, gabung dengan DEFAULTS. Selalu mengembalikan dict lengkap."""
    path = path or CONFIG_PATH
    cfg = dict(DEFAULTS)
    if os.path.isfile(path):
        try:
            import re
            with open(path, 'r', encoding='utf-8') as fh:
                for line in fh:
                    # buang komentar, tapi JANGAN potong warna hex (#BD00FF)
                    line = re.sub(r'(^|\s)#.*$', '', line).strip()
                    if not line or '=' not in line:
                        continue
                    key, raw = line.split('=', 1)
                    key = key.strip().upper()
                    if key in DEFAULTS:
                        cfg[key] = _coerce(key, raw)
        except OSError:
            pass
    return cfg


def save_config(cfg, path=None):
    """Tulis config dengan urutan & komentar yang rapi."""
    path = path or CONFIG_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    merged = dict(DEFAULTS)
    merged.update({k: v for k, v in cfg.items() if k in DEFAULTS})

    groups = [
        ('Tampilan', ['BARS', 'GAP', 'WIDTH', 'HEIGHT', 'X', 'Y',
                      'MIN_HEIGHT', 'OPACITY']),
        ('Animasi & sensitivitas', ['FPS', 'SENSITIVITY', 'FREQ_MIN',
                                    'FREQ_MAX']),
        ('Warna', ['COLOR_BOTTOM', 'COLOR_TOP']),
        ('Perilaku', ['FULL_WIDTH', 'STICK_BOTTOM']),
    ]
    lines = ['# CayberEQ configuration',
             '# Dibuat otomatis oleh installer / GUI pengaturan.',
             '# Ubah lewat: cayber-eq-settings  (atau edit manual)', '']
    for title, keys in groups:
        lines.append('# --- %s ---' % title)
        for key in keys:
            lines.append('%s=%s' % (key, merged[key]))
        lines.append('')

    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines))
    os.replace(tmp, path)
    return path


def resolve_geometry(cfg):
    """Hitung (x, y, width, height) final setelah flag FULL_WIDTH/STICK_BOTTOM."""
    sw, sh, sx, sy = screen_geometry()
    width = int(cfg['WIDTH'])
    height = int(cfg['HEIGHT'])
    x = int(cfg['X'])
    y = int(cfg['Y'])
    if cfg.get('FULL_WIDTH'):
        width = sw
        x = sx
    if cfg.get('STICK_BOTTOM'):
        y = sy + sh - height
    return x, y, width, height


def cli_value(cfg, key):
    """Representasi string untuk ditulis ke config."""
    val = cfg.get(key, DEFAULTS.get(key, ''))
    if isinstance(val, float):
        return ('%.2f' % val).rstrip('0').rstrip('.')
    return str(val)


if __name__ == '__main__':
    # `python3 cayber_eq_config.py` -> tulis config default (dipakai installer)
    import json
    c = load_config()
    if not os.path.isfile(CONFIG_PATH):
        save_config(c)
    print(json.dumps(c, indent=2))
