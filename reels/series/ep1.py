"""Episode 1 - Electronics - 'Price Shock'. Headphones: MRP 2,999 -> deal 899 (70.02% off -> 70%)."""
import math
from lib import *
import alib as A

FILENAME = "SuperDealsIndia_Ep1_Electronics_PriceShock.mp4"
CHIP = "ELECTRONICS DEALS"
FLOOR1 = 1560
BG1 = make_bg((255, 246, 222), (255, 231, 186), FLOOR1, (243, 200, 140), (226, 178, 112),
              blobs=[(160, 330, 120, (255, 239, 205)), (930, 520, 170, (255, 236, 196)),
                     (120, 1180, 90, (255, 233, 190)), (980, 1300, 70, (255, 230, 186))])
SH1 = (214, 166, 102)
FLOOR2 = 1560
BG2 = make_bg((226, 244, 255), (190, 228, 250), FLOOR2, (150, 204, 235), (122, 182, 220),
              blobs=[(900, 300, 150, (214, 238, 255)), (140, 860, 120, (206, 234, 252)),
                     (960, 1250, 90, (200, 232, 252))])
SH2 = (112, 168, 206)
BURST = make_burst(3)


def s1_walk(t):
    p = seg(t, 0, 1.8)
    xp = 1 - (1 - p) ** 1.5
    return lerp(-200, 540, xp), xp * 25.2


def s1(t):
    c = Cv(BG1)
    if t >= 2.6:
        ty = lerp(-380, 560, bounce(seg(t, 2.6, 3.1)))
        ang = 14 * math.exp(-2.0 * (t - 2.78)) * math.sin(9 * (t - 2.78)) if t > 2.78 else 0
        draw_tag(c, 540, ty, "₹2,999", angle=ang, k=1.25, string_top=-10)
    kw = dict(shadow=SH1, tt=t)
    if t < 1.8:
        x, ph = s1_walk(t)
        sw = math.sin(ph)
        baggu(c, x, FLOOR1, lift=7 * abs(sw), look=(0.6, 0), arms=(16 + 14 * sw, 16 - 14 * sw), walk=ph, wig=sw, **kw)
    elif t < 2.78:
        d = t - 1.8
        baggu(c, 540, FLOOR1, lift=6 * abs(math.sin(d * 7)), eyes="happy",
              arms=(18 + 10 * math.sin(d * 7), 18 + 10 * math.sin(d * 7 + 1)), wig=math.sin(d * 14), **kw)
    elif t < 3.0:
        baggu(c, 540, FLOOR1, squash=0.2 * ease_out(seg(t, 2.78, 3.0)), look=(0, -1), eyes="wide", mouth="o", arms=(20, 20), **kw)
    elif t < 3.45:
        p = seg(t, 3.0, 3.45)
        baggu(c, lerp(540, 610, ease_out(p)), FLOOR1, squash=lerp(-0.18, 0, p), lift=jump_arc(p, 130), look=(-0.3, -1),
              eyes="wide", mouth="o", arms=(160, 160), wig=1.0, **kw)
    elif t < 3.7:
        baggu(c, 610, FLOOR1, squash=0.22 * (1 - ease_out(seg(t, 3.45, 3.7))), look=(-0.3, -1), eyes="wide", mouth="o",
              arms=(60, 60), **kw)
    else:
        baggu(c, 610 + 3.5 * math.sin(t * 85), FLOOR1, look=(-0.35, -1), eyes="wide", mouth="frown", arms=(28, 28),
              sweat=1 if t > 4.0 else 0, **kw)
    return c.out()


S2_KEYS = [(0.0, 540), (0.5, 540), (1.0, 300), (1.9, 300), (2.5, 780), (3.4, 780), (3.9, 540), (6.0, 540)]
S2_RUNS = [(0.5, 1.0), (1.9, 2.5), (3.4, 3.9)]
TAGS2 = [(1.0, 290, 430, "₹2,799"), (2.5, 790, 430, "₹3,199"), (3.9, 540, 740, "₹2,899")]
SHAKES = [(1.25, 1.85), (2.75, 3.35), (4.1, 4.55)]


def s2_x(tau):
    for (ta, xa), (tb, xb) in zip(S2_KEYS, S2_KEYS[1:]):
        if ta <= tau <= tb:
            return lerp(xa, xb, ease_io(seg(tau, ta, tb)))
    return S2_KEYS[-1][1]


def s2_phase(tau):
    dist = 0.0
    for (a, b) in S2_RUNS:
        if tau > a:
            dist += abs(s2_x(min(tau, b)) - s2_x(a))
    return dist / 11.0


def tags2(c, tau, shrink=0.0):
    for (t0, x, y, txt) in TAGS2:
        hanging_tag(c, tau, t0, x, y, txt, k=0.95, shrink=shrink)


def puffs(c, tau):
    for (a, b) in S2_RUNS:
        s = a
        dr = 1 if s2_x(b) > s2_x(a) else -1
        while s < b:
            age = tau - s
            if 0 <= age < 0.45:
                q = age / 0.45
                r = 12 + 30 * q
                c.ell(s2_x(s) - dr * 70 - dr * 30 * q, FLOOR2 - 8 - 26 * q, r, r * 0.8, fill=mix((242, 250, 255), (150, 204, 235), q))
            s += 0.07


def dropped_magnifier(c, tau):
    p = seg(tau, 4.6, 4.92)
    x = lerp(740, 760, p)
    y = lerp(1170, FLOOR2 - 14, ease_in(p))
    if p >= 1:
        b = tau - 4.92
        y -= 18 * math.exp(-8 * b) * abs(math.sin(b * 18))
    magnifier(c, x - 60, y, lerp(-78, 8, ease_in(p)))


def s2(tau):
    c = Cv(BG2)
    tags2(c, tau)
    puffs(c, tau)
    x = s2_x(tau)
    kw = dict(shadow=SH2, tt=tau)
    running = any(a <= tau < b for a, b in S2_RUNS)
    if tau < 4.6:
        look, mouth, eyes, aR, aL, walk, lift = (0.0, -0.2), "flat", "normal", 120, 22, None, 0
        sweat = 0 if tau < 3.0 else 1
        if tau < 0.5:
            look = (math.sin(tau * 9), -0.2)
        if running:
            ph = s2_phase(tau)
            walk, lift, aL, mouth = ph, 10 * abs(math.sin(ph)), 22 + 28 * math.sin(ph), "o"
            look = (1 if s2_x(tau + 0.05) > x else -1, 0)
        for (t0, tx, ty, _), (sa, sb) in zip(TAGS2, SHAKES):
            if t0 + 0.2 <= tau < sb:
                look = ((0.5 if tx > x + 20 else (-0.5 if tx < x - 20 else 0)), -1)
                aR = 150
                eyes = "wide" if tau < sa else "normal"
                mouth = "o" if tau < sa else "frown"
                if sa <= tau < sb:
                    look = (math.sin((tau - sa) * 28), -0.7)
        info = baggu(c, x, FLOOR2, lift=lift, look=look, eyes=eyes, mouth=mouth, arms=(aL, aR), walk=walk, sweat=sweat,
                     wig=math.sin(tau * 12) if running else 0, **kw)
        magnifier(c, *info["handR"], -62 if aR < 140 else -78)
    else:
        p = seg(tau, 4.6, 4.95)
        sq = 0.4 * ease_back(p, 2.5) if tau <= 5.0 else 0.4 + 0.025 * math.sin((tau - 5.0) * 5)
        baggu(c, x, FLOOR2, squash=sq, look=(0, 0.3), eyes="spiral", mouth="wavy",
              arms=(lerp(22, 86, ease_out(p)), lerp(150, 86, ease_out(p))), sweat=2, **kw)
        dropped_magnifier(c, tau)
    return c.out()


def s3(tau):
    c = Cv(BG2)
    tags2(c, 6.0 + tau, shrink=seg(tau, 0.0, 0.35))
    dropped_magnifier(c, 99)
    if tau >= 0.5:
        py = phone_drop_y(tau, 0.5, 600)
        jit = 9 * math.sin(tau * 95) if (1.0 <= tau < 1.2 or 1.3 <= tau < 1.5) else 0.0
        if jit:
            buzz_lines(c, 540, py)
        deal_phone(c, 540, py, tau, 1.7, "Wireless Headphones", "₹899", "₹2,999", 70, prod_headphones, jit)
    kw = dict(shadow=SH2, tt=tau)
    X = 540
    if tau < 1.1:
        baggu(c, X, FLOOR2, squash=0.4 + 0.025 * math.sin(tau * 5), eyes="shut", mouth="wavy", arms=(86, 86), sweat=1, **kw)
    elif tau < 1.5:
        baggu(c, X, FLOOR2, squash=0.4, look=(0, -1), eyes="tired", mouth="flat", arms=(86, 86), **kw)
    elif tau < 2.7:
        p = ease_out(seg(tau, 1.5, 1.9))
        baggu(c, X, FLOOR2, squash=lerp(0.4, 0.2, p), look=(0, -1), eyes="wide" if tau >= 2.5 else "normal", mouth="o",
              arms=(lerp(86, 40, p), lerp(86, 40, p)), **kw)
    elif tau < 2.9:
        p = seg(tau, 2.7, 2.9)
        sq = lerp(0.2, 0.32, ease_out(seg(tau, 2.7, 2.82))) if tau < 2.82 else lerp(0.32, -0.2, seg(tau, 2.82, 2.9))
        baggu(c, X, FLOOR2, squash=sq, look=(0, -1), eyes="star", mouth="big", arms=(lerp(40, 150, p), lerp(40, 150, p)), **kw)
    elif tau < 3.45:
        p = seg(tau, 2.9, 3.45)
        baggu(c, X, FLOOR2, squash=lerp(-0.2, 0, p), lift=jump_arc(p, 110), look=(0, -0.6), eyes="star", mouth="big",
              arms=(165, 165), wig=1, **kw)
    elif tau < 3.6:
        baggu(c, X, FLOOR2, squash=0.18 * (1 - seg(tau, 3.45, 3.6)), eyes="star", mouth="big", arms=(150, 150), **kw)
    else:
        d = tau - 3.6
        hop = 40 * abs(math.sin(2 * math.pi * d))
        sw = math.sin(4 * math.pi * d)
        baggu(c, X + 40 * math.sin(math.pi * d), FLOOR2, squash=0.1 * max(0.0, 1 - hop / 14), lift=hop, look=(0, -0.3),
              eyes="star" if int(d * 2) % 2 == 0 else "happy", mouth="big", arms=(140 + 30 * sw, 140 - 30 * sw), wig=sw, **kw)
    draw_burst(c, BURST, tau - 3.0)
    iris_to_end(c, tau, 5.5, 6.0)
    return c.out()


def s4(tau):
    return end_card(tau, CHIP)


SCENES = [(0.0, 5.0, s1), (5.0, 11.0, s2), (11.0, 17.0, s3), (17.0, 22.0, s4)]
DURATION = 22.0


def audio(path):
    tr = A.Track(DURATION)
    for tc in A.contacts(lambda x: s1_walk(x)[1], 0.0, 1.8):
        tr.s(tc, A.footstep(), 0.8)
    for (a, b) in S2_RUNS:
        for tc in A.contacts(s2_phase, a, b, offset=5.0):
            tr.s(tc, A.footstep(), 0.7)
    A.tune(tr, 0.2, [72, 76, 79, 76, 77, 81, 79, 76, 74, 79])
    for i, m in enumerate([48, 43, 45, 41, 43]):
        tr.m(0.2 + i * 0.5, A.bassnote(A.mtof(m), 0.48), 0.5)
    for i in range(10):
        tr.m(0.325 + i * 0.25, A.hat(), 0.5)
    tr.s(2.6, A.whoosh(0.3), 0.8)
    tr.s(2.78, A.thunk(), 1.0)
    tr.s(3.0, A.boing(), 0.9)
    tr.s(3.45, A.thunk(0.2, 120), 0.5)
    tr.m(3.7, A.bassnote(A.mtof(40), 0.6, 2.5), 0.9)
    tr.m(4.25, A.bassnote(A.mtof(39), 0.7, 2.0), 0.9)
    A.chase_music(tr, 5.0, 9.6)
    for ts in (5.5, 6.9, 8.4):
        for j, m in enumerate([69, 72, 76, 81]):
            tr.m(ts + j * 0.06, A.pluck(A.mtof(m), 0.3), 0.35)
        tr.s(ts, A.whoosh(0.4), 0.45)
    for t0 in (6.0, 7.5, 8.9):
        tr.s(t0, A.whoosh(0.3), 0.6)
        tr.s(t0 + 0.164, A.thunk(), 0.85)
    for sa in (6.25, 7.75, 9.1):
        tr.s(sa, A.wobble(), 1.0)
    tr.m(9.6, A.sad_trombone(), 1.0)
    tr.s(9.92, A.clink(), 0.6)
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
    tr.s(13.75, A.pop(), 0.5)
    tr.s(13.7, A.sparkle(), 1.0)
    tr.s(13.9, A.boing(0.55, 220, 330), 0.8)
    tr.s(14.0, A.pop(), 1.0)
    tr.s(14.02, A.pop(), 0.9)
    tr.s(14.0, A.crackle(), 0.8)
    A.happy_music(tr, 14.0, 16.5)
    tr.s(16.5, A.whoosh(0.5), 0.8)
    A.end_card_audio(tr, 17.0)
    tr.write(path, fade_from=21.2)
