#!/usr/bin/env python3
"""
Generate ikon CayberEQ (assets/) memakai cairo.

Menghasilkan:
  assets/icon-on.png        - bar equalizer ungu-pink (status ON)
  assets/icon-off.png       - bar equalizer abu-abu (status OFF)
  assets/icon-settings.png  - tiga slider ungu-pink (tombol Settings)

Jalankan:  python3 tools/make-icons.py
"""

import math
import os

import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets')
S = 128

PURPLE = (0.741, 0.0, 1.0)      # BD00FF
PINK = (1.0, 0.31, 0.847)       # FF4FD8


def rounded(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()


def new_surface():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    return surf, cairo.Context(surf)


def draw_bars(path, colors, glow_alpha):
    surf, cr = new_surface()
    cr.set_line_join(cairo.LINE_JOIN_ROUND)

    n = 5
    bw, gap = 12.0, 9.0
    total = n * bw + (n - 1) * gap
    x0 = (S - total) / 2.0
    heights = [0.42, 0.68, 0.95, 0.72, 0.50]
    base_y = S - 22.0
    max_h = 88.0

    for i in range(n):
        h = heights[i] * max_h
        x = x0 + i * (bw + gap)
        y = base_y - h

        if glow_alpha > 0:
            cr.set_source_rgba(*colors[i], glow_alpha)
            rounded(cr, x - 3, y - 3, bw + 6, h + 6, (bw + 6) / 2)
            cr.fill()

        r, g, b = colors[i]
        grad = cairo.LinearGradient(0, y, 0, base_y)
        grad.add_color_stop_rgb(0, min(r * 1.25, 1), min(g * 1.25, 1),
                                min(b * 1.25, 1))
        grad.add_color_stop_rgb(1, r * 0.72, g * 0.72, b * 0.72)
        cr.set_source(grad)
        rounded(cr, x, y, bw, h, bw / 2)
        cr.fill()

    surf.write_to_png(path)


def draw_sliders(path):
    """Tiga garis slider dengan knob — ikon 'pengaturan'."""
    surf, cr = new_surface()
    cr.set_line_cap(cairo.LINE_CAP_ROUND)

    rows = [(40.0, 0.30), (64.0, 0.68), (88.0, 0.46)]
    x_start, x_end = 24.0, 104.0

    for y, pos in rows:
        xk = x_start + (x_end - x_start) * pos

        # track
        cr.set_source_rgba(0.45, 0.45, 0.52, 0.55)
        cr.set_line_width(7.0)
        cr.move_to(x_start, y)
        cr.line_to(x_end, y)
        cr.stroke()

        # bagian aktif (kiri knob)
        cr.set_source_rgb(*PURPLE)
        cr.move_to(x_start, y)
        cr.line_to(xk, y)
        cr.stroke()

        # glow knob
        cr.set_source_rgba(*PINK, 0.22)
        cr.arc(xk, y, 14.0, 0, 2 * math.pi)
        cr.fill()

        # knob
        grad = cairo.LinearGradient(xk, y - 10, xk, y + 10)
        grad.add_color_stop_rgb(0, *PINK)
        grad.add_color_stop_rgb(1, *PURPLE)
        cr.set_source(grad)
        cr.arc(xk, y, 10.0, 0, 2 * math.pi)
        cr.fill()

        cr.set_source_rgba(1, 1, 1, 0.85)
        cr.set_line_width(2.0)
        cr.arc(xk, y, 10.0, 0, 2 * math.pi)
        cr.stroke()

    surf.write_to_png(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    on_colors = [PURPLE, (0.87, 0.15, 0.93), PINK,
                 (0.95, 0.20, 0.90), PURPLE]
    off_colors = [(0.42, 0.42, 0.47)] * 5

    draw_bars(os.path.join(OUT, 'icon-on.png'), on_colors, 0.18)
    draw_bars(os.path.join(OUT, 'icon-off.png'), off_colors, 0.0)
    draw_sliders(os.path.join(OUT, 'icon-settings.png'))
    print('ikon dibuat di', os.path.abspath(OUT))


if __name__ == '__main__':
    main()
