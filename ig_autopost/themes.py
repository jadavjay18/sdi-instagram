"""Festival themes for the daily carousel (1080x1350 JPEG, Pillow only, no image files needed).

Date ranges (IST post date):
  2026-12-16 .. 2026-12-31  christmas  (pine green / ivory / red / gold)
  2027-01-01 .. 2027-01-07  newyear    (midnight / ivory / pink / gold)
  2027-01-08 .. 2027-01-15  kite       (navy / ivory / saffron / green / gold)
  2027-01-16 .. 2027-01-31  republic   (navy / ivory / saffron / green / gold, no emblems or flag)
Any other date falls back to the classic December design in render.py.

Every text block is measured before drawing: fonts shrink to fit their box, and body text is
trimmed at a sentence if it still does not fit, so text never runs off the slide or into the art.
"""
import math
import random
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
FONTS = BASE / "fonts"
LOGO = BASE / "assets" / "logo.png"
LOGO_B64 = BASE / "assets" / "logo.b64"

W, H = 1080, 1350
K = 1.0  # vertical scale for decoration positions (0.8 on the square YouTube format)
SS = 2  # decorations are drawn at 2x and scaled down for smooth edges

IVORY = (255, 248, 236)
GOLD = (255, 209, 102)
WHITE = (255, 255, 255)
SAFFRON = (255, 122, 61)
GREEN = (24, 138, 69)
NAVY = (16, 36, 58)

THEMES = {
    "christmas": dict(dark=(18, 58, 44), light=IVORY, accent=(200, 30, 45), accent2=GREEN, gold=GOLD,
                      body_light=(58, 70, 66), tip_bg=(227, 242, 232), tip_text=(24, 110, 60)),
    "newyear": dict(dark=(20, 24, 58), light=IVORY, accent=(222, 60, 112), accent2=(40, 170, 160), gold=GOLD,
                    body_light=(58, 62, 86), tip_bg=(252, 232, 238), tip_text=(170, 40, 85)),
    "kite": dict(dark=NAVY, light=IVORY, accent=SAFFRON, accent2=GREEN, gold=GOLD,
                 body_light=(58, 70, 86), tip_bg=(227, 242, 232), tip_text=GREEN),
    "republic": dict(dark=NAVY, light=IVORY, accent=SAFFRON, accent2=GREEN, gold=GOLD,
                     body_light=(58, 70, 86), tip_bg=(227, 242, 232), tip_text=GREEN),
}

GREETINGS = {
    "2026-12-24": ("Merry", "Christmas!", "Merry Christmas! 🎄"),
    "2026-12-25": ("Merry", "Christmas!", "Merry Christmas! 🎄"),
    "2026-12-31": ("Happy New", "Year 2027!", "Happy New Year 2027! 🎉"),
    "2027-01-01": ("Happy New", "Year 2027!", "Happy New Year 2027! 🎉"),
    "2027-01-13": ("Happy", "Uttarayan!", "Happy Uttarayan! 🪁"),
    "2027-01-14": ("Happy", "Uttarayan!", "Happy Uttarayan & Makar Sankranti! 🪁"),
    "2027-01-15": ("Happy", "Uttarayan!", "Happy Uttarayan! 🪁"),
    "2027-01-26": ("Happy", "Republic Day!", "Happy Republic Day! 🇮🇳"),
}


def theme_for(date: str):
    if "2026-12-16" <= date <= "2026-12-31":
        return "christmas"
    if "2027-01-01" <= date <= "2027-01-07":
        return "newyear"
    if "2027-01-08" <= date <= "2027-01-15":
        return "kite"
    if "2027-01-16" <= date <= "2027-01-31":
        return "republic"
    return None


# ---------------------------------------------------------------- fonts & safe text

_FONT_FILES = {"head": "Poppins-Bold.ttf", "italic": "Poppins-BoldItalic.ttf", "medium": "Poppins-Medium.ttf",
               "body": "Inter-Regular.otf", "semibold": "Inter-SemiBold.otf"}
_FONT_FALLBACK = {"body": "Poppins-Medium.ttf", "semibold": "Poppins-Bold.ttf", "italic": "Poppins-Bold.ttf"}
_font_cache, _notdef = {}, {}


def font(name, size):
    key = (name, size)
    if key not in _font_cache:
        path = FONTS / _FONT_FILES[name]
        if not path.exists():
            path = FONTS / _FONT_FALLBACK.get(name, "Poppins-Bold.ttf")
        _font_cache[key] = ImageFont.truetype(str(path), size)
    return _font_cache[key]


def _glyph_img(fnt, ch):
    im = Image.new("L", (64, 64))
    ImageDraw.Draw(im).text((8, 8), ch, font=fnt, fill=255)
    return im.tobytes()


def _has_glyph(fnt, ch):
    if ch.isspace() or ord(ch) < 128:
        return True
    key = fnt.path
    if key not in _notdef:
        _notdef[key] = (_glyph_img(ImageFont.truetype(fnt.path, 40), ""), {})
    box, seen = _notdef[key]
    if ch not in seen:
        seen[ch] = _glyph_img(ImageFont.truetype(fnt.path, 40), ch) != box
    return seen[ch]


SUBS = {"≈": "~", "“": '"', "”": '"', "‘": "'", "’": "'", "…": "...", "×": "x", "→": "-", "–": "-", "—": "-",
        "•": "-"}
LEAD_NUM = re.compile(r"^\s*(?:#?\d{1,2}\s*[\.\):\-–]|step\s*\d+\s*[:\-]?)\s*", re.I)


def safe(text, fnt, heading=False):
    """Remove emoji / characters the font can't draw (they show as boxes) and duplicate numbering."""
    t = "".join(SUBS.get(c, c) for c in (text or ""))
    if heading:
        t = LEAD_NUM.sub("", t)
    t = "".join(c for c in t if _has_glyph(fnt, c))
    return re.sub(r"\s{2,}", " ", t).strip()


def rupee_safe(text, fnt):
    if "₹" in text and not _has_glyph(fnt, "₹"):
        text = text.replace("₹", "Rs ")
    return text


def wrap(d, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


_measure = ImageDraw.Draw(Image.new("RGB", (10, 10)))


class Text:
    """Wrapped text that shrinks until it fits max_lines and max_w (every line, even one long word)."""

    def __init__(self, text, fname, size, color, max_w, lh=1.2, max_lines=3, min_size=24, heading=False):
        self.color, self.fname = color, fname
        raw = text
        while True:
            f = font(fname, size)
            t = safe(rupee_safe(raw, f), f, heading)
            lines = wrap(_measure, t, f, max_w)
            widest = max([_measure.textlength(l, font=f) for l in lines] or [0])
            if (len(lines) <= max_lines and widest <= max_w) or size <= min_size:
                break
            size -= 2
        if len(lines) > max_lines:  # still too long at the smallest size: keep whole sentences
            keep = lines[:max_lines]
            last = keep[-1]
            cut = max(last.rfind(". "), last.rfind("! "), last.rfind("? "))
            keep[-1] = last[:cut + 1] if cut > 10 else last.rstrip(",;:") + "..."
            lines = keep
        while lines and _measure.textlength(lines[-1], font=f) > max_w:  # single unbreakable word
            size -= 2
            f = font(fname, size)
        self.font, self.size, self.lines = f, size, lines
        self.lh = int(size * lh)
        self.height = self.lh * len(lines) if lines else 0
        self.text = " ".join(lines)

    def draw(self, d, x, y, strike=None):
        for i, line in enumerate(self.lines):
            ly = y + i * self.lh
            d.text((x, ly), line, font=self.font, fill=self.color)
            if strike:
                tw = d.textlength(line, font=self.font)
                sy = ly + int(self.size * 0.6)
                d.rectangle([x, sy - 5, x + tw, sy + 5], fill=strike)
        return y + self.height


# ---------------------------------------------------------------- drawing helpers (1x coords, drawn at SS)

class Art:
    def __init__(self, bg):
        self.im = Image.new("RGB", (W * SS, H * SS), bg)
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.k = 1.0  # set to K while drawing background decorations

    @staticmethod
    def c(col, a=1.0):
        return tuple(col[:3]) + (int(255 * a),)

    def s(self, pts):
        return [(x * SS, y * self.k * SS) for x, y in pts]

    def poly(self, pts, col, a=1.0):
        self.d.polygon(self.s(pts), fill=self.c(col, a))

    def circle(self, x, y, r, col, a=1.0, outline=None, width=0, oa=1.0):
        y = y * self.k
        box = [(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS]
        self.d.ellipse(box, fill=self.c(col, a) if col else None,
                       outline=self.c(outline, oa) if outline else None, width=int(width * SS))

    def rect(self, x0, y0, x1, y1, col, a=1.0, r=0, outline=None, width=0):
        y0, y1 = y0 * self.k, y1 * self.k
        self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=r * SS,
                                 fill=self.c(col, a) if col else None,
                                 outline=self.c(outline) if outline else None, width=int(width * SS))

    def line(self, pts, col, w=2, a=1.0):
        self.d.line(self.s(pts), fill=self.c(col, a), width=max(1, int(w * SS)), joint="curve")

    def bez(self, p0, p1, p2, p3, n=40):
        out = []
        for i in range(n + 1):
            t = i / n
            mt = 1 - t
            out.append((mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0],
                        mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]))
        return out

    def glow(self, x, y, r, col, a):
        y = y * self.k
        n = 96
        g = Image.new("L", (n, n))
        g.putdata([int(255 * a * max(0.0, 1 - math.hypot(x - n / 2 + 0.5, y - n / 2 + 0.5) / (n / 2)) ** 2)
                   for y in range(n) for x in range(n)])
        mask = g.resize((int(2 * r * SS), int(2 * r * SS)), Image.BILINEAR)
        layer = Image.new("RGB", mask.size, col[:3])
        self.im.paste(layer, (int((x - r) * SS), int((y - r) * SS)), mask)

    def finish(self):
        return self.im.resize((W, H), Image.LANCZOS)


def rot(pts, ang, cx, cy):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


# ---- motifs

def sparkle(A, x, y, r, col=GOLD, a=0.9):
    k = r * 0.16
    A.poly([(x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k), (x, y + r), (x - k, y + k), (x - r, y),
            (x - k, y - k)], col, a)


def confetti(A, box, n, cols, a=0.5, seed=1):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        w, h = rnd.uniform(6, 12), rnd.uniform(3, 5)
        A.poly(rot([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], rnd.uniform(0, 180), x, y),
               rnd.choice(cols), a)


def kite(A, x, y, s, ang, ca, cb, tail=True, a=1.0):
    T, R, B, L, M = (0, -s), (0.72 * s, -0.12 * s), (0, 1.05 * s), (-0.72 * s, -0.12 * s), (0, -0.12 * s)
    for tri, col, al in (((T, R, M), ca, a), ((T, L, M), cb, a), ((L, B, M), ca, 0.82 * a), ((R, B, M), cb, 0.82 * a)):
        A.poly(rot(tri, ang, x, y), col, al)
    A.line(rot([T, B], ang, x, y), GOLD, max(1.5, s * 0.03), a)
    A.line(rot([L, R], ang, x, y), GOLD, max(1.5, s * 0.03), a)
    if tail:
        pts = A.bez(B, (0.5 * s, 1.75 * s), (-0.5 * s, 2.45 * s), (0.2 * s, 3.4 * s))
        A.line(rot(pts, ang, x, y), GOLD, max(1.5, s * 0.025), a)
        for i, col in ((10, SAFFRON), (22, GREEN), (34, GOLD)):
            bx, by = pts[i]
            bw = s * 0.14
            A.poly(rot([(bx - bw, by - bw * 0.6), (bx, by), (bx - bw, by + bw * 0.6)], ang, x, y), col, a)
            A.poly(rot([(bx + bw, by - bw * 0.6), (bx, by), (bx + bw, by + bw * 0.6)], ang, x, y), col, a)


def kite_string(A, x, y, ex, ey, a=0.3):
    A.line(A.bez((x, y), (x - 40, y + (ey - y) * 0.4), (ex + 80, ey - (ey - y) * 0.3), (ex, ey)), GOLD, 1.5, a)


def ribbons(A, y, cols, amp=60, w=10, a=0.9, gap=26):
    for i, col in enumerate(cols):
        yy = y + i * gap
        pts = A.bez((-40, yy), (300, yy - amp * 1.5), (560, yy + amp * 1.6), (1120, yy - amp * 0.4), 60)
        A.line(pts, col, w, a)


def snowflake(A, x, y, r, col=WHITE, a=0.6, w=2.5):
    for k in range(6):
        ang = math.radians(k * 60)
        ex, ey = x + r * math.cos(ang), y + r * math.sin(ang)
        A.line([(x, y), (ex, ey)], col, w, a)
        for f in (0.55,):
            mx, my = x + r * f * math.cos(ang), y + r * f * math.sin(ang)
            for side in (-1, 1):
                b = ang + side * math.radians(40)
                A.line([(mx, my), (mx + r * 0.3 * math.cos(b), my + r * 0.3 * math.sin(b))], col, w * 0.8, a)


def star5(A, x, y, r, col=GOLD, a=1.0):
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        ang = math.radians(-90 + k * 36)
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    A.poly(pts, col, a)


def bauble(A, x, top, y, r, col, a=1.0):
    A.line([(x, top), (x, y - r - 8)], GOLD, 2, 0.7 * a)
    A.rect(x - r * 0.22, y - r - 12, x + r * 0.22, y - r + 4, GOLD, a, r=3)
    A.circle(x, y, r, col, a)
    A.circle(x - r * 0.35, y - r * 0.35, r * 0.18, WHITE, 0.45 * a)
    A.line(A.bez((x - r * 0.95, y + r * 0.1), (x - r * 0.3, y + r * 0.45), (x + r * 0.3, y + r * 0.45),
                 (x + r * 0.95, y + r * 0.1), 20), GOLD, 2.5, 0.8 * a)


def lights(A, p0, p1, p2, p3, cols, n=14, a=1.0):
    pts = A.bez(p0, p1, p2, p3, n * 4)
    A.line(pts, (40, 70, 55) if cols[0] != GOLD else GOLD, 2, 0.8 * a)
    for i in range(2, len(pts) - 1, 4):
        x, y = pts[i]
        col = cols[(i // 4) % len(cols)]
        A.circle(x, y + 12, 16, col, 0.18 * a)
        A.rect(x - 4, y, x + 4, y + 6, GOLD, a, r=1)
        A.circle(x, y + 13, 8, col, a)


def gift(A, x, y, w, col, rib, a=1.0):
    h = w * 0.8
    A.rect(x, y, x + w, y + h, col, a, r=6)
    A.rect(x - 6, y - 4, x + w + 6, y + h * 0.28, col, a, r=6)
    A.rect(x + w * 0.44, y - 4, x + w * 0.56, y + h, rib, a)
    A.circle(x + w * 0.36, y - 14, w * 0.13, None, outline=rib, width=5, oa=a)
    A.circle(x + w * 0.64, y - 14, w * 0.13, None, outline=rib, width=5, oa=a)


def tree(A, x, y, h, col, a=1.0):
    for i, (f, wf) in enumerate(((0.0, 0.42), (0.28, 0.55), (0.55, 0.7))):
        top = y + h * f
        A.poly([(x, top), (x + h * wf / 2, top + h * 0.42), (x - h * wf / 2, top + h * 0.42)], col, a)
    A.rect(x - h * 0.06, y + h * 0.97, x + h * 0.06, y + h * 1.1, (120, 80, 50), a)
    star5(A, x, y, h * 0.09, GOLD, a)


def firework(A, x, y, r, col, a=1.0, n=18):
    for k in range(n):
        ang = math.radians(k * 360 / n)
        A.line([(x + r * 0.25 * math.cos(ang), y + r * 0.25 * math.sin(ang)),
                (x + r * 0.85 * math.cos(ang), y + r * 0.85 * math.sin(ang))], col, 3, a)
        A.circle(x + r * math.cos(ang), y + r * math.sin(ang), 4.5, col, a)
    A.circle(x, y, r * 0.08, GOLD, a)


def streamer(A, x, y, length, col, a=0.9, w=7):
    A.line(A.bez((x, y), (x + length * 0.3, y - 60), (x + length * 0.6, y + 60), (x + length, y)), col, w, a)


def bunting(A, x0, y0, x1, y1, sag, cols, size=34, a=1.0):
    pts = A.bez((x0, y0), (x0 + (x1 - x0) * 0.3, y0 + sag), (x0 + (x1 - x0) * 0.7, y1 + sag), (x1, y1), 60)
    A.line(pts, GOLD, 2, 0.8 * a)
    for k, i in enumerate(range(3, len(pts) - 3, 6)):
        x, y = pts[i]
        A.poly([(x - size * 0.5, y), (x + size * 0.5, y), (x, y + size * 1.1)], cols[k % len(cols)], a)


# ---------------------------------------------------------------- backgrounds

def background(theme, kind, P, seed):
    """kind: cover | light | light2 | dark | cta. Returns an Art canvas with the decorations."""
    bg = P["dark"] if kind in ("cover", "dark") else P["light"]
    A = Art(bg)
    A.k = K
    ac, ac2 = P["accent"], P["accent2"]
    on_dark = kind in ("cover", "dark")
    if theme == "christmas":
        if kind == "cover":
            A.glow(820, 300, 520, GOLD, 0.12)
            A.glow(150, 1250, 480, ac, 0.10)
            lights(A, (230, 30), (480, 150), (760, 110), (1100, 0), [GOLD, ac, WHITE, (90, 200, 120)], 16)
            for bx, by, br, bc in ((640, 380, 58, ac), (820, 470, 74, GOLD), (980, 330, 50, WHITE), (540, 250, 36, (90, 200, 120))):
                bauble(A, bx, 0, by, br, bc)
            for sx, sy, sr in ((120, 300, 26), (330, 520, 18), (470, 120, 14), (980, 760, 22), (700, 640, 16), (260, 640, 12)):
                snowflake(A, sx, sy, sr, WHITE, 0.55)
            confetti(A, (60, 200, 1040, 720), 26, [GOLD, WHITE, ac], 0.5, seed)
            A.line(A.bez((-20, 1305), (300, 1260), (700, 1330), (1100, 1280), 60), WHITE, 6, 0.25)
        elif kind == "dark":
            A.glow(900, 250, 420, GOLD, 0.10)
            lights(A, (-20, 1215), (300, 1300), (700, 1180), (1100, 1260), [GOLD, ac, WHITE, (90, 200, 120)], 14, 0.9)
            for sx, sy, sr in ((960, 260, 30), (1010, 520, 18), (900, 420, 14), (60, 1150, 16)):
                snowflake(A, sx, sy, sr, WHITE, 0.5)
            star5(A, 1010, 240, 16, GOLD, 0.9)
            confetti(A, (880, 200, 1060, 1150), 12, [GOLD, WHITE], 0.4, seed)
        elif kind == "light":
            A.glow(930, 200, 380, GOLD, 0.18)
            bauble(A, 1032, 0, 300, 36, ac)
            bauble(A, 975, 156, 400, 26, GOLD)
            for sx, sy, sr in ((960, 470, 20), (1030, 640, 14)):
                snowflake(A, sx, sy, sr, (190, 200, 205), 0.6)
            confetti(A, (900, 520, 1070, 1150), 10, [ac, GREEN, GOLD], 0.35, seed)
            A.line([(72, 1220), (700, 1220)], GOLD, 2, 0.6)
            sparkle(A, 72, 1220, 10)
        elif kind == "light2":
            A.glow(150, 1250, 380, GOLD, 0.16)
            gift(A, 60, 1240, 110, ac, GOLD)
            gift(A, 190, 1268, 80, ac2, GOLD)
            tree(A, 975, 200, 120, (34, 110, 74), 0.95)
            for sx, sy, sr in ((1010, 420, 16), (930, 520, 12)):
                snowflake(A, sx, sy, sr, (190, 200, 205), 0.6)
            confetti(A, (880, 560, 1070, 1150), 8, [ac, GREEN, GOLD], 0.35, seed)
        else:  # cta
            A.rect(40, 40, 1040, 1310, None, outline=GOLD, width=2, r=36)
            lights(A, (60, 230), (360, 300), (720, 300), (1020, 230), [ac, GOLD, GREEN], 14)
            bauble(A, 520, 40, 150, 26, ac)
            bauble(A, 860, 40, 170, 32, GREEN)
            gift(A, 70, 1252, 64, ac, GOLD)
            gift(A, 150, 1268, 46, GREEN, GOLD)
            confetti(A, (240, 1250, 680, 1300), 8, [ac, GREEN, GOLD], 0.4, seed)
    elif theme == "newyear":
        if kind == "cover":
            A.glow(800, 330, 540, GOLD, 0.12)
            A.glow(180, 1220, 480, ac, 0.10)
            firework(A, 820, 330, 170, GOLD)
            firework(A, 560, 170, 95, ac)
            firework(A, 990, 470, 70, ac2)
            firework(A, 320, 330, 70, WHITE, 0.8)
            for sx, sy, sr in ((150, 230, 12), (460, 500, 10), (700, 600, 14), (1010, 140, 12)):
                sparkle(A, sx, sy, sr)
            confetti(A, (40, 120, 1060, 760), 40, [GOLD, ac, ac2, WHITE], 0.6, seed)
            streamer(A, -20, 1290, 560, GOLD, 0.7)
            streamer(A, 520, 1300, 600, ac, 0.6)
        elif kind == "dark":
            A.glow(900, 260, 420, GOLD, 0.10)
            firework(A, 960, 290, 90, GOLD)
            firework(A, 1010, 520, 50, ac, 0.9)
            confetti(A, (870, 340, 1070, 1150), 16, [GOLD, ac, ac2], 0.5, seed)
            streamer(A, -20, 1300, 650, GOLD, 0.6)
        elif kind == "light":
            A.glow(930, 200, 380, GOLD, 0.2)
            firework(A, 965, 290, 85, ac)
            firework(A, 1035, 460, 40, ac2)
            confetti(A, (880, 330, 1070, 1150), 14, [ac, ac2, GOLD], 0.5, seed)
            streamer(A, -20, 1300, 520, ac, 0.5, 6)
        elif kind == "light2":
            A.glow(150, 1250, 380, GOLD, 0.16)
            firework(A, 990, 260, 60, GOLD)
            for sx, sy, sr in ((960, 330, 12), (1030, 470, 9)):
                sparkle(A, sx, sy, sr, ac)
            confetti(A, (880, 380, 1070, 1150), 12, [ac, ac2, GOLD], 0.5, seed)
            streamer(A, -20, 1290, 480, ac2, 0.6, 6)
        else:
            A.rect(40, 40, 1040, 1310, None, outline=GOLD, width=2, r=36)
            firework(A, 820, 270, 100, ac)
            firework(A, 560, 150, 50, GOLD)
            confetti(A, (240, 60, 1040, 330), 26, [ac, ac2, GOLD], 0.5, seed)
            streamer(A, 40, 1290, 600, GOLD, 0.7)
    elif theme == "kite":
        if kind == "cover":
            A.glow(780, 300, 520, GOLD, 0.10)
            A.glow(200, 1200, 500, SAFFRON, 0.08)
            for kx, ky, ks, ka, c1, c2 in ((820, 250, 120, -12, SAFFRON, GOLD), (600, 170, 62, 8, GREEN, WHITE),
                                           (960, 520, 58, 14, WHITE, SAFFRON), (420, 330, 44, -6, GOLD, SAFFRON),
                                           (700, 470, 40, 18, GREEN, GOLD), (300, 170, 34, 10, WHITE, GREEN)):
                kite_string(A, kx, ky + ks * 1.05, kx - 300, 1350, 0.25)
                kite(A, kx, ky, ks, ka, c1, c2)
            for sx, sy, sr in ((520, 90, 10), (1010, 330, 8), (250, 420, 7), (880, 640, 9)):
                sparkle(A, sx, sy, sr)
            confetti(A, (60, 60, 1040, 700), 36, [GOLD, GREEN, SAFFRON, WHITE], 0.55, seed)
            ribbons(A, 1240, [SAFFRON, GOLD, IVORY], 30, 8, 0.8)
        elif kind == "dark":
            A.glow(900, 280, 420, GOLD, 0.1)
            kite_string(A, 960, 420, 700, 1350, 0.3)
            kite(A, 960, 320, 70, 12, SAFFRON, GOLD)
            for sx, sy, sr in ((880, 150, 9), (1030, 600, 8)):
                sparkle(A, sx, sy, sr)
            confetti(A, (880, 650, 1070, 1150), 12, [GOLD, SAFFRON, GREEN], 0.5, seed)
            ribbons(A, 1250, [SAFFRON, GOLD, IVORY], 24, 6, 0.7, 20)
        elif kind == "light":
            A.glow(900, 200, 420, GOLD, 0.18)
            kite(A, 975, 270, 66, 12, SAFFRON, GOLD)
            kite_string(A, 975, 340, 760, 1350, 0.4)
            confetti(A, (880, 600, 1070, 1150), 10, [SAFFRON, GREEN, GOLD], 0.4, seed)
            A.line([(72, 1220), (700, 1220)], GOLD, 2, 0.7)
            sparkle(A, 72, 1220, 10)
        elif kind == "light2":
            kite(A, 1010, 250, 44, -10, GREEN, GOLD, tail=False)
            kite(A, 120, 1250, 50, 10, SAFFRON, GOLD, tail=False)
            for sx, sy, sr in ((940, 260, 9), (1030, 420, 7)):
                sparkle(A, sx, sy, sr)
            confetti(A, (880, 450, 1070, 1150), 10, [SAFFRON, GREEN, GOLD], 0.4, seed)
        else:
            A.rect(40, 40, 1040, 1310, None, outline=GOLD, width=2, r=36)
            ribbons(A, 232, [SAFFRON, GOLD, GREEN], 16, 6, 0.8, 16)
            ribbons(A, 1230, [GREEN, GOLD, SAFFRON], 30, 7, 0.8, 20)
            kite(A, 950, 390, 56, 10, SAFFRON, GOLD)
            kite(A, 140, 1080, 40, -12, GREEN, GOLD, tail=False)
            confetti(A, (700, 420, 1040, 1150), 10, [SAFFRON, GREEN, GOLD], 0.4, seed)
    else:  # republic
        tri = [SAFFRON, WHITE if on_dark else (235, 228, 214), GREEN]
        if kind == "cover":
            A.glow(780, 300, 520, GOLD, 0.10)
            A.glow(200, 1200, 500, SAFFRON, 0.08)
            bunting(A, 240, 30, 880, 20, 130, tri, 40)
            bunting(A, 420, 250, 1100, 320, 90, tri, 30, 0.85)
            for sx, sy, sr in ((900, 470, 14), (640, 520, 10), (1010, 640, 9), (300, 420, 8), (480, 140, 9)):
                sparkle(A, sx, sy, sr)
            confetti(A, (60, 380, 1040, 760), 30, [GOLD, SAFFRON, GREEN, WHITE], 0.5, seed)
            ribbons(A, 1230, [SAFFRON, WHITE, GREEN], 45, 10, 0.9)
        elif kind == "dark":
            A.glow(900, 260, 400, GOLD, 0.1)
            for i, col in enumerate([SAFFRON, WHITE, GREEN]):
                A.rect(-10, 1225 + i * 30, 1090, 1225 + i * 30 + 18, col, 0.85, r=9)
            bunting(A, 840, 190, 1100, 230, 60, tri, 28)
            for sx, sy, sr in ((950, 360, 10), (1020, 560, 8)):
                sparkle(A, sx, sy, sr)
            confetti(A, (880, 620, 1070, 1150), 10, [GOLD, SAFFRON, GREEN], 0.5, seed)
        elif kind == "light":
            A.glow(920, 200, 400, GOLD, 0.18)
            bunting(A, 800, 180, 1100, 210, 100, tri, 30)
            for sx, sy, sr in ((960, 330, 10), (1030, 500, 8)):
                sparkle(A, sx, sy, sr)
            confetti(A, (880, 560, 1070, 1150), 10, [SAFFRON, GREEN, GOLD], 0.4, seed)
            A.line([(72, 1220), (700, 1220)], GOLD, 2, 0.7)
            sparkle(A, 72, 1220, 10)
        elif kind == "light2":
            A.glow(150, 1250, 380, GOLD, 0.16)
            ribbons(A, 1255, [SAFFRON, (235, 228, 214), GREEN], 30, 8, 0.85, 20)
            for sx, sy, sr in ((980, 160, 14), (920, 300, 9), (1030, 420, 8)):
                sparkle(A, sx, sy, sr)
            confetti(A, (880, 460, 1070, 1150), 10, [SAFFRON, GREEN, GOLD], 0.4, seed)
        else:
            A.rect(40, 40, 1040, 1310, None, outline=GOLD, width=2, r=36)
            bunting(A, 240, 50, 880, 50, 110, tri, 32)
            ribbons(A, 1220, [SAFFRON, (235, 228, 214), GREEN], 30, 8, 0.85, 22)
            for sx, sy, sr in ((90, 1120, 10), (990, 1100, 12)):
                sparkle(A, sx, sy, sr)
    A.k = 1.0
    return A


# ---------------------------------------------------------------- topic icons (120x120 box, drawn on Art)

def _icon(A, name, ox, oy, size, P, dark_badge):
    k = size / 120.0
    fg = IVORY if dark_badge else P["dark"]
    ac, ac2, g = P["accent"], P["accent2"], GOLD

    def X(x): return ox + x * k
    def Y(y): return oy + y * k
    def R(x0, y0, x1, y1, col, r=0, a=1.0): A.rect(X(x0), Y(y0), X(x1), Y(y1), col, a, r=r * k)
    def C(x, y, r, col, a=1.0, outline=None, w=0): A.circle(X(x), Y(y), r * k, col, a, outline, w * k)
    def Pg(pts, col, a=1.0): A.poly([(X(x), Y(y)) for x, y in pts], col, a)
    def L(pts, col, w=4, a=1.0): A.line([(X(x), Y(y)) for x, y in pts], col, w * k, a)

    if name == "phone":
        R(36, 14, 84, 106, ac, 10); R(41, 24, 79, 92, IVORY, 4); C(60, 99, 3.5, g); R(52, 17, 68, 20, g, 2)
    elif name == "battery":
        R(22, 38, 92, 82, None, 10); A.rect(X(22), Y(38), X(92), Y(82), None, outline=fg, width=5 * k, r=10 * k)
        R(92, 50, 100, 70, fg, 3)
        for i, col in enumerate((ac2, ac2, g)):
            R(30 + i * 20, 46, 46 + i * 20, 74, col, 3)
    elif name == "laptop":
        R(24, 26, 96, 78, ac, 6); R(30, 32, 90, 72, IVORY, 3); Pg([(14, 82), (106, 82), (98, 92), (22, 92)], g)
    elif name == "card":
        R(14, 30, 106, 92, ac, 10); R(14, 44, 106, 56, fg); R(24, 66, 44, 80, g, 3); R(54, 72, 92, 76, IVORY, 2)
    elif name == "gift":
        R(22, 52, 98, 104, ac, 5); R(16, 40, 104, 56, ac, 5); R(54, 40, 66, 104, g)
        C(48, 32, 11, None, outline=g, w=5); C(72, 32, 11, None, outline=g, w=5)
    elif name == "cart":
        L([(10, 24), (26, 24), (38, 78), (94, 78)], fg, 6)
        Pg([(30, 34), (104, 34), (96, 66), (36, 66)], ac); C(44, 94, 8, g); C(88, 94, 8, g)
    elif name == "tag":
        Pg([(14, 60), (60, 14), (104, 14), (104, 58), (58, 106)], ac); C(84, 34, 8, IVORY)
        L([(46, 64), (70, 64)], IVORY, 5); L([(52, 78), (70, 78)], IVORY, 5)
    elif name == "bell":
        Pg([(60, 16), (84, 32), (88, 74), (100, 88), (20, 88), (32, 74), (36, 32)], ac); C(60, 98, 9, g); C(60, 14, 5, g)
    elif name == "shield":
        Pg([(60, 10), (100, 26), (96, 70), (60, 108), (24, 70), (20, 26)], ac2)
        L([(40, 58), (55, 74), (82, 44)], IVORY, 8)
    elif name == "tv":
        R(10, 20, 110, 84, ac, 8); R(17, 27, 103, 77, IVORY, 4); R(52, 84, 68, 96, g); R(34, 96, 86, 102, g, 3)
    elif name == "box":
        Pg([(60, 14), (104, 34), (60, 54), (16, 34)], g); Pg([(16, 34), (60, 54), (60, 106), (16, 86)], ac)
        Pg([(104, 34), (60, 54), (60, 106), (104, 86)], ac, 0.75); L([(38, 24), (82, 44), (82, 60)], IVORY, 5)
    elif name == "calendar":
        R(16, 24, 104, 104, IVORY, 10); R(16, 24, 104, 46, ac, 10); R(16, 36, 104, 46, ac)
        R(34, 14, 42, 34, g, 3); R(78, 14, 86, 34, g, 3)
        for r_ in range(2):
            for c_ in range(3):
                R(30 + c_ * 24, 58 + r_ * 22, 44 + c_ * 24, 70 + r_ * 22, ac2 if (r_, c_) == (1, 2) else fg, 3, 0.85)
    elif name == "wallet":
        R(14, 30, 106, 96, ac, 12); R(60, 50, 110, 78, g, 10); C(76, 64, 6, ac); R(14, 30, 106, 44, fg, 8, 0.25)
    elif name == "scale":
        L([(60, 16), (60, 98)], fg, 6); L([(22, 34), (98, 34)], g, 6); R(40, 98, 80, 106, fg, 3)
        Pg([(8, 70), (36, 70), (22, 38)], ac, 0.0); Pg([(6, 66), (38, 66), (32, 78), (12, 78)], ac)
        Pg([(82, 66), (114, 66), (108, 78), (88, 78)], ac2); L([(22, 34), (10, 66)], g, 3); L([(22, 34), (34, 66)], g, 3)
        L([(98, 34), (86, 66)], g, 3); L([(98, 34), (110, 66)], g, 3)
    elif name == "chart":
        for i, h in enumerate((30, 50, 70)):
            R(20 + i * 28, 100 - h, 40 + i * 28, 100, (ac2, g, ac)[i], 4)
        L([(16, 64), (46, 44), (70, 54), (104, 18)], fg, 5); Pg([(104, 12), (108, 30), (92, 22)], fg)
    elif name == "receipt":
        Pg([(24, 10), (96, 10), (96, 108), (84, 100), (72, 108), (60, 100), (48, 108), (36, 100), (24, 108)], IVORY)
        for i, w in enumerate((56, 40, 50, 30)):
            R(34, 26 + i * 16, 34 + w, 32 + i * 16, fg, 2, 0.8)
        R(62, 88, 88, 94, ac, 2)
    elif name == "heater":
        for i in range(5):
            R(18 + i * 17, 24, 32 + i * 17, 92, ac, 6)
        R(14, 92, 106, 100, g, 3); C(28, 106, 5, fg); C(92, 106, 5, fg)
    elif name == "drop":
        Pg([(60, 10), (88, 58), (32, 58)], ac2); C(60, 72, 30, ac2); C(50, 70, 7, IVORY, 0.7)
    elif name == "wind":
        R(32, 10, 88, 108, IVORY, 14); A.rect(X(32), Y(10), X(88), Y(108), None, outline=fg, width=4 * k, r=14 * k)
        for i in range(5):
            R(42, 26 + i * 10, 78, 30 + i * 10, ac2, 2)
        C(60, 88, 10, ac)
    elif name == "fridge":
        R(28, 8, 92, 110, IVORY, 10); A.rect(X(28), Y(8), X(92), Y(110), None, outline=fg, width=4 * k, r=10 * k)
        L([(28, 44), (92, 44)], fg, 4); R(36, 22, 40, 36, ac, 2); R(36, 54, 40, 78, ac, 2)
    elif name == "washer":
        R(18, 10, 102, 110, IVORY, 10); A.rect(X(18), Y(10), X(102), Y(110), None, outline=fg, width=4 * k, r=10 * k)
        C(60, 66, 30, ac2); C(60, 66, 20, IVORY, 0.6); C(32, 24, 4, ac); C(46, 24, 4, g)
    elif name == "cream":
        R(28, 40, 92, 104, ac, 12); R(36, 24, 84, 42, g, 6); R(40, 62, 80, 78, IVORY, 4)
    elif name == "mixer":
        Pg([(34, 12), (86, 12), (80, 70), (40, 70)], IVORY); L([(34, 12), (86, 12), (80, 70), (40, 70), (34, 12)], fg, 4)
        R(30, 70, 90, 106, ac, 8); C(60, 88, 8, g)
    elif name == "camera":
        R(12, 34, 108, 98, ac, 12); R(40, 22, 72, 36, ac, 5); C(60, 66, 22, IVORY); C(60, 66, 13, fg); C(94, 48, 5, g)
    elif name == "speaker":
        R(30, 10, 90, 110, ac, 14); C(60, 74, 20, fg); C(60, 74, 9, g); C(60, 34, 10, fg); C(60, 34, 4, g)
    elif name == "chikki":
        C(60, 82, 46, None, outline=g, w=4); A.circle(X(60), Y(82), 0, None)
        Pg([(14, 82), (106, 82), (96, 96), (24, 96)], g)
        for x_, y_ in ((30, 58), (56, 50), (80, 60), (42, 66), (68, 68)):
            R(x_, y_, x_ + 22, y_ + 16, ac, 4)
    elif name == "spool":
        R(22, 30, 98, 90, ac, 10)
        for i in range(6):
            L([(26, 38 + i * 8), (94, 42 + i * 8)], IVORY, 3, 0.85)
        R(14, 22, 26, 98, g, 5); R(94, 22, 106, 98, g, 5); L([(98, 60), (112, 40), (116, 20), (108, 8)], ac2, 3)
    elif name == "sun":
        C(46, 46, 22, g)
        for kk in range(8):
            ang = math.radians(kk * 45)
            L([(46 + 28 * math.cos(ang), 46 + 28 * math.sin(ang)), (46 + 38 * math.cos(ang), 46 + 38 * math.sin(ang))], g, 5)
        R(40, 74, 72, 96, fg, 10); R(80, 74, 112, 96, fg, 10); L([(72, 82), (80, 82)], fg, 4)
    elif name == "bandage":
        Pg(rot([(-46, -16), (46, -16), (46, 16), (-46, 16)], -35, 60, 60), (240, 190, 140))
        Pg(rot([(-14, -16), (14, -16), (14, 16), (-14, 16)], -35, 60, 60), IVORY)
        for dx, dy in ((-4, -4), (4, 4), (-4, 4), (4, -4)):
            C(60 + dx, 60 + dy, 2, fg, 0.6)
    elif name == "kite":
        kite(A, X(60), Y(52), 40 * k, 0, ac, g, tail=False); L([(60, 94), (70, 104), (56, 114)], g, 3)
    elif name == "party":
        Pg([(18, 104), (46, 40), (82, 76)], ac); L([(30, 76), (54, 92)], g, 4)
        for x_, y_, col in ((70, 26, g), (92, 44, ac2), (100, 18, ac), (84, 10, IVORY)):
            C(x_, y_, 5, col)
        L([(58, 36), (74, 18)], g, 4); L([(86, 62), (106, 54)], ac2, 4)
    elif name == "chat":
        R(12, 16, 108, 82, ac, 18); Pg([(30, 80), (52, 80), (26, 104)], ac)
        for x_ in (38, 60, 82):
            C(x_, 49, 7, IVORY)
    elif name == "clock":
        C(60, 62, 46, IVORY); C(60, 62, 46, None, outline=fg, w=5); L([(60, 62), (60, 32)], ac, 6); L([(60, 62), (82, 74)], fg, 5)
        C(60, 62, 5, g)
    elif name == "lightning":
        Pg([(68, 8), (26, 66), (56, 66), (46, 112), (94, 50), (62, 50), (74, 8)], g)
    elif name == "star":
        star5(A, X(60), Y(62), 50 * k, g)
    elif name == "check":
        C(60, 60, 48, ac2); L([(36, 60), (54, 78), (86, 42)], IVORY, 10)
    elif name == "snow":
        snowflake(A, X(60), Y(60), 46 * k, ac2 if not dark_badge else IVORY, 1.0, 6 * k)
    else:  # bulb
        C(60, 48, 32, g); R(46, 76, 74, 92, ac, 4); R(50, 96, 70, 104, ac, 4)
        L([(52, 50), (60, 62), (68, 50)], IVORY, 4)


ICON_RULES = [
    ("spool", r"manja|dhaag|charkhi"), ("sun", r"dhoop|sunglass|\bsun\b|\bcap\b"), ("bandage", r"ungli|finger|tape"),
    ("speaker", r"speaker|music|gaana"), ("chikki", r"chikki|snack|khana|drinks|food"), ("kite", r"patang|kite"),
    ("heater", r"heater|garmi"), ("drop", r"geyser|paani|water"), ("wind", r"purifier|hawa|\bair\b|hepa|filter"),
    ("fridge", r"fridge|refrigerator"), ("washer", r"washing|kapd"), ("mixer", r"mixer|grinder|\bjar"),
    ("cream", r"cream|skin|lotion|ingredient|patch test"), ("camera", r"photo|camera|selfie"),
    ("battery", r"battery|charging|charger|power bank"), ("phone", r"phone|mobile|smartphone|processor|\bram\b|display"),
    ("laptop", r"laptop"), ("tv", r"\btv\b|television|screen|panel"),
    ("card", r"card|credit|debit|bank|reward|points|emi"), ("gift", r"gift|tohfa"),
    ("receipt", r"bill|invoice|receipt|statement"), ("box", r"deliver|parcel|unbox|packag|seal|return|exchange"),
    ("bell", r"notification|alert|reminder"), ("shield", r"safe|secur|warrant|guarantee|original|seller"),
    ("cart", r"cart|wishlist|\blist\b|need|want"), ("lightning", r"lightning|flash|jaldi|quick|deal ka time"),
    ("calendar", r"date|calendar|expiry|slot|annual|monthly|mahine|subscription|ott|trial"),
    ("clock", r"time|ghante|wait|timing"), ("scale", r"\bvs\b|compare|\bya\b|choice"),
    ("wallet", r"wallet|paisa|money|bachat|saving|fund|cashback|budget|salary|50-30-20"),
    ("tag", r"price|discount|sasta|mehenga|unit|offer|coupon|₹|sale"), ("chart", r"chart|trend|history|review"),
    ("party", r"party|celebrat|new year|decor|guest"), ("chat", r"comment|sawal|question|q&a|batao"),
    ("star", r"star|rating|brand|best"), ("snow", r"snow|thand|winter|sardi|cold"),
    ("check", r"rule|resolution|goal|checklist|check"),
]
FALLBACK_ICONS = ["bulb", "star", "check", "tag", "wallet", "shield"]


def pick_icons(slides, topic):
    used, out = set(), []
    for s in slides:
        choice = None
        for field in (s.get("heading", ""), s.get("body", ""), topic):
            text = (field or "").lower()
            for name, pat in ICON_RULES:
                if name not in used and re.search(pat, text):
                    choice = name
                    break
            if choice:
                break
        if not choice:
            choice = next((f for f in FALLBACK_ICONS if f not in used), "bulb")
        used.add(choice)
        out.append(choice)
    return out


# ---------------------------------------------------------------- slide chrome

def _logo_img():
    import base64
    import io
    if LOGO.exists():
        return Image.open(LOGO).convert("RGBA")
    if LOGO_B64.exists():
        return Image.open(io.BytesIO(base64.b64decode(LOGO_B64.read_text()))).convert("RGBA")
    return None


def chrome_art(A, dark):
    # logo tile frame (logo pasted after downscale)
    A.rect(69, 61, 207, 199, GOLD, 1.0 if dark else 0.6, r=33)
    A.rect(72, 64, 204, 196, IVORY, 1.0, r=30)


def paste_logo(img):
    src = _logo_img()
    if src is None:
        return
    s = 124
    logo = src.resize((s, s), Image.LANCZOS)
    mask = Image.new("L", (s * 4, s * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, s * 4, s * 4], radius=26 * 4, fill=255)
    mask = mask.resize((s, s), Image.LANCZOS)
    alpha = Image.composite(logo.getchannel("A"), Image.new("L", (s, s), 0), mask)
    img.paste(logo.convert("RGB"), (76, 68), alpha)


def counter(d, A, n, total, dark, P, draw_phase):
    f = font("medium", 26)
    label = f"{n}/{total}"
    tw = _measure.textlength(label, font=f)
    w, h = int(tw) + 48, 52
    x, y = W - 80 - w, 104
    if draw_phase == "art":
        A.rect(x, y, x + w, y + h, P["dark"] if dark else P["light"], outline=GOLD, width=2, r=26)
    else:
        d.text((x + 24, y + 9), label, font=f, fill=IVORY if dark else P["dark"])


def swipe(d, A, dark, last, P, phase):
    """'Swipe karo ->' button at the bottom right (Link in bio on the last slide)."""
    f = font("medium", 30)
    label = "Link in bio" if last else "Swipe karo"
    tw = _measure.textlength(label, font=f)
    arrow = 0 if last else 34
    x1, y0, y1 = W - 36, H - 94, H - 34
    x0 = x1 - tw - arrow - 48
    col = GOLD if dark else (190, 110, 0)
    if phase == "art":
        A.rect(x0, y0, x1, y1, P["dark"] if dark else P["light"], outline=GOLD, width=2, r=30)
        if not last:
            ax, ay = x0 + 24 + tw + 12, (y0 + y1) / 2
            A.line([(ax, ay), (ax + 22, ay)], col, 4)
            A.line([(ax + 12, ay - 9), (ax + 22, ay), (ax + 12, ay + 9)], col, 4)
    else:
        d.text((x0 + 24, y0 + 12), label, font=f, fill=col)


# ---------------------------------------------------------------- slides

TOP, BOTTOM = 240, 1200


def render_cover(P, theme, c, total, seed):
    A = background(theme, "cover", P, seed)
    maxw = 880
    tag = Text(c.get("pillar", ""), "medium", 28, WHITE, maxw - 60, max_lines=1, min_size=22)
    kicker = c.get("cover_kicker", "").strip()
    ymin = int(560 * H / 1350)
    ks, ts, ss = 120, 88, 38
    for _ in range(12):
        kb = Text(kicker, "italic", ks, GOLD, maxw, lh=1.08, max_lines=1, min_size=56) if kicker else None
        tb = Text(c["cover_title"], "head", ts, IVORY, maxw, lh=1.08, max_lines=3, min_size=52)
        sb = Text(c.get("cover_sub", ""), "body", ss, (235, 230, 220), maxw, lh=1.38, max_lines=3, min_size=26)
        blocks = [("tag", 56)] + ([("kick", kb.height)] if kb else []) + [("title", tb.height), ("sub", sb.height)]
        gap = 24 if H >= 1350 else 18
        total_h = sum(h for _, h in blocks) + gap * (len(blocks) - 1)
        if total_h <= BOTTOM - ymin:
            break
        ks, ts, ss = ks - 8, ts - 6, max(26, ss - 2)
    y = max(ymin, BOTTOM - total_h)
    tag_w = int(_measure.textlength(tag.text, font=tag.font)) + 56
    A.rect(80, y, 80 + tag_w, y + 56, P["accent"], r=28)
    chrome_art(A, True)
    counter(None, A, 1, total, True, P, "art")
    swipe(None, A, True, False, P, "art")
    img = A.finish()
    paste_logo(img)
    d = ImageDraw.Draw(img)
    for name, h in blocks:
        if name == "tag":
            d.text((108, y + 12), tag.text, font=tag.font, fill=WHITE)
        elif name == "kick":
            kb.draw(d, 80, y, strike=IVORY if c.get("cover_strike") else None)
        elif name == "title":
            tb.draw(d, 80, y)
        else:
            sb.draw(d, 80, y)
        y += h + gap
    counter(d, None, 1, total, True, P, "text")
    swipe(d, None, True, False, P, "text")
    return img


def render_point(P, theme, p, idx, n, total, icon, kind, seed):
    dark = kind == "dark"
    A = background(theme, kind, P, seed)
    maxw = 800
    hcol = IVORY if dark else P["dark"]
    bcol = (230, 226, 216) if dark else P["body_light"]
    tip_bg = (255, 255, 255) if dark else P["tip_bg"]
    tip_col = IVORY if dark else P["tip_text"]
    sizes = dict(h=64, b=35, t=31)
    for _ in range(12):
        hb = Text(p["heading"], "head", sizes["h"], hcol, maxw, lh=1.1, max_lines=2, min_size=48, heading=True)
        bb = Text(p["body"], "body", sizes["b"], bcol, maxw, lh=1.45, max_lines=6, min_size=28)
        tb = Text("Pro tip: " + p["tip"].replace("Pro tip:", "").strip(), "body", sizes["t"], tip_col,
                  maxw - 60, lh=1.4, max_lines=3, min_size=26)
        tip_h = tb.height + 48
        heights = [150, hb.height, bb.height, tip_h]
        gap = 26
        total_h = sum(heights) + gap * 3
        if total_h <= BOTTOM - TOP:
            break
        if sizes["b"] > 29:
            sizes["b"] -= 2
        elif sizes["h"] > 50:
            sizes["h"] -= 4
        else:
            sizes["t"] -= 2
    y0 = TOP + max(0, (BOTTOM - TOP - total_h) // 2)
    # art: badge + tip box
    badge_dark = not dark
    A.circle(155, y0 + 75, 75, P["dark"] if badge_dark else IVORY)
    A.circle(155, y0 + 75, 77, None, outline=GOLD, width=4)
    _icon(A, icon, 103, y0 + 23, 104, P, badge_dark)
    ty = y0 + 150 + gap + hb.height + gap + bb.height + gap
    A.rect(80, ty, 80 + maxw, ty + tip_h, tip_bg, 0.12 if dark else 1.0, r=24)
    chrome_art(A, dark)
    counter(None, A, n, total, dark, P, "art")
    swipe(None, A, dark, False, P, "art")
    img = A.finish()
    paste_logo(img)
    d = ImageDraw.Draw(img)
    numf = font("italic", 120)
    d.text((260, y0 + 75), f"{idx:02d}", font=numf, fill=GOLD if dark else P["accent"], anchor="lm")
    y = y0 + 150 + gap
    y = hb.draw(d, 80, y) + gap
    y = bb.draw(d, 80, y) + gap
    # tip: "Pro tip:" in semibold
    semi = font("semibold", tb.size)
    lab_col = GOLD if dark else P["tip_text"]
    for i, line in enumerate(tb.lines):
        ly = ty + 24 + i * tb.lh
        if i == 0 and line.startswith("Pro tip:"):
            d.text((110, ly), "Pro tip:", font=semi, fill=lab_col)
            off = d.textlength("Pro tip: ", font=semi)
            d.text((110 + off, ly), line[len("Pro tip: "):], font=tb.font, fill=tip_col)
        else:
            d.text((110, ly), line, font=tb.font, fill=tip_col)
    counter(d, None, n, total, dark, P, "text")
    swipe(d, None, dark, False, P, "text")
    return img


def _row_icon(A, i, x, y, P):
    A.rect(x, y, x + 76, y + 76, P["accent"], r=20)
    if i == 0:  # bookmark
        A.poly([(x + 24, y + 16), (x + 52, y + 16), (x + 52, y + 62), (x + 38, y + 50), (x + 24, y + 62)], IVORY)
    elif i == 1:  # share
        for cx, cy in ((x + 52, y + 22), (x + 24, y + 38), (x + 52, y + 54)):
            A.circle(cx, cy, 8, IVORY)
        A.line([(x + 24, y + 38), (x + 52, y + 22)], IVORY, 4)
        A.line([(x + 24, y + 38), (x + 52, y + 54)], IVORY, 4)
    else:  # arrow
        A.line([(x + 18, y + 38), (x + 58, y + 38)], IVORY, 6)
        A.line([(x + 42, y + 22), (x + 58, y + 38), (x + 42, y + 54)], IVORY, 6)


def render_cta(P, theme, total, greeting, seed):
    A = background(theme, "cta", P, seed)
    rows = [("Save karo", "Next shopping se pehle ek baar dekh lena."),
            ("Share karo", "Us dost ko jo har sale mein phas jaata hai."),
            ("Daily deals chahiye?", "Telegram + WhatsApp channel, link in bio.")]
    if greeting:
        first, second = greeting[0], greeting[1]
    else:
        first, second = "Ye post kaam ki", "lagi?"
    big = 92 if H >= 1350 else 76
    f1 = font("head", big)
    f2 = font("italic", big)
    while max(_measure.textlength(first, font=f1), _measure.textlength(second, font=f2)) > 880:
        f1, f2 = font("head", f1.size - 4), font("italic", f2.size - 4)
    title_h = int(f1.size * 1.1) * 2
    row_h, gap = (150, 24) if H >= 1350 else (124, 16)
    total_h = title_h + 40 + 3 * row_h + 2 * gap
    y0 = max(TOP + 20, (TOP + 60) + (BOTTOM - TOP - 60 - total_h) // 2)
    ry = y0 + title_h + 40
    for i in range(3):
        y = ry + i * (row_h + gap)
        A.rect(80, y, 1000, y + row_h, WHITE, 0.75, r=26, outline=GOLD, width=2)
        _row_icon(A, i, 112, y + (row_h - 76) // 2, P)
    chrome_art(A, False)
    counter(None, A, total, total, False, P, "art")
    swipe(None, A, False, True, P, "art")
    img = A.finish()
    paste_logo(img)
    d = ImageDraw.Draw(img)
    d.text((80, y0), first, font=f1, fill=P["dark"])
    d.text((80, y0 + int(f1.size * 1.1)), second, font=f2, fill=P["accent"])
    rt, rs = font("head", 40), font("body", 29)
    for i, (t, s) in enumerate(rows):
        y = ry + i * (row_h + gap)
        d.text((216, y + row_h // 2 - 46), t, font=rt, fill=P["dark"])
        sub = Text(s, "body", 29, (90, 96, 106), 750, max_lines=1, min_size=22)
        d.text((216, y + row_h // 2 + 12), sub.text, font=sub.font, fill=(90, 96, 106))
    counter(d, None, total, total, False, P, "text")
    swipe(d, None, False, True, P, "text")
    return img


POINT_KINDS = ["light", "light2", "dark", "light", "dark", "light2", "light"]


def render_themed(content, date, theme, out_dir):
    P = THEMES[theme]
    slides = content["slides"]
    total = len(slides) + 2
    seed = int(date.replace("-", ""))
    greeting = GREETINGS.get(date)
    if greeting:
        content["greeting"] = greeting[2]
    icons = pick_icons(slides, content.get("topic", ""))
    content["icons"] = icons
    content["theme"] = theme
    paths = _render_set(P, theme, content, slides, icons, total, seed, greeting, out_dir)
    try:  # square 1:1 copy for YouTube community posts (YouTube crops 4:5 images in the feed)
        _render_set(P, theme, content, slides, icons, total, seed, greeting, out_dir / "yt", height=1080)
    except Exception as e:  # never block the Instagram post
        print(f"::warning::YouTube square slides failed: {e}")
    return paths


def _render_set(P, theme, content, slides, icons, total, seed, greeting, out_dir, height=1350):
    global H, TOP, BOTTOM, K
    H, TOP, BOTTOM, K = height, (240 if height >= 1350 else 228), height - 150, height / 1350
    try:
        imgs = [render_cover(P, theme, content, total, seed)]
        for i, p in enumerate(slides, 1):
            kind = POINT_KINDS[(i - 1) % len(POINT_KINDS)]
            imgs.append(render_point(P, theme, p, i, i + 1, total, icons[i - 1], kind, seed + i))
        imgs.append(render_cta(P, theme, total, greeting, seed))
    finally:
        H, TOP, BOTTOM, K = 1350, 240, 1200, 1.0
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, im in enumerate(imgs, 1):
        path = out_dir / f"slide-{i:02d}.jpg"
        im.save(path, "JPEG", quality=92, optimize=True, progressive=False)
        paths.append(path)
    return paths


def square_copies(paths, out_dir):
    """Square YouTube copies for the classic design: slide centred on a soft blurred fill."""
    from PIL import ImageFilter
    out_dir.mkdir(parents=True, exist_ok=True)
    for p in paths:
        im = Image.open(p).convert("RGB")
        bg = im.resize((1080, 1080)).filter(ImageFilter.GaussianBlur(40))
        fg = im.resize((864, 1080), Image.LANCZOS)
        bg.paste(fg, (108, 0))
        bg.save(out_dir / p.name, "JPEG", quality=92)
