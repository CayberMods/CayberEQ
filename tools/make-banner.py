#!/usr/bin/env python3
"""Generate banner.png untuk README CayberEQ."""
import math
import os
import random

import cairo

W, H = 1280, 400
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   '..', 'screenshots', 'banner.png')


def rounded(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()


def main():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)

    # background
    cr.set_source_rgb(0.055, 0.055, 0.062)
    cr.paint()

    # glow ungu di kiri atas
    grad = cairo.RadialGradient(220, 120, 20, 220, 120, 620)
    grad.add_color_stop_rgba(0, 0.741, 0.0, 1.0, 0.30)
    grad.add_color_stop_rgba(1, 0.741, 0.0, 1.0, 0.0)
    cr.set_source(grad)
    cr.paint()

    # glow pink di kanan bawah
    grad = cairo.RadialGradient(1080, 330, 20, 1080, 330, 520)
    grad.add_color_stop_rgba(0, 1.0, 0.31, 0.85, 0.22)
    grad.add_color_stop_rgba(1, 1.0, 0.31, 0.85, 0.0)
    cr.set_source(grad)
    cr.paint()

    # --- judul ---
    cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(104)
    ext = cr.text_extents('CayberEQ')
    tx = 80
    ty = 190

    # bayangan teks
    cr.set_source_rgba(0.741, 0.0, 1.0, 0.55)
    cr.move_to(tx + 4, ty + 4)
    cr.show_text('CayberEQ')

    pat = cairo.LinearGradient(tx, ty - 90, tx + ext.x_advance, ty + 10)
    pat.add_color_stop_rgb(0, 0.85, 0.35, 1.0)
    pat.add_color_stop_rgb(0.55, 0.741, 0.0, 1.0)
    pat.add_color_stop_rgb(1, 1.0, 0.31, 0.85)
    cr.set_source(pat)
    cr.move_to(tx, ty)
    cr.show_text('CayberEQ')

    # subjudul
    cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(27)
    cr.set_source_rgb(0.80, 0.78, 0.86)
    cr.move_to(tx + 4, ty + 56)
    cr.show_text('Visualizer ringan  +  equalizer DSP 10 band')

    cr.set_font_size(21)
    cr.set_source_rgba(0.60, 0.58, 0.68, 1)
    cr.move_to(tx + 4, ty + 92)
    cr.show_text('PipeWire filter-chain  ·  cocok untuk laptop kentang')

    cr.set_font_size(20)
    cr.set_source_rgba(1.0, 0.31, 0.85, 0.95)
    cr.move_to(tx + 4, ty + 128)
    cr.show_text('by CayberMods')

    # --- bar equalizer di bagian bawah ---
    random.seed(7)
    n = 44
    bw = 11.0
    gap = 6.5
    total = n * bw + (n - 1) * gap
    x0 = W - total - 12
    base = H - 18
    max_h = 150

    for i in range(n):
        t = i / (n - 1)
        # bentuk spektrum: bass & mid tinggi, treble menurun
        env = 0.35 + 0.65 * math.exp(-((t - 0.28) ** 2) / 0.09)
        env *= 0.55 + 0.45 * math.exp(-((t - 0.62) ** 2) / 0.02)
        h = max(6.0, max_h * env * (0.55 + 0.45 * random.random()))
        x = x0 + i * (bw + gap)
        y = base - h

        # glow
        cr.set_source_rgba(0.741, 0.0, 1.0, 0.10)
        rounded(cr, x - 4, y - 4, bw + 8, h + 8, (bw + 8) / 2)
        cr.fill()

        g = cairo.LinearGradient(0, y, 0, base)
        g.add_color_stop_rgb(0, 1.0, 0.42, 0.90)
        g.add_color_stop_rgb(1, 0.741, 0.0, 1.0)
        cr.set_source(g)
        rounded(cr, x, y, bw, h, bw / 2)
        cr.fill()

    surf.write_to_png(OUT)
    print('banner ->', os.path.abspath(OUT))


if __name__ == '__main__':
    main()
