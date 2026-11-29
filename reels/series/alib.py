"""Synthesised instruments, sound effects and the shared sonic logo for the series."""
import math, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
_seed = [0]


def T(d):
    return np.arange(int(d * SR)) / SR


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def noise(d):
    _seed[0] += 1
    return np.random.default_rng(_seed[0]).standard_normal(int(d * SR))


def band(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def low(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def high(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def fade_tail(s, ms=8):
    n = min(len(s), int(ms / 1000 * SR))
    if n > 0:
        s[-n:] *= np.linspace(1, 0, n)
    return s


def overlay(a, b, gb=1.0):
    n = max(len(a), len(b))
    out = np.zeros(n)
    out[: len(a)] += a
    out[: len(b)] += b * gb
    return out


class Track:
    def __init__(self, dur):
        self.dur = dur
        self.n = int(dur * SR)
        self.music = np.zeros(self.n)
        self.sfx = np.zeros(self.n)

    def _add(self, buf, t0, sig, gain):
        i = int(round(t0 * SR))
        if i < 0:
            sig = sig[-i:]
            i = 0
        j = min(len(buf), i + len(sig))
        if j > i:
            buf[i:j] += sig[: j - i] * gain

    def m(self, t0, sig, gain=1.0):
        self._add(self.music, t0, sig, gain)

    def s(self, t0, sig, gain=1.0):
        self._add(self.sfx, t0, sig, gain)

    def write(self, path, fade_from=None):
        mixb = self.music * 0.55 + self.sfx * 0.75
        if fade_from is not None:
            f0 = int(fade_from * SR)
            mixb[f0:] *= np.linspace(1, 0, self.n - f0) ** 1.5
        mixb = np.tanh(mixb * 1.2) / np.tanh(1.2)
        mixb = mixb / (np.max(np.abs(mixb)) + 1e-9) * 0.89
        right = np.concatenate([np.zeros(int(0.006 * SR)), mixb])[: self.n]
        st = np.stack([mixb, 0.85 * mixb + 0.15 * right], axis=1)
        data = (np.clip(st, -1, 1) * 32767).astype(np.int16)
        with wave.open(path, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(data.tobytes())


# ------------------------------------------------------------------ instruments
def pluck(f, d=0.5, bright=1.0):
    t = T(d)
    s = np.zeros_like(t)
    for h in range(1, 10):
        if f * h > 15000:
            break
        s += (1 / h ** 1.2) * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + h * 2.4 * bright))
    return fade_tail(s * np.minimum(1, t / 0.003) * 0.5)


def bassnote(f, d=0.45, decay=3.5):
    t = T(d)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
    return fade_tail(s * np.minimum(1, t / 0.008) * np.exp(-t * decay) * 0.6, 30)


def bell(f, d=1.5):
    t = T(d)
    parts = [(1, 1, 2.2), (2.0, 0.5, 3.2), (3.0, 0.28, 4.5), (4.2, 0.16, 6), (5.4, 0.09, 8)]
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dk) for r, a, dk in parts if f * r < 18000)
    return fade_tail(s * np.minimum(1, t / 0.002) * 0.4)


def hat(d=0.05):
    t = T(d)
    return fade_tail(high(noise(d), 7000) * np.exp(-t * 70) * 0.25)


def clap():
    d = 0.25
    t = T(d)
    env = np.zeros_like(t)
    for ti in (0.0, 0.011, 0.022):
        env += (t >= ti) * np.exp(-np.maximum(0, t - ti) * 300)
    env += (t >= 0.03) * np.exp(-np.maximum(0, t - 0.03) * 22)
    return fade_tail(band(noise(d), 900, 2600) * env * 0.5)


# ------------------------------------------------------------------ sfx
def whoosh(d=0.45):
    t = T(d)
    p = t / d
    s = band(noise(d), 300, 1400) * (1 - p) + band(noise(d), 1400, 4500) * p
    return fade_tail(s * np.sin(np.pi * p) ** 2 * 0.5)


def thunk(d=0.3, f=90):
    t = T(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 16) + 0.5 * np.sin(2 * np.pi * f * 1.7 * t) * np.exp(-t * 24)
    s += low(noise(d), 700) * np.exp(-t * 45) * 0.5
    return fade_tail(s * 0.7)


def pop():
    d = 0.1
    t = T(d)
    f = 900 * np.exp(-t * 22) + 220
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 32) + high(noise(d), 3000) * np.exp(-t * 200) * 0.3
    return fade_tail(s * 0.6)


def plop():
    d = 0.18
    t = T(d)
    f = 260 + 520 * np.exp(-t * 30)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18)
    return fade_tail(s * 0.6)


def boing(d=0.6, base=170, rise=280):
    t = T(d)
    f = base + rise * (1 - np.exp(-t * 9)) + 22 * np.sin(2 * np.pi * 17 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return fade_tail((np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.exp(-t * 3.2) * np.minimum(1, t / 0.005) * 0.45)


def footstep():
    d = 0.07
    return fade_tail(low(noise(d), 1100) * np.exp(-T(d) * 70) * 0.45)


def buzz(d):
    t = T(d)
    s = low(np.tanh(3 * np.sin(2 * np.pi * 158 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 36 * t)), 1400)
    return s * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.015) * 0.4


def ding():
    return overlay(bell(1318.5, 1.6), bell(2637.0, 0.8), 0.3)


def sparkle(n=6):
    out = np.zeros(int(0.6 * SR))
    for i, f in enumerate([2093, 2637, 3136, 4186, 3520, 4699][:n]):
        s = np.sin(2 * np.pi * f * T(0.25)) * np.exp(-T(0.25) * 14) * 0.18
        i0 = int(i * 0.045 * SR)
        out[i0:i0 + len(s)] += s[: len(out) - i0]
    return out


def wobble(d=0.55):
    t = T(d)
    f = 330 + 45 * np.sin(2 * np.pi * 13 * t)
    s = np.arcsin(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 2 / np.pi
    return fade_tail(s * np.sin(np.pi * t / d) * 0.22)


def swish(d=0.2):
    t = T(d)
    return fade_tail(band(noise(d), 2000, 7000) * np.sin(np.pi * t / d) ** 2 * 0.35)


def blip():
    d = 0.14
    t = T(d)
    f = 1046 + (1568 - 1046) * np.minimum(1, t / 0.06)
    return fade_tail(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.3)


def ping():
    a = bell(1760, 0.5)
    b = bell(2349, 0.5)
    out = np.zeros(int(0.65 * SR))
    out[: len(a)] += a * 0.7
    i = int(0.09 * SR)
    out[i:i + len(b)] += b[: len(out) - i] * 0.7
    return out


def clink(f=2400):
    return overlay(0.5 * bell(f, 0.45), 0.3 * bell(f * 1.32, 0.35))


def crackle(d=0.5, seed=77):
    t = T(d)
    rng = np.random.default_rng(seed)
    s = np.zeros_like(t)
    for _ in range(40):
        i = rng.integers(0, len(t) - 400)
        s[i:i + 200] += high(rng.standard_normal(200), 4000) * 0.4 * np.exp(-np.arange(200) / 40)
    return s * np.exp(-t * 3)


def sad_trombone():
    notes = [(58, 0.32), (57, 0.32), (56, 0.32), (55, 1.0)]
    out = []
    for i, (m, d) in enumerate(notes):
        t = T(d)
        last = i == len(notes) - 1
        vib = (0.018 if last else 0.006) * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.2)
        ph = 2 * np.pi * np.cumsum(mtof(m) * (1 + vib)) / SR
        w = 0.25 + 0.75 * np.sin(np.pi * np.clip(t / (0.8 * d), 0, 1))
        s = sum((1 / h) * w ** ((h - 1) * 0.35) * np.sin(h * ph) for h in range(1, 13))
        env = np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.04)
        if last:
            env *= np.exp(-np.maximum(0, t - 0.5) * 3)
        out.append(s * env)
    return np.concatenate(out) * 0.32


def printer(d=1.0):
    t = T(d)
    clicks = (np.sin(2 * np.pi * 28 * t) > 0.6).astype(float)
    s = band(noise(d), 1500, 5000) * clicks * 0.5 + np.sin(2 * np.pi * 220 * t) * 0.15
    s *= np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05)
    return s * 0.6


def flutter(d=0.8):
    t = T(d)
    s = band(noise(d), 300, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t)) ** 3
    return fade_tail(s * np.sin(np.pi * t / d) * 0.35)


def motor(d, base=110, rough=1.0, rise=1.0):
    t = T(d)
    f = base * (1 + 0.6 * rise * np.minimum(1, t / 0.6)) + rough * 18 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.tanh(2.5 * np.sin(ph)) * 0.5 + 0.3 * np.sin(2 * ph)
    s += band(noise(d), 600, 3000) * 0.25 * rough * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t))
    s = low(s, 2500)
    return s * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.06) * 0.45


def boom(d=0.9):
    t = T(d)
    s = low(noise(d), 300, 4) * 3 * np.exp(-t * 5) + np.sin(2 * np.pi * 55 * t) * np.exp(-t * 6) * 0.8
    s += high(noise(d), 2000) * np.exp(-t * 30) * 0.4
    return fade_tail(s * 0.6)


def splat():
    d = 0.3
    t = T(d)
    s = low(noise(d), 900) * np.exp(-t * 16) * 1.2
    f = 400 * np.exp(-t * 12) + 120
    s += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.5
    return fade_tail(s * 0.6)


def shutter(d=0.55):
    t = T(d)
    rattle = band(noise(d), 800, 4000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 30 * t))) * np.minimum(1, t / 0.05)
    s = rattle * 0.35 * (t < d - 0.12)
    slam = np.zeros_like(t)
    i0 = int((d - 0.12) * SR)
    tt = t[i0:] - t[i0]
    slam[i0:] = (np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 14) + low(noise(len(tt) / SR), 1500)[: len(tt)] * np.exp(-tt * 30)) * 0.9
    return fade_tail(s + slam)


def whistle(notes, step=0.22):
    out = []
    for m in notes:
        t = T(step)
        f = mtof(m) * (1 + 0.01 * np.sin(2 * np.pi * 6 * t))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.05 * band(noise(step), 1500, 4000)
        out.append(s * np.minimum(1, t / 0.03) * np.minimum(1, (step - t) / 0.05))
    return np.concatenate(out) * 0.18


def thunder(d=1.2):
    t = T(d)
    return fade_tail(low(noise(d), 200, 4) * 3 * (np.minimum(1, t / 0.1)) * np.exp(-t * 2.5) * 0.5)


def press_click():
    d = 0.06
    t = T(d)
    return fade_tail((np.sin(2 * np.pi * 1800 * t) * 0.3 + high(noise(d), 3000) * 0.3) * np.exp(-t * 90))


def zap(d=0.25):
    t = T(d)
    return fade_tail(band(noise(d), 2500, 8000) * (np.random.default_rng(5).random(len(t)) > 0.6) * np.exp(-t * 8) * 0.6)


# ------------------------------------------------------------------ helpers
def contacts(phase_fn, t0, t1, offset=0.0):
    ts = np.arange(t0, t1, 0.002)
    ph = np.array([phase_fn(x) for x in ts])
    k = np.floor(ph / math.pi)
    idx = np.where(np.diff(k) > 0)[0]
    return [ts[i + 1] + offset for i in idx]


def tune(tr, t0, notes, step=0.25, gain=0.55, bright=1.0):
    for i, m in enumerate(notes):
        if m:
            tr.m(t0 + i * step, pluck(mtof(m), 0.45, bright), gain)


def groove(tr, t0, t1, bass, step=0.5, hats=True, claps=False, gain=0.5):
    i = 0
    t = t0
    while t < t1 - 0.05:
        tr.m(t, bassnote(mtof(bass[i % len(bass)]), min(0.48, step * 0.95)), gain)
        if hats:
            tr.m(t + step / 2, hat(), 0.5)
        if claps and i % 2 == 1:
            tr.m(t, clap(), 0.6)
        i += 1
        t += step


def happy_music(tr, t0, t1):
    mel = [79, 76, 84, 79, 81, 79, 76, 79, 84, 84, 81, 79, 77, 76, 74, 76]
    n = int((t1 - t0) / 0.25)
    tune(tr, t0, (mel * 3)[:n])
    groove(tr, t0, t1, [48, 52, 53, 55], 0.5, claps=True, gain=0.55)


def chase_music(tr, t0, t1):
    ost = [45, 45, 48, 45, 52, 45, 50, 48]
    i = 0
    t = t0
    while t < t1 - 0.05:
        tr.m(t, bassnote(mtof(ost[i % 8]), 0.19, 9), 0.55)
        tr.m(t + 0.1, hat(), 0.45 if i % 2 else 0.3)
        i += 1
        t += 0.2


def end_card_audio(tr, t0):
    """Shared sonic logo + outro bed; end card starts at t0 (5 s long)."""
    tr.s(t0 + 0.05, boing(0.5, 200, 300), 0.5)
    for dt, m in ((0.35, 79), (0.55, 79), (0.75, 81), (0.95, 84)):
        tr.m(t0 + dt, bell(mtof(m), 1.0), 0.8)
    for m in (84, 88, 91):
        tr.m(t0 + 1.25, bell(mtof(m), 2.8), 0.55)
    tr.s(t0 + 1.0, sparkle(), 0.8)
    tr.s(t0 + 1.45, pop(), 0.6)
    arp = [60, 64, 67, 72, 67, 64]
    i = 0
    t = t0 + 1.3
    while t < t0 + 4.6:
        tr.m(t, pluck(mtof(arp[i % 6] + 12), 0.4, 1.3), 0.22)
        if i % 4 == 0:
            tr.m(t, bassnote(mtof(48), 0.9, 2.0), 0.35)
        i += 1
        t += 0.25
    for dt in (1.75, 2.75, 3.75):
        tr.m(t0 + dt, clap(), 0.35)
    tr.s(t0 + 3.5, sparkle(), 0.5)
