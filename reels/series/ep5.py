"""Episode 5 - WhatsApp channel - 'Always Late'. No discount maths; channel messages show illustrative % OFF labels."""
import math
from lib import *
import alib as A

FILENAME = "SuperDealsIndia_Ep5_WhatsApp_AlwaysLate.mp4"
CHIP = "FREE DAILY DEALS ON WHATSAPP"
FLOOR = 1560
BG = make_bg((255, 246, 222), (255, 231, 186), FLOOR, (243, 200, 140), (226, 178, 112),
             blobs=[(160, 330, 120, (255, 239, 205)), (120, 1180, 90, (255, 233, 190))])
SH = (214, 166, 102)
BX = 330
SX0, SX1, ST = 560, 1040, 640       # stall frame
OY0, OY1 = 700, 1400               # opening
BURST = make_burst(13)
MSGS = [(11.2, "Earbuds", "65% OFF"), (11.7, "Kurta", "70% OFF"), (12.2, "Smartwatch", "74% OFF")]
JOIN_T = 9.68


# ---------------------------------------------------------------- stall
def shutter_state(t):
    """(closed fraction, board price or None, stamp scale)"""
    if t < 2.1:
        return 0.0, "₹299", 0.0
    if t < 3.0:
        return ease_in(seg(t, 2.1, 2.25)), "₹299", ease_back(seg(t, 2.28, 2.5))
    if t < 3.4:
        return 1 - ease_io(seg(t, 3.0, 3.4)), "₹199", 1 - seg(t, 3.0, 3.1)
    if t < 4.05:
        return 0.0, "₹199", 0.0
    if t < 12.6:
        return ease_in(seg(t, 4.05, 4.2)), "₹199", ease_back(seg(t, 4.25, 4.45))
    if t < 13.6:
        board = "₹1,299" if t < 13.3 else None
        return 1 - ease_io(seg(t, 12.6, 12.95)), board, 1 - seg(t, 12.6, 12.7)
    return ease_in(seg(t, 13.6, 13.75)), None, ease_back(seg(t, 13.8, 14.0))


def stall(c, t):
    closed, board, st = shutter_state(t)
    n = 8
    sw = (SX1 - SX0 + 60) / n
    c.rect(SX0 - 36, ST - 100, SX1 + 36, ST - 12, NAVY)
    for i in range(n):
        col = PINKM if i % 2 == 0 else WHITE
        x0 = SX0 - 30 + i * sw
        c.rect(x0, ST - 94, x0 + sw, ST - 18, col)
        c.ell(x0 + sw / 2, ST - 18, sw / 2, 22, fill=col)
    c.rrect(SX0, ST, SX1, FLOOR, 12, fill=NAVY)
    c.rect(SX0 + 30, OY0, SX1 - 30, OY1, (255, 248, 226))
    if board:
        c.rrect(650, 790, 950, 1080, 18, fill=WHITE, outline=NAVY, width=6)
        c.text(800, 868, "DEAL!", 64, RED)
        c.text(800, 990, board, 84, NAVY)
    if closed > 0:
        yb = OY0 + (OY1 - OY0) * closed
        c.rect(SX0 + 30, OY0, SX1 - 30, yb, (176, 182, 198))
        y = yb - 30
        while y > OY0:
            c.line([(SX0 + 30, y), (SX1 - 30, y)], (150, 156, 174), 5, caps=False)
            y -= 34
        c.rect(SX0 + 30, yb - 16, SX1 - 30, yb, (120, 126, 146))
        c.rrect(770, yb - 12, 830, yb, 4, fill=NAVY)
    c.rect(SX0 + 16, OY1, SX1 - 16, FLOOR, (236, 196, 150))
    c.line([(SX0 + 16, OY1), (SX1 - 16, OY1)], NAVY, 8, caps=False)
    c.rrect(SX0 + 60, OY1 + 40, SX1 - 60, FLOOR - 30, 10, outline=(206, 164, 118), width=5)
    if st > 0.03:
        stamp(c, 800, 1060, "SOLD OUT", 64, RED, angle=-12, scale=st)


def dizzy(c, x, y, t):
    for i in range(3):
        a = t * 5 + i * 2.09
        sx, sy = x + 120 * math.cos(a), y + 30 * math.sin(a)
        c.poly(star_pts(sx, sy, 20, 9), fill=YELLOW, outline=NAVY, width=3)


def thought(c, t, t0, t1):
    s = ease_back(seg(t, t0, t0 + 0.3)) * (1 - ease_in(seg(t, t1 - 0.2, t1)))
    if s < 0.03:
        return
    for (x, y, r) in ((470, 1090, 12), (505, 1040, 18)):
        c.ell(x, y, r * s, r * s, fill=WHITE, outline=NAVY, width=4)
    c.ell(610, 930, 120 * s, 86 * s, fill=WHITE, outline=NAVY, width=5)
    c.text(610, 934, "?", 96 * s, NAVY)


# ---------------------------------------------------------------- channel phone
def channel_phone(c, cx, cy, t, jit=0.0, k=0.9):
    x0, y0, x1, y1 = phone_shell(c, cx, cy, jit, k, screen=(236, 229, 221), shadow=(224, 184, 128))
    Y = lambda v: y0 + v * k
    cj = cx + jit
    c.rrect(x0 + 18 * k, y0 + 18 * k, x1 - 18 * k, Y(128), 46 * k, fill=(18, 140, 72), corners=(True, True, False, False))
    c.rrect(cj - 55 * k, y0 + 32 * k, cj + 55 * k, y0 + 54 * k, 11 * k, fill=NAVY)
    lg = LOGO.resize((int(58 * k * SS), int(58 * k * SS)), Image.LANCZOS)
    c.paste_center(lg, x0 + 74 * k, Y(92))
    c.text(x0 + 112 * k, Y(84), "SuperDealsIndia", 26 * k, WHITE, anchor="lm")
    c.text(x0 + 112 * k, Y(110), "WhatsApp Channel", 18 * k, (214, 240, 222), anchor="lm", path=FONT_M)
    joined = t >= JOIN_T
    fade = seg(t, MSGS[0][0] - 0.3, MSGS[0][0])
    s = 1 - ease_in(fade)
    if s > 0.03:
        cy0, cy1 = Y(180), Y(760)
        mid = (cy0 + cy1) / 2
        c.rrect(cj - 170 * k * s, mid - (cy1 - cy0) / 2 * s, cj + 170 * k * s, mid + (cy1 - cy0) / 2 * s, 30 * k * s, fill=WHITE)
        ty = lambda v: mid + (Y(v) - mid) * s
        c.ell(cj, ty(280), 56 * k * s, 56 * k * s, fill=WA_GREEN)
        chat_icon(c, cj, ty(276), 28 * k * s, WHITE, WA_GREEN)
        c.text(cj, ty(400), "Get Deals Before", 34 * k * s, NAVY)
        c.text(cj, ty(446), "Anyone Else", 34 * k * s, AMBER)
        c.text(cj, ty(508), "Free daily deals,", 24 * k * s, GREY, path=FONT_M)
        c.text(cj, ty(540), "straight to your phone", 24 * k * s, GREY, path=FONT_M)
        by = ty(690)
        press = 1 - 0.08 * math.sin(seg(t, JOIN_T - 0.05, JOIN_T + 0.15) * math.pi)
        bs = s * press
        if not joined:
            c.rrect(cj - 136 * k * bs, by - 40 * k * bs, cj + 136 * k * bs, by + 40 * k * bs, 40 * k * bs, fill=WA_GREEN)
            c.text(cj, by + 1, "Join Channel", 30 * k * bs, WHITE)
        else:
            c.rrect(cj - 136 * k * bs, by - 40 * k * bs, cj + 136 * k * bs, by + 40 * k * bs, 40 * k * bs, fill=(214, 242, 224),
                    outline=WA_GREEN, width=4)
            check_mark(c, cj - 62 * k * bs, by, 16 * k * bs, WA_GREEN, 6 * k * bs)
            c.text(cj + 20 * k * bs, by + 1, "Joined", 30 * k * bs, (18, 140, 72))
    for i, (tm, name, off) in enumerate(MSGS):
        ms = ease_back(seg(t, tm, tm + 0.25))
        if ms < 0.03:
            continue
        by0 = Y(170 + i * 128)
        bx0, bx1 = x0 + 40 * k, x1 - 56 * k
        h = 104 * k
        c.poly([(bx0, by0 + 10), (bx0 - 16 * k * ms, by0), (bx0 + 10, by0 + 30 * ms)], fill=WHITE)
        c.rrect(bx0, by0, bx0 + (bx1 - bx0) * ms, by0 + h * ms, 18 * k * ms, fill=WHITE)
        if ms > 0.6:
            bolt(c, bx0 + 34 * k, by0 + 40 * k, 16 * k, AMBER, NAVY)
            c.text(bx0 + 58 * k, by0 + 40 * k, name, 24 * k, NAVY, anchor="lm")
            c.text(bx1 - 18 * k, by0 + 40 * k, off, 22 * k, (18, 140, 72), anchor="rm")
            c.text(bx0 + 60 * k, by0 + 78 * k, "Grab it fast", 20 * k, GREY, anchor="lm", path=FONT_M)
            c.text(bx1 - 20 * k, by0 + 78 * k, "now", 18 * k, GREY, anchor="rm", path=FONT_M)


def phone_pos(t):
    if t < 8.0:
        return None
    if t < 10.5:
        return 700, phone_drop_y(t, 8.0, 880)
    if t < 12.6:
        p = ease_io(seg(t, 10.5, 11.0))
        return lerp(700, 540, p), lerp(880, 620, p)
    p = ease_in(seg(t, 12.6, 12.9))
    return 540, lerp(620, -700, p)


# ---------------------------------------------------------------- Baggu timeline
def walk_x(t):
    p = seg(t, 0, 2.1)
    xp = 1 - (1 - p) ** 1.3
    return lerp(-200, BX, xp), xp * 24


def held_tag(c, info, x):
    yt = info["top"]
    hx = x
    hy = yt - 250
    draw_tag(c, hx, hy, "₹1,299", k=0.7, label="DEAL")
    hl, hr = info["handL"], info["handR"]
    c.line([hl, (hx - 120, hy + 150)], NAVY, 8)
    c.line([hr, (hx + 120, hy + 150)], NAVY, 8)


def draw_baggu(c, t):
    kw = dict(shadow=SH, tt=t)
    if t < 2.1:
        x, ph = walk_x(t)
        sw = math.sin(ph)
        baggu(c, x, FLOOR, lift=6 * abs(sw), look=(0.5, 0), eyes="happy", mouth="smile", arms=(16 + 12 * sw, 16 - 12 * sw),
              walk=ph, wig=sw, **kw)
    elif t < 3.0:
        baggu(c, BX, FLOOR, look=(1, 0), eyes="wide", mouth="o", arms=(40, 30), walk=0.9, **kw)
    elif t < 3.7:
        sq = 0.15 * ease_out(seg(t, 3.4, 3.7))
        baggu(c, BX, FLOOR, squash=sq, look=(1, 0), eyes="normal", mouth="flat", arms=(20, 20), **kw)
    elif t < 4.25:
        p = seg(t, 3.7, 4.25)
        x = lerp(BX, 410, ease_in(p))
        ph = p * 14
        baggu(c, x, FLOOR, lift=8 * abs(math.sin(ph)), look=(1, 0), eyes="normal", mouth="flat",
              arms=(40 + 30 * math.sin(ph), 40 - 30 * math.sin(ph)), walk=ph, **kw)
        for i in range(4):
            c.line([(x - 190 - i * 18, 1250 + i * 50), (x - 260 - i * 18, 1250 + i * 50)], (226, 178, 112), 6)
    elif t < 4.7:
        p = seg(t, 4.25, 4.7)
        x = lerp(410, BX, ease_out(p))
        sq = -0.12 * (1 - p)
        baggu(c, x, FLOOR, squash=sq, lift=jump_arc(p, 60), look=(0, 0), eyes="spiral", mouth="o", arms=(70, 70), **kw)
    elif t < 8.6:
        sq = 0.3 * ease_back(seg(t, 4.7, 4.9), 2.0) if t < 6.0 else 0.25
        sad = t >= 6.0
        look = (0.8, -1) if t >= 8.0 else ((0, 0.6) if sad else (0, 0))
        info = baggu(c, BX, FLOOR, squash=sq, look=look, eyes="tired" if sad and t < 8.0 else ("normal" if sad else "spiral"),
                     mouth="frown" if sad else "wavy", arms=(60, 60), **kw)
        if t < 6.0:
            dizzy(c, BX, info["top"] - 40, t)
    elif t < 9.4:
        sq = lerp(0.25, 0, ease_out(seg(t, 8.6, 9.0)))
        baggu(c, BX, FLOOR, squash=sq, look=(0.8, -1), eyes="wide" if t > 9.0 else "normal", mouth="o", arms=(40, 40), **kw)
    elif t < 9.95:
        p = seg(t, 9.4, 9.95)
        baggu(c, BX, FLOOR, squash=-0.1 * math.sin(p * math.pi), lift=jump_arc(p, 200), look=(0.8, -0.8), eyes="normal",
              mouth="big", arms=(30, 92), **kw)
    elif t < 11.2:
        baggu(c, BX, FLOOR, squash=0.1 * (1 - seg(t, 9.95, 10.1)), look=(0.6, -1), eyes="happy", mouth="big", arms=(150, 150), **kw)
    elif t < 12.6:
        hop = sum(40 * math.exp(-8 * (t - tm)) * abs(math.sin((t - tm) * 12)) for tm, _, _ in MSGS if t >= tm)
        baggu(c, BX, FLOOR, lift=hop, look=(0.6, -1), eyes="star", mouth="big", arms=(150, 150), wig=hop / 30, **kw)
    elif t < 12.9:
        sq = 0.15 * ease_out(seg(t, 12.6, 12.9))
        baggu(c, BX, FLOOR, squash=sq, look=(1, 0), eyes="normal", mouth="flat", arms=(20, 20), **kw)
    elif t < 13.3:
        p = seg(t, 12.9, 13.3)
        x = lerp(BX, 410, ease_in(p))
        ph = p * 12
        baggu(c, x, FLOOR, lift=8 * abs(math.sin(ph)), look=(1, 0), eyes="normal", mouth="o", arms=(40, 120), walk=ph, **kw)
        for i in range(4):
            c.line([(x - 190 - i * 18, 1250 + i * 50), (x - 260 - i * 18, 1250 + i * 50)], (226, 178, 112), 6)
    elif t < 13.5:
        baggu(c, 410, FLOOR, look=(1, -0.5), eyes="wide", mouth="big", arms=(150, 175), **kw)
        p = seg(t, 13.3, 13.5)
        draw_tag(c, lerp(800, 410, p), lerp(840, 1150 - 250, p), "₹1,299", k=lerp(1.0, 0.7, p), label="DEAL")
    elif t < 13.85:
        p = seg(t, 13.5, 13.85)
        x = lerp(410, 300, ease_out(p))
        info = baggu(c, x, FLOOR, lift=jump_arc(p, 40), look=(-1, 0), eyes="normal", mouth="big", arms=(172, 172), **kw)
        held_tag(c, info, x)
    else:
        d = t - 13.85
        hop = 34 * abs(math.sin(2 * math.pi * d))
        x = 300 + 26 * math.sin(math.pi * d)
        info = baggu(c, x, FLOOR, squash=0.1 * max(0.0, 1 - hop / 12), lift=hop, look=(0, -0.2),
                     eyes="star" if int(d * 2) % 2 == 0 else "happy", mouth="big", arms=(172, 172), **kw)
        held_tag(c, info, x)


def scene(t):
    c = Cv(BG)
    stall(c, t)
    thought(c, t, 6.5, 8.0)
    pp = phone_pos(t)
    front = t >= 10.5  # before that Baggu stands in front so his tap on the button is visible

    def ph():
        if pp:
            jit = 9 * math.sin(t * 95) if (8.5 <= t < 8.7 or 8.8 <= t < 9.0) else 0.0
            if jit:
                buzz_lines(c, pp[0], pp[1])
            channel_phone(c, pp[0], pp[1], t, jit)

    if not front:
        ph()
    draw_baggu(c, t)
    if front:
        ph()
    if 13.9 <= t:
        stamp(c, 300, 760, "GOT IT!", 58, (18, 140, 72), angle=10, scale=ease_back(seg(t, 13.9, 14.15)), fill=(18, 140, 72))
    draw_burst(c, BURST, t - 14.0)
    if t >= 16.5:
        iris_to_end(c, t - 16.5, 0.0, 0.5, cx=300, cy=1250)
    return c.out()


def s1(tau):
    return scene(tau)


def s2(tau):
    return scene(tau + 6.0)


def s3(tau):
    return scene(tau + 10.5)


def s4(tau):
    return end_card(tau, CHIP)


SCENES = [(0.0, 6.0, s1), (6.0, 10.5, s2), (10.5, 17.0, s3), (17.0, 22.0, s4)]
DURATION = 22.0


def chirp():
    t = A.T(0.12)
    f = 2600 + 1400 * t / 0.12
    return A.fade_tail(A.np.sin(2 * A.np.pi * A.np.cumsum(f) / A.SR) * A.np.exp(-t * 18) * 0.25)


def rattle(d):
    t = A.T(d)
    s = A.band(A.noise(d), 800, 4000) * (0.5 + 0.5 * A.np.sign(A.np.sin(2 * A.np.pi * 26 * t)))
    return s * A.np.minimum(1, t / 0.05) * A.np.minimum(1, (d - t) / 0.05) * 0.3


def audio(path):
    tr = A.Track(DURATION)
    for tc in A.contacts(lambda x: walk_x(x)[1], 0.0, 2.1):
        tr.s(tc, A.footstep(), 0.8)
    tr.s(0.1, A.whistle([72, 76, 79, 76, 77, 81, 79, 0, 76], 0.22), 0.9)
    tr.s(2.0, A.shutter(0.25), 1.0)
    tr.s(2.3, A.thunk(0.25, 110), 0.8)
    tr.m(2.4, A.bassnote(A.mtof(40), 0.5, 3.0), 0.9)
    tr.m(2.75, A.bassnote(A.mtof(39), 0.6, 2.5), 0.9)
    tr.s(3.0, rattle(0.4), 0.9)
    tr.m(3.4, A.bassnote(A.mtof(45), 0.3, 6), 0.8)
    A.chase_music(tr, 3.7, 4.25)
    tr.s(3.7, A.whoosh(0.5), 0.6)
    for tc in A.contacts(lambda x: seg(x, 3.7, 4.25) * 14, 3.7, 4.25):
        tr.s(tc, A.footstep(), 0.8)
    tr.s(3.95, A.shutter(0.25), 1.0)
    tr.s(4.25, A.thunk(0.3, 140), 1.0)
    tr.s(4.27, A.boing(0.6, 320, -150), 0.7)
    tr.s(4.3, A.thunk(0.2, 110), 0.5)
    for tc in (4.8, 5.15, 5.5):
        tr.s(tc, chirp(), 0.9)
        tr.s(tc + 0.12, chirp(), 0.7)
    sad = [69, 0, 67, 0, 65, 64, 0, 0]
    A.tune(tr, 6.0, sad, 0.25, 0.4, 0.6)
    tr.m(6.0, A.bassnote(A.mtof(41), 1.0, 1.5), 0.5)
    tr.s(6.5, A.pop(), 0.6)
    tr.s(8.0, A.whoosh(0.45), 0.7)
    tr.s(8.5, A.buzz(0.2), 1.0)
    tr.s(8.8, A.buzz(0.2), 1.0)
    tr.s(9.4, A.boing(0.5, 200, 260), 0.6)
    tr.s(JOIN_T, A.press_click(), 1.0)
    tr.s(JOIN_T + 0.02, A.ding(), 0.8)
    tr.s(JOIN_T + 0.1, A.sparkle(), 0.8)
    tr.s(10.5, A.swish(0.3), 0.4)
    for tm, _, _ in MSGS:
        tr.s(tm, A.ping(), 0.9)
    A.tune(tr, 11.2, [76, 79, 84, 0, 79, 84, 88], 0.2, 0.45)
    tr.s(12.6, rattle(0.35), 0.9)
    tr.s(12.6, A.whoosh(0.3), 0.6)
    tr.s(12.9, A.whoosh(0.4), 0.6)
    for tc in A.contacts(lambda x: seg(x, 12.9, 13.3) * 12, 12.9, 13.3):
        tr.s(tc, A.footstep(), 0.8)
    tr.s(13.3, A.swish(0.2), 0.8)
    tr.s(13.32, A.pop(), 0.8)
    tr.s(13.55, A.shutter(0.2), 1.0)
    tr.s(13.8, A.thunk(0.25, 110), 0.7)
    tr.s(13.9, A.ding(), 0.9)
    tr.s(14.0, A.pop(), 1.0)
    tr.s(14.02, A.pop(), 0.9)
    tr.s(14.0, A.crackle(), 0.8)
    A.happy_music(tr, 14.0, 16.5)
    tr.s(16.5, A.whoosh(0.5), 0.8)
    A.end_card_audio(tr, 17.0)
    tr.write(path, fade_from=21.2)
