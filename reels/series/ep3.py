"""Episode 3 - Fashion - 'Window Shopping'. Sunglasses: MRP 1,499 -> deal 449: (1499-449)/1499 = 70.05% -> 70% OFF."""
import math
from lib import *
import alib as A

FILENAME = "SuperDealsIndia_Ep3_Fashion_WindowShopping.mp4"
CHIP = "FASHION DEALS"
FLOOR = 1560
BG = make_bg((242, 238, 255), (222, 214, 252), FLOOR, (188, 174, 240), (166, 150, 228),
             blobs=[(160, 330, 120, (234, 228, 255)), (200, 980, 90, (230, 224, 254))])
SH = (158, 142, 222)
BX = 330
WX0, WX1, WY0, WY1 = 570, 1040, 640, 1480
BURST = make_burst(7)


def shop_window(c, tag_s=0.55, t=0.0):
    # awning
    c.rect(WX0 - 30, WY0 - 96, WX1 + 30, WY0 - 10, NAVY)
    n = 8
    sw = (WX1 - WX0 + 48) / n
    for i in range(n):
        col = AMBER if i % 2 == 0 else WHITE
        x0 = WX0 - 24 + i * sw
        c.rect(x0, WY0 - 90, x0 + sw, WY0 - 16, col)
        c.ell(x0 + sw / 2, WY0 - 16, sw / 2, 22, fill=col)
    c.line([(WX0 - 30, WY0 - 92), (WX1 + 30, WY0 - 92)], NAVY, 6, caps=False)
    # frame + glass
    c.rrect(WX0 - 16, WY0 - 4, WX1 + 16, WY1 + 16, 18, fill=NAVY)
    c.rect(WX0, WY0 + 12, WX1, WY1, (214, 232, 250))
    # reflections (behind the display)
    for (ox, w_) in ((40, 34), (100, 16), (300, 26)):
        c.poly([(WX0 + ox, WY1), (WX0 + ox + w_, WY1), (WX0 + ox + w_ + 260, WY0 + 12), (WX0 + ox + 260, WY0 + 12)],
               fill=(232, 243, 255))
    # spotlight + pedestal + product
    cx = (WX0 + WX1) / 2
    c.poly([(cx - 40, WY0 + 12), (cx + 40, WY0 + 12), (cx + 170, WY1 - 120), (cx - 170, WY1 - 120)], fill=(226, 240, 254))
    c.rrect(cx - 110, WY1 - 150, cx + 110, WY1, 14, fill=WHITE, outline=NAVY, width=6)
    c.rect(cx - 10, WY1 - 360, cx + 10, WY1 - 150, NAVY)
    c.ell(cx, WY1 - 420, 92, 108, fill=(240, 228, 214), outline=NAVY, width=6)
    prod_sunglasses(c, cx, WY1 - 432, 1.15)
    c.rrect(WX0 - 16, WY0 - 4, WX1 + 16, WY1 + 16, 18, outline=NAVY, width=14)
    # tag hanging inside the window
    ang = 4 * math.sin(t * 2.2)
    draw_tag(c, WX1 - 112, WY0 + 120, "₹1,499", angle=ang, scale=tag_s, k=0.6, string_top=WY0 + 12)


def hearts(c, t, t0, t1, x, y):
    for i in range(3):
        ph = ((t - t0) * 0.9 + i * 0.33) % 1.0
        if t0 <= t < t1:
            hx = x + (i - 1) * 60 + 14 * math.sin((t - t0) * 6 + i)
            hy = y - ph * 220
            r = 22 * (1 - 0.4 * ph)
            c.poly(heart_pts(hx, hy, r), fill=(238, 52, 92), outline=NAVY, width=3)


def moth(c, x, y, t, q=1.6):
    f = 0.35 + 0.65 * abs(math.sin(t * 28))
    for side in (-1, 1):
        c.ell(x + side * 20 * q, y - 4 * q, 22 * q, 24 * q * f, fill=(206, 204, 214), outline=NAVY, width=3)
    c.ell(x, y, 9 * q, 20 * q, fill=(150, 148, 162), outline=NAVY, width=3)
    c.line([(x - 4 * q, y - 18 * q), (x - 12 * q, y - 34 * q)], NAVY, 3)
    c.line([(x + 4 * q, y - 18 * q), (x + 12 * q, y - 34 * q)], NAVY, 3)


def walk_x(t):
    p = seg(t, 0, 1.6)
    xp = 1 - (1 - p) ** 1.5
    return lerp(-200, BX, xp), xp * 21


def tag_scale(t):
    return 0.55 + 0.5 * ease_back(seg(t, 4.3, 4.6)) if t < 6 else 1.05


def s1(t):
    c = Cv(BG)
    shop_window(c, tag_scale(t), t)
    kw = dict(shadow=SH, tt=t)
    # breath fog on the glass
    if t > 2.9:
        r = 52 * ease_out(seg(t, 2.9, 3.4)) * (1 - 0.5 * seg(t, 4.4, 5.5))
        c.ell(WX0 + 14, 1300, r * 0.7, r, fill=(240, 246, 255))
    if t < 1.6:
        x, ph = walk_x(t)
        sw = math.sin(ph)
        baggu(c, x, FLOOR, lift=7 * abs(sw), eyes="happy", mouth="smile", arms=(16 + 14 * sw, 16 - 14 * sw), walk=ph, wig=sw, **kw)
    elif t < 1.9:
        baggu(c, BX, FLOOR, look=(1, -0.2), eyes="wide", mouth="o", arms=(20, 20), **kw)
    elif t < 2.6:
        lift = 40 * ease_out(seg(t, 1.9, 2.3)) + 8 * math.sin(t * 6)
        baggu(c, BX, FLOOR, lift=lift, look=(1, -0.2), eyes="heart", mouth="big", arms=(150, 150), wig=0.5, **kw)
    elif t < 4.3:
        p = ease_io(seg(t, 2.6, 3.0))
        x = lerp(BX, 418, p)
        lift = lerp(40, 0, p) + (8 * math.sin(t * 6) if t < 2.8 else 0)
        baggu(c, x, FLOOR, lift=lift, squash=-0.07 * p, look=(1, -0.1), eyes="heart", mouth="big", arms=(60, 120), **kw)
    elif t < 4.9:
        p = seg(t, 4.45, 4.9)
        x = lerp(418, BX, ease_out(p))
        baggu(c, x, FLOOR, lift=jump_arc(p, 110), look=(1, -0.6), eyes="wide", mouth="o", arms=(165, 165), wig=1, **kw)
    else:
        baggu(c, BX + 3 * math.sin(t * 80), FLOOR, look=(0.1, 0.2), eyes="wide", mouth="frown", arms=(28, 28), sweat=1, **kw)
    hearts(c, t, 1.9, 4.3, BX + 40, 1000)
    return c.out()


COINS = [(110, 230, 7.62), (532, 190, 7.74)]


def coin_draw(c, tau):
    # tau = global time; coins pop at 7.2
    for (xe, hh, tl) in COINS:
        if tau < 7.2:
            continue
        p = seg(tau, 7.2, tl)
        x = lerp(BX, xe, p)
        y = lerp(1170, FLOOR - 26, p) - jump_arc(p, hh) if p < 1 else FLOOR - 26 - 30 * math.exp(-9 * (tau - tl)) * abs(math.sin((tau - tl) * 16))
        coin(c, x, y, 26)


def moth_pos(t):
    p = seg(t, 8.4, 10.8)
    return BX + 320 * p + 40 * math.sin(p * 12), 1110 - 760 * p + 30 * math.sin(p * 17)


def cloud_s(t):
    return ease_back(seg(t, 9.3, 9.6))


def s2(tau):
    t = tau + 6.0
    c = Cv(BG)
    shop_window(c, 1.05, t)
    kw = dict(shadow=SH, tt=t)
    if t < 7.2:
        d = t - 6.0
        hop = abs(math.sin(d * math.pi * 2.5)) * 55
        sq = 0.12 * max(0, 1 - hop / 15)
        baggu(c, BX, FLOOR, lift=hop, squash=sq, look=(0, 0.3), eyes="squeeze", mouth="flat", arms=(150, 150), wig=1, **kw)
    elif t < 7.8:
        baggu(c, BX, FLOOR, look=(0, 0.8), eyes="normal", mouth="o", arms=(30, 30), **kw)
    elif t < 8.4:
        baggu(c, BX, FLOOR, look=(0, 1), eyes="normal", mouth="frown", arms=(30, 30), **kw)
    elif t < 9.3:
        mx, my = moth_pos(t)
        baggu(c, BX, FLOOR, look=(clamp((mx - BX) / 200, -1, 1), -1), eyes="wide", mouth="o", arms=(30, 30), **kw)
    else:
        sq = 0.14 * ease_out(seg(t, 9.4, 9.8))
        baggu(c, BX, FLOOR, squash=sq, look=(0, 0.5), eyes="tired", mouth="frown", arms=(20, 20), **kw)
    coin_draw(c, t)
    if 8.4 <= t < 10.8:
        moth(c, *moth_pos(t), t)
    if t >= 9.3:
        rain_cloud(c, BX, 900, t, scale=cloud_s(t))
    return c.out()


def s3(tau):
    t = tau + 11.0
    c = Cv(BG)
    shop_window(c, 1.05, t)
    coin_draw(c, t)
    cs = 1 - ease_in(seg(tau, 0.3, 0.55))
    if cs > 0.03:
        rain_cloud(c, BX, 900, t, scale=cs)
    elif tau < 0.9:
        q = seg(tau, 0.55, 0.9)
        puff(c, BX, 900, 90 * (1 + q), mix((190, 196, 220), (222, 214, 252), q))
    kw = dict(shadow=SH, tt=tau)
    py = None
    if tau >= 0.5:
        py = phone_drop_y(tau, 0.5, 600)
        jit = 9 * math.sin(tau * 95) if (1.0 <= tau < 1.2 or 1.3 <= tau < 1.5) else 0.0
        if jit:
            buzz_lines(c, 540, py)
        deal_phone(c, 540, py, tau, 1.7, "Sunglasses", "₹449", "₹1,499", 70, prod_sunglasses, jit, shadow=(176, 162, 236))
    on = tau >= 3.7
    if tau < 1.1:
        baggu(c, BX, FLOOR, squash=0.14, look=(0, 0.5), eyes="tired", mouth="frown", arms=(20, 20), **kw)
    elif tau < 2.7:
        baggu(c, BX, FLOOR, squash=lerp(0.14, 0.0, seg(tau, 1.1, 1.5)), look=(0.6, -1), eyes="wide" if tau > 2.5 else "normal",
              mouth="o", arms=(30, 30), **kw)
    elif tau < 2.9:
        baggu(c, BX, FLOOR, squash=0.25 * math.sin(seg(tau, 2.7, 2.9) * math.pi), look=(0.6, -1), eyes="star", mouth="big",
              arms=(150, 150), **kw)
    elif tau < 3.45:
        p = seg(tau, 2.9, 3.45)
        baggu(c, BX, FLOOR, squash=lerp(-0.2, 0, p), lift=jump_arc(p, 120), look=(0.4, -0.6), eyes="star", mouth="big",
              arms=(165, 165), wig=1, **kw)
    elif tau < 3.7:
        baggu(c, BX, FLOOR, squash=0.12 * (1 - seg(tau, 3.45, 3.6)), look=(0.5, -0.5), eyes="star", mouth="big", arms=(150, 150), **kw)
    else:
        d = tau - 3.7
        hop = 30 * abs(math.sin(2 * math.pi * d))
        sw = math.sin(4 * math.pi * d)
        pose = int(d * 2) % 2
        baggu(c, BX + 30 * math.sin(math.pi * d), FLOOR, squash=0.1 * max(0.0, 1 - hop / 12), lift=hop, look=(0, 0),
              eyes="normal", mouth="smirk" if pose else "big", arms=(150 + 20 * sw, 40 if pose else 150 - 20 * sw), wig=sw,
              glasses=True, **kw)
    # sunglasses fly from the phone onto Baggu
    if 3.3 <= tau < 3.7 and py is not None:
        p = ease_in(seg(tau, 3.3, 3.7))
        sx = lerp(540, BX, p)
        sy = lerp(py - 360 * 0.9 + 252 * 0.9, 1287, p)
        prod_sunglasses(c, sx, sy, lerp(1.08, 0.98, p))
    if 3.7 <= tau < 4.1:
        r = 60 * (1 - seg(tau, 3.7, 4.1))
        c.poly(star_pts(BX + 120, 1240, r, r * 0.28, n=4), fill=WHITE)
    draw_burst(c, BURST, tau - 3.0)
    iris_to_end(c, tau, 5.5, 6.0, cx=BX, cy=1300)
    return c.out()


def s4(tau):
    return end_card(tau, CHIP)


SCENES = [(0.0, 6.0, s1), (6.0, 11.0, s2), (11.0, 17.0, s3), (17.0, 22.0, s4)]
DURATION = 22.0


def rain_noise(d):
    t = A.T(d)
    s = A.band(A.noise(d), 2000, 8000) * 0.12
    return s * A.np.minimum(1, t / 0.3) * A.np.minimum(1, (d - t) / 0.4)


def audio(path):
    tr = A.Track(DURATION)
    for tc in A.contacts(lambda x: walk_x(x)[1], 0.0, 1.6):
        tr.s(tc, A.footstep(), 0.8)
    tr.s(0.15, A.whistle([79, 76, 79, 84, 81, 0, 79], 0.2), 0.9)
    tr.s(1.65, A.swish(0.15), 0.4)
    tr.s(1.9, A.sparkle(), 0.9)
    for i, m in enumerate([65, 69, 72, 77, 81, 84]):
        tr.m(1.95 + i * 0.07, A.pluck(A.mtof(m), 0.6, 0.7), 0.4)
    dream = [77, 0, 81, 84, 81, 0, 79, 0, 76, 79, 77]
    A.tune(tr, 2.4, dream, 0.18, 0.35, 0.6)
    for i, m in enumerate([41, 45, 43]):
        tr.m(2.4 + i * 0.6, A.bassnote(A.mtof(m), 0.6, 2.0), 0.4)
    t = A.T(0.35)
    squeak = A.np.sin(2 * A.np.pi * A.np.cumsum(1800 + 400 * A.np.sin(2 * A.np.pi * 9 * t)) / A.SR) * A.np.sin(A.np.pi * t / 0.35) * 0.2
    tr.s(2.95, squeak, 0.8)
    tr.s(4.3, A.thunk(0.3, 80), 0.8)
    tr.m(4.3, A.bassnote(A.mtof(40), 0.7, 2.0), 1.0)
    tr.s(4.45, A.boing(0.5), 0.8)
    tr.m(5.1, A.bassnote(A.mtof(39), 0.7, 2.0), 0.8)
    for th in (6.0, 6.4, 6.8):
        tr.s(th + 0.18, A.boing(0.3, 260, 160), 0.5)
        tr.s(th + 0.18, A.clink(3000), 0.15)
    tr.s(7.2, A.pop(), 0.6)
    tr.s(7.62, A.clink(2600), 0.8)
    tr.s(7.74, A.clink(3100), 0.7)
    tr.s(8.4, A.flutter(1.6), 0.9)
    tr.s(9.3, A.thunder(1.4), 1.0)
    tr.s(9.3, rain_noise(2.4), 1.0)
    tr.m(9.6, A.sad_trombone(), 1.0)
    tr.s(11.25, A.whoosh(0.35), 0.4)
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
    tr.s(14.3, A.whoosh(0.4), 0.5)
    tr.s(14.7, A.bell(A.mtof(96), 0.8), 0.7)
    A.happy_music(tr, 14.0, 16.5)
    tr.s(16.5, A.whoosh(0.5), 0.8)
    A.end_card_audio(tr, 17.0)
    tr.write(path, fade_from=21.2)
