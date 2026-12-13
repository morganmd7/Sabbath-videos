# subtle synthesized sound effects (exec'd by kit/mix.py after picture lock; uses SR, L, fx, np, db)
rng = np.random.default_rng(7)
def lp(x, a):            # one-pole low-pass
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def put(t, x, g):
    i = int(t * SR); j = min(L, i + len(x))
    if i < L: fx[i:j] += (x[:j - i] * g).astype(np.float32)
def whoosh(d=0.9):
    n = int(d * SR); x = rng.standard_normal(n).astype(np.float32)
    x = lp(x, 0.08) - lp(x, 0.01); e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return x * e / (np.abs(x * e).max() + 1e-9)
def chime(f=880):
    n = int(2.2 * SR); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * m * t) for m, a in [(1, 1), (2.01, .35), (3.0, .15)])
    x *= np.exp(-t * 2.4) * np.minimum(1, t * 200)
    return x / np.abs(x).max()
def scratch(d):
    n = int(d * SR); x = rng.standard_normal(n).astype(np.float32); x = x - lp(x, 0.25)
    t = np.arange(n) / SR; strokes = (np.sin(2 * np.pi * 2.6 * t) > 0.1) * (np.sin(2 * np.pi * 0.35 * t) > -0.6)
    e = lp(strokes.astype(np.float32), 0.004)
    return x * e / (np.abs(x).max() + 1e-9)
def crackle(d):
    n = int(d * SR); x = (lp(rng.standard_normal(n).astype(np.float32), 0.05)) * 0.25
    for _ in range(int(d * 9)):
        i = rng.integers(0, n - 2000); k = rng.integers(200, 1500)
        x[i:i + k] += rng.standard_normal(k) * np.exp(-np.arange(k) / (k / 5)) * rng.uniform(.4, 1)
    x *= np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.8 * SR))
    return x / np.abs(x).max()
amb = 0.06
for t in [10.75, 24.75, 63.62, 110.0, 159.75, 161.62, 188.67, 197.83]: put(t - 0.35, whoosh(), amb * 1.0)   # scene turns
for t in [11.1, 57.0, 83.13, 130.52]: put(t, chime(784 if t > 100 else 880), amb * 0.9)                   # title, word cards, Lewis line
for t, d in [(44.6, 5.0), (63.9, 5.0), (75.6, 4.0)]: put(t, scratch(d), amb * 0.5)                           # quills on parchment
put(98.3, crackle(9.0), amb * 0.7)                                                                           # iron in the fire
