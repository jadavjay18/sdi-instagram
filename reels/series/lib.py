"""Shared kit for the SuperDealsIndia x Baggu ad series."""
import math, random, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
SS = 2
FPS = 30
FONT_B = os.path.join(HERE, "assets", "fonts", "Poppins-Bold.ttf")
FONT_M = os.path.join(HERE, "assets", "fonts", "Poppins-Medium.ttf")

# ---- site theme (sampled from superdealsind.com)
SITE_NAVY = (27, 36, 64)
SITE_NAVY2 = (38, 52, 100)
AMBER = (239, 160, 11)
WA_GREEN = (31, 175, 90)
PINKM = (226, 74, 140)
SKY = (76, 173, 249)
VIOLET = (121, 96, 243)

# ---- character / drawing palette
NAVY = (30, 39, 72)
ORANGE = (247, 146, 22)
ORANGE_D = (214, 110, 6)
ORANGE_L = (255, 196, 102)
WHITE = (255, 255, 255)
TEAL = (25, 181, 165)
CHEEK = (255, 104, 118)
YELLOW = (255, 210, 63)
RED = (232, 62, 54)
GREEN = (20, 158, 72)
MOUTH = (122, 30, 46)
TONGUE = (255, 128, 140)
GREY = (128, 132, 152)

_fc = {}


def font(sz, path=FONT_B):
    sz = max(1, int(round(sz * SS)))
    key = (sz, path)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(path, sz)
    return _fc[key]


def text_w(s, sz, path=FONT_B):
    return font(sz, path).getlength(s) / SS


def fit_size(s, sz, maxw, path=FONT_B):
    while sz > 6 and text_w(s, sz, path) > maxw:
        sz -= 1
    return sz


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c0, c1, t):
    t = clamp(t)
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c0, c1))


def seg(t, a, b):
    return clamp((t - a) / (b - a))


def ease_io(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = clamp(t)
    return t ** 3


def ease_back(t, s=1.9):
    t = clamp(t)
    t -= 1
    return t * t * ((s + 1) * t + s) + 1


def bounce(t):
    t = clamp(t)
    n1, d1 = 7.5625, 2.75
    if t < 1 / d1:
        return n1 * t * t
    if t < 2 / d1:
        t -= 1.5 / d1
        return n1 * t * t + 0.75
    if t < 2.5 / d1:
        t -= 2.25 / d1
        return n1 * t * t + 0.9375
    t -= 2.625 / d1
    return n1 * t * t + 0.984375


def jump_arc(p, h):
    p = clamp(p)
    return h * 4 * p * (1 - p)


class Cv:
    def __init__(self, base):
        self.im = base.copy()
        self.d = ImageDraw.Draw(self.im)

    @staticmethod
    def w(v):
        return max(1, int(round(v * SS)))

    def ell(self, cx, cy, rx, ry, fill=None, outline=None, width=0):
        if rx <= 0.3 or ry <= 0.3:
            return
        self.d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS],
                       fill=fill, outline=outline, width=self.w(width) if outline else 0)

    def rrect(self, x0, y0, x1, y1, r, fill=None, outline=None, width=0, corners=None):
        if x1 - x0 < 1 or y1 - y0 < 1:
            return
        r = max(0, min(r, (x1 - x0) / 2 - 0.5, (y1 - y0) / 2 - 0.5))
        self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=r * SS, fill=fill,
                                 outline=outline, width=self.w(width) if outline else 0, corners=corners)

    def rect(self, x0, y0, x1, y1, fill):
        if x1 - x0 < 0.5 or y1 - y0 < 0.5:
            return
        self.d.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=fill)

    def line(self, pts, fill, width, caps=True):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.line(p, fill=fill, width=self.w(width), joint="curve")
        if caps:
            r = width / 2
            for (x, y) in (pts[0], pts[-1]):
                self.ell(x, y, r, r, fill=fill)

    def arc(self, cx, cy, rx, ry, a0, a1, fill, width, caps=False):
        if rx <= 0.5 or ry <= 0.5:
            return
        self.d.arc([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], a0, a1,
                   fill=fill, width=self.w(width))
        if caps:
            for a in (a0, a1):
                ar = math.radians(a)
                px = cx + (rx - width / 2) * math.cos(ar)
                py = cy + (ry - width / 2) * math.sin(ar)
                self.ell(px, py, width / 2, width / 2, fill=fill)

    def chord(self, cx, cy, rx, ry, a0, a1, fill, outline=None, width=0):
        if rx <= 0.5 or ry <= 0.5:
            return
        self.d.chord([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], a0, a1,
                     fill=fill, outline=outline, width=self.w(width) if outline else 0)

    def pieslice(self, cx, cy, rx, ry, a0, a1, fill, outline=None, width=0):
        if rx <= 0.5 or ry <= 0.5:
            return
        self.d.pieslice([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], a0, a1,
                        fill=fill, outline=outline, width=self.w(width) if outline else 0)

    def poly(self, pts, fill=None, outline=None, width=0):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill, outline=outline,
                       width=self.w(width) if outline else 0)

    def text(self, x, y, s, sz, fill, anchor="mm", path=FONT_B):
        if sz < 2:
            return
        self.d.text((x * SS, y * SS), s, font=font(sz, path), fill=fill, anchor=anchor)

    def paste_center(self, layer, cx, cy):
        lw, lh = layer.size
        self.im.paste(layer, (int(round(cx * SS - lw / 2)), int(round(cy * SS - lh / 2))), layer)

    def out(self):
        return self.im.reduce(SS)


def star_pts(cx, cy, ro, ri, n=5, rot=-90):
    pts = []
    for i in range(2 * n):
        r = ro if i % 2 == 0 else ri
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def bolt(c, x, y, s, fill, outline=None):
    """Lightning bolt icon centred at x,y, height ~2s."""
    pts = [(0.15, -1.0), (-0.55, 0.12), (-0.05, 0.12), (-0.25, 1.0), (0.55, -0.15), (0.05, -0.15), (0.35, -1.0)]
    c.poly([(x + px * s, y + py * s) for px, py in pts], fill=fill, outline=outline, width=2 if outline else 0)


def arrow_right(c, x, y, s, col, width):
    c.line([(x - s, y), (x + s, y)], col, width)
    c.line([(x + s * 0.35, y - s * 0.6), (x + s, y), (x + s * 0.35, y + s * 0.6)], col, width)


def check_mark(c, x, y, s, col, width):
    c.line([(x - s, y), (x - s * 0.3, y + s * 0.7), (x + s, y - s * 0.7)], col, width)


def chat_icon(c, x, y, r, fill, inner):
    """Generic round chat bubble (not any brand's logo)."""
    c.ell(x, y, r, r, fill=fill)
    c.poly([(x - r * 0.75, y + r * 0.45), (x - r * 0.95, y + r * 1.05), (x - r * 0.25, y + r * 0.82)], fill=fill)
    for i in (-1, 0, 1):
        c.ell(x + i * r * 0.42, y, r * 0.13, r * 0.13, fill=inner)


# ---------------------------------------------------------------- backgrounds
def make_bg(c0, c1, floor_y=None, floor=None, floor_line=None, blobs=()):
    h, w = H * SS, W * SS
    t = np.linspace(0, 1, h)[:, None]
    arr = np.array(c0, float)[None, :] * (1 - t) + np.array(c1, float)[None, :] * t
    img = np.repeat(arr[:, None, :], w, axis=1).astype(np.uint8)
    if floor_y is not None:
        fy = int(floor_y * SS)
        tf = np.linspace(0, 1, h - fy)[:, None]
        f0 = np.array(floor, float)
        farr = f0[None, :] * (1 - tf) + (f0 * 0.93)[None, :] * tf
        img[fy:, :, :] = farr[:, None, :].astype(np.uint8)
    im = Image.fromarray(img)
    c = Cv(im)
    for (x, y, r, col) in blobs:
        c.ell(x, y, r, r, fill=col)
    if floor_y is not None and floor_line is not None:
        c.line([(0, floor_y), (W, floor_y)], floor_line, 6, caps=False)
    return c.im


# ---------------------------------------------------------------- Baggu
def heart_pts(x, y, r):
    pts = []
    for i in range(40):
        t = i / 40 * 2 * math.pi
        hx = 16 * math.sin(t) ** 3
        hy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((x + hx * r / 17, y + hy * r / 17))
    return pts


def baggu(c, x, y, k=1.0, squash=0.0, lift=0.0, look=(0, 0), eyes="normal", mouth="smile",
          arms=(15, 15), walk=None, sweat=0, tt=0.0, shadow=None, wig=0.0, blush=True,
          hat=None, glasses=False, splash=0.0, hide_below=None, splash_col=(96, 176, 58)):
    s = squash
    bw = 300 * k * (1 + 0.55 * s)
    bh = 340 * k * (1 - s)
    L = 70 * k * (1 - 0.5 * max(0.0, s))
    lx, ly = look
    if shadow is not None:
        sh = 1 / (1 + max(0.0, lift) / 220)
        c.ell(x, y + 3 * k, bw * 0.62 * sh, 20 * k * sh, fill=shadow)
    yb = y - L - lift
    yt = yb - bh
    x0, x1 = x - bw / 2, x + bw / 2

    hips = [x - 50 * k, x + 50 * k]
    if walk is not None:
        dl, dr = 30 * k * math.sin(walk), -30 * k * math.sin(walk)
        ll, lr = 20 * k * max(0, math.cos(walk)), 20 * k * max(0, -math.cos(walk))
    else:
        dl = dr = ll = lr = 0
    spread = 30 * k * max(0.0, s)
    for hx, dx, lf, side in ((hips[0], dl, ll, -1), (hips[1], dr, lr, 1)):
        fx = hx + dx + side * spread
        fy = y - lift - lf
        c.line([(hx, yb - 6 * k), (fx, fy - 14 * k)], NAVY, 16 * k)
        c.ell(fx + side * 6 * k, fy - 14 * k, 32 * k, 17 * k, fill=TEAL, outline=NAVY, width=5 * k)
        c.line([(fx + side * 6 * k - 22 * k, fy - 6 * k), (fx + side * 6 * k + 22 * k, fy - 6 * k)], WHITE, 4 * k)

    hr = 62 * k * (1 - 0.35 * s) * (1 + 0.06 * wig)
    for hxo in (-58, 58):
        c.arc(x + hxo * k * (1 + 0.4 * s), yt + 8 * k, 38 * k * (1 + 0.3 * s), hr, 180, 360, NAVY, 13 * k)

    r = 36 * k
    gus = 44 * k * (1 + 0.55 * s)
    c.rrect(x0, yt, x1, yb, r, fill=ORANGE_D)
    c.rrect(x0, yt, x1 - gus, yb, r, fill=ORANGE, corners=(True, False, False, True))
    band = 46 * k * (1 - 0.4 * s)
    c.rrect(x0, yt, x1, yt + band, r, fill=ORANGE_L, corners=(True, True, False, False))
    c.line([(x0 + 4 * k, yt + band), (x1 - 4 * k, yt + band)], NAVY, 5 * k, caps=False)
    c.rrect(x0, yt, x1, yb, r, outline=NAVY, width=7 * k)

    eo = 64 * k * (1 + 0.35 * s)
    ey = yt + band + (bh - band) * 0.34
    erx, ery = 40 * k, 48 * k * (1 - 0.3 * max(0.0, s))
    for side in (-1, 1):
        ex = x + side * eo + lx * 6 * k
        e = eyes
        if e in ("normal", "wide", "tired"):
            f = 1.18 if e == "wide" else 1.0
            c.ell(ex, ey, erx * f, ery * f, fill=WHITE, outline=NAVY, width=5 * k)
            pr = (13 if e == "wide" else 19) * k
            px = ex + lx * 14 * k
            py = ey + ly * 16 * k + (8 * k if e == "tired" else 0)
            c.ell(px, py, pr, pr, fill=NAVY)
            c.ell(px - pr * 0.35, py - pr * 0.4, pr * 0.32, pr * 0.32, fill=WHITE)
            if e == "tired":
                c.chord(ex, ey, erx + 1 * k, ery + 1 * k, 180, 360, fill=ORANGE, outline=NAVY, width=5 * k)
        elif e == "happy":
            c.arc(ex, ey + 12 * k, 30 * k, 26 * k, 200, 340, NAVY, 9 * k, caps=True)
        elif e == "shut":
            c.line([(ex - 28 * k, ey + 8 * k), (ex + 28 * k, ey + 8 * k)], NAVY, 8 * k)
        elif e == "squeeze":
            c.line([(ex + side * 24 * k, ey - 10 * k), (ex - side * 22 * k, ey + 6 * k), (ex + side * 24 * k, ey + 22 * k)],
                   NAVY, 8 * k)
        elif e == "spiral":
            c.ell(ex, ey, erx, ery, fill=WHITE, outline=NAVY, width=5 * k)
            pts = []
            for i in range(44):
                th = i * 0.42 + tt * 9 * side
                rr = (2 + i * 0.72) * k
                pts.append((ex + rr * math.cos(th), ey + rr * math.sin(th) * (ery / erx)))
            c.line(pts, NAVY, 5 * k, caps=False)
        elif e == "star":
            pulse = 1 + 0.12 * math.sin(tt * 14)
            c.poly(star_pts(ex, ey, 54 * k * pulse, 24 * k * pulse, rot=-90 + 8 * math.sin(tt * 6)),
                   fill=YELLOW, outline=NAVY, width=5 * k)
            c.ell(ex - 10 * k, ey - 12 * k, 7 * k, 7 * k, fill=WHITE)
        elif e == "heart":
            pulse = 1 + 0.15 * abs(math.sin(tt * 8))
            c.poly(heart_pts(ex, ey + 4 * k, 46 * k * pulse), fill=(238, 52, 92), outline=NAVY, width=5 * k)
            c.ell(ex - 14 * k, ey - 8 * k, 7 * k, 7 * k, fill=WHITE)

    if glasses:
        gy = ey + 2 * k
        for side in (-1, 1):
            ex = x + side * eo
            c.rrect(ex - 50 * k, gy - 30 * k, ex + 50 * k, gy + 32 * k, 22 * k, fill=(34, 36, 58), outline=NAVY, width=5 * k)
            c.line([(ex - 30 * k, gy - 12 * k), (ex - 10 * k, gy - 22 * k)], (120, 130, 170), 6 * k)
        c.line([(x - eo + 50 * k, gy - 8 * k), (x + eo - 50 * k, gy - 8 * k)], NAVY, 8 * k)

    mx = x + lx * 8 * k
    my = yt + band + (bh - band) * 0.66
    if blush:
        for side in (-1, 1):
            c.ell(x + side * (eo + 40 * k), my - 18 * k, 22 * k, 13 * k, fill=CHEEK)
    if mouth == "smile":
        c.arc(mx, my - 14 * k, 40 * k, 30 * k, 25, 155, NAVY, 8 * k, caps=True)
    elif mouth == "big":
        c.pieslice(mx, my - 6 * k, 50 * k, 40 * k, 0, 180, fill=MOUTH, outline=NAVY, width=6 * k)
        c.chord(mx, my + 20 * k, 24 * k, 12 * k, 0, 360, fill=TONGUE)
    elif mouth == "o":
        c.ell(mx, my, 17 * k, 21 * k, fill=MOUTH, outline=NAVY, width=5 * k)
    elif mouth == "frown":
        c.arc(mx, my + 16 * k, 34 * k, 22 * k, 205, 335, NAVY, 8 * k, caps=True)
    elif mouth == "wavy":
        pts = [(mx - 38 * k + i * 76 * k / 16, my + 7 * k * math.sin(i * math.pi / 2)) for i in range(17)]
        c.line(pts, NAVY, 6 * k)
    elif mouth == "flat":
        c.line([(mx - 26 * k, my), (mx + 26 * k, my)], NAVY, 7 * k)
    elif mouth == "smirk":
        c.arc(mx + 10 * k, my - 10 * k, 34 * k, 22 * k, 20, 120, NAVY, 8 * k, caps=True)

    if splash > 0:
        sc = splash
        red = splash_col
        for (dx, dy, rr) in ((-62, -10, 26), (-30, 22, 18), (40, -30, 22), (70, 10, 16), (0, -48, 14), (-80, 34, 12), (22, 40, 12)):
            c.ell(x + dx * k, ey + dy * k, rr * k * sc, rr * k * sc, fill=red)
        for (dx, ln) in ((-62, 60), (40, 46), (-30, 40)):
            c.rrect(x + dx * k - 7 * k * sc, ey, x + dx * k + 7 * k * sc, ey + ln * k * sc, 7 * k * sc, fill=red)

    if hat == "chef":
        hy = yt + 6 * k
        for (dx, dy, rr) in ((-52, -62, 46), (52, -62, 46), (0, -88, 56)):
            c.ell(x + dx * k, hy + dy * k, rr * k + 6 * k, rr * k + 6 * k, fill=NAVY)
        for (dx, dy, rr) in ((-52, -62, 46), (52, -62, 46), (0, -88, 56)):
            c.ell(x + dx * k, hy + dy * k, rr * k, rr * k, fill=WHITE)
        c.rrect(x - 78 * k, hy - 40 * k, x + 78 * k, hy + 8 * k, 10 * k, fill=WHITE, outline=NAVY, width=6 * k)

    sy = yt + bh * 0.6
    hands = []
    for side, a in ((-1, arms[0]), (1, arms[1])):
        sx = (x0 + 6 * k) if side < 0 else (x1 - 6 * k)
        ar = math.radians(a)
        hx = sx + side * math.sin(ar) * 100 * k
        hy = sy + math.cos(ar) * 100 * k
        c.line([(sx, sy), (hx, hy)], NAVY, 15 * k)
        c.ell(hx, hy, 17 * k, 17 * k, fill=NAVY)
        hands.append((hx, hy))

    for i in range(sweat):
        ph = (tt * 1.1 + i * 0.45) % 1.0
        dx = x1 + 8 * k + i * 26 * k
        dy = yt + 20 * k + ph * 110 * k
        rr = 15 * k * (1 - 0.3 * ph)
        col = (118, 204, 255)
        c.ell(dx, dy, rr, rr, fill=col)
        c.poly([(dx - rr * 0.88, dy - rr * 0.45), (dx + rr * 0.88, dy - rr * 0.45), (dx, dy - rr * 2.3)], fill=col)
        c.ell(dx - rr * 0.3, dy - rr * 0.1, rr * 0.28, rr * 0.28, fill=WHITE)
    return dict(handL=hands[0], handR=hands[1], top=yt, x0=x0, x1=x1, yb=yb, ey=ey, mouth_y=my)


def magnifier(c, hx, hy, ang, k=1.0):
    a = math.radians(ang)
    hl, R = 52 * k, 44 * k
    ex, ey = hx + math.cos(a) * hl, hy + math.sin(a) * hl
    lx, ly = hx + math.cos(a) * (hl + R), hy + math.sin(a) * (hl + R)
    c.line([(hx, hy), (ex, ey)], (128, 78, 42), 15 * k)
    c.ell(lx, ly, R, R, fill=(214, 240, 255), outline=NAVY, width=9 * k)
    c.arc(lx, ly, R * 0.62, R * 0.62, 200, 255, WHITE, 6 * k, caps=True)


# ---------------------------------------------------------------- price tag
_tags = {}


def tag_layer(text, k, label="PRICE", color=AMBER):
    key = (text, k, label, color)
    if key in _tags:
        return _tags[key]
    tw, th, hole_y = 360 * k, 320 * k, 50 * k
    reach = math.hypot(tw / 2, th - hole_y) + 10 * k
    Lsz = int(2 * reach * SS) + 4
    lay = Image.new("RGBA", (Lsz, Lsz), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx = cy = Lsz / 2
    ox, oy = cx - tw / 2 * SS, cy - hole_y * SS
    cut = 90 * k
    pts = [(cut, 0), (tw - cut, 0), (tw, cut * 0.9), (tw, th), (0, th), (0, cut * 0.9)]
    d.polygon([(ox + px * SS, oy + py * SS) for px, py in pts], fill=color + (255,), outline=NAVY + (255,),
              width=int(7 * k * SS))
    hr = 17 * k * SS
    d.ellipse([cx - hr, cy - hr, cx + hr, cy + hr], fill=(0, 0, 0, 0), outline=NAVY + (255,), width=int(5 * k * SS))
    d.text((cx, oy + 128 * k * SS), label, font=font(32 * k), fill=NAVY + (255,), anchor="mm")
    sz = fit_size(text, 86 * k, tw - 46 * k)
    d.text((cx, oy + 222 * k * SS), text, font=font(sz), fill=NAVY + (255,), anchor="mm")
    _tags[key] = lay
    return lay


def draw_tag(c, x, y, text, angle=0.0, scale=1.0, k=1.0, string_top=None, label="PRICE", color=AMBER):
    if scale < 0.02:
        return
    if string_top is not None:
        c.line([(x, string_top), (x, y)], NAVY, 4, caps=False)
    lay = tag_layer(text, k, label, color)
    if abs(scale - 1) > 1e-3:
        n = max(2, int(lay.size[0] * scale))
        lay = lay.resize((n, n), Image.BICUBIC)
    if abs(angle) > 0.05:
        lay = lay.rotate(angle, resample=Image.BICUBIC)
    c.paste_center(lay, x, y)


def hanging_tag(c, t, t0, x, y, text, k=1.0, dur=0.45, shrink=0.0, idle=True, label="PRICE"):
    """Tag dropping on a string from the ceiling at time t0."""
    if t < t0:
        return
    ty = lerp(-400, y, bounce(seg(t, t0, t0 + dur)))
    d = t - (t0 + 0.364 * dur)
    ang = 13 * math.exp(-2.2 * d) * math.sin(9 * d) if d > 0 else 0
    if idle:
        ang += 2.2 * math.sin(t * 2.1 + x * 0.01)
    sc = 1 - ease_in(shrink)
    if sc > 0.02:
        draw_tag(c, x, ty, text, angle=ang, scale=sc, k=k, string_top=-10 if sc > 0.98 else None, label=label)


# ---------------------------------------------------------------- stamps (rotated text plate)
_stamps = {}


def stamp(c, x, y, text, sz, col, angle=-12, scale=1.0, fill=None):
    if scale < 0.03:
        return
    key = (text, sz, col, angle, fill)
    if key not in _stamps:
        f = font(sz)
        tw = f.getlength(text)
        pad = int(sz * 0.45 * SS)
        w_, h_ = int(tw + 2 * pad), int(sz * 1.5 * SS)
        lay = Image.new("RGBA", (w_ + 40, h_ + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle([20, 20, 20 + w_, 20 + h_], radius=int(sz * 0.25 * SS),
                            fill=(fill + (255,)) if fill else None, outline=col + (255,), width=int(sz * 0.12 * SS))
        d.text((20 + w_ / 2, 20 + h_ / 2), text, font=f, fill=(col if not fill else WHITE) + (255,), anchor="mm")
        lay = lay.rotate(angle, resample=Image.BICUBIC, expand=True)
        _stamps[key] = lay
    lay = _stamps[key]
    if abs(scale - 1) > 1e-3:
        lay = lay.resize((max(2, int(lay.size[0] * scale)), max(2, int(lay.size[1] * scale))), Image.BICUBIC)
    c.paste_center(lay, x, y)


# ---------------------------------------------------------------- confetti
_rng = random.Random(11)
CONF_COLS = [ORANGE, YELLOW, TEAL, CHEEK, VIOLET, RED, WHITE, (90, 200, 120), SKY]


def make_burst(seed, n=60, y0=1730, xs=(70, 1010)):
    rng = random.Random(seed)
    out = []
    for x0 in xs:
        side = -1 if x0 < 540 else 1
        for i in range(n):
            out.append(dict(x0=x0, y0=y0, vx=-side * rng.uniform(250, 1050), vy=-rng.uniform(2700, 4300),
                            col=rng.choice(CONF_COLS), w=rng.uniform(14, 26), h=rng.uniform(8, 13),
                            spin=rng.uniform(3, 10), ph=rng.uniform(0, 6.28), sway=rng.uniform(15, 55),
                            circ=rng.random() < 0.25))
    return out


def conf_piece(c, x, y, p, tau):
    if p["circ"]:
        r = p["h"] * 0.7
        c.ell(x, y, r, r * (0.4 + 0.6 * abs(math.cos(p["ph"] + tau * p["spin"]))), fill=p["col"])
        return
    a = p["ph"] + tau * p["spin"]
    fw = p["w"] * (0.25 + 0.75 * abs(math.cos(p["ph"] * 1.7 + tau * p["spin"] * 0.8)))
    hw, hh = fw / 2, p["h"] / 2
    ca, sa = math.cos(a), math.sin(a)
    pts = [(x + dx * ca - dy * sa, y + dx * sa + dy * ca) for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
    c.poly(pts, fill=p["col"])


def draw_burst(c, burst, tau):
    if tau <= 0:
        return
    b, g = 1.5, 1600
    e = math.exp(-b * tau)
    for p in burst:
        x = p["x0"] + p["vx"] * (1 - e) / b + p["sway"] * math.sin(tau * 3 + p["ph"]) * min(1, tau)
        y = p["y0"] + (g / b) * tau + (p["vy"] - g / b) * (1 - e) / b
        if -40 < y < H + 40:
            conf_piece(c, x, y, p, tau)


RAIN = []
for i in range(46):
    RAIN.append(dict(x=_rng.uniform(20, 1060), y0=-_rng.uniform(40, 1900), v=_rng.uniform(260, 430),
                     col=_rng.choice([cc for cc in CONF_COLS if cc != WHITE] + [WHITE]), w=_rng.uniform(12, 22),
                     h=_rng.uniform(7, 12), spin=_rng.uniform(2, 7), ph=_rng.uniform(0, 6.28),
                     sway=_rng.uniform(15, 45), circ=_rng.random() < 0.25))


def draw_rain_confetti(c, tau):
    for p in RAIN:
        y = p["y0"] + p["v"] * (tau + 1.2)
        x = p["x"] + p["sway"] * math.sin(tau * 2.2 + p["ph"])
        if -40 < y < H + 40:
            conf_piece(c, x, y, p, tau)


# ---------------------------------------------------------------- props
def puff(c, x, y, r, col):
    for dx, dy, f in ((-0.55, 0.1, 0.65), (0.5, 0.05, 0.7), (0, -0.25, 0.85), (0, 0.2, 0.7)):
        c.ell(x + dx * r, y + dy * r, r * f, r * f * 0.9, fill=col)


def rain_cloud(c, x, y, tau, k=1.0, scale=1.0, rain=True):
    if scale < 0.03:
        return
    q = k * scale
    if rain:
        for i in range(7):
            ph = (tau * 2.2 + i * 0.37) % 1.0
            rx = x - 90 * q + i * 30 * q
            ry = y + 40 * q + ph * 170 * q
            c.line([(rx, ry), (rx - 6 * q, ry + 26 * q)], (96, 170, 235), 6 * q)
    col, out = (150, 160, 186), NAVY
    blobs = ((-70, 10, 48), (-20, -20, 62), (45, -6, 54), (90, 18, 40), (10, 22, 52), (-50, 26, 40))
    for dx, dy, rr in blobs:
        c.ell(x + dx * q, y + dy * q, rr * q + 6 * q, rr * q + 6 * q, fill=out)
    for dx, dy, rr in blobs:
        c.ell(x + dx * q, y + dy * q, rr * q, rr * q, fill=col)
    c.ell(x - 28 * q, y - 34 * q, 22 * q, 12 * q, fill=(184, 192, 214))


def coin(c, x, y, r):
    c.ell(x, y, r, r, fill=(255, 202, 40), outline=NAVY, width=max(2, r * 0.14))
    c.ell(x, y, r * 0.72, r * 0.72, outline=(222, 160, 10), width=max(1.5, r * 0.08))
    c.text(x, y + r * 0.04, "₹", r * 1.0, (170, 110, 0))


# ---------------------------------------------------------------- products (for phone cards)
def prod_headphones(c, px, py, q):
    c.arc(px, py - 12 * q, 88 * q, 88 * q, 180, 360, NAVY, 18 * q, caps=True)
    for sd in (-1, 1):
        cx0 = px + (66 * q if sd > 0 else -118 * q)
        c.rrect(cx0, py - 14 * q, cx0 + 52 * q, py + 78 * q, 24 * q, fill=ORANGE, outline=NAVY, width=6 * q)
        c.rrect(cx0 + (6 * q if sd < 0 else 22 * q), py, cx0 + (30 * q if sd < 0 else 46 * q), py + 64 * q, 10 * q,
                fill=ORANGE_L)


def prod_beauty(c, px, py, q):
    # bottle
    c.rrect(px - 110 * q, py - 40 * q, px - 40 * q, py + 90 * q, 16 * q, fill=(255, 182, 206), outline=NAVY, width=5 * q)
    c.rrect(px - 92 * q, py - 78 * q, px - 58 * q, py - 38 * q, 6 * q, fill=VIOLET, outline=NAVY, width=5 * q)
    c.rrect(px - 100 * q, py + 10 * q, px - 50 * q, py + 50 * q, 6 * q, fill=WHITE)
    # jar
    c.rrect(px - 30 * q, py + 20 * q, px + 60 * q, py + 90 * q, 14 * q, fill=WHITE, outline=NAVY, width=5 * q)
    c.rrect(px - 36 * q, py - 4 * q, px + 66 * q, py + 24 * q, 10 * q, fill=TEAL, outline=NAVY, width=5 * q)
    # lipstick
    c.rrect(px + 74 * q, py + 10 * q, px + 112 * q, py + 90 * q, 6 * q, fill=(60, 60, 80), outline=NAVY, width=5 * q)
    c.rrect(px + 78 * q, py - 20 * q, px + 108 * q, py + 14 * q, 4 * q, fill=(210, 180, 90), outline=NAVY, width=4 * q)
    c.poly([(px + 82 * q, py - 20 * q), (px + 104 * q, py - 20 * q), (px + 104 * q, py - 56 * q), (px + 82 * q, py - 42 * q)],
           fill=(226, 40, 80), outline=NAVY, width=4 * q)


def prod_sunglasses(c, px, py, q, frame=NAVY):
    for sd in (-1, 1):
        cx = px + sd * 62 * q
        c.rrect(cx - 52 * q, py - 34 * q, cx + 52 * q, py + 34 * q, 24 * q, fill=(34, 36, 58), outline=frame, width=8 * q)
        c.line([(cx - 32 * q, py - 14 * q), (cx - 12 * q, py - 24 * q)], (130, 140, 180), 6 * q)
    c.arc(px, py - 4 * q, 14 * q, 12 * q, 200, 340, frame, 7 * q)
    c.line([(px - 114 * q, py - 24 * q), (px - 140 * q, py - 30 * q)], frame, 7 * q)
    c.line([(px + 114 * q, py - 24 * q), (px + 140 * q, py - 30 * q)], frame, 7 * q)


def prod_mixer(c, px, py, q, shiny=True, shake=0.0):
    body = WHITE if shiny else (172, 172, 182)
    acc = AMBER if shiny else (128, 120, 110)
    c.rrect(px - 78 * q, py + 20 * q, px + 78 * q, py + 100 * q, 18 * q, fill=body, outline=NAVY, width=6 * q)
    c.ell(px, py + 60 * q, 20 * q, 20 * q, fill=acc, outline=NAVY, width=5 * q)
    c.line([(px, py + 60 * q), (px + 10 * q, py + 48 * q)], NAVY, 5 * q)
    # jar
    c.poly([(px - 62 * q, py - 100 * q), (px + 62 * q, py - 100 * q), (px + 48 * q, py + 22 * q), (px - 48 * q, py + 22 * q)],
           fill=(214, 238, 250) if shiny else (196, 206, 210), outline=NAVY, width=6 * q)
    c.rrect(px - 70 * q, py - 122 * q, px + 70 * q, py - 96 * q, 8 * q, fill=acc, outline=NAVY, width=6 * q)
    c.line([(px + 62 * q, py - 70 * q), (px + 92 * q, py - 64 * q), (px + 86 * q, py - 10 * q), (px + 52 * q, py - 14 * q)],
           NAVY, 9 * q, caps=True)
    if shiny:
        c.line([(px - 38 * q, py - 80 * q), (px - 30 * q, py - 10 * q)], WHITE, 8 * q)


def prod_watch(c, px, py, q):
    c.rrect(px - 30 * q, py - 118 * q, px + 30 * q, py + 118 * q, 14 * q, fill=VIOLET, outline=NAVY, width=5 * q)
    c.rrect(px - 66 * q, py - 70 * q, px + 66 * q, py + 70 * q, 30 * q, fill=NAVY)
    c.rrect(px - 54 * q, py - 58 * q, px + 54 * q, py + 58 * q, 22 * q, fill=(20, 26, 50))
    c.arc(px, py, 36 * q, 36 * q, 200, 470, WA_GREEN, 9 * q)
    c.text(px, py + 2 * q, "10:09", 22 * q, WHITE)


# ---------------------------------------------------------------- phone with site-style deal card
def phone_shell(c, cx, cy, jit=0.0, k=0.9, screen=WHITE, shadow=(150, 196, 226)):
    pw, ph = 460 * k, 800 * k
    x0 = cx - pw / 2 + jit
    y0 = cy - ph / 2
    x1, y1 = x0 + pw, y0 + ph
    c.rrect(x0 + 16 * k, y0 + 22 * k, x1 + 16 * k, y1 + 22 * k, 62 * k, fill=shadow)
    c.rrect(x0, y0, x1, y1, 62 * k, fill=NAVY)
    c.rrect(x0 + 18 * k, y0 + 18 * k, x1 - 18 * k, y1 - 18 * k, 46 * k, fill=screen)
    c.rrect(cx + jit - 55 * k, y0 + 32 * k, cx + jit + 55 * k, y0 + 54 * k, 11 * k, fill=NAVY)
    return x0, y0, x1, y1


def buzz_lines(c, cx, cy, k=0.9):
    for side in (-1, 1):
        for i in (1, 2):
            bx = cx + side * (230 * k + 22 * i + 6)
            c.line([(bx, cy - 44 + i * 14), (bx, cy + 44 - i * 14)], NAVY, 7)


def rupees(s):
    """'₹2,999' -> 2999"""
    return int("".join(ch for ch in s if ch.isdigit()))


def check_discount(price, mrp, off_pct):
    """The % OFF shown must equal (MRP - price) / MRP, rounded DOWN, so we never over-claim."""
    p, m = rupees(price), rupees(mrp)
    real = (m - p) / m * 100
    if int(real) != off_pct:
        raise ValueError(f"Discount mismatch: MRP {mrp}, price {price} is {real:.2f}% off, but the card says {off_pct}%. "
                         f"Use {int(real)}.")


def deal_phone(c, cx, cy, tau, t_on, name, price, mrp, off_pct, product, jit=0.0, k=0.9, shadow=(150, 196, 226)):
    """Phone showing a SuperDealsIndia-style deal card. Timeline relative to t_on."""
    check_discount(price, mrp, off_pct)
    on = ease_io(seg(tau, t_on, t_on + 0.2))
    x0, y0, x1, y1 = phone_shell(c, cx, cy, jit, k, screen=mix((48, 60, 108), WHITE, on), shadow=shadow)
    if on <= 0:
        return
    cj = cx + jit
    Y = lambda v: y0 + v * k
    T = lambda d: tau - (t_on + d)
    # image panel
    a = ease_out(seg(tau, t_on + 0.05, t_on + 0.3))
    if a > 0:
        c.rrect(x0 + 36 * k, Y(70), x1 - 36 * k, Y(400), 26 * k, fill=mix(WHITE, (241, 243, 250), a))
    s = ease_back(seg(tau, t_on + 0.15, t_on + 0.4))
    if s > 0.03:
        product(c, cj, Y(252), k * s * 1.2)
    # JUST IN pill
    s1 = ease_back(seg(tau, t_on + 0.1, t_on + 0.32))
    if s1 > 0.03:
        px, py = x0 + 118 * k, Y(110)
        c.rrect(px - 72 * k * s1, py - 22 * k * s1, px + 72 * k * s1, py + 22 * k * s1, 22 * k * s1, fill=AMBER)
        bolt(c, px - 42 * k * s1, py, 13 * k * s1, NAVY)
        c.text(px + 12 * k * s1, py + 1 * k, "JUST IN", 22 * k * s1, NAVY)
    # name
    a2 = seg(tau, t_on + 0.35, t_on + 0.5)
    if a2 > 0:
        sz = fit_size(name, 32 * k, 360 * k)
        c.text(cj, Y(448), name, sz, mix(WHITE, NAVY, a2))
    # MRP + strike
    a3 = seg(tau, t_on + 0.45, t_on + 0.6)
    if a3 > 0:
        txt = "M.R.P. " + mrp
        c.text(cj, Y(596), txt, 30 * k, mix(WHITE, GREY, a3), path=FONT_M)
        p = ease_io(seg(tau, t_on + 0.55, t_on + 0.8))
        if p > 0:
            w = text_w(mrp, 30 * k, FONT_M)
            wt = text_w(txt, 30 * k, FONT_M)
            xa = cj + wt / 2 - w - 6 * k
            c.line([(xa, Y(598)), (xa + (w + 12 * k) * p, Y(598))], RED, 5 * k)
    # price
    s4 = ease_back(seg(tau, t_on + 0.8, t_on + 1.05))
    if s4 > 0.03:
        c.text(cj, Y(528), price, 84 * k * s4, NAVY)
    # OFF badge
    s3 = ease_back(seg(tau, t_on + 0.95, t_on + 1.2))
    if s3 > 0.03:
        bx, by = x1 - 112 * k, Y(110)
        c.rrect(bx - 76 * k * s3, by - 24 * k * s3, bx + 76 * k * s3, by + 24 * k * s3, 24 * k * s3, fill=WA_GREEN)
        c.text(bx, by + 1 * k, f"{off_pct}% OFF", 24 * k * s3, WHITE)
    # Grab it button
    s5 = ease_back(seg(tau, t_on + 1.05, t_on + 1.3))
    if tau > t_on + 1.3:
        s5 = 1 + 0.05 * math.sin((tau - t_on - 1.3) * 8)
    if s5 > 0.03:
        by = Y(700)
        c.rrect(cj - 150 * k * s5, by - 38 * k * s5, cj + 150 * k * s5, by + 38 * k * s5, 38 * k * s5, fill=NAVY)
        c.text(cj - 18 * k * s5, by + 1 * k, "Grab it", 34 * k * s5, WHITE)
        arrow_right(c, cj + 70 * k * s5, by, 16 * k * s5, WHITE, 5 * k * s5)


def phone_drop_y(tau, t0, target, dur=0.5):
    return lerp(-560, target, ease_back(seg(tau, t0, t0 + dur), 1.4))


# ---------------------------------------------------------------- end card (shared by all episodes)
LOGO = Image.open(os.path.join(HERE, "assets", "logo_tile.png")).convert("RGBA")


def _bg_end():
    im = make_bg((22, 30, 56), (40, 54, 104))
    return im


BG_END = _bg_end()
_wm = {}


def wordmark_layer(sz):
    if sz in _wm:
        return _wm[sz]
    f = font(sz)
    parts = [("Super", WHITE), ("Deals", AMBER), ("India", WHITE)]
    widths = [f.getlength(p) for p, _ in parts]
    asc, desc = f.getmetrics()
    pad = int(16 * SS)
    lay = Image.new("RGBA", (int(sum(widths)) + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    xx = pad
    for (p, col), wdt in zip(parts, widths):
        d.text((xx, pad), p, font=f, fill=col + (255,))
        xx += wdt
    _wm[sz] = lay
    return lay


def scaled(layer, s):
    return layer.resize((max(2, int(layer.size[0] * s)), max(2, int(layer.size[1] * s))), Image.BICUBIC)


END_SPARKS = [(140, 300, 0.0), (950, 330, 1.3), (110, 900, 2.1), (980, 960, 0.7), (850, 520, 2.8)]


def end_card(tau, chip):
    c = Cv(BG_END)
    # rotating rays behind the disc
    ray = ease_out(seg(tau, 0.0, 0.5))
    CX, CY = 540, 1000
    if ray > 0:
        for i in range(16):
            a0 = math.radians(i * 22.5 + tau * 9)
            a1 = a0 + math.radians(10)
            R = 760 * ray
            c.poly([(CX, CY), (CX + R * math.cos(a0), CY + R * math.sin(a0)), (CX + R * math.cos(a1), CY + R * math.sin(a1))],
                   fill=(44, 60, 112))
    s = ease_back(seg(tau, 0.0, 0.45))
    if s > 0.02:
        c.ell(CX, CY, 282 * s, 282 * s, fill=AMBER)
        c.ell(CX, CY, 262 * s, 262 * s, fill=(255, 230, 178))
    draw_rain_confetti(c, tau)
    # Baggu hops in and waves
    G = 1200
    kk = 0.95
    if tau < 0.65:
        p = seg(tau, 0.05, 0.65)
        y = lerp(2300, G, ease_back(p, 1.6))
        baggu(c, CX, y, k=kk, eyes="happy", mouth="big", arms=(160, 160), tt=tau)
    else:
        d = tau - 0.65
        blink = any(b <= tau < b + 0.12 for b in (2.4, 3.9))
        wave = 152 + 24 * math.sin(d * 10)
        baggu(c, CX, G, k=kk, lift=5 * abs(math.sin(d * 3)), look=(0.15, 0.1), eyes="shut" if blink else "normal",
              mouth="big", arms=(22, wave), shadow=(236, 196, 132), wig=math.sin(d * 10) * 0.5, tt=tau)
    # logo tile
    sl = ease_back(seg(tau, 0.25, 0.7))
    if sl > 0.02:
        lw = 232 * SS * sl
        lay = LOGO.resize((max(2, int(lw)), max(2, int(lw * LOGO.size[1] / LOGO.size[0]))), Image.LANCZOS)
        c.paste_center(lay, 540, 360)
    # wordmark
    sw = ease_back(seg(tau, 0.55, 0.95))
    if sw > 0.02:
        sz = 96
        while text_w("SuperDealsIndia", sz) > 880:
            sz -= 2
        c.paste_center(scaled(wordmark_layer(sz), sw), 540, 568)
    a = ease_out(seg(tau, 0.9, 1.3))
    if a > 0:
        c.text(540, 650 + 24 * (1 - a), "Because Every Little Saving Matters", 38, mix(BG_END.getpixel((1080, 1300)), (226, 232, 248), a),
               path=FONT_M)
    # category chip
    sc = ease_back(seg(tau, 1.2, 1.55))
    if sc > 0.03:
        sz = 28
        tw = text_w(chip, sz)
        c.rrect(540 - (tw / 2 + 34) * sc, 1330 - 30 * sc, 540 + (tw / 2 + 34) * sc, 1330 + 30 * sc, 30 * sc,
                fill=(40, 52, 96), outline=AMBER, width=3)
        c.text(540, 1331, chip, sz * sc, AMBER)
    # WhatsApp CTA
    sb = ease_back(seg(tau, 1.4, 1.8))
    if tau > 2.0:
        sb = 1 + 0.04 * math.sin((tau - 2.0) * 7)
    if sb > 0.03:
        cy = 1440
        label = "Join our WhatsApp channel"
        tw = text_w(label, 36)
        grp = 48 + 18 + tw
        x0g = 540 - grp / 2
        half = grp / 2 + 46
        c.rrect(540 - half * sb, cy - 52 * sb, 540 + half * sb, cy + 52 * sb, 52 * sb, fill=WA_GREEN)
        chat_icon(c, 540 + (x0g + 24 - 540) * sb, cy - 4 * sb, 24 * sb, WHITE, WA_GREEN)
        c.text(540 + (x0g + 66 + tw / 2 - 540) * sb, cy + 2, label, 36 * sb, WHITE)
    au = ease_out(seg(tau, 1.6, 2.0))
    if au > 0:
        c.text(540, 1548 + 16 * (1 - au), "superdealsind.com", 40, mix((40, 54, 104), WHITE, au))
    if tau > 1.0:
        for (x, y, ph) in END_SPARKS:
            r = 24 * max(0.0, math.sin((tau - 1.0) * 3.2 + ph))
            if r > 1:
                c.poly(star_pts(x, y, r, r * 0.28, n=4, rot=-90), fill=AMBER)
    return c.out()


def iris_to_end(c, tau, t0, t1, cx=540, cy=1300):
    if tau < t0:
        return
    r = 2300 * ease_in(seg(tau, t0, t1)) + 2
    mask = Image.new("L", c.im.size, 0)
    ImageDraw.Draw(mask).ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=255)
    c.im.paste(BG_END, (0, 0), mask)


# ---------------------------------------------------------------- render helpers
def render_scene(scenes, n, out):
    a, b, f = scenes[n]
    i0, i1 = int(round(a * FPS)), int(round(b * FPS))
    tmp = out[:-4] + ".part.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-r", str(FPS), tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(i0, i1):
        pr.stdin.write(f(i / FPS - a).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.replace(tmp, out)
    else:
        sys.exit(1)


def frame_at(scenes, t):
    for a, b, f in scenes:
        if a <= t < b:
            return f(t - a)
    a, b, f = scenes[-1]
    return f(min(t, b - 1e-6) - a)
