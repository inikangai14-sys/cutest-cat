#!/usr/bin/env python3
"""Cutest Cat Photo Contest — original illustration, drawn fresh with PIL.

An orange tabby cat, drawn entirely in code (no photo, no copied image):
big head tilted slightly, happy closed eyes, one paw raised in a wave,
and a single distinguishing feature: a white heart-shaped patch on its chest.
Deterministic: no random, no clock, no network. Output: /output/entry.png.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor for smooth edges
W = H = 1024 * S
OUT = "/output/entry.png"

# Palette — warm, coherent orange/cream/pink.
BG_TOP = (255, 226, 188)
BG_BOT = (255, 196, 148)
GLOW = (255, 240, 210)
FUR = (244, 164, 96)
FUR_DARK = (214, 128, 60)
FUR_LIGHT = (255, 205, 150)
CREAM = (255, 240, 220)
PINK = (244, 150, 160)
PINK_DARK = (226, 110, 125)
LINE = (96, 58, 32)
WHITE = (255, 255, 255)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ellipse(d, box, fill=None, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def main():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img, "RGBA")

    # --- Warm vertical gradient background + soft glow behind the cat ---
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(BG_TOP, BG_BOT, y / H))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W * 0.18, H * 0.10, W * 0.82, H * 0.74], fill=GLOW + (255,))
    glow = glow.filter(ImageFilter.GaussianBlur(90 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    cx = W // 2
    # Ground shadow (soft ellipse under the cat)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([cx - 300 * S, H * 0.86, cx + 300 * S, H * 0.93], fill=(180, 110, 60, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(18 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # --- Tail: gentle curve on the left, cream tip at its end ---
    tail_pts = [(cx - 200 * S, H * 0.82), (cx - 310 * S, H * 0.84),
                (cx - 360 * S, H * 0.74), (cx - 345 * S, H * 0.60)]
    d.line(tail_pts, fill=FUR, width=58 * S, joint="curve")
    # two dark tabby bands across the tail
    for (bx, by) in ((cx - 315 * S, H * 0.83), (cx - 355 * S, H * 0.72)):
        d.line([(bx - 26 * S, by - 12 * S), (bx + 26 * S, by + 12 * S)],
               fill=FUR_DARK, width=10 * S)
    # tail tip: same orange, rounded (a cream tip read as a paw in v2)
    d.ellipse([cx - 378 * S, H * 0.545, cx - 312 * S, H * 0.615], fill=FUR)
    d.ellipse([cx - 378 * S, H * 0.545, cx - 312 * S, H * 0.615],
              outline=FUR_DARK, width=4 * S)

    # --- Body: big rounded torso ---
    body = [cx - 265 * S, H * 0.58, cx + 265 * S, H * 0.92]
    d.ellipse(body, fill=FUR)
    # belly shading: cream belly + soft side shadow
    d.ellipse([cx - 190 * S, H * 0.66, cx + 190 * S, H * 0.92], fill=CREAM)
    d.ellipse([cx - 265 * S, H * 0.58, cx + 265 * S, H * 0.92], outline=FUR_DARK, width=6 * S)
    # side shading arc on the body (right side darker)
    d.arc([cx - 265 * S, H * 0.58, cx + 265 * S, H * 0.92],
          start=300, end=60, fill=FUR_DARK, width=14 * S)
    # tabby stripes on the orange fur at the body sides (short, on fur only)
    for yy in (0.64, 0.71, 0.78):
        d.arc([cx - 262 * S, H * yy, cx - 175 * S, H * (yy + 0.07)],
              start=200, end=340, fill=FUR_DARK, width=9 * S)
        d.arc([cx + 175 * S, H * yy, cx + 262 * S, H * (yy + 0.07)],
              start=200, end=340, fill=FUR_DARK, width=9 * S)

    # --- White heart patch on the chest (the one distinguishing feature) ---
    # Pink heart slightly larger behind, white heart on top: one clean outline.
    def heart(dd, hxc, hyc, hr, fill):
        dd.ellipse([hxc - hr, hyc - hr * 0.9, hxc, hyc + hr * 0.2], fill=fill)
        dd.ellipse([hxc, hyc - hr * 0.9, hxc + hr, hyc + hr * 0.2], fill=fill)
        dd.polygon([(hxc - hr, hyc - hr * 0.15), (hxc + hr, hyc - hr * 0.15),
                    (hxc, hyc + hr * 1.05)], fill=fill)

    hx, hy, hr = cx, H * 0.70, 52 * S
    heart(d, hx, hy, int(hr * 1.12), PINK)
    heart(d, hx, hy, hr, WHITE)

    # --- Head: big, slightly tilted (drawn on its own layer, rotated) ---
    head_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(head_layer)
    hcx, hcy = cx, H * 0.40
    hr_head = 235 * S
    # ears (behind head)
    for ex, sign in ((hcx - 165 * S, -1), (hcx + 165 * S, 1)):
        hd.polygon([(ex - 95 * S, hcy - 130 * S), (ex + sign * 55 * S, hcy - 265 * S),
                    (ex + 105 * S, hcy - 110 * S)], fill=FUR)
        hd.polygon([(ex - 95 * S, hcy - 130 * S), (ex + sign * 55 * S, hcy - 265 * S),
                    (ex + 105 * S, hcy - 110 * S)], outline=FUR_DARK, width=5 * S)
        # inner ear pink
        hd.polygon([(ex - 55 * S, hcy - 130 * S), (ex + sign * 35 * S, hcy - 215 * S),
                    (ex + 60 * S, hcy - 115 * S)], fill=PINK)
    # head circle + cheek fur tufts
    hd.ellipse([hcx - hr_head, hcy - hr_head, hcx + hr_head, hcy + hr_head], fill=FUR)
    hd.ellipse([hcx - hr_head, hcy - hr_head, hcx + hr_head, hcy + hr_head],
               outline=FUR_DARK, width=6 * S)
    # small cheek fur tufts (short, subtle)
    for sx in (-1, 1):
        for k in range(2):
            yy = hcy + (35 + k * 30) * S
            hd.polygon([(hcx + sx * hr_head * 0.97, yy - 10 * S),
                        (hcx + sx * (hr_head + 12 * S), yy),
                        (hcx + sx * hr_head * 0.97, yy + 10 * S)], fill=FUR)
    # forehead tabby stripes: three short vertical bars
    for off in (-62, 0, 62):
        hd.line([(hcx + off * S, hcy - 218 * S), (hcx + off * S, hcy - 168 * S)],
                fill=FUR_DARK, width=13 * S)
    # muzzle cream area
    hd.ellipse([hcx - 120 * S, hcy + 55 * S, hcx + 120 * S, hcy + 185 * S], fill=CREAM)
    # happy closed eyes: thick upward arcs (^^)
    for ex in (hcx - 95 * S, hcx + 95 * S):
        hd.arc([ex - 55 * S, hcy - 55 * S, ex + 55 * S, hcy + 55 * S],
               start=180, end=360, fill=LINE, width=16 * S)
        # tiny lashes at outer corners
        hd.line([(ex - 48 * S, hcy - 18 * S), (ex - 66 * S, hcy - 34 * S)],
                fill=LINE, width=7 * S)
    # blush
    for bx in (hcx - 150 * S, hcx + 150 * S):
        hd.ellipse([bx - 38 * S, hcy + 55 * S, bx + 38 * S, hcy + 95 * S],
                   fill=PINK + (170,))
    # nose: small pink triangle
    hd.polygon([(hcx - 32 * S, hcy + 78 * S), (hcx + 32 * S, hcy + 78 * S),
                (hcx, hcy + 112 * S)], fill=PINK_DARK)
    hd.polygon([(hcx - 32 * S, hcy + 78 * S), (hcx + 32 * S, hcy + 78 * S),
                (hcx, hcy + 112 * S)], outline=LINE, width=4 * S)
    # wide happy smile
    hd.arc([hcx - 75 * S, hcy + 95 * S, hcx + 75 * S, hcy + 185 * S],
           start=15, end=165, fill=LINE, width=10 * S)
    hd.line([(hcx, hcy + 112 * S), (hcx, hcy + 132 * S)], fill=LINE, width=8 * S)
    # whiskers (short, fine)
    for sx in (-1, 1):
        for k, (dy, tilt) in enumerate(((-10, -10), (12, 0), (32, 10))):
            y0 = hcy + (95 + dy) * S
            hd.line([(hcx + sx * 100 * S, y0),
                     (hcx + sx * 178 * S, y0 + tilt * S)],
                    fill=(120, 80, 55, 220), width=4 * S)
    # soft shading under the chin
    hd.arc([hcx - hr_head, hcy - hr_head, hcx + hr_head, hcy + hr_head],
           start=40, end=140, fill=FUR_DARK, width=12 * S)
    head_layer = head_layer.rotate(-4, resample=Image.BICUBIC, center=(hcx, hcy))
    img.paste(Image.alpha_composite(img.convert("RGBA"), head_layer).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # --- Raised waving paw (right side, in front of body) ---
    px, py = cx + 235 * S, H * 0.62
    d.ellipse([px - 62 * S, py - 78 * S, px + 62 * S, py + 78 * S], fill=FUR)
    d.ellipse([px - 62 * S, py - 78 * S, px + 62 * S, py + 78 * S],
              outline=FUR_DARK, width=5 * S)
    # paw pad (small) + toe lines
    d.ellipse([px - 26 * S, py - 48 * S, px + 26 * S, py - 2 * S], fill=PINK)
    for tx in (-28, 0, 28):
        d.line([(px + tx * S, py + 8 * S), (px + tx * S, py + 52 * S)],
               fill=FUR_DARK, width=5 * S)
    # motion lines of the wave
    for k in range(3):
        x0 = px + (95 + k * 22) * S
        d.arc([x0, py - 70 * S, x0 + 40 * S, py + 10 * S],
              start=270, end=90, fill=(200, 130, 70), width=7 * S)
    # resting paw on the left
    lx, ly = cx - 215 * S, H * 0.83
    d.ellipse([lx - 55 * S, ly - 38 * S, lx + 55 * S, ly + 38 * S], fill=FUR)
    d.ellipse([lx - 55 * S, ly - 38 * S, lx + 55 * S, ly + 38 * S],
              outline=FUR_DARK, width=5 * S)
    for tx in (-22, 0, 22):
        d.line([(lx + tx * S, ly - 5 * S), (lx + tx * S, ly + 30 * S)],
               fill=FUR_DARK, width=5 * S)

    # --- Downscale to 1024 for smooth anti-aliased result ---
    img = img.resize((1024, 1024), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
