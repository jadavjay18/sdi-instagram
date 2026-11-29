"""Episode 2 - Beauty - 'The Long Bill'.
Bill: Lipstick 550 + Face Cream 650 + Serum 750 + Compact 450 = 2,400.
Deal: Skincare combo 999, MRP 2,400 -> (2400-999)/2400 = 58.4% -> 58% OFF."""
import math, random
from lib import *
import alib as A

FILENAME = "SuperDealsIndia_Ep2_Beauty_TheLongBill.mp4"
CHIP = "BEAUTY DEALS"
FLOOR = 1560
BG = make_bg((255, 238, 246), (252, 214, 232), FLOOR, (240, 178, 208), (224, 150, 188),
             blobs=[(170, 360, 130, (255, 228, 240)), (920, 300, 110, (255, 230, 242)), (150, 1150, 90, (252, 222, 236))])
SH = (212, 140, 178)
BX = 420  # Baggu x
RX = 840  # receipt x
ITEMS = [(1.6, "lipstick", "Lipstick", "₹550"), (2.2, "jar", "Face Cream", "₹650"),
         (2.8, "serum", "Serum", "₹750"), (3.4, "compact", "Compact", "₹450")]
TOTAL = "₹2,400"
assert sum(rupees(p) for *_x, p in ITEMS) == rupees(TOTAL), "receipt lines must add up to TOTAL"
BURST = make_burst(5)


def paper_burst():
    rng = random.Random(21)
    out = []
    for i in range(70):
        out.append(dict(x0=rng.uniform(170, 670), y0=rng.uniform(1320, 1550), vx=rng.uniform(-700, 700),
                        vy=-rng.uniform(1400, 2700), col=rng.choice([WHITE, WHITE, (236, 238, 246)]),
                        w=rng.uniform(26, 48), h=rng.uniform(16, 26), spin=rng.uniform(2, 7), ph=rng.uniform(0, 6.28),
                        sway=rng.uniform(10, 30), circ=False))
    return out


PAPER = paper_burst()


# ---------------------------------------------------------------- props
def item(c, kind, x, y, q=1.0):
    if kind == "lipstick":
        c.rrect(x - 20 * q, y, x + 20 * q, y + 60 * q, 6 * q, fill=(60, 60, 80), outline=NAVY, width=5 * q)
        c.rrect(x - 16 * q, y - 22 * q, x + 16 * q, y + 4 * q, 4 * q, fill=(214, 182, 92), outline=NAVY, width=4 * q)
        c.poly([(x - 12 * q, y - 22 * q), (x + 12 * q, y - 22 * q), (x + 12 * q, y - 58 * q), (x - 12 * q, y - 42 * q)],
               fill=(226, 40, 80), outline=NAVY, width=4 * q)
    elif kind == "jar":
        c.rrect(x - 46 * q, y - 6 * q, x + 46 * q, y + 50 * q, 14 * q, fill=WHITE, outline=NAVY, width=5 * q)
        c.rrect(x - 52 * q, y - 30 * q, x + 52 * q, y - 2 * q, 10 * q, fill=TEAL, outline=NAVY, width=5 * q)
        c.rrect(x - 28 * q, y + 10 * q, x + 28 * q, y + 34 * q, 6 * q, fill=(255, 214, 230))
    elif kind == "serum":
        c.rrect(x - 30 * q, y - 20 * q, x + 30 * q, y + 66 * q, 14 * q, fill=(255, 182, 206), outline=NAVY, width=5 * q)
        c.rrect(x - 14 * q, y - 54 * q, x + 14 * q, y - 18 * q, 6 * q, fill=VIOLET, outline=NAVY, width=5 * q)
        c.ell(x, y - 60 * q, 16 * q, 12 * q, fill=VIOLET, outline=NAVY, width=4 * q)
        c.rrect(x - 20 * q, y + 14 * q, x + 20 * q, y + 44 * q, 5 * q, fill=WHITE)
    elif kind == "compact":
        c.ell(x, y, 50 * q, 50 * q, fill=(214, 182, 92), outline=NAVY, width=5 * q)
        c.ell(x, y, 38 * q, 38 * q, fill=(250, 196, 214))
        c.ell(x - 12 * q, y - 12 * q, 10 * q, 10 * q, fill=WHITE)


def item_pos(t, t0):
    p = seg(t, t0, t0 + 0.55)
    x = lerp(1180, BX, p)
    y = lerp(880, 1120, p) - jump_arc(p, 520)
    return p, x, y


def receipt(c, x, bottom, w=300, top=-30):
    if bottom <= top + 10:
        return
    x0, x1 = x - w / 2, x + w / 2
    zz = 16
    c.rect(x0 - 5, top, x1 + 5, bottom - zz, NAVY)
    c.rect(x0, top, x1, bottom - zz, WHITE)
    pts = [(x0, bottom - zz)]
    n = 10
    for i in range(n + 1):
        pts.append((x0 + i * w / n, bottom - (0 if i % 2 else zz) + (zz if False else 0)))
    pts = [(x0, bottom - zz)] + [(x0 + i * w / n, bottom if i % 2 else bottom - zz) for i in range(n + 1)] + [(x1, bottom - zz)]
    c.poly(pts, fill=WHITE)
    c.line([(x0 + i * w / n, bottom if i % 2 else bottom - zz) for i in range(n + 1)], (200, 204, 220), 3, caps=False)
    # content anchored to the bottom (the latest printed line sits at the bottom)
    yb = bottom - 66
    c.text(x0 + 22, yb, "TOTAL", 34, NAVY, anchor="lm")
    c.text(x1 - 22, yb, TOTAL, 38, RED, anchor="rm")
    for i in range(12):
        xx = x0 + 22 + i * 22
        c.line([(xx, yb - 44), (xx + 12, yb - 44)], (170, 176, 196), 3, caps=False)
    for j, (_, _, nm, pr) in enumerate(reversed(ITEMS)):
        yy = yb - 90 - j * 50
        if yy > top + 20:
            c.text(x0 + 22, yy, nm, 27, NAVY, anchor="lm", path=FONT_M)
            c.text(x1 - 22, yy, pr, 27, NAVY, anchor="rm", path=FONT_M)
    rng = random.Random(4)
    yy = yb - 90 - len(ITEMS) * 50 - 10
    while yy > top + 10:
        w1 = rng.uniform(80, 170)
        c.line([(x0 + 22, yy), (x0 + 22 + w1, yy)], (206, 210, 224), 9)
        c.line([(x1 - 22 - rng.uniform(40, 60), yy), (x1 - 22, yy)], (206, 210, 224), 9)
        yy -= 40


def heap(c, cx, base, w, h, tau):
    if h < 4:
        return
    blobs = []
    n = 6
    for i in range(n):
        bx = cx - w / 2 + (i + 0.5) * w / n
        bump = (0.82 + 0.18 * math.sin(i * 2.3)) * h
        blobs.append((bx, base - bump * 0.55, w / n * 0.72, bump * 0.55))
    blobs.append((cx, base - h * 0.62, w * 0.3, h * 0.62))
    for bx, by, rx, ry in blobs:
        c.ell(bx, by, rx + 6, ry + 6, fill=NAVY)
    c.rect(cx - w / 2 - 6, base - h * 0.3, cx + w / 2 + 6, base, NAVY)
    for bx, by, rx, ry in blobs:
        c.ell(bx, by, rx, ry, fill=WHITE)
    c.rect(cx - w / 2, base - h * 0.3, cx + w / 2, base - 2, WHITE)
    # printed lines, like receipt text
    rng = random.Random(8)
    for bx, by, rx, ry in blobs:
        for j in range(3):
            yy = by - ry * 0.35 + j * ry * 0.32
            if yy < base - 8:
                ww = rx * rng.uniform(0.5, 0.9)
                c.line([(bx - ww * 0.6, yy), (bx - ww * 0.6 + ww * 0.7, yy)], (190, 196, 214), 6)
                c.line([(bx + ww * 0.25, yy), (bx + ww * 0.45, yy)], (190, 196, 214), 6)
    # paper curls on the top edge
    if h > 60:
        for i, (bx, by, rx, ry) in enumerate(blobs[:-1]):
            if i % 2 == 0:
                lx, ly = bx + rx * 0.2, by - ry * 0.75
                lr = min(46, 18 + h * 0.12)
                pts = []
                for q in range(60):
                    th = q / 60 * 4.2 * math.pi
                    rr = lr * (0.12 + 0.88 * q / 60)
                    pts.append((lx + rr * math.cos(th), ly + rr * 0.7 * math.sin(th)))
                c.line(pts, NAVY, 7)
                c.line(pts, WHITE, 3, caps=False)
    # strip of paper spilling from the receipt
    c.poly([(cx + w / 2 - 10, base - min(h, 40)), (RX - 140, base - 30), (RX - 140, base), (cx + w / 2 - 10, base)], fill=WHITE)
    c.line([(cx + w / 2 - 10, base - min(h, 40)), (RX - 140, base - 30)], NAVY, 5)


# ---------------------------------------------------------------- scenes
def walk_x(t):
    p = seg(t, 0, 1.2)
    xp = 1 - (1 - p) ** 1.5
    return lerp(-200, BX, xp), xp * 17


def receipt_bottom_s1(t):
    return lerp(-30, FLOOR - 20, ease_out(seg(t, 4.6, 5.8)))


def s1(t):
    c = Cv(BG)
    receipt(c, RX, receipt_bottom_s1(t))
    for (t0, kind, _, _) in ITEMS:
        if t0 <= t < t0 + 0.55:
            p, x, y = item_pos(t, t0)
            item(c, kind, x, y, 1.1)
    kw = dict(shadow=SH, tt=t)
    if t < 1.2:
        x, ph = walk_x(t)
        sw = math.sin(ph)
        baggu(c, x, FLOOR, lift=7 * abs(sw), look=(0.6, 0), arms=(16 + 14 * sw, 16 - 14 * sw), walk=ph, wig=sw, **kw)
    elif t < 4.6:
        sq = 0.0
        happy = False
        for (t0, _, _, _) in ITEMS:
            tl = t0 + 0.55
            if t >= tl:
                sq += 0.16 * math.exp(-10 * (t - tl)) * math.cos(14 * (t - tl))
            if tl <= t < tl + 0.3:
                happy = True
        look = (0.8, -0.7) if t < 4.0 else (0.2, 0)
        baggu(c, BX, FLOOR, squash=sq, look=look, eyes="happy" if happy or t < 1.5 else "normal", mouth="big" if happy else "smile",
              arms=(140 + 8 * math.sin(t * 6), 140 - 8 * math.sin(t * 6)), wig=sq * 4, **kw)
    elif t < 5.55:
        baggu(c, BX, FLOOR, look=(1, -0.6 + 1.2 * seg(t, 4.6, 5.5)), eyes="normal", mouth="o", arms=(40, 40), **kw)
    else:
        p = seg(t, 5.55, 5.95)
        baggu(c, BX, FLOOR, lift=jump_arc(p, 90), squash=-0.12 * math.sin(p * math.pi), look=(1, 0.6), eyes="wide", mouth="o",
              arms=(165, 165), sweat=1, **kw)
    return c.out()


def heap_h(tau):
    return 186 * ease_io(seg(tau, 0.3, 3.4))


def s2(tau):
    c = Cv(BG)
    receipt(c, RX, FLOOR - 20)
    kw = dict(shadow=SH, tt=tau)
    if tau < 0.6:
        baggu(c, BX, FLOOR, look=(1, 0.6), eyes="wide", mouth="o", arms=(60, 60), sweat=1, **kw)
    elif tau < 3.6:
        w = math.sin(tau * 11)
        baggu(c, BX, FLOOR, look=(math.sin(tau * 3) * 0.8, -0.3), eyes="wide", mouth="o" if tau < 2.2 else "frown",
              arms=(165 + 10 * w, 165 - 10 * w), sweat=1, **kw)
    else:
        baggu(c, BX, FLOOR, look=(math.sin((tau - 3.6) * 4), 0.2), eyes="tired", mouth="frown", arms=(95, 95), sweat=2, **kw)
    heap(c, BX, FLOOR, 520, heap_h(tau), tau)
    return c.out()


def s3(tau):
    c = Cv(BG)
    receipt(c, RX, lerp(FLOOR - 20, -60, ease_in(seg(tau, 0.15, 0.6))))
    kw = dict(shadow=SH, tt=tau)
    if tau >= 0.5:
        py = phone_drop_y(tau, 0.5, 600)
        jit = 9 * math.sin(tau * 95) if (1.0 <= tau < 1.2 or 1.3 <= tau < 1.5) else 0.0
        if jit:
            buzz_lines(c, 540, py)
        deal_phone(c, 540, py, tau, 1.7, "Skincare Combo", "₹999", TOTAL, 58, prod_beauty, jit, shadow=(226, 160, 196))
    if tau < 2.7:
        eyes = "shut" if tau < 1.1 else ("normal" if tau < 2.5 else "wide")
        baggu(c, BX, FLOOR, look=(0.3, -1) if tau >= 1.1 else (0, 0), eyes=eyes, mouth="frown" if tau < 1.1 else "o",
              arms=(95, 95), **kw)
        heap(c, BX, FLOOR, 520, heap_h(9), tau)
    elif tau < 3.3:
        p = seg(tau, 2.7, 3.3)
        baggu(c, lerp(BX, 540, ease_out(p)), FLOOR, squash=lerp(-0.2, 0, p), lift=jump_arc(p, 115), look=(0, -0.6), eyes="star",
              mouth="big", arms=(165, 165), wig=1, **kw)
    elif tau < 3.45:
        baggu(c, 540, FLOOR, squash=0.18 * (1 - seg(tau, 3.3, 3.45)), eyes="star", mouth="big", arms=(150, 150), **kw)
    else:
        d = tau - 3.45
        hop = 40 * abs(math.sin(2 * math.pi * d))
        sw = math.sin(4 * math.pi * d)
        baggu(c, 540 + 40 * math.sin(math.pi * d), FLOOR, squash=0.1 * max(0.0, 1 - hop / 14), lift=hop, look=(0, -0.3),
              eyes="star" if int(d * 2) % 2 == 0 else "happy", mouth="big", arms=(140 + 30 * sw, 140 - 30 * sw), wig=sw, **kw)
    draw_burst(c, PAPER, tau - 2.7)
    draw_burst(c, BURST, tau - 3.0)
    iris_to_end(c, tau, 5.5, 6.0)
    return c.out()


def s4(tau):
    return end_card(tau, CHIP)


SCENES = [(0.0, 6.0, s1), (6.0, 11.0, s2), (11.0, 17.0, s3), (17.0, 22.0, s4)]
DURATION = 22.0


def audio(path):
    tr = A.Track(DURATION)
    for tc in A.contacts(lambda x: walk_x(x)[1], 0.0, 1.2):
        tr.s(tc, A.footstep(), 0.8)
    mel = [72, 0, 76, 79, 81, 79, 76, 0, 74, 77, 81, 77, 76, 72, 74, 0, 72]
    A.tune(tr, 0.3, mel, 0.25, 0.5)
    A.groove(tr, 0.3, 4.55, [48, 45, 41, 43], 0.5, gain=0.45)
    for i, (t0, *_rest) in enumerate(ITEMS):
        tr.s(t0, A.whoosh(0.35), 0.35)
        tr.s(t0 + 0.55, A.plop(), 0.9)
        tr.m(t0 + 0.55, A.pluck(A.mtof([84, 88, 91, 96][i]), 0.4), 0.45)
    tr.s(4.6, A.swish(0.3), 0.5)
    tr.s(4.6, A.printer(1.3), 1.0)
    tr.m(5.5, A.bassnote(A.mtof(40), 0.6, 2.5), 0.9)
    tr.s(5.55, A.boing(0.5), 0.8)
    tr.s(6.25, A.printer(3.2), 0.8)
    t = A.T(3.4)
    drone = (A.np.sin(2 * A.np.pi * 110 * t) + 0.5 * A.np.sin(2 * A.np.pi * 164.8 * t)) * (0.5 + 0.5 * A.np.sin(2 * A.np.pi * 6 * t))
    tr.m(6.2, drone * A.np.sin(A.np.pi * t / 3.4) * 0.12)
    for ts in (6.8, 7.6, 8.4):
        tr.s(ts, A.wobble(0.45), 0.8)
    tr.m(9.6, A.sad_trombone(), 1.0)
    tr.s(11.2, A.whoosh(0.4), 0.5)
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
    tr.s(13.7, A.boom(0.5), 0.45)
    tr.s(13.7, A.crackle(0.6, 9), 0.9)
    tr.s(13.72, A.boing(0.55, 220, 330), 0.8)
    tr.s(14.0, A.pop(), 1.0)
    tr.s(14.02, A.pop(), 0.9)
    tr.s(14.0, A.crackle(), 0.8)
    A.happy_music(tr, 14.0, 16.5)
    tr.s(16.5, A.whoosh(0.5), 0.8)
    A.end_card_audio(tr, 17.0)
    tr.write(path, fade_from=21.2)
