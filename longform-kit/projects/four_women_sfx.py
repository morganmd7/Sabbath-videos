# The Four Women: synthesized ambience and spot effects (exec'd by kit/mix.py after picture lock)
import sys as _sys
from scipy.signal import butter, sosfilt
_sys.path[:0] = [PROJ, KIT]
import women_scenes as WS
from timing import T as _T
st = {n: t for n, t, _ in WS.SCENES}
names = [n for n, _, _ in WS.SCENES]
end_of = {n: (st[names[i + 1]] if i + 1 < len(names) else TAG_AT) for i, n in enumerate(names)}
rng = np.random.default_rng(23)
ref = db(narr_level)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], btype='band', fs=SR, output='sos'), x).astype(np.float32)
def lowp(x, f, o=2): return sosfilt(butter(o, f, btype='low', fs=SR, output='sos'), x).astype(np.float32)
def put(t, x, g):
    i = int(t * SR); j = min(L, i + len(x))
    if 0 <= i < L: fx[i:j] += (x[:j - i] * g).astype(np.float32)
def edges(x, a=.8):
    k = min(len(x) // 2, int(a * SR)); r = np.linspace(0, 1, k, dtype=np.float32); x[:k] *= r; x[-k:] *= r[::-1]; return x
def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)
def norm(x): return x / (np.sqrt((x ** 2).mean()) + 1e-9)
def tt(d): return np.arange(int(d * SR)) / SR
def wind(d):
    x = norm(bp(noise(d), 250, 1100)); t = tt(d)[:len(x)]
    return edges(x * (.6 + .4 * np.sin(2 * np.pi * t / 6.7)).astype(np.float32))
def chirp():
    d = .12; t = tt(d); f = 3200 + 1800 * t / d
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2).astype(np.float32)
def birdsong(d):
    out = np.zeros(int(d * SR), np.float32); k = 0.4
    while k < d - 1:
        for j in range(rng.integers(2, 5)):
            c = chirp(); i = int((k + j * .16) * SR); out[i:i + len(c)] += c[:len(out) - i]
        k += rng.uniform(1.6, 3.2)
    return out
def bleat():
    d = .75; t = tt(d); f = 420 * (1 + .04 * np.sin(2 * np.pi * 6 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(a * np.sin(m * ph) for m, a in [(1, 1), (2, .6), (3, .4), (4, .25)]) * (.6 + .4 * np.sin(2 * np.pi * 17 * t)) * np.sin(np.pi * t / d) ** .7
    return bp(x.astype(np.float32), 300, 3000)
def crickets(d):
    t = tt(d); x = np.sin(2 * np.pi * 4400 * t) * (np.sin(2 * np.pi * 30 * t) > .3) * (np.sin(2 * np.pi * .9 * t) > 0)
    return edges(x.astype(np.float32))
def rumble(d=3.0):
    x = norm(lowp(noise(d), 200)); t = tt(d)[:len(x)]
    return (x * np.minimum(1, t / .1) * np.exp(-t / 1.2)).astype(np.float32)
def boom():
    t = tt(2.5); x = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 1.8) + .4 * norm(lowp(noise(2.5), 120))[:len(t)] * np.exp(-t * 3)
    return (x * np.minimum(1, t / .01)).astype(np.float32)
def chime(f=880):
    t = tt(2.2)
    x = sum(a * np.sin(2 * np.pi * f * m * t) for m, a in [(1, 1), (2.01, .35), (3.0, .15)]) * np.exp(-t * 2.4) * np.minimum(1, t * 200)
    return (x / np.abs(x).max()).astype(np.float32)
def whoosh(d=.9):
    x = norm(bp(noise(d), 400, 3000)); return x * np.sin(np.linspace(0, np.pi, len(x))) ** 2
def span(a, b): return st[a], end_of[b] - st[a]

A_BED, A_SPOT = ref * db(-29), ref * db(-18)
for a, b in [("w04", "w04"), ("w06", "w06"), ("w08", "w08"), ("w11", "w11"), ("w13", "w14"), ("w16", "w17"), ("w18b", "w18c"), ("w24", "w24"), ("w26", "w26")]:
    t0, d = span(a, b); put(t0, wind(d), A_BED)
for a, b in [("w13", "w14"), ("w24", "w24"), ("w26", "w26"), ("w18b", "w18b")]:
    t0, d = span(a, b); put(t0, birdsong(d), A_SPOT * .22)
t0, d = span("w09", "w09"); put(t0, crickets(d), A_SPOT * .12)
for t in [st["w04"] + 2.0, st["w04"] + 3.4, st["w06"] + 8.0, st["w18b"] + 3.0, _T("The poor man had") + 1.2, _T("He took the poor") + .4]:
    put(t, bleat(), A_SPOT * .4)
put(st["w11"] + .2, rumble(3.5), A_SPOT * .9)
put(_T("You are the man") - .05, boom(), A_SPOT * 1.0)
for p in ["In the Greek", "The Hebrew word", "Boaz became her", "In Greek, of whom"]: put(_T(p) + .2, chime(880), A_SPOT * .35)
put(st["title"] + .2, chime(784), A_SPOT * .4)
for n in ["w04", "w08", "w12", "w16", "w18", "w20", "w22", "w25"]: put(st[n] - .35, whoosh(), A_SPOT * .3)
