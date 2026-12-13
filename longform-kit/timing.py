"""Word timings for the current project: PROJ env var points at a project folder holding words_picture.json + timeline.json."""
import json, re, os
PROJ = os.environ["PROJ"]
W = json.load(open(os.path.join(PROJ, "words_picture.json")))
_norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
_toks = [_norm(w['w']) for w in W]
def _find(phrase, after=0.0):
    p = [_norm(x) for x in phrase.split()]
    for i in range(len(_toks) - len(p) + 1):
        if W[i]['s'] >= after - 1e-6 and _toks[i:i+len(p)] == p:
            return i, i + len(p) - 1
    raise KeyError(phrase)
def T(phrase, after=0.0): return W[_find(phrase, after)[0]]['s']
def E(phrase, after=0.0): return W[_find(phrase, after)[1]]['e']
END = json.load(open(os.path.join(PROJ, "timeline.json")))['end']
