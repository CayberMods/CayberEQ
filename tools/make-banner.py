#!/usr/bin/env python3
import math
import os
import random

import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.normpath(os.path.join(HERE, '..', 'screenshots'))

PURPLE = (0.741, 0.0, 1.0)
PINK = (1.0, 0.31, 0.85)

def rounded(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()

def paint_background(cr, w, h):
    cr.set_source_rgb(0.055, 0.055, 0.062)
    cr.paint()

    grad = cairo.RadialGradient(w * 0.17, h * 0.30, 20,
                                w * 0.17, h * 0.30, w * 0.50)
    grad.add_color_stop_rgba(0, PURPLE[0], PURPLE[1], PURPLE[2], 0.30)
    grad.add_color_stop_rgba(1, PURPLE[0], PURPLE[1], PURPLE[2], 0.0)
    cr.set_source(grad)
    cr.paint()

    grad = cairo.RadialGradient(w * 0.84, h * 0.82, 20,
                                w * 0.84, h * 0.82, w * 0.42)
    grad.add_color_stop_rgba(0, PINK[0], PINK[1], PINK[2], 0.22)
    grad.add_color_stop_rgba(1, PINK[0], PINK[1], PINK[2], 0.0)
    cr.set_source(grad)
    cr.paint()

def draw_title(cr, x, y, size, align='left'):
    cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    ext = cr.text_extents('CayberEQ')
    tx = x - ext.x_advance / 2 if align == 'center' else x

    cr.set_source_rgba(PURPLE[0], PURPLE[1], PURPLE[2], 0.55)
    cr.move_to(tx + 4, y + 4)
    cr.show_text('CayberEQ')

    pat = cairo.LinearGradient(tx, y - size * 0.86, tx + ext.x_advance,
                               y + size * 0.10)
    pat.add_color_stop_rgb(0, 0.85, 0.35, 1.0)
    pat.add_color_stop_rgb(0.55, PURPLE[0], PURPLE[1], PURPLE[2])
    pat.add_color_stop_rgb(1, PINK[0], PINK[1], PINK[2])
    cr.set_source(pat)
    cr.move_to(tx, y)
    cr.show_text('CayberEQ')
    return ext.x_advance

def draw_taglines(cr, x, y, scale, align='left'):
    cr.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_NORMAL)
    lines = [
        ('Featherweight visualizer  +  10-band EQ', 27, scale,
         (0.80, 0.78, 0.86, 1.0)),
        ('PipeWire filter-chain  \u00b7  built for low-end laptops', 21,
         scale, (0.60, 0.58, 0.68, 1.0)),
        ('by CayberMods', 20, scale, (PINK[0], PINK[1], PINK[2], 0.95)),
    ]
    sizes = (56, 92, 128)
    for (text, size, _s, color), offset in zip(lines, sizes):
        cr.set_font_size(size * scale)
        cr.set_source_rgba(*color)
        width = cr.text_extents(text).x_advance
        tx = x - width / 2 if align == 'center' else x
        cr.move_to(tx, y + offset * scale)
        cr.show_text(text)

def draw_bars(cr, w, bottom, count, bar_w, gap, max_h, seed=7,
              align='center'):
    random.seed(seed)
    total = count * bar_w + (count - 1) * gap
    if align == 'right':
        x0 = w - total - 12
    else:
        x0 = (w - total) / 2

    for i in range(count):
        t = i / (count - 1)
        env = 0.35 + 0.65 * math.exp(-((t - 0.28) ** 2) / 0.09)
        env *= 0.55 + 0.45 * math.exp(-((t - 0.62) ** 2) / 0.02)
        h = max(6.0, max_h * env * (0.55 + 0.45 * random.random()))
        x = x0 + i * (bar_w + gap)
        y = bottom - h

        cr.set_source_rgba(PURPLE[0], PURPLE[1], PURPLE[2], 0.10)
        rounded(cr, x - 4, y - 4, bar_w + 8, h + 8, (bar_w + 8) / 2)
        cr.fill()

        g = cairo.LinearGradient(0, y, 0, bottom)
        g.add_color_stop_rgb(0, 1.0, 0.42, 0.90)
        g.add_color_stop_rgb(1, PURPLE[0], PURPLE[1], PURPLE[2])
        cr.set_source(g)
        rounded(cr, x, y, bar_w, h, bar_w / 2)
        cr.fill()

def make_banner():
    w, h = 1280, 400
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    cr = cairo.Context(surf)
    paint_background(cr, w, h)
    draw_title(cr, 84, 190, 104)
    draw_taglines(cr, 84, 190, 1.0)
    draw_bars(cr, w, h - 18, 38, 11.0, 6.0, 150, align='right')
    out = os.path.join(SHOTS, 'banner.png')
    surf.write_to_png(out)
    print('banner ->', out)

def make_social():
    w, h = 1280, 640
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    cr = cairo.Context(surf)
    paint_background(cr, w, h)
    draw_title(cr, w / 2, 236, 132, align='center')
    draw_taglines(cr, w / 2, 236, 1.15, align='center')
    draw_bars(cr, w, h - 28, 56, 12.0, 7.6, 210, seed=11)
    out = os.path.join(SHOTS, 'social-preview.png')
    surf.write_to_png(out)
    print('social ->', out)

def main():
    make_banner()
    make_social()

if __name__ == '__main__':
    main()
