"""Episode 4 - Kitchen - 'Mixer Mayhem'. Mixer grinder: MRP 3,895 -> deal 1,790: (3895-1790)/3895 = 54.04% -> 54% OFF."""
import math, random
from lib import *
import alib as A

FILENAME = "SuperDealsIndia_Ep4_Kitchen_MixerMayhem.mp4"
CHIP = "KITCHEN DEALS"
FLOOR = 1560
CT = 1340            # counter top
MX, MQ = 750, 1.5    # mixer x and scale
MPY = CT - 100 * MQ  # mixer origin y (base bottom sits on the counter)
BX = 400
BURST = make_burst(9)
TOSS = [0.8, 1.25, 1.7]


def _bg():
    im = make_bg((236, 250, 242), (208, 238, 222), FLOOR, (176, 214, 196), (150, 196, 176))
    c = Cv(im)
    for y in range(140, FLOOR, 96):
        c.line([(0, y), (W, y)], (222, 242, 232), 3, caps=False)
    for x in range(48, W, 96):
        c.line([(x, 0), (x, FLOOR)], (222, 242, 232), 3, caps=False)
    # shelf with jars
    c.rrect(70, 610, 440, 632, 6, fill=(214, 164, 112), outline=NAVY, width=5)
    for (x, w_, h_, col) in ((110, 60, 90, (255, 200, 120)), (200, 70, 120, (248, 120, 110)), (300, 56, 80, TEAL), (370, 50, 100, AMBER)):
        c.rrect(x, 610 - h_, x + w_, 610, 12, fill=col, outline=NAVY, width=5)
        c.rrect(x - 4, 610 - h_ - 16, x + w_ + 4, 610 - h_ + 4, 6, fill=WHITE, outline=NAVY, width=5)
    # counter cabinet
    c.rect(600, CT, W + 10, FLOOR, (240, 204, 160))
    c.line([(600, CT), (600, FLOOR)], NAVY, 6, caps=False)
    for x in (600, 840):
        c.rrect(x + 22, CT + 46, x + 218, FLOOR - 30, 10, outline=(200, 160, 116), width=5)
        c.rrect(x + 90, CT + 60, x + 150, CT + 74, 7, fill=NAVY)
    c.rrect(580, CT - 26, W + 20, CT + 8, 8, fill=(250, 250, 252), outline=NAVY, width=6)
    return c.im


BG = _bg()
SH = (148, 190, 170)


def tomato(c, x, y, r=24):
    """Green chilli (name kept for the toss logic)."""
    pts = [(x - r * 1.3 + i * r * 2.6 / 10, y + r * 0.5 * math.sin(i / 10 * math.pi) - r * 0.3) for i in range(11)]
    c.line(pts, NAVY, r * 0.75)
    c.line(pts, (72, 172, 60), r * 0.5)
    c.line([(x - r * 1.3, y - r * 0.3), (x - r * 1.7, y - r * 0.75)], (40, 120, 40), r * 0.25)


def jar_halfwidth(y, q=MQ):
    top, bot = MPY - 100 * q, MPY + 22 * q
    f = clamp((bot - y) / (bot - top))
    return lerp(48 * q, 62 * q, f) - 8


def old_mixer(c, t, dx=0.0, dy=0.0, landed=3, blend=0.0, lid=True):
    q = MQ
    px, py = MX + dx, MPY + dy
    body, acc = (176, 176, 188), (132, 124, 112)
    c.rrect(px - 78 * q, py + 20 * q, px + 78 * q, py + 100 * q, 18 * q, fill=body, outline=NAVY, width=6 * q)
    c.line([(px - 50 * q, py + 40 * q), (px - 30 * q, py + 52 * q), (px - 44 * q, py + 66 * q)], (120, 120, 132), 4)
    c.ell(px, py + 60 * q, 20 * q, 20 * q, fill=acc, outline=NAVY, width=5 * q)
    c.poly([(px - 62 * q, py - 100 * q), (px + 62 * q, py - 100 * q), (px + 48 * q, py + 22 * q), (px - 48 * q, py + 22 * q)],
           fill=(200, 216, 222), outline=NAVY, width=6 * q)
    bot = py + 22 * q - 8
    if blend > 0:
        lvl = bot - 110 * q * blend
        pts = []
        for i in range(13):
            yy = lvl + 10 * math.sin(i * 1.1 + t * 30) * min(1, blend * 2)
            hw = jar_halfwidth(yy - dy)
            pts.append((px - hw + 2 * hw * i / 12, yy))
        hwb = jar_halfwidth(bot - dy)
        pts += [(px + hwb, bot), (px - hwb, bot)]
        c.poly(pts, fill=(86, 166, 56))
    else:
        for i in range(landed):
            tomato(c, px + (-18, 18, 0)[i] * q * 0.8, bot - 20 - i * 26, 22)
    if lid:
        c.rrect(px - 70 * q, py - 122 * q, px + 70 * q, py - 96 * q, 8 * q, fill=acc, outline=NAVY, width=6 * q)
    c.line([(px + 62 * q, py - 70 * q), (px + 92 * q, py - 64 * q), (px + 86 * q, py - 10 * q), (px + 52 * q, py - 14 * q)],
           NAVY, 9 * q)


def broken_mixer(c, t):
    q = MQ
    px, py = MX, MPY
    c.rrect(px - 78 * q, py + 20 * q, px + 78 * q, py + 100 * q, 18 * q, fill=(86, 86, 98), outline=NAVY, width=6 * q)
    c.line([(px - 40 * q, py + 22 * q), (px - 20 * q, py + 50 * q), (px - 36 * q, py + 70 * q)], (40, 40, 50), 5)
    c.line([(px + 30 * q, py + 30 * q), (px + 12 * q, py + 58 * q)], (40, 40, 50), 5)
    # spring popping out
    pts = []
    for i in range(14):
        pts.append((px + (14 if i % 2 else -14) * q, py + 20 * q - i * 9 * q))
    c.line(pts, (150, 150, 160), 6)
    c.ell(px, py + 20 * q - 13 * 9 * q, 12 * q, 8 * q, fill=(150, 150, 160), outline=NAVY, width=4)
    # shards
    for (sx, sy, r, a) in ((-120, 96, 22, 0.3), (110, 96, 18, 1.7), (150, 98, 14, 2.6), (-170, 98, 12, 4.0)):
        x, y = px + sx * q * 0.8, py + sy * q
        c.poly([(x + r * math.cos(a), y - r * 0.5), (x + r * math.cos(a + 2.2), y), (x + r * math.cos(a + 4.1), y - r * 0.2)],
               fill=(200, 222, 236), outline=NAVY, width=3)
    smoke(c, t, px, py + 10 * q, rate=0.22)


def smoke(c, t, x, y, rate=0.12, life=1.2, col0=(150, 150, 160)):
    s = 0.0
    k = 0
    while s < t:
        age = t - s
        if age < life:
            q = age / life
            r = 18 + 50 * q
            c.ell(x + 30 * math.sin(k * 1.7) * q + 20 * q, y - 200 * q, r, r * 0.85, fill=mix(col0, (214, 238, 224), q))
        s += rate
        k += 1


def flight(t, t0, dur, x0, y0, x1, y1, h):
    p = seg(t, t0, t0 + dur)
    return p, lerp(x0, x1, p), lerp(y0, y1, p) - jump_arc(p, h)


# ---------------------------------------------------------------- scene 1
def s1(t):
    c = Cv(BG)
    kw = dict(shadow=SH, tt=t, hat="chef")
    landed = sum(1 for tt in TOSS if t >= tt + 0.45)
    running = 2.6 <= t < 4.4
    dx = dy = 0.0
    if running:
        e = min(1, (t - 2.6) / 0.6)
        dx = 11 * e * math.sin(t * 70)
        dy = -abs(8 * e * math.sin(t * 43))
    blend = ease_out(seg(t, 2.7, 3.4)) * 0.8 if t >= 2.7 else 0.0
    if running:
        smoke(c, t - 2.9, MX - 80, MPY + 40, rate=0.15) if t > 2.9 else None
        if t > 3.4:
            smoke(c, t - 3.4, MX + 90, MPY + 50, rate=0.18)
    old_mixer(c, t, dx, dy, landed=landed, blend=blend if t >= 2.7 else 0.0, lid=t < 4.3)
    # tomatoes in flight
    for tt in TOSS:
        if tt <= t < tt + 0.45:
            p, x, y = flight(t, tt, 0.45, BX + 170, 1290, MX, MPY - 80, 260)
            tomato(c, x, y, 26)
    # lid flying away
    if 4.3 <= t < 5.3:
        p = seg(t, 4.3, 5.3)
        lx, ly = MX + 380 * p, MPY - 122 * MQ - 900 * p + 1200 * p * p
        a = p * 9
        hw, hh = 70 * MQ, 13 * MQ
        pts = [(lx + ddx * math.cos(a) - ddy * math.sin(a), ly + ddx * math.sin(a) + ddy * math.cos(a))
               for ddx, ddy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
        c.poly(pts, fill=(132, 124, 112), outline=NAVY, width=6)
    # Baggu
    if t < 2.2:
        throwing = any(tt - 0.15 <= t < tt + 0.1 for tt in TOSS)
        aR = 150 if throwing else 60
        baggu(c, BX, FLOOR, look=(1, -0.4), eyes="happy" if not throwing else "normal", mouth="big",
              arms=(30, aR), lift=6 * abs(math.sin(t * 6)), **kw)
    elif t < 2.5:
        p = seg(t, 2.2, 2.5)
        ph = p * 6.3
        baggu(c, lerp(BX, 470, p), FLOOR, look=(1, 0), eyes="normal", mouth="smile", arms=(20, 40), walk=ph, **kw)
    elif t < 2.7:
        baggu(c, 470, FLOOR, look=(1, 0.2), eyes="normal", mouth="smile", arms=(20, 112), **kw)
    elif t < 3.0:
        p = seg(t, 2.7, 3.0)
        baggu(c, lerp(470, 380, ease_out(p)), FLOOR, lift=jump_arc(p, 70), look=(1, -0.3), eyes="wide", mouth="o", arms=(160, 160), **kw)
    elif t < 4.6:
        baggu(c, 380 + 3 * math.sin(t * 80), FLOOR, look=(1, -0.3), eyes="wide", mouth="o" if t < 4.0 else "frown",
              arms=(150, 150), sweat=1, **kw)
    else:
        sp = ease_out(seg(t, 4.55, 4.7))
        eyes = "shut" if t < 5.2 or 5.6 <= t < 5.7 else "normal"
        baggu(c, 380, FLOOR, look=(0, 0.2), eyes=eyes, mouth="flat", arms=(14, 14), splash=sp, **kw)
    # splash projectile
    if 4.35 <= t < 4.58:
        p, x, y = flight(t, 4.35, 0.23, MX, MPY - 110, 380, 1290, 120)
        c.ell(x, y, 34, 30, fill=(96, 176, 58))
        for i in range(3):
            c.ell(x + 30 + i * 26, y - 10 + i * 8, 10 - i * 2, 10 - i * 2, fill=(96, 176, 58))
    return c.out()


# ---------------------------------------------------------------- scene 2
def s2(tau):
    t = tau + 6.0
    c = Cv(BG)
    kw = dict(shadow=SH, tt=t, hat="chef")
    if t < 6.4:
        old_mixer(c, t, 4 * math.sin(t * 90), 0, blend=0.8, lid=False)
        for i in range(6):
            a = t * 40 + i * 1.05
            r = 60 + 30 * abs(math.sin(t * 30 + i))
            x0, y0 = MX + 60 * math.cos(a), MPY + 60 + 30 * math.sin(a)
            c.line([(x0, y0), (x0 + r * math.cos(a) * 0.6, y0 + r * math.sin(a) * 0.6)], YELLOW, 6)
        smoke(c, t - 6.0, MX, MPY + 40, rate=0.1)
    else:
        broken_mixer(c, t - 6.4)
        if t < 7.1:
            p = seg(t, 6.4, 7.1)
            puff(c, MX, MPY, 140 + 180 * ease_out(p), mix((120, 120, 132), (208, 238, 222), p ** 1.5))
    hanging_tag(c, t, 7.8, 720, 560, "₹3,895", k=1.1)
    splash = 1.0 if t < 7.0 else lerp(1.0, 0.45, seg(t, 7.0, 7.6))
    if t < 6.4:
        baggu(c, 380, FLOOR, look=(1, 0), eyes="normal", mouth="flat", arms=(14, 14), splash=1, **kw)
    elif t < 6.9:
        p = seg(t, 6.4, 6.9)
        baggu(c, 380, FLOOR, lift=jump_arc(p, 100), look=(1, -0.2), eyes="wide", mouth="o", arms=(165, 165), splash=1, wig=1, **kw)
    elif t < 7.0:
        baggu(c, 380, FLOOR, squash=0.15, look=(1, 0), eyes="wide", mouth="o", arms=(60, 60), splash=1, **kw)
    elif t < 7.7:
        wipe = 150 + 65 * (0.5 + 0.5 * math.sin((t - 7.0) * 18))
        baggu(c, 380, FLOOR, look=(0, 0), eyes="shut", mouth="flat", arms=(14, wipe), splash=splash, **kw)
    elif t < 9.6:
        baggu(c, 380 + (3 * math.sin(t * 80) if t > 8.0 else 0), FLOOR, look=(0.8, -1), eyes="wide",
              mouth="o" if t < 8.4 else "frown", arms=(28, 28), splash=splash, sweat=1 if t > 8.2 else 0, **kw)
    else:
        p = seg(t, 9.6, 9.95)
        sq = 0.4 * ease_back(p, 2.5) if t <= 10.0 else 0.4 + 0.025 * math.sin((t - 10.0) * 5)
        baggu(c, 380, FLOOR, squash=sq, look=(0, 0.3), eyes="spiral", mouth="wavy", arms=(lerp(28, 86, p), lerp(28, 86, p)),
              splash=splash, sweat=2, **kw)
    return c.out()


# ---------------------------------------------------------------- scene 3
def new_mixer(c, t, s):
    if s < 0.03:
        return
    jig = 1.5 * math.sin(t * 60) if t > 0 else 0
    prod_mixer(c, MX + jig, CT - 100 * MQ * s + (1 - s) * 0, MQ * s)
    bot = CT - 100 * MQ * s + 22 * MQ * s - 8
    lvl = bot - 100 * MQ * s * 0.6
    if s > 0.9:
        pts = []
        for i in range(13):
            yy = lvl + 5 * math.sin(i * 0.9 + t * 14)
            hw = jar_halfwidth(yy)
            pts.append((MX + jig - hw + 2 * hw * i / 12, yy))
        hwb = jar_halfwidth(bot)
        pts += [(MX + jig + hwb, bot), (MX + jig - hwb, bot)]
        c.poly(pts, fill=(104, 184, 70))
        c.line([(MX + jig - 38 * MQ, MPY - 80 * MQ), (MX + jig - 30 * MQ, MPY - 10 * MQ)], WHITE, 8 * MQ)


def s3(tau):
    t = tau + 11.0
    c = Cv(BG)
    kw = dict(shadow=SH, tt=tau, hat="chef")
    if tau < 3.2:
        broken_mixer(c, t - 6.4)
    else:
        new_mixer(c, tau - 3.6, ease_back(seg(tau, 3.2, 3.55)))
    if 3.15 <= tau < 3.6:
        q = seg(tau, 3.15, 3.6)
        puff(c, MX, MPY, 120 + 120 * q, mix(WHITE, (208, 238, 222), q))
    if 3.5 <= tau < 4.1:
        r = 70 * (1 - seg(tau, 3.5, 4.1))
        c.poly(star_pts(MX + 110, MPY - 140, r, r * 0.28, n=4), fill=WHITE)
    hanging_tag(c, t, 7.8, 720, 560, "₹3,895", k=1.1, shrink=seg(tau, 0.0, 0.35))
    if tau >= 0.5:
        py = phone_drop_y(tau, 0.5, 600)
        jit = 9 * math.sin(tau * 95) if (1.0 <= tau < 1.2 or 1.3 <= tau < 1.5) else 0.0
        if jit:
            buzz_lines(c, 540, py)
        deal_phone(c, 540, py, tau, 1.7, "Mixer Grinder", "₹1,790", "₹3,895", 54,
                   lambda cc, x, y, q: prod_mixer(cc, x, y + 10 * q, q * 0.92), jit, shadow=(168, 210, 190))
    X = 380
    splash = 0.45 if tau < 2.7 else 0.45 * (1 - seg(tau, 2.7, 2.95))
    if tau < 1.1:
        baggu(c, X, FLOOR, squash=0.4 + 0.025 * math.sin(tau * 5), eyes="shut", mouth="wavy", arms=(86, 86), splash=splash, **kw)
    elif tau < 1.5:
        baggu(c, X, FLOOR, squash=0.4, look=(0.3, -1), eyes="tired", mouth="flat", arms=(86, 86), splash=splash, **kw)
    elif tau < 2.7:
        p = ease_out(seg(tau, 1.5, 1.9))
        baggu(c, X, FLOOR, squash=lerp(0.4, 0.2, p), look=(0.3, -1), eyes="wide" if tau >= 2.5 else "normal", mouth="o",
              arms=(lerp(86, 40, p), lerp(86, 40, p)), splash=splash, **kw)
    elif tau < 2.9:
        p = seg(tau, 2.7, 2.9)
        sq = lerp(0.2, 0.32, ease_out(seg(tau, 2.7, 2.82))) if tau < 2.82 else lerp(0.32, -0.2, seg(tau, 2.82, 2.9))
        baggu(c, X, FLOOR, squash=sq, look=(0.3, -1), eyes="star", mouth="big", arms=(lerp(40, 150, p), lerp(40, 150, p)),
              splash=splash, **kw)
    elif tau < 3.45:
        p = seg(tau, 2.9, 3.45)
        baggu(c, X, FLOOR, squash=lerp(-0.2, 0, p), lift=jump_arc(p, 90), look=(0.3, -0.6), eyes="star", mouth="big",
              arms=(165, 165), wig=1, **kw)
    elif tau < 3.6:
        baggu(c, X, FLOOR, squash=0.18 * (1 - seg(tau, 3.45, 3.6)), eyes="star", mouth="big", arms=(150, 150), **kw)
    else:
        d = tau - 3.6
        hop = 36 * abs(math.sin(2 * math.pi * d))
        sw = math.sin(4 * math.pi * d)
        baggu(c, X + 30 * math.sin(math.pi * d), FLOOR, squash=0.1 * max(0.0, 1 - hop / 12), lift=hop, look=(0.4, -0.3),
              eyes="star" if int(d * 2) % 2 == 0 else "happy", mouth="big", arms=(140 + 30 * sw, 140 - 30 * sw), wig=sw, **kw)
    draw_burst(c, BURST, tau - 3.0)
    iris_to_end(c, tau, 5.5, 6.0, cx=X, cy=1300)
    return c.out()


def s4(tau):
    return end_card(tau, CHIP)


SCENES = [(0.0, 6.0, s1), (6.0, 11.0, s2), (11.0, 17.0, s3), (17.0, 22.0, s4)]
DURATION = 22.0


def audio(path):
    tr = A.Track(DURATION)
    A.tune(tr, 0.2, [72, 74, 76, 79, 76, 74, 72, 79, 81], 0.25, 0.5)
    A.groove(tr, 0.2, 2.45, [48, 43, 45, 43], 0.5, gain=0.45)
    for i, tt in enumerate(TOSS):
        tr.s(tt, A.whoosh(0.3), 0.3)
        tr.s(tt + 0.45, A.plop(), 0.9)
        tr.m(tt + 0.45, A.pluck(A.mtof([84, 88, 91][i]), 0.4), 0.4)
    for tc in (2.3, 2.42):
        tr.s(tc, A.footstep(), 0.7)
    tr.s(2.55, A.press_click(), 1.0)
    tr.s(2.6, A.motor(1.8, 110, 1.0, 1.0), 1.0)
    tr.s(2.75, A.boing(0.4, 230, 200), 0.6)
    tr.s(4.3, A.pop(), 1.0)
    tr.s(4.3, A.whoosh(0.3), 0.6)
    tr.s(4.56, A.splat(), 1.0)
    for tc in (5.05, 5.45):
        tr.s(tc, A.plop(), 0.35)
    tr.m(4.9, A.bassnote(A.mtof(40), 0.7, 2.0), 0.6)
    tr.s(6.0, A.zap(0.4), 1.0)
    tr.s(6.0, A.motor(0.4, 150, 1.5, 0.3), 0.5)
    tr.s(6.4, A.boom(), 1.0)
    tr.s(6.45, A.boing(0.5), 0.7)
    tr.s(6.7, A.boing(0.6, 400, -200), 0.4)
    tr.s(7.05, A.swish(0.25), 0.6)
    tr.s(7.35, A.swish(0.25), 0.6)
    tr.s(7.8, A.whoosh(0.3), 0.6)
    tr.s(7.96, A.thunk(), 0.9)
    tr.m(8.05, A.bassnote(A.mtof(40), 0.6, 2.5), 0.9)
    tr.m(8.6, A.bassnote(A.mtof(39), 0.7, 2.0), 0.9)
    tr.m(9.6, A.sad_trombone(), 1.0)
    tr.s(9.95, A.thunk(0.25, 70), 0.6)
    tr.s(11.0, A.pop(), 0.3)
    tr.s(11.5, A.whoosh(0.45), 0.7)
    tr.s(12.0, A.buzz(0.2), 1.0)
    tr.s(12.3, A.buzz(0.2), 1.0)
    tr.s(12.7, A.blip(), 0.8)
    for dt in (12.8, 12.85, 12.95):
        tr.s(dt, A.pop(), 0.45)
    tr.s(13.25, A.swish(), 0.9)
    tr.s(13.5, A.ding(), 0.9)
    tr.s(13.65, A.pop(), 0.6)
    tr.s(13.7, A.sparkle(), 1.0)
    tr.s(13.9, A.boing(0.55, 220, 330), 0.8)
    tr.s(14.0, A.pop(), 1.0)
    tr.s(14.02, A.pop(), 0.9)
    tr.s(14.0, A.crackle(), 0.8)
    tr.s(14.2, A.pop(), 0.9)
    tr.s(14.5, A.sparkle(), 0.7)
    tr.s(14.6, A.motor(1.9, 170, 0.1, 0.1), 0.35)
    A.happy_music(tr, 14.0, 16.5)
    tr.s(16.5, A.whoosh(0.5), 0.8)
    A.end_card_audio(tr, 17.0)
    tr.write(path, fade_from=21.2)
