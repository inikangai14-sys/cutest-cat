#!/usr/bin/env python3
"""Cutest Cat Photo Contest — original illustration, drawn fresh with PIL.

An orange tabby cat, drawn entirely in code (no photo, no copied image):
big head tilted ~9 degrees, happy closed eyes, slightly open smile, one paw
raised in a wave holding a mini yarn ball on a string, and a single
distinguishing feature: a white heart-shaped patch on its chest.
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
    # NOTE: base fill is GLOW at alpha 0 (not transparent black) — blurring a
    # (0,0,0,0) layer drags black into the edge and leaves a grey-brown ring.
    glow = Image.new("RGBA", (W, H), GLOW + (0,))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W * 0.16, H * 0.08, W * 0.84, H * 0.76], fill=GLOW + (255,))
    glow = glow.filter(ImageFilter.GaussianBlur(110 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    cx = W // 2
    # Ground shadow (soft ellipse under the cat)
    sh = Image.new("RGBA", (W, H), (180, 110, 60, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([cx - 310 * S, H * 0.855, cx + 310 * S, H * 0.935], fill=(180, 110, 60, 105))
    sd.ellipse([cx - 210 * S, H * 0.875, cx + 210 * S, H * 0.925], fill=(170, 100, 55, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(16 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # --- Tail: ONE smooth continuous cubic Bezier curve (no angled segments) ---
    # Base tucked inside the body so the tail grows out of it; tip curls back
    # toward the body with a rounded end. A wider dark pass underneath gives
    # the curve a clean outline that follows the bend.
    def bezier(p0, p1, p2, p3, n=90):
        pts = []
        for i in range(n + 1):
            t = i / n
            mt = 1 - t
            pts.append((mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0]
                        + 3 * mt * t * t * p2[0] + t ** 3 * p3[0],
                        mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1]
                        + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]))
        return pts

    tail_pts = bezier((cx - 185 * S, H * 0.87), (cx - 350 * S, H * 0.91),
                      (cx - 400 * S, H * 0.70), (cx - 322 * S, H * 0.52))
    # Fill the stroked curve as ONE offset polygon per side: drawing a wide
    # polyline leaves scalloped/dashed joints along the edge. The dark
    # polygon underneath is the outline; the fur polygon sits on top.
    def stroke_polygon(pts, half_w):
        left, right = [], []
        for i, (x, y) in enumerate(pts):
            (x0, y0), (x1, y1) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
            dx, dy = x1 - x0, y1 - y0
            ln = math.hypot(dx, dy) or 1
            nx, ny = -dy / ln * half_w, dx / ln * half_w
            left.append((x + nx, y + ny))
            right.append((x - nx, y - ny))
        return left + right[::-1]

    d.polygon(stroke_polygon(tail_pts, 33 * S), fill=FUR_DARK)
    d.polygon(stroke_polygon(tail_pts, 28 * S), fill=FUR)
    # rounded tip cap: dark ring + fur centre, merges with the curve
    tx, ty = tail_pts[-1]
    d.ellipse([tx - 33 * S, ty - 33 * S, tx + 33 * S, ty + 33 * S], fill=FUR_DARK)
    d.ellipse([tx - 28 * S, ty - 28 * S, tx + 28 * S, ty + 28 * S], fill=FUR)
    # tabby bands across the tail, perpendicular to the curve at each point
    for tt in (0.30, 0.55, 0.78):
        i = int(tt * 90)
        (x0, y0), (x1, y1) = tail_pts[max(i - 1, 0)], tail_pts[min(i + 1, 90)]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        mx, my = tail_pts[i]
        d.line([(mx - nx * 24 * S, my - ny * 24 * S),
                (mx + nx * 24 * S, my + ny * 24 * S)],
               fill=FUR_DARK, width=10 * S)

    # --- Body: big rounded torso ---
    body = [cx - 265 * S, H * 0.58, cx + 265 * S, H * 0.92]
    d.ellipse(body, fill=FUR)
    # belly shading: cream belly + soft side shadow
    d.ellipse([cx - 190 * S, H * 0.66, cx + 190 * S, H * 0.92], fill=CREAM)
    d.ellipse([cx - 265 * S, H * 0.58, cx + 265 * S, H * 0.92], outline=FUR_DARK, width=6 * S)
    # side shading arc on the body (right side darker)
    d.arc([cx - 265 * S, H * 0.58, cx + 265 * S, H * 0.92],
          start=300, end=60, fill=FUR_DARK, width=22 * S)
    # tabby stripes on the orange fur at the body sides (short, on fur only)
    for yy in (0.64, 0.71, 0.78):
        d.arc([cx - 262 * S, H * yy, cx - 175 * S, H * (yy + 0.07)],
              start=200, end=340, fill=FUR_DARK, width=9 * S)
        d.arc([cx + 175 * S, H * yy, cx + 262 * S, H * (yy + 0.07)],
              start=200, end=340, fill=FUR_DARK, width=9 * S)

    # --- Soft fur shading (stepped alpha, no blur: blur on a transparent
    # black base drags grey into the edges — see the background glow note) ---
    # light wash on the left flank, darker wash on the right flank
    # (kept off the belly centre so the cream stays clean)
    # v5: alphas raised ~1.8x so the gradient reads as real fur shading,
    # not a whisper — the juri's one unfinished point from v4.
    for inset, alpha in ((0, 72), (14, 58), (28, 44), (42, 30), (56, 16)):
        d.ellipse([cx - 265 * S + inset * S, H * 0.60 + inset * S * 0.5,
                   cx - 90 * S - inset * S, H * 0.92 - inset * S * 0.5],
                  fill=FUR_LIGHT + (alpha,))
        d.ellipse([cx + 90 * S + inset * S, H * 0.60 + inset * S * 0.5,
                   cx + 265 * S - inset * S, H * 0.92 - inset * S * 0.5],
                  fill=FUR_DARK + (alpha,))
    # soft shadow under the chin (the head, pasted later, covers its top half)
    # v5: deeper + slightly taller so the shadow reads below the chin.
    for inset, alpha in ((0, 95), (22, 58), (44, 30)):
        d.ellipse([cx - 170 * S + inset * S, H * 0.585 + inset * S * 0.4,
                   cx + 170 * S - inset * S, H * 0.68 - inset * S * 0.4],
                  fill=FUR_DARK + (alpha,))
    # soft shadow under the waving paw (paw is drawn later, on top)
    d.ellipse([cx + 165 * S, H * 0.665, cx + 305 * S, H * 0.715],
              fill=FUR_DARK + (38,))
    # fine fur tufts on the body flanks (v5: one extra mid row for texture)
    for sx in (-1, 1):
        for yy in (0.68, 0.74, 0.80):
            d.polygon([(cx + sx * 262 * S, H * yy - 10 * S),
                       (cx + sx * 280 * S, H * yy),
                       (cx + sx * 262 * S, H * yy + 10 * S)], fill=FUR)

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
        # tiny fur tuft at the ear tip
        tipx, tipy = ex + sign * 55 * S, hcy - 265 * S
        hd.polygon([(tipx - 14 * S, tipy + 16 * S), (tipx, tipy - 16 * S),
                    (tipx + 14 * S, tipy + 16 * S)], fill=FUR)
    # head circle + cheek fur tufts
    hd.ellipse([hcx - hr_head, hcy - hr_head, hcx + hr_head, hcy + hr_head], fill=FUR)
    hd.ellipse([hcx - hr_head, hcy - hr_head, hcx + hr_head, hcy + hr_head],
               outline=FUR_DARK, width=6 * S)
    # small cheek fur tufts (short, subtle)
    for sx in (-1, 1):
        for k in range(3):
            yy = hcy + (35 + k * 30) * S
            hd.polygon([(hcx + sx * hr_head * 0.97, yy - 10 * S),
                        (hcx + sx * (hr_head + 16 * S), yy),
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
    # slightly open happy mouth: dark open shape + a hint of tongue,
    # so the smile reads as a living expression, not a drawn line
    hd.pieslice([hcx - 30 * S, hcy + 124 * S, hcx + 30 * S, hcy + 180 * S],
                start=0, end=180, fill=(166, 72, 72))
    hd.pieslice([hcx - 15 * S, hcy + 150 * S, hcx + 15 * S, hcy + 178 * S],
                start=0, end=180, fill=PINK)
    # whiskers (short, fine)
    for sx in (-1, 1):
        for k, (dy, tilt) in enumerate(((-10, -10), (12, 0), (32, 10))):
            y0 = hcy + (95 + dy) * S
            hd.line([(hcx + sx * 100 * S, y0),
                     (hcx + sx * 178 * S, y0 + tilt * S)],
                    fill=(120, 80, 55, 220), width=4 * S)
    # soft shading under the chin (v5: thicker so the jaw reads rounded)
    hd.arc([hcx - hr_head, hcy - hr_head, hcx + hr_head, hcy + hr_head],
           start=40, end=140, fill=FUR_DARK, width=18 * S)
    head_layer = head_layer.rotate(-9, resample=Image.BICUBIC, center=(hcx, hcy))
    img.paste(Image.alpha_composite(img.convert("RGBA"), head_layer).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # --- Raised waving paw (right side, in front of body) ---
    px, py = cx + 235 * S, H * 0.62
    d.ellipse([px - 62 * S, py - 78 * S, px + 62 * S, py + 78 * S], fill=FUR)
    d.ellipse([px - 62 * S, py - 78 * S, px + 62 * S, py + 78 * S],
              outline=FUR_DARK, width=5 * S)
    # paw pad: one main bean + three little toe beans (not a plain oval)
    d.ellipse([px - 30 * S, py - 26 * S, px + 30 * S, py + 20 * S], fill=PINK)
    d.ellipse([px - 30 * S, py - 26 * S, px + 30 * S, py + 20 * S],
              outline=PINK_DARK, width=3 * S)
    for (bx, by) in ((px - 32 * S, py - 50 * S), (px, py - 58 * S),
                     (px + 32 * S, py - 50 * S)):
        d.ellipse([bx - 12 * S, by - 13 * S, bx + 12 * S, by + 13 * S], fill=PINK)
    # short toe lines under the pad
    for tx in (-28, 0, 28):
        d.line([(px + tx * S, py + 30 * S), (px + tx * S, py + 56 * S)],
               fill=FUR_DARK, width=5 * S)
    # motion lines of the wave
    for k in range(3):
        x0 = px + (95 + k * 22) * S
        d.arc([x0, py - 70 * S, x0 + 40 * S, py + 10 * S],
              start=270, end=90, fill=(200, 130, 70), width=7 * S)
    # --- One small fresh moment: a mini yarn ball dangling from the waving paw ---
    YARN = (238, 118, 128)
    YARN_DARK = (205, 85, 95)
    ybx, yby = cx + 305 * S, H * 0.79
    # string: gentle curve from the paw's lower edge down to the ball
    str_pts = []
    for i in range(21):
        t = i / 20
        mt = 1 - t
        str_pts.append((mt * mt * (px + 28 * S) + 2 * mt * t * (px + 78 * S)
                        + t * t * ybx,
                        mt * mt * (py + 60 * S) + 2 * mt * t * (py + 96 * S)
                        + t * t * (yby - 28 * S)))
    d.line(str_pts, fill=YARN_DARK, width=4 * S, joint="curve")
    d.ellipse([ybx - 30 * S, yby - 30 * S, ybx + 30 * S, yby + 30 * S], fill=YARN)
    d.ellipse([ybx - 30 * S, yby - 30 * S, ybx + 30 * S, yby + 30 * S],
              outline=YARN_DARK, width=4 * S)
    # yarn wraps: three curved arcs across the ball
    d.arc([ybx - 30 * S, yby - 30 * S, ybx + 30 * S, yby + 30 * S],
          start=200, end=340, fill=YARN_DARK, width=5 * S)
    d.arc([ybx - 26 * S, yby - 26 * S, ybx + 26 * S, yby + 26 * S],
          start=20, end=160, fill=YARN_DARK, width=5 * S)
    d.arc([ybx - 22 * S, yby - 22 * S, ybx + 22 * S, yby + 22 * S],
          start=100, end=250, fill=YARN_DARK, width=5 * S)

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
