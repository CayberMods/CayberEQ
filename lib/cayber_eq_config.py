#!/usr/bin/env python3

import os

from cayber_eq_i18n import _

CONFIG_DIR = os.path.expanduser('~/.config/cayber-eq')
CONFIG_PATH = os.path.join(CONFIG_DIR, 'config.conf')

EQ_BANDS = (31, 62, 125, 250, 500, 1000, 2000, 4000, 8000, 16000)
EQ_Q = 1.4
EQ_GAIN_MIN = -12.0
EQ_GAIN_MAX = 12.0
EQ_PREAMP_MIN = -24.0
EQ_PREAMP_MAX = 0.0

EQ_PRESETS = {
    'Flat':      (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    'Bass Boost': (6.0, 5.0, 4.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    'Vocal':     (-2.0, -1.0, 0.0, 2.0, 4.0, 4.0, 3.0, 1.0, 0.0, 0.0),
    'Treble':    (0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 2.0, 4.0, 5.0, 5.0),
    'V-Shape':   (5.0, 4.0, 2.0, 0.0, -2.0, -2.0, 0.0, 2.0, 4.0, 5.0),
    'Loudness':  (4.0, 3.0, 1.0, 0.0, -1.0, -1.0, 0.0, 1.0, 3.0, 4.0),
}

DEFAULTS = {

    'BARS':           64,
    'GAP':            3.0,
    'WIDTH':          1366,
    'HEIGHT':         90,
    'X':              0,
    'Y':              678,
    'MIN_HEIGHT':     2.0,
    'OPACITY':        0.92,

    'FPS':            20,
    'SENSITIVITY':    48.0,
    'FREQ_MIN':       60.0,
    'FREQ_MAX':       10000.0,

    'COLOR_BOTTOM':   '#BD00FF',
    'COLOR_TOP':      '#FF4FD8',

    'FULL_WIDTH':     1,
    'STICK_BOTTOM':   1,

    'MODE':           'visual',
    'EQ_VISUAL':      1,
    'LANGUAGE':       'auto',

    'PREAMP':         -3.0,
}

for _freq in EQ_BANDS:
    DEFAULTS['EQ_GAIN_%d' % _freq] = 0.0
del _freq

INT_KEYS = {'BARS', 'WIDTH', 'HEIGHT', 'X', 'Y', 'FPS',
            'FULL_WIDTH', 'STICK_BOTTOM', 'EQ_VISUAL'}
FLOAT_KEYS = ({'GAP', 'MIN_HEIGHT', 'OPACITY', 'SENSITIVITY',
               'FREQ_MIN', 'FREQ_MAX', 'PREAMP'}
              | {'EQ_GAIN_%d' % f for f in EQ_BANDS})
COLOR_KEYS = {'COLOR_BOTTOM', 'COLOR_TOP'}

PRESETS = {
    'Sweet (purple-pink)': ('#BD00FF', '#FF4FD8'),
    'Neon (green-cyan)':   ('#00FF9C', '#00E5FF'),
    'Ice (blue-lavender)': ('#4FC3FF', '#B388FF'),
    'Fire (red-yellow)':   ('#FF2D00', '#FFD200'),
    'Matrix (green)':      ('#00FF41', '#00B32D'),
    'Mono (white-gray)':   ('#FFFFFF', '#8A8A8A'),
}

def hex_to_rgb(value):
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
    if key == 'MODE':
        val = raw.lower()
        return val if val in ('visual', 'eq') else DEFAULTS['MODE']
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

def load_config(path=None):
    path = path or CONFIG_PATH
    cfg = dict(DEFAULTS)
    if os.path.isfile(path):
        try:
            import re
            with open(path, 'r', encoding='utf-8') as fh:
                for line in fh:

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
    path = path or CONFIG_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    merged = dict(DEFAULTS)
    merged.update({k: v for k, v in cfg.items() if k in DEFAULTS})

    groups = [
        (_('Language'), ['LANGUAGE']),
        (_('Mode'), ['MODE', 'EQ_VISUAL']),
        (_('Appearance'), ['BARS', 'GAP', 'WIDTH', 'HEIGHT', 'X', 'Y',
                           'MIN_HEIGHT', 'OPACITY']),
        (_('Animation & sensitivity'), ['FPS', 'SENSITIVITY', 'FREQ_MIN',
                                        'FREQ_MAX']),
        (_('Colors'), ['COLOR_BOTTOM', 'COLOR_TOP']),
        (_('Behavior'), ['FULL_WIDTH', 'STICK_BOTTOM']),
        (_('Equalizer (DSP)'), ['PREAMP']
         + ['EQ_GAIN_%d' % f for f in EQ_BANDS]),
    ]
    lines = ['# CayberEQ configuration',
             '# Generated by the installer / settings GUI.',
             '# Edit with: cayber-eq-settings  (or manually)', '']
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
    val = cfg.get(key, DEFAULTS.get(key, ''))
    if isinstance(val, float):
        return ('%.2f' % val).rstrip('0').rstrip('.')
    return str(val)

def eq_gains(cfg):
    return [float(cfg.get('EQ_GAIN_%d' % f, 0.0)) for f in EQ_BANDS]

def set_eq_gains(cfg, gains):
    for freq, gain in zip(EQ_BANDS, gains):
        cfg['EQ_GAIN_%d' % freq] = float(gain)
    return cfg

def eq_preset(name):
    return list(EQ_PRESETS.get(name, (0.0,) * len(EQ_BANDS)))

if __name__ == '__main__':

    import json
    c = load_config()
    if not os.path.isfile(CONFIG_PATH):
        save_config(c)
    print(json.dumps(c, indent=2))
