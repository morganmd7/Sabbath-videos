# Taming the Waters: synthesized ambience and spot effects (exec'd by kit/mix.py after picture lock)
import sys as _sys
from scipy.signal import butter, sosfilt
_sys.path[:0] = [PROJ, KIT]
import waters_scenes as WS
from timing import T as _T
st = {n: t for n, t, _ in WS.SCENES}
names = [n for n, _, _ in WS.SCENES]
end_of = {n: (st[names[i + 1]] if i + 1 < len(names) else TAG_AT) for i, n in enumerate(names)}
rng = np.random.default_rng(11)
ref = db(narr_level)
def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], btype='band', fs=SR, output='sos'), x).astype(np.float32)
def lowp(x, f, o=2):
    return sosfilt(butter(o, f, btype='low', fs=SR, output='sos'), x).astype(np.float32)
def put(t, x, g):
    i = int(t * SR); j = min(L, i + len(x))
    if 0 <= i < L: fx[i:j] += (x[:j - i] * g).astype(np.float32)
def edges(x, a=.8):
    k = min(len(x) // 2, int(a * SR)); r = np.linspace(0, 1, k, dtype=np.float32); x[:k] *= r; x[-k:] *= r[::-1]; return x
def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)
def norm(x): return x / (np.sqrt((x ** 2).mean()) + 1e-9)
def ocean(d, rough=False):
    x = norm(bp(noise(d), 120, 1400 if rough else 900)); t = np.arange(len(x)) / SR
    per = 2.6 if rough else 5.0
    env = (.45 + .55 * np.clip(np.sin(2 * np.pi * t / per) * .5 + .5, 0, 1) ** 2).astype(np.float32)
    return edges(x * env)
def rainfall(d): return edges(norm(bp(noise(d), 2500, 9000)))
def wind(d):
    x = norm(bp(noise(d), 300, 1200)); t = np.arange(len(x)) / SR
    return edges(x * (.6 + .4 * np.sin(2 * np.pi * t / 7.3)).astype(np.float32))
def thunder():
    x = norm(lowp(noise(3.5), 180)); t = np.arange(len(x)) / SR
    crack = norm(bp(noise(.25), 800, 4000)) * np.exp(-np.arange(int(.25 * SR)) / (.05 * SR))
    x = x * (np.minimum(1, t / .05) * np.exp(-t / 1.1)).astype(np.float32); x[:len(crack)] += crack * .8; return x
def gull():
    d = .45; t = np.arange(int(d * SR)) / SR; f = 1500 - 700 * t / d
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2
    return (x + .3 * np.sign(x)).astype(np.float32) * .5
def wings(d=2.0, rate=1.1):
    x = norm(bp(noise(d), 200, 900)); t = np.arange(len(x)) / SR
    return (x * np.clip(np.sin(2 * np.pi * rate * t), 0, 1) ** 3).astype(np.float32)
def chime(f=880):
    t = np.arange(int(2.2 * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f * m * t) for m, a in [(1, 1), (2.01, .35), (3.0, .15)]) * np.exp(-t * 2.4) * np.minimum(1, t * 200)
    return (x / np.abs(x).max()).astype(np.float32)
def whoosh(d=.9):
    x = norm(bp(noise(d), 400, 3000)); return x * np.sin(np.linspace(0, np.pi, len(x))) ** 2
def splash():
    x = norm(bp(noise(1.2), 300, 5000)); t = np.arange(len(x)) / SR
    return x * (np.minimum(1, t / .02) * np.exp(-t / .35)).astype(np.float32)
def span(a, b): return st[a], end_of[b] - st[a]

A_SEA, A_RAIN, A_SPOT = ref * db(-27), ref * db(-30), ref * db(-17)
# beds
for a, b, rough in [("w01", "w01", True), ("title", "title", False), ("w02", "w04", True), ("w05", "w06", False), ("w07", "w07", False), ("w08", "w08", False),
                    ("w09", "w10", False), ("w11", "w11", False), ("w12", "w12", True), ("w13", "w13", True), ("w14", "w17", False), ("w19", "w20", False),
                    ("w22", "w22", False), ("w24", "w24", False), ("w25", "w26", True), ("w27", "w27", False), ("w28", "w28", False), ("w30", "w30", False), ("w32", "w33", False)]:
    t0, d = span(a, b); put(t0, ocean(d, rough), A_SEA * (1.3 if rough else 1.0))
for a, b in [("w01", "w01"), ("w12", "w12"), ("w13", "w13"), ("w17", "w17"), ("w26", "w26")]:
    t0, d = span(a, b); put(t0, rainfall(d), A_RAIN)
t0, d = span("w29", "w29"); put(t0, wind(d), A_SEA * .8)
t0, d = span("w07", "w07"); put(t0, wind(d), A_SEA)
# thunder, gulls, wings
for t in [st["w01"] + 1.2, st["w01"] + 5.0, st["w01"] + 9.4, _T("A great storm comes") + .4, st["w13"] + .35 + 2.6]: put(t, thunder(), A_SPOT * 1.1)
for t in [st["w06"] + 4, st["w12"] + 6, st["w15"] + 2, st["w16"] + 3, st["w27"] + 2, st["w31"] + 4]: put(t, gull(), A_SPOT * .35); put(t + .6, gull(), A_SPOT * .25)
put(_T("The same verb Moses") + .2, wings(4.0, 0.9), A_SPOT * .55)
put(_T("the Spirit descends"), wings(2.2, 1.1), A_SPOT * .5)
put(_T("And the Spirit of God was") + .6, wings(2.5, .9), A_SPOT * .35)
put(_T("when Jonah is thrown") + .5, splash(), A_SPOT * .9)
put(_T("Then he looked at") + .3, splash(), A_SPOT * .5)
# chimes on word cards and the title, whooshes on the big turns
for p in ["In Hebrew, the deep", "The Hebrew word is", "In Greek, \"be still\" is", "In Greek, \"it is I\"", "In Greek, Joshua and"]: put(_T(p) + .2, chime(880), A_SPOT * .35)
put(st["title"] + .2, chime(784), A_SPOT * .4)
for n in ["w02", "w09", "w11b", "w13", "w20", "w23", "w25", "w31"]: put(st[n] - .35, whoosh(), A_SPOT * .3)
