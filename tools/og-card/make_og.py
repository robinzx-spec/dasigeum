#!/usr/bin/env python3
"""Render assets/og-doronyang.png, the 1200x630 link preview card.

    python3 tools/og-card/make_og.py [output.png]

Layout numbers are in the final 1200x630 space; the canvas is drawn at S x and
downsampled once at the end so every edge stays smooth. Pretendard (SIL OFL 1.1)
is downloaded once into tools/og-card/fonts/ when missing; needs Pillow + numpy.
"""
import os
import sys
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FONT_DIR = os.path.join(HERE, "fonts")
FONT_URL = ("https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/"
            "pretendard/dist/public/static/Pretendard-%s.otf")

S = 3
W, H = 1200 * S, 630 * S

_fonts = {}
def F(weight, size):
    """Font at drawing resolution (size is in final-image pixels)."""
    key = (weight, size)
    if key not in _fonts:
        path = os.path.join(FONT_DIR, "Pretendard-%s.otf" % weight)
        if not os.path.exists(path):
            os.makedirs(FONT_DIR, exist_ok=True)
            urllib.request.urlretrieve(FONT_URL % weight, path)
        _fonts[key] = ImageFont.truetype(path, int(round(size * S)))
    return _fonts[key]

# ---------------------------------------------------------------- canvas
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = (xx / W * 0.5 + yy / H * 0.5)
c0 = np.array([251, 247, 242], dtype=np.float32)   # #FBF7F2
c1 = np.array([242, 233, 221], dtype=np.float32)   # #F2E9DD
base = c0[None, None, :] + (c1 - c0)[None, None, :] * t[:, :, None]
img = Image.fromarray(base.astype(np.uint8), "RGB").convert("RGBA")
d = ImageDraw.Draw(img, "RGBA")

def ellipse(cx, cy, rx, ry=None, **kw):
    ry = rx if ry is None else ry
    d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], **kw)

ellipse(1026, 206, 340, fill=(242, 232, 221, 255))

glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow, "RGBA").ellipse(
    [(1026 - 292) * S, (206 - 292) * S, (1026 + 292) * S, (206 + 292) * S],
    fill=(255, 253, 249, 175))
img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(26 * S)))
d = ImageDraw.Draw(img, "RGBA")
ellipse(1026, 202, 334, outline=(201, 123, 99, 42), width=int(2.2 * S))

# ---------------------------------------------------------------- text utils
def tw(label, font, track=0.0):
    if not label:
        return 0.0
    return sum(font.getlength(ch) for ch in label) / S + track * (len(label) - 1)

def put(x, baseline, label, font, fill, track=0.0):
    """Left-baseline text, coordinates in final-image pixels."""
    cx = x * S
    tr = track * S
    for ch in label:
        d.text((cx, baseline * S), ch, font=font, fill=fill, anchor="ls")
        cx += font.getlength(ch) + tr
    return cx / S

def pill(x, y, h, label, font, fg, bg, border, pad_l, pad_r, dot=None, gap=0):
    w = pad_l + (dot[0] * 2 + gap if dot else 0) + tw(label, font) + pad_r
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=(h / 2) * S,
                        fill=bg, outline=border, width=max(1, int(1.2 * S)))
    tx = x + pad_l
    if dot:
        r, col = dot
        ellipse(tx + r, y + h / 2, r, fill=col)
        tx += 2 * r + gap
    bb = font.getbbox(label)
    cap = (bb[3] - bb[1]) / S
    put(tx, y + h / 2 + cap * 0.34, label, font, fg)
    return w

# ---------------------------------------------------------------- eyebrow
X = 84
ey = F("SemiBold", 20)
pill(X, 86, 46, "쇼핑 리워드 × 길고양이 기부", ey, (117, 71, 53, 255),
     (255, 253, 249, 255), (231, 222, 210, 255), 21, 24,
     dot=(4.5, (201, 123, 99, 255)), gap=12)

# ---------------------------------------------------------------- headline
hf = F("ExtraBold", 92)
tr = -2.6
l1, l2 = "모은 냥을,", "길냥이에게"
w2 = tw(l2, hf, tr)
ink = (hf.getbbox(l2)[3] - hf.getbbox(l2)[1]) / S
b1, b2 = 240, 352

# warm marker highlight behind the second line
d.rounded_rectangle([(X - 3) * S, (b2 - ink * 0.30) * S, (X + w2 + 4) * S, (b2 + 5) * S],
                    radius=9 * S, fill=(243, 217, 200, 235))
put(X, b1, l1, hf, (47, 42, 38, 255), tr)
put(X, b2, l2, hf, (47, 42, 38, 255), tr)

# ---------------------------------------------------------------- subtitle
sf = F("Medium", 25)
bf = F("Bold", 25)
put(X, 416, "쇼핑하고, 출석하고, 모은 냥을", sf, (108, 98, 89, 255), -0.3)
x = put(X, 458, "1냥 = 1원", bf, (117, 71, 53, 255), -0.3)
put(x, 458, "처럼 모아 사료·치료·TNR·구조에 씁니다", sf, (108, 98, 89, 255), -0.3)

# ---------------------------------------------------------------- mascot
def resize_rgba(im, size):
    """Resize a cut-out image without bleeding the white of transparent pixels."""
    a = np.asarray(im).astype(np.float32)
    alpha = a[..., 3:4] / 255.0
    pm = Image.fromarray(np.concatenate([a[..., :3] * alpha, a[..., 3:4]], -1).astype(np.uint8), "RGBA")
    pm = pm.resize(size, Image.LANCZOS)
    b = np.asarray(pm).astype(np.float32)
    al = np.clip(b[..., 3:4] / 255.0, 1e-6, 1.0)
    rgb = np.clip(b[..., :3] / al, 0, 255)
    return Image.fromarray(np.concatenate([rgb, b[..., 3:4]], -1).astype(np.uint8), "RGBA")

cat = Image.open(os.path.join(ROOT, "assets", "tanyu", "tanyu-hero.webp")).convert("RGBA")
ch = int(552 * S)
cat = resize_rgba(cat, (ch, ch))
cat_x, cat_y = int(1148 * S) - ch, int(640 * S) - ch

shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
shadow.paste(Image.new("RGBA", cat.size, (117, 71, 53, 115)),
             (cat_x, cat_y + int(14 * S)), cat)
img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(15 * S)))
img.alpha_composite(cat, (cat_x, cat_y))
d = ImageDraw.Draw(img, "RGBA")

# ---------------------------------------------------------------- brand row
BY = 566
nf = F("ExtraBold", 38)
put(X, BY, "도로냥", nf, (47, 42, 38, 255), -1.0)
nw = tw("도로냥", nf, -1.0)
ef = F("SemiBold", 14)
ex = X + nw + 13
for ch in "DORONYANG":
    d.text((ex * S, (BY - 3) * S), ch, font=ef, fill=(157, 146, 136, 255), anchor="ls")
    ex += (ef.getlength(ch) / S) + 3.4
d.line([(X + 340) * S, (BY - 24) * S, (X + 340) * S, (BY + 4) * S],
       fill=(223, 212, 198, 255), width=max(1, int(1.3 * S)))
pill(X + 366, BY - 22, 34, "냥 기부 · 기프티콘 교환", F("Bold", 16),
     (104, 132, 102, 255), (255, 255, 255, 165), (163, 189, 160, 255), 15, 17)

out = img.convert("RGB").resize((1200, 630), Image.LANCZOS)
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets", "og-doronyang.png")
out.save(path, "PNG", optimize=True)
print("saved", path, out.size)
