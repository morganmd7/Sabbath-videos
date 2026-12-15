from lbase import *
from timing import T, E, END
import json, os, math

q = lambda t: round(t * 24) / 24
C = P
NIGHT = "#2E3A4F"
STORM = "#3B4656"
DEEP = "#1F2C3E"
SEA = "#3F6F86"
SEA2 = "#2F5A70"
FOAM = "#EAF2F0"
GOLD = "#F3D36B"

JESUS = dict(robe=C["cream"], head="jesus")
PETER = dict(robe=C["ochre"], sash=C["teal2"], head="cloth", headc=C["cream"], beardc="#2E2018")
JOHNB = dict(robe="#8A6A44", sash="#5E4128", head="cloth", headc="#B89A6A", beardc="#3A2A1C")       # John the Baptist, camel hair
JOB = dict(robe=C["stone2"], sash=C["stone"], head="cloth", headc=C["cream"], beardc="#B8B2A6")
PRIEST = dict(robe=C["cream"], sash=C["teal"], head="cloth", headc=C["cream"], beardc="#4A3426")
CROWD = [dict(robe=c, head=h, headc=C["cream"], **({"beardc": b} if b else {})) for c, h, b in
         [(C["terra"], "cloth", "#4A3426"), (C["olive"], "veil", None), (C["stone2"], "cloth", "#2E2018"), (C["plum"], "veil", None), (C["ochre"], "cloth", "#6B4E36"), (C["teal2"], "cloth", "#8A8074")]]
DISC = [CROWD[0], CROWD[2], CROWD[4], CROWD[5]]
BISHOP = dict(robe=C["cream"], sash=C["terra"], head="cloth", headc=C["cream"], beardc="#B8B2A6")
SERAPHIM = dict(robe="#EDE6D6", sash=C["stone2"], head="cloth", headc="#EDE6D6", beardc="#E4DED2")

def fig(x, y, s, cast, at=None, out=None, walk=None, k="rise", **kw):
    d = dict(cast); d.update(kw)
    return G(figure(0, 0, 1, **d), x, y, s, at=at, k=k, out=out, walk=walk)

def glow(x, y, r, c=GOLD, o=.55):
    return (f'<defs><radialGradient id="gl{x}{y}"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#gl{x}{y})"/>')

# ---------------------------------------------------------------- water
_ph = [0]
def _nph():
    _ph[0] = (_ph[0] + 0.37) % 1; return round(_ph[0], 2)

def sway(inner, ax=30, ay=6, rot=0, per=4.0, ph=None):
    return f'<g data-sway="{ax},{ay},{rot},{per},{_nph() if ph is None else ph}">{inner}</g>'

def rock(inner, amp=12, per=.8, ph=0, origin="50% 50%"):
    return f'<g data-rock="{amp},{per},{ph}" style="transform-origin:{origin}">{inner}</g>'

def wave_line(y, amp=18, wl=160, x0=-60, x1=1980, ph=0):
    d = f"M{x0},{y}"; x = x0; i = ph
    while x < x1:
        d += f" q{wl/4:.0f},{-amp if i % 2 == 0 else amp} {wl/2:.0f},0"; x += wl / 2; i += 1
    return d, x

def _shade(c, f):
    c = c.lstrip("#"); r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(v * f))) for v in (r, g, b))

def sea(y, c=SEA, amp=18, wl=160, ph=0, bottom=1090, foam=True, sw=5, x0=None, still=False):
    """animated sea: a lighter back swell, the main body, depth shading, glints and foam"""
    edge = x0 is not None
    x0 = x0 if edge else -260
    x1 = 1980 if edge else 2180
    per = 3.2 + (wl / 160) * 1.4
    back_d, xb = wave_line(y - amp * 1.4, amp * .7, wl * 1.3, x0=x0, x1=x1, ph=ph + 1)
    back = D(back_d + f" L{xb},{bottom} L{x0},{bottom} Z", _shade(c, 1.18), sw=sw * .8)
    d, x = wave_line(y, amp, wl, x0=x0, x1=x1, ph=ph)
    body = D(d + f" L{x},{bottom} L{x0},{bottom} Z", c, sw=sw)
    depth = "".join(D(f"M{x0},{y + 70 + k * 70} " + "".join(f"q{wl/2:.0f},{12 if j % 2 else -12} {wl:.0f},0 " for j in range(int((x1 - x0) / wl) + 1)) + f"L{x1 + wl},{bottom} L{x0},{bottom} Z",
                        _shade(c, .9 - k * .05), sw=0, extra='opacity=".35"') for k in range(3))
    glints = "".join(D(f"M{xx},{y + 26 + (k * 53) % 140} q{18 + k % 3 * 6},-8 {40 + k % 4 * 10},0", "none", sw=3, stroke=_shade(c, 1.45), extra='opacity=".75"')
                     for k, xx in enumerate(range(x0 + 80, x1, 130)))
    caps = ""
    if foam:
        caps = "".join(D(f"M{xx},{y - amp * .6} q{wl * .12:.0f},-{amp * .55:.0f} {wl * .25:.0f},0 q-{wl * .08:.0f},-2 -{wl * .14:.0f},6 Z", FOAM, sw=2.5)
                       for xx in range(int(x0 + wl * .12), int(x1), int(wl)))
    if still:
        return back + body + depth + glints
    return sway(back, wl * .22, amp * .25, 0, per * 1.15) + sway(body + depth + caps, wl * .28, amp * .3, 0, per) + sway(glints, wl * .18, 2, 0, per * .8)

def rough_sea(y, c=SEA2, c2=SEA):
    """storm sea: tall breaking crests with white caps and spray, rolling"""
    crest = D(f"M-300,{y + 60} " + "".join(f"Q{x + 60},{y - 90} {x + 150},{y + 10} Q{x + 120},{y - 20} {x + 190},{y + 60} " for x in range(-300, 2200, 190)) + "L2240,1090 L-300,1090 Z", c, sw=5)
    caps = "".join(D(f"M{x + 40},{y - 6} Q{x + 70},{y - 46} {x + 112},{y - 34} Q{x + 132},{y - 26} {x + 128},{y - 12}", "none", sw=7, stroke=FOAM) +
                   D(f"M{x + 128},{y - 12} q-12,4 -16,-6", "none", sw=5, stroke=FOAM) for x in range(-300, 2200, 190))
    spray = "".join(f'<circle cx="{x + 110 + (k % 3) * 14}" cy="{y - 56 - (k % 4) * 10}" r="{3 + k % 3}" fill="{FOAM}" opacity=".85"/>' for k, x in enumerate(range(-300, 2200, 95)))
    streaks = "".join(D(f"M{x},{y + 60 + (x % 5) * 12} q40,-10 90,4", "none", sw=3, stroke=_shade(c, 1.35), extra='opacity=".6"') for x in range(-200, 2100, 160))
    return (sway(crest + caps + spray + streaks, 60, 12, 0, 2.6) + sea(y + 130, c2, amp=26, wl=220, ph=1, foam=True))

def rain(n=120, seed=4, c="#C9D6DC", o=.6):
    import random as _r
    R = _r.Random(seed)
    lines = "".join(D(f"M{R.randint(-400, 2300)},{R.randint(-700, 1080)} l-22,62", "none", sw=3, stroke=c, extra=f'opacity="{o}"') for _ in range(n))
    return f'<g data-loop="-176,496,.42">{lines}<g transform="translate(176,-496)">{lines}</g></g>'

def snow(n=110, seed=8):
    import random as _r
    R = _r.Random(seed)
    flakes = "".join(f'<circle cx="{R.randint(-200, 2100)}" cy="{R.randint(-1100, 1080)}" r="{R.uniform(2.5, 6):.1f}" fill="#FFFFFF" opacity="{R.uniform(.6, .95):.2f}"/>' for _ in range(n))
    return f'<g data-loop="60,1080,9">{flakes}<g transform="translate(-60,-1080)">{flakes}</g></g>'

def storm_clouds(c="#4A5566", y=40, seed=3):
    import random as _r
    R = _r.Random(seed); g = ""
    for i in range(9):
        x = -100 + i * 250 + R.randint(-40, 40); yy = y + 110 + R.randint(-20, 50); s = R.uniform(1.5, 2.2)
        blob = f'<g transform="translate({x},{yy}) scale({s:.2f})">' + D("M-110,40 Q-120,-10 -70,-14 Q-60,-60 -10,-50 Q20,-84 70,-50 Q120,-48 120,0 Q150,10 130,40 Z", _shade(c, R.uniform(.85, 1.1)), sw=4) + \
               D("M-90,30 Q-20,20 110,30", "none", sw=3, stroke=_shade(c, .75)) + "</g>"
        g += sway(blob, 40, 4, 0, R.uniform(9, 14))
    return g

def bolt(x, y, s=1.0):
    return f'<g transform="translate({x},{y}) scale({s})">' + D("M0,0 L-40,120 L-6,116 L-36,240 L50,90 L12,96 L40,0 Z", GOLD, sw=4) + "</g>" + glow(x, y + 100, int(220 * s), "#FFF4C0", .35)

def oar(x1, y1, x2, y2):
    return D(f"M{x1},{y1} L{x2},{y2}", "none", sw=7, stroke="#6B4E36") + D(f"M{x2 - 14},{y2 - 6} L{x2 + 14},{y2 + 6} L{x2 + 10},{y2 + 30} L{x2 - 18},{y2 + 22} Z", "#8A6239", sw=3)

def boat(x, y, s=1.0, tilt=0, c="#8A6239", mast=True, sail=False, bob=(5, 2.5, 3.2), nets=True):
    """Galilee fishing boat (like the 1st-century Kinneret boat): (x,y) = waterline centre"""
    g = ""
    if mast:
        g += D("M10,-40 L10,-300", "none", sw=9, stroke="#5E4128") + D("M-80,-250 L110,-262", "none", sw=6, stroke="#5E4128")
        g += D("M10,-296 L-300,-64 M10,-296 L318,-84", "none", sw=2, stroke="#3A2A1C")          # stays
        if sail: g += D("M-72,-244 L104,-256 Q120,-150 96,-60 Q20,-80 -60,-54 Q-84,-150 -72,-244 Z", C["cream"], sw=4)
        else: g += D("M-76,-252 Q20,-230 108,-262 Q30,-214 -76,-252 Z", C["cream"], sw=3)               # furled sail
    g += D("M-300,-60 Q-260,40 -40,44 L60,44 Q280,40 320,-80 L280,-58 L-260,-50 Z", c)
    g += D("M-300,-60 L-260,-50 L280,-58 L320,-80", "none", sw=10, stroke=_shade(c, .75))                   # gunwale
    g += "".join(D(f"M{-280 + k * 6},{-30 + k * 22} Q-40,{-8 + k * 20} {300 - k * 12},{-44 + k * 22}", "none", sw=3, stroke="#5E4128") for k in range(3))
    g += "".join(f'<circle cx="{xx}" cy="-48" r="3" fill="#3A2A1C"/>' for xx in range(-230, 280, 60))          # pegs
    g += D("M300,-70 Q330,-100 340,-130", "none", sw=6, stroke=_shade(c, .7)) + D("M-290,-56 L-340,40", "none", sw=8, stroke="#6B4E36") + D("M-352,20 L-330,70 L-318,30 Z", "#8A6239", sw=3)  # bow post, steering oar
    if nets:
        g += D("M120,-58 Q150,0 200,-6 Q240,-10 250,-60", "#C9B48F", sw=3) + "".join(D(f"M{xx},-56 L{xx + 6},-8", "none", sw=2, stroke="#8A7350") for xx in range(130, 250, 24))
    body = f'<g transform="translate({x},{y}) rotate({tilt}) scale({s})">{g}</g>'
    return sway(body, 4, bob[0], bob[1], bob[2]) if bob else body

def ship(x, y, s=1.0, tilt=0, crew_n=3, bob=(8, 4, 2.6)):
    """Jonah's merchant ship from Joppa: big hull, square sail, rigging, steering oars, crew"""
    g = D("M10,-60 L10,-420", "none", sw=12, stroke="#5E4128") + D("M-150,-390 L170,-400", "none", sw=8, stroke="#5E4128")
    g += D("M10,-420 L-400,-80 M10,-420 L420,-110 M-150,-390 L-300,-90 M170,-400 L330,-100", "none", sw=2, stroke="#3A2A1C")
    g += D("M-140,-380 L160,-392 Q176,-250 150,-120 Q10,-150 -130,-110 Q-160,-250 -140,-380 Z", "#E8DCC0", sw=5)
    g += D("M-140,-300 L160,-310 M-140,-210 L156,-218", "none", sw=3, stroke=C["terra"]) + f'<circle cx="10" cy="-260" r="28" fill="none" stroke="{C["terra"]}" stroke-width="5"/>'
    for i in range(crew_n):
        g += figure(-260 + i * 150, -88, .42, robe=[C["stone2"], C["ochre"], C["olive"]][i % 3], head="cloth", headc=C["cream"], prop="reach" if i % 2 else None, facing=1 if i % 2 else -1)
    g += D("M-420,-100 Q-380,40 -60,50 L120,50 Q400,40 440,-130 L390,-100 L-370,-90 Z", "#7A5536")
    g += D("M-420,-100 L-370,-90 L390,-100 L440,-130", "none", sw=12, stroke="#5E3F2A")
    g += "".join(D(f"M{-380 + k * 8},{-60 + k * 28} Q-60,{-30 + k * 26} {420 - k * 16},{-90 + k * 28}", "none", sw=3, stroke="#4E3524") for k in range(3))
    g += "".join(f'<circle cx="{xx}" cy="-70" r="9" fill="#5E3F2A" stroke="{INK}" stroke-width="2.5"/>' for xx in range(-300, 360, 90))     # oar ports
    g += D("M-360,-90 Q-440,-160 -430,-200", "none", sw=10, stroke="#4E3524") + f'<circle cx="-432" cy="-206" r="10" fill="{C["ochre"]}" stroke="{INK}" stroke-width="3"/>'
    g += D("M380,-110 L470,60", "none", sw=10, stroke="#4E3524") + D("M452,30 L490,90 L470,40 Z", "#6B4E36", sw=3)
    body = f'<g transform="translate({x},{y}) rotate({tilt}) scale({s})">{g}</g>'
    return sway(body, 6, bob[0], bob[1], bob[2]) if bob else body

def dove(x, y, s=1.0, c="#FBF6EC", flap=True):
    lw = D("M-10,-4 Q-60,-90 -120,-80 Q-80,-40 -40,8 Z", c, sw=4) + D("M-40,-40 Q-70,-60 -96,-66 M-26,-20 Q-60,-40 -86,-44", "none", sw=2.5, stroke=_shade(c, .8))
    rw = D("M10,-6 Q40,-100 100,-110 Q80,-50 30,4 Z", c, sw=4) + D("M30,-50 Q60,-80 88,-90 M26,-26 Q50,-50 78,-60", "none", sw=2.5, stroke=_shade(c, .8))
    if flap: lw, rw = rock(lw, 14, .9, 0, "100% 100%"), rock(rw, -14, .9, 0, "0% 100%")
    g = lw + D("M-60,0 Q-20,-20 30,-6 Q60,-4 74,-18 Q80,-4 66,8 Q20,30 -40,16 Z", c, sw=4) + rw
    g += D("M-60,0 L-96,-10 L-90,14 Z", c, sw=4) + f'<circle cx="62" cy="-8" r="3.5" fill="{INK}"/>' + D("M74,-14 l10,2 l-10,4", C["ochre"], sw=2.5)
    return sway(f'<g transform="translate({x},{y}) scale({s})">{g}</g>', 6, 10, 2, 3.0)

def eagle(x, y, s=1.0):
    def feathers(sign):
        return "".join(D(f"M{sign * (60 + k * 30)},{-40 - k * 14} l{sign * 30},{-26 + k * 4}", "none", sw=4, stroke="#4E3524") for k in range(4))
    lw = rock(D("M-10,-4 Q-90,-110 -200,-90 Q-170,-70 -190,-56 Q-150,-50 -160,-36 Q-110,-30 -30,8 Z", "#7A5536", sw=4) + feathers(-1), 16, 1.1, 0, "100% 100%")
    rw = rock(D("M10,-6 Q80,-120 200,-110 Q176,-86 196,-70 Q156,-62 170,-46 Q110,-36 30,6 Z", "#7A5536", sw=4) + feathers(1), -16, 1.1, 0, "0% 100%")
    g = lw + rw + D("M-30,0 Q0,-20 40,-4 Q60,0 70,-14 L86,-8 L70,4 Q30,26 -30,14 Z", "#6B4E36", sw=4)
    g += D("M-30,4 L-70,-6 L-66,18 Z", "#F2EAD6", sw=3)                                                     # white tail
    g += D("M56,-20 a16,16 0 1,1 26,14 Z", "#F2EAD6", sw=3) + f'<circle cx="72" cy="-14" r="3" fill="{INK}"/>' + D("M84,-12 l12,6 l-12,4 Z", GOLD, sw=2.5)
    g += D("M-6,14 l-6,26 M12,14 l6,26", "none", sw=4, stroke=GOLD)                                          # talons hanging
    return sway(f'<g transform="translate({x},{y}) scale({s})">{g}</g>', 10, 14, 3, 3.6)

def eaglet(x, y, s=1.0, open_=True, ph=0):
    g = D("M-26,0 Q-30,-40 0,-44 Q30,-40 26,0 Z", "#D9D2C4", sw=3.5) + "".join(D(f"M{a},-30 l{b},-8", "none", sw=2, stroke="#B5AC9A") for a, b in [(-16, -8), (8, 8), (-4, -6)])
    head = D("M-16,-40 Q-18,-70 4,-72 Q26,-70 22,-44 Z", "#E4DED2", sw=3.5) + f'<circle cx="10" cy="-58" r="3" fill="{INK}"/>' + D("M-8,-76 l4,-10 l4,10 M2,-76 l6,-8 l2,10", "none", sw=2, stroke="#B5AC9A")
    head += (D("M20,-60 L40,-62 L22,-54 Z M20,-52 L38,-48 L22,-48 Z", GOLD, sw=2.5) if open_ else D("M20,-58 L38,-56 L20,-50 Z", GOLD, sw=2.5))
    return f'<g transform="translate({x},{y}) scale({s})">{g}{rock(head, 6, .7, ph, "50% 100%")}</g>'

def nest(x, y, s=1.0):
    g = D("M-120,0 Q-130,-60 -80,-66 L80,-66 Q130,-60 120,0 Q0,28 -120,0 Z", "#8A6239", sw=4)
    g += "".join(D(f"M{a},{b} l{c},{d}", "none", sw=4, stroke=["#5E4128", "#A07A50"][i % 2]) for i, (a, b, c, d) in enumerate([(-110, -40, 60, -14), (-70, -20, 70, 6), (-20, -50, 80, -4), (30, -24, 80, 10), (-120, -10, 50, -30), (60, -50, 60, 20), (-40, 0, 70, -6)]))
    g += eaglet(-50, -50, .9, True, 0) + eaglet(10, -54, 1.0, True, .3) + eaglet(66, -48, .85, False, .6)
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def ark(x, y, s=1.0):
    g = D("M-110,0 L110,0 L110,-80 L-110,-80 Z", C["ochre"]) + D("M-100,-10 L100,-10 L100,-70 L-100,-70 Z", "none", sw=3, stroke="#B88A2E")
    g += D("M-110,-80 L110,-80 L110,-96 L-110,-96 Z", "#E3C26A", sw=4)
    g += D("M-90,-96 Q-120,-150 -40,-130 L-30,-96 Z M90,-96 Q120,-150 40,-130 L30,-96 Z", "#E3C26A", sw=3.5)
    g += D("M-170,-30 L170,-30", "none", sw=10, stroke="#6B4E36") + glow(0, -60, 140, GOLD, .35)
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def chariot(x, y, s=1.0, f=1):
    g = D("M-60,-70 L60,-70 L70,-10 L-50,-10 Z", "#8C3B2E") + D("M-50,-60 L60,-60", "none", sw=3, stroke=GOLD)
    g += f'<circle cx="0" cy="-10" r="40" fill="none" stroke="{INK}" stroke-width="7"/>' + D("M0,-50 L0,30 M-40,-10 L40,-10 M-28,-38 L28,18 M28,-38 L-28,18", "none", sw=3)
    g += figure(-10, -60, .45, robe="#8C3B2E", head="bare", prop="reach")
    g += D("M60,-60 L170,-80", "none", sw=6) + D("M150,-40 Q170,-120 230,-120 Q270,-110 260,-80 L240,-60 L250,0 M180,-40 L170,0", "#6B4E36", sw=6)
    g += D("M226,-120 l-6,-24 l16,14", "#6B4E36", sw=4) + D("M150,-60 Q130,-80 140,-100", "none", sw=6, stroke="#3A2A1C")
    return f'<g transform="translate({x},{y}) scale({s * f},{s})">{g}</g>'

def whirlwind(x, y, s=1.0):
    rings = "".join(D(f"M{-160 + i * 24},{-360 + i * 70} Q0,{-400 + i * 70} {160 - i * 24},{-360 + i * 70}", "none", sw=6, stroke="#5E6878", extra='opacity=".8"') for i in range(5))
    rings2 = "".join(D(f"M{-140 + i * 24},{-330 + i * 70} Q0,{-300 + i * 70} {140 - i * 24},{-330 + i * 70}", "none", sw=4, stroke="#7E8898", extra='opacity=".7"') for i in range(5))
    dust = "".join(f'<circle cx="{(-1) ** k * (30 + k * 14)}" cy="{-40 - k * 30}" r="{3 + k % 3}" fill="#A89A80" opacity=".7"/>' for k in range(10))
    return f'<g transform="translate({x},{y}) scale({s})">' + sway(rings, 24, 4, 3, 1.6) + sway(rings2 + dust, 30, 6, -4, 1.3) + "</g>"

def ichthys(x, y, s=1.0, c=None):
    return f'<g transform="translate({x},{y}) scale({s})">' + D("M-120,-50 Q0,-140 110,40 M-120,50 Q0,140 110,-40", "none", sw=10, stroke=c or C["teal2"]) + "</g>"

def fish(x, y, s=1.0, c=None, f=1):
    body = D("M-40,0 Q0,-28 40,0 Q0,28 -40,0 Z", c or C["ochre"], sw=3.5) + D("M-6,-18 Q-2,0 -6,18", "none", sw=2.5, stroke=_shade(c or C["ochre"], .75))
    tail = rock(D("M40,0 L64,-18 L64,18 Z", c or C["ochre"], sw=3.5), 14, .5, 0, "0% 50%")
    return f'<g transform="translate({x},{y}) scale({s * f},{s})">' + body + tail + f'<circle cx="-22" cy="-4" r="3" fill="{INK}"/></g>'

def fir(x, y, s=1.0, snow=True):
    g = D("M0,0 L0,-40", "none", sw=10, stroke="#5E4128")
    for i, (w, h) in enumerate([(90, 0), (74, -70), (56, -136), (38, -196)]):
        g += D(f"M{-w},{h - 30} L0,{h - 130} L{w},{h - 30} Z", "#3E5E46", sw=4)
        if snow: g += D(f"M{-w + 10},{h - 36} Q0,{h - 60} {w - 10},{h - 36}", "none", sw=6, stroke="#F4F6F2")
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def footprints(x0, y0, n=6, dx=110, dy=-6, c=GOLD, at=None):
    return "".join(G(f'<ellipse cx="{x0 + i * dx}" cy="{y0 + i * dy + (14 if i % 2 else 0)}" rx="22" ry="9" fill="{c}" stroke="{INK}" stroke-width="2.5" opacity=".9"/>',
                     at=(at + i * .25) if at is not None else None, k="fade") for i in range(n))

def band(y, c=SEA):
    return sea(y, c, amp=8, wl=180, foam=False, sw=4)

def wade(x, y, s, cast, water_c=SEA, **kw):
    return fig(x, y + 90 * s, s, cast, **kw) + band(y, water_c)

def sleeper(x, y, s=1.0):
    """Jesus asleep in the stern on a cushion"""
    g = D("M-150,-20 Q-150,-56 -110,-56 L-60,-56 Q-40,-56 -40,-30 L-40,-10 L-150,-10 Z", C["terra"], sw=4) + D("M-140,-40 L-50,-40", "none", sw=2.5, stroke=GOLD)
    g += f'<g transform="translate(-40,-40) rotate(-90)">' + figure(0, 0, .95, **JESUS, facing=1) + "</g>"
    g += sway(f'<text x="-150" y="-110" font-family="Fraunces" font-size="44" fill="{C["cream"]}" opacity=".9">z z</text>', 4, 8, 0, 2.2)
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def gulls(x, y, n=3, s=1.0):
    return "".join(sway(D(f"M{x + i * 70},{y + (i % 2) * 30} q14,-14 28,0 q14,-14 28,0", "none", sw=4), 30, 10, 0, 5 + i, i * .2) for i in range(n))

def village(x, y, n=4, s=.5):
    return "".join(house(x + i * 120 * s * 2, y - (i % 2) * 10, s) for i in range(n))

def palms(xs, y, s=.9):
    return "".join(sway(palm(x, y, s), 3, 0, 1.5, 4.5) for x in xs)

def jericho(x, y, s=1.0):
    g = D("M-240,0 L-240,-90 L240,-90 L240,0 Z", "#C9A97A") + "".join(D(f"M{xx},-90 l0,-16 l20,0 l0,16", "#C9A97A", sw=3) for xx in range(-236, 236, 34))
    g += D("M-260,-60 L-260,-150 L-200,-150 L-200,-60 Z M200,-60 L200,-150 L260,-150 L260,-60 Z", "#BF9C6A") + D("M-30,0 L-30,-50 Q0,-76 30,-50 L30,0 Z", "#5E4128")
    g += "".join(D(f"M{-220 + k * 60},-30 l40,0 M{-200 + k * 60},-60 l40,0", "none", sw=2.5, stroke="#9A7A4E") for k in range(8))
    g += "".join(house(xx, -90, .35) for xx in (-160, -40, 90))
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def crewboat(x, y, inner, bob=(6, 3, 2.8), tilt=0):
    return sway(f'<g transform="translate({x},{y}) rotate({tilt})">{inner}</g>', 4, bob[0], bob[1], bob[2])

def river_bg(c_bank=None, h=700):
    g = bg(C["sky"]) + "".join(sway(cloud(x, 140 + (i % 2) * 60, .9), 30, 3, 0, 14) for i, x in enumerate((800, 1300, 1750)))
    g += hills("#9AA866", "#A9B878", h - 40, detail=True)
    g += sea(h + 110, SEA, amp=8, wl=220, foam=False)
    g += "".join(sway(D(f"M{x},{h + 120} l-8,-60 M{x + 10},{h + 118} l6,-70 M{x + 20},{h + 120} l14,-56", "none", sw=4, stroke="#5E7A44"), 3, 0, 3, 3.5) for x in range(40, 1920, 260))
    return g

def moon(x, y, r=46):
    return glow(x, y, r * 4, "#F2E8CF", .45) + f'<circle cx="{x}" cy="{y}" r="{r}" fill="#F2E8CF" stroke="{INK}" stroke-width="3"/>' + \
           f'<circle cx="{x - r * .3}" cy="{y - r * .2}" r="{r * .18}" fill="#E2D6B6"/><circle cx="{x + r * .25}" cy="{y + r * .3}" r="{r * .12}" fill="#E2D6B6"/>'


def moon_path(x, y0, y1):
    return sway("".join(D(f"M{x - 60 + (k % 3) * 20},{y} l{120 - (k % 3) * 40},0", "none", sw=5, stroke="#F2E8CF", extra=f'opacity="{.8 - k * .05:.2f}"') for k, y in enumerate(range(y0, y1, 34))), 10, 2, 0, 2.4)


def water_wall(x0, x1, inner_edge, side):
    body = D(f"M{x0},140 L{x1},140 Q{inner_edge},400 {x1},1090 L{x0},1090 Z" if side < 0 else f"M{x1},140 L{x0},140 Q{inner_edge},400 {x0},1090 L{x1},1090 Z", SEA, sw=6)
    xs = range(x0 + 60, x1 - 40, 150) if side < 0 else range(x0 + 60, x1 - 40, 150)
    det = "".join(fish(x, 260 + (i * 137) % 700, .8, [C["ochre"], C["sand"], C["terra"]][i % 3], f=-side) for i, x in enumerate(xs))
    det += "".join(D(f"M{x},{1090} q-20,-60 6,-120 q20,-50 -4,-100", "none", sw=5, stroke="#4E7A5E") for x in xs)
    det += "".join(D(f"M{x},{y} q20,-12 40,0", "none", sw=3, stroke=FOAM) for x, y in [(x0 + 120, 300), (x0 + 300, 520), (x0 + 200, 760), (x0 + 380, 900)])
    det += D(f"M{x0},150 " + "".join(f"q30,-30 60,0 " for _ in range((x1 - x0) // 60 + 1)), "none", sw=6, stroke=FOAM)
    return sway(body + det, 0, 6, 0, 3.4)


def bigfish(x, y, s=1.0):
    g = D("M-260,0 Q-120,-110 120,-70 Q220,-50 260,0 Q220,50 120,70 Q-120,110 -260,0 Z", "#2A4A5E", sw=5) + D("M260,0 L360,-70 L340,0 L360,70 Z", "#2A4A5E", sw=5)
    g += D("M-200,30 Q-60,60 120,40", "none", sw=4, stroke="#4E7A8E") + f'<circle cx="-180" cy="-20" r="10" fill="{FOAM}" stroke="{INK}" stroke-width="3"/>'
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'


def galilee_hills(c="#8C9B60", dark=False):
    g = D("M-20,520 Q300,400 640,470 Q900,380 1240,450 Q1600,370 1940,470 L1940,700 L-20,700 Z", c, sw=4)
    g += D("M-20,600 Q500,540 960,580 Q1500,620 1940,570 L1940,700 L-20,700 Z", _shade(c, .9), sw=4)
    if not dark:
        g += "".join(house(x, 570 + (i % 2) * 8, .28) for i, x in enumerate((1380, 1440, 1500, 1560, 1620))) + olive_tree(1300, 590, .4) + olive_tree(260, 560, .45) + olive_tree(330, 570, .35)
    else:
        g += "".join(house(x, 570 + (i % 2) * 8, .28) for i, x in enumerate((1380, 1440, 1500, 1560))).replace(C["sand"], "#6E6A60")
    return g


def church(x, y, s=1.0):
    g = D("M-160,0 L-160,-200 L160,-200 L160,0 Z", "#EFE6D2") + D("M-180,-200 L0,-260 L180,-200 Z", "#C9B48F")
    g += D("M-80,-260 Q-80,-360 0,-370 Q80,-360 80,-260 Z", "#4E7A8E") + D("M0,-370 L0,-420 M-18,-400 L18,-400 M-12,-386 L12,-392", "none", sw=6, stroke=GOLD)
    g += D("M-30,0 L-30,-90 Q0,-120 30,-90 L30,0 Z", "#6B4E36") + "".join(D(f"M{xx},-150 L{xx},-110 Q{xx + 15},-126 {xx + 30},-110 L{xx + 30},-150 Z", "#8CB6C8", sw=3) for xx in (-130, 100))
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'


def candle(x, y):
    return D(f"M{x - 4},{y} L{x - 4},{y - 34} L{x + 4},{y - 34} L{x + 4},{y} Z", "#F4EBD8", sw=2) + sway(D(f"M{x},{y - 36} q-6,-10 0,-20 q6,10 0,20 Z", "#F0A040", sw=2), 1, 1, 6, .6) + glow(x, y - 44, 26, GOLD, .6)


def lamp_hang(x, y):
    return D(f"M{x},0 L{x},{y - 30}", "none", sw=2.5) + sway(D(f"M{x - 26},{y - 30} L{x + 26},{y - 30} L{x + 14},{y} L{x - 14},{y} Z", "#C9A040", sw=3) + glow(x, y + 10, 70, GOLD, .6), 3, 1, 3, 3.5)


def bear(x, y, s=1.0, f=1):
    g = D("M-90,0 Q-110,-90 -40,-110 Q20,-130 70,-100 Q110,-80 100,0 Z", "#6B4E36", sw=4)
    g += D("M60,-100 Q70,-150 120,-150 Q160,-140 160,-110 Q150,-90 110,-86 Z", "#6B4E36", sw=4) + f'<circle cx="80" cy="-150" r="12" fill="#6B4E36" stroke="{INK}" stroke-width="3"/>'
    g += D("M150,-118 a8,6 0 1,1 4,10", "#3A2A1C", sw=2.5) + f'<circle cx="128" cy="-128" r="3.5" fill="{INK}"/>' + D("M-70,0 L-70,20 M-20,0 L-20,20 M40,0 L40,20 M80,0 L80,20", "none", sw=12, stroke="#5E4128")
    return f'<g transform="translate({x},{y}) scale({s * f},{s})">{g}</g>'


# ---------------------------------------------------------------- opening
def w01():
    t_bib = T("And in the Bible")
    art = bg(STORM) + storm_clouds("#46505F", 20) + glow(1500, 120, 400, "#8C98A8", .4) + rain()
    art += G(bolt(1560, 40, 1.1), at=1.2, k="pop", out=1.9) + G(bolt(380, 60, .8), at=5.0, k="pop", out=5.6) + G(bolt(1180, 30, .7), at=9.4, k="pop", out=9.9)
    art += gulls(260, 330, 2, .8)
    art += ship(980, 730, .9, tilt=-6) + rough_sea(720)
    ov = (label(960, 140, "To the ancient world, the most frightening thing there was", at=.4, size=46, w=1600, color=C["cream"]) +
          pill(960, 980, "Deep. Dark. Impossible to control.", size=42, at=T("Deep, dark") + .2) +
          pill(960, 980, "When God saves, the water obeys him.", size=42, color=C["teal2"], at=t_bib + 1.0))
    return page(svg(art), overlay=ov, cam_keys=f"0,960,540,1.12;{t_bib:.2f},960,560,1")

def title():
    art = bg(DEEP) + dots(60, 5, y1=520) + glow(960, 420, 460, GOLD, .28) + sea(720, SEA2, amp=14, wl=200) + sea(820, SEA, amp=12, wl=240, ph=1)
    ov = (f'<div style="position:absolute;left:0;right:0;top:210px;text-align:center"><div class="title" style="font-size:170px;color:{C["cream"]}">Taming the Waters</div>'
          f'<div class="kicker" style="color:{GOLD};margin-top:24px">Genesis 1 · Exodus 14 · Joshua 3 · Mark 4 &amp; 6</div></div>')
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- Genesis 1
def w02():
    t, t_q = T("It starts on the"), T("The earth was without")
    art = bg(DEEP) + rough_sea(620, "#24344A", "#2B3D55") + G(f'<rect width="1920" height="1080" fill="{DEEP}" opacity=".35"/>', out=t_q + 3)
    ov = kicker("Genesis 1:2", at=t) + quote("The earth was without form and void, and darkness was over the face of the deep.", "Genesis 1:2", y=300, w=1300, at=t_q - .3, size=50)
    return page(svg(art), overlay=ov, cam_keys=f"0,960,600,1.15;{t_q + 4:.2f},960,540,1")

def w03():
    t = T("In Hebrew, the deep")
    art = bg(DEEP) + rough_sea(680, "#24344A", "#2B3D55")
    ov = (wordcard("The deep", "תְּהוֹם", "tehom · the dark, restless ocean", "Hebrew · Genesis 1:2", y=360, w=940, at=t + .2, rtl=True) +
          label(960, 700, "no shape, no shore", at=T("A dark, restless") + .8, size=44, w=900, color=C["sky"]))
    return page(svg(art), overlay=ov)

def w04():
    t, t_q = T("But look what's already"), T("And the Spirit of God was")
    art = bg(DEEP) + dots(30, 9, y1=420, r=2.5) + G(glow(960, 520, 520, GOLD, .55), at=t_q, k="fade") + sea(700, "#2B3D55", amp=16, wl=200)
    art += G(dove(960, 520, 1.3, "#FFF4D6"), at=t_q + .6, k="fade")
    ov = quote("And the Spirit of God was hovering over the face of the waters.", "Genesis 1:2", y=220, w=1300, at=t_q - .2, size=50)
    return page(svg(art), overlay=ov, cam_keys=f"0,960,600,1.15;{t_q + 3:.2f},960,520,1.05")

def w05():
    t, t_v, t_mom = T("The Hebrew word is"), T("The same verb Moses"), T("like a mother bird")
    sky = (bg(C["sky"]) + glow(1600, 160, 260, GOLD, .5) + sway(cloud(1300, 170, .8), 30, 3, 0, 14) + sway(cloud(1780, 260, .6), 30, 3, 0, 12) +
           D("M1060,1090 L1130,820 L1210,760 L1260,700 Q1420,640 1560,660 L1700,640 L1790,700 L1940,760 L1940,1090 Z", C["stone"], sw=5) +
           D("M1150,860 L1230,840 M1300,760 L1380,770 M1620,700 L1700,720 M1720,820 L1820,850 M1240,960 L1340,940", "none", sw=3, stroke=_shade(C["stone"], .8)) +
           D("M1130,820 L1210,760", "none", sw=6, stroke=_shade(C["stone"], .85)) + shrub(1180, 820, .6) + shrub(1830, 720, .5) +
           nest(1480, 672, 1.15) + G(eagle(1480, 470, 1.05), at=t_v + .2, k="fade"))
    art = bg(DEEP) + sea(780, "#2B3D55", amp=14, wl=220) + G(sky, at=t_v, k="fade")
    ov = (wordcard("Hovering, brooding", "מְרַחֶפֶת", "merachefet", "Hebrew · Genesis 1:2", x=620, y=420, w=860, at=t + .2, rtl=True) +
          kicker("Deuteronomy 32:11", x=1240, y=110, at=t_v + .4) +
          pill(1480, 860, "an eagle hovering over its young", size=34, at=t_v + .6) +
          pill(620, 760, "God, already present over the chaos", size=36, at=t_mom - 2.5))
    return page(svg(art), overlay=ov)

def w06():
    t, t_div, t_bound = T("Then he speaks"), T("He divides the waters"), T("gives them a boundary")
    land = (D("M-60,780 Q200,650 460,690 Q700,610 960,690 Q1020,720 1040,780 L1040,1090 L-60,1090 Z", "#9AA866") +
            D("M-60,860 Q300,800 600,840 Q860,820 1040,860 L1040,1090 L-60,1090 Z", "#8C9B5A", sw=4) +
            olive_tree(240, 720, .9) + olive_tree(620, 700, .8) + shrub(860, 720) + shrub(420, 820, .7) +
            "".join(D(f"M{x},{830 + (x % 3) * 20} l-6,-22 M{x + 8},{830 + (x % 3) * 20} l4,-26", "none", sw=3, stroke="#5E7A44") for x in range(40, 1000, 90)))
    art = bg(DEEP) + G(bg(C["sky"]) + glow(1500, 200, 300, GOLD, .5) + sway(cloud(400, 220), 30, 3, 0, 14) + sway(cloud(1400, 160, 1.2), 30, 3, 0, 12) + gulls(1200, 300, 3), at=t_div, k="fade")
    art += G(sea(760, SEA, amp=14, wl=200, x0=1000), at=t_div, k="fade")
    art += G(sea(700, "#2B3D55", amp=18, wl=200), out=t_div + .2, k="fade")
    art += G(land, at=t_bound - .6, walk=f"{t_bound - .6:.2f},{t_bound + 1.2:.2f},0,300")
    art += G(D("M1030,700 L1030,1090", "none", sw=10, stroke=GOLD, extra='stroke-dasharray="18 14"'), at=t_bound + .3, k="fade")
    ov = (kicker("Genesis 1:6-10", at=t) + label(960, 170, "He speaks", at=t + .1, size=60, w=900, color=C["cream"], out=t_div - .1) +
          pill(600, 200, "divides", size=44, at=t_div + .1) + pill(960, 200, "gathers", size=44, at=t_div + 1.0) + pill(1340, 200, "gives a boundary", size=44, color=C["terra"], at=t_bound + .1))
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- Job
def w07():
    t, t_q1, t_q2 = T("Centuries later, God answers"), T("Who shut in the"), T("Thus far shall you")
    art = desert(sky="#C9C2B0", horizon=760, detail=True) + storm_clouds("#8C8676", 10, 5) + whirlwind(600, 520, 1.15)
    art += D("M300,980 Q380,920 470,950 Q560,930 640,980 Z", "#9A948A", sw=4) + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#7E786E"/>' for x, y in [(360, 960), (420, 950), (520, 955), (590, 965)])   # ash heap
    art += fig(500, 960, 1.0, JOB, pose="sit") + D("M560,960 l30,-6 l8,10 Z", "#B5774A", sw=3)                                  # potsherd (Job 2:8)
    art += "".join(fig(120 + i * 70, 980, .62, CROWD[(i * 2) % 6], pose="sit", facing=1) for i in range(3))                     # the three friends
    art += sea(760, SEA, amp=16, wl=180, x0=1100) + D("M1100,760 Q1090,900 1120,1090", "none", sw=5, stroke=_shade(C["sand"], .8))
    doors = D("M1080,560 L1180,580 L1180,900 L1080,920 Z", "#7A5536") + D("M1300,560 L1200,580 L1200,900 L1300,920 Z", "#7A5536")
    doors += D("M1080,640 L1180,650 M1080,820 L1180,820 M1300,640 L1200,650 M1300,820 L1200,820", "none", sw=6, stroke="#3A2A1C") + D("M1060,540 L1060,940 M1320,540 L1320,940", "none", sw=12, stroke="#5E4128")
    doors += "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>' for x, y in [(1100, 600), (1100, 880), (1280, 600), (1280, 880)])
    art += G(doors, at=t_q1 + 1.6, k="pop")
    ov = (kicker("Job 38:8-11", at=t) +
          quote("Who shut in the sea with doors when it burst out from the womb?", "Job 38:8", x=1280, y=270, w=1060, at=t_q1 - .2, out=t_q2 - .3, size=46) +
          quote("Thus far shall you come, and no farther, and here shall your proud waves be stayed.", "Job 38:11", x=1280, y=270, w=1060, at=t_q2 - .2, size=46))
    return page(svg(art), overlay=ov)

def w08():
    t, t_q, t_gr, t_rem = T("Job himself had said"), T("stretched out the heavens"), T("The old Greek translation"), T("Remember that line")
    art = bg(NIGHT) + dots(140, 8, y1=640) + moon(1620, 160, 40) + sea(700, SEA2, amp=22, wl=200) + moon_path(1620, 730, 1060) + footprints(380, 760, 8, at=t_gr + 1.2)
    ov = (kicker("Job 9:8", at=t) + quote("…who alone stretched out the heavens and trampled the waves of the sea.", "Job 9:8", y=250, w=1300, at=t_q - .4, size=48) +
          pill(960, 560, "Greek: “walks on the sea as on dry ground”", size=42, color=C["teal2"], at=t_gr + .6) +
          pill(960, 1000, "Remember that line.", size=40, color=C["terra"], at=t_rem))
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- Red Sea and Jordan
def w09():
    t, t_q = T("The sea keeps showing"), T("the Lord drove the sea")
    art = bg(NIGHT) + dots(120, 12, y1=300) + G(D("M700,1090 Q760,400 700,140 L1220,140 Q1160,400 1220,1090 Z", C["sand"], sw=0) +
                                         "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#B99A6A"/>' for x, y, r in [(820, 900, 10), (1050, 700, 8), (900, 500, 7), (1100, 980, 12), (780, 640, 6)]) +
                                         D("M860,420 q30,-20 60,0 M1000,860 q30,-20 60,0", "none", sw=3, stroke="#9A7A4E"), at=t_q, k="fade")
    art += G(water_wall(-20, 700, 760, -1) + water_wall(1220, 1940, 1160, 1), at=t_q - .2, k="fade")
    people = ""
    for i in range(7):
        c = CROWD[i % 6]
        people += fig(800 + (i % 3) * 110, 560 + i * 70, .5 + i * .05, c, pose="walk", prop="staff" if i % 3 == 0 else None, at=t_q + 1.5 + i * .2, walk=f"{t_q + 1.5:.2f},{t_q + 7:.2f},0,120")
    people += G(sheep(1080, 900, .6) + sheep(1140, 960, .55), at=t_q + 2.4, walk=f"{t_q + 2.4:.2f},{t_q + 7:.2f},0,100")
    art += people
    pillar = G(glow(960, 220, 260, "#F0A040", .7) + sway(D("M920,300 Q900,220 940,160 Q930,120 960,60 Q990,120 980,160 Q1020,220 1000,300 Z", "#F0A040", sw=4) +
               D("M940,280 Q930,220 958,170 Q984,220 976,280 Z", GOLD, sw=3), 4, 6, 2, 1.2), at=t_q + 3.0, k="fade")
    art += G(chariot(820, 150, .45) + chariot(1100, 160, .45, f=-1), at=t_q + 3.5, k="fade") + pillar
    ov = (kicker("Exodus 14:19-22", at=t_q - .4) + label(960, 160, "The turning points of Israel’s story", at=t + .1, size=50, w=1300, color=C["cream"], out=t_q - .4) +
          quote("…the Lord drove the sea back by a strong east wind all night and made the sea dry land.", "Exodus 14:21", y=900, w=1300, at=t_q - .2, out=t_q + 6.6, size=42) +
          pill(1300, 120, "the pillar of fire between them", size=30, color=C["terra"], at=t_q + 3.4))
    return page(svg(art), overlay=ov)

def w10():
    t, t_q = T("A psalm looks back"), T("Your way was through")
    art = bg(NIGHT) + dots(140, 21, y1=640) + moon(1500, 200) + sea(680, SEA2, amp=14, wl=220) + moon_path(1500, 720, 1060)
    art += footprints(300, 820, 11, dx=130, dy=-10, c="#F2E8CF", at=t_q + 2).replace('opacity=".9"', 'opacity=".35"')
    ov = kicker("Psalm 77:19", at=t) + quote("Your way was through the sea, your path through the great waters; yet your footprints were unseen.", "Psalm 77:19", y=330, w=1300, at=t_q - .2, size=50)
    return page(svg(art), overlay=ov)

def w11():
    t, t_harv, t_pr, t_feet, t_adam, t_cross = T("Forty years later"), T("And it's harvest season"), T("The priests carrying"), T("And when their feet"), T("far upstream at"), T("The whole nation crosses")
    art = bg(C["sky"]) + sway(cloud(400, 140), 30, 3, 0, 14) + sway(cloud(1300, 110, 1.1), 30, 3, 0, 13)
    art += D("M-20,560 Q300,500 640,540 Q1000,470 1400,530 Q1700,500 1940,540 L1940,700 L-20,700 Z", "#C9B48F", sw=4)                     # far bank
    art += jericho(1500, 590, .75) + palms([1120, 1240, 1780], 620, .6) + "".join(sway(D(f"M{x},640 l0,-50", "none", sw=0), 0, 0, 0, 3) for x in [0])
    art += D("M-20,640 Q500,600 960,630 Q1500,660 1940,620 L1940,700 L-20,700 Z", "#A9B878", sw=4)
    art += G(sea(720, SEA, amp=10, wl=220), out=t_feet + 1.0, k="fade")                                                                   # flood stage
    art += G(D("M-20,720 Q500,700 960,720 Q1500,740 1940,720 L1940,1090 L-20,1090 Z", "#B99A6A", sw=5) +
             "".join(rock(x, 860 + (x % 3) * 50, .9) for x in (260, 640, 1160, 1580)) + "".join(D(f"M{x},{y} q20,-8 40,0", "none", sw=3, stroke="#9A7A4E") for x, y in [(400, 800), (900, 900), (1400, 820)]), at=t_feet + .6, k="fade")
    art += G(D("M1640,520 Q1700,360 1780,330 Q1860,360 1900,520 Z", SEA, sw=5) + D("M1690,460 q30,-14 60,0 M1720,400 q30,-14 60,0", "none", sw=3, stroke=FOAM), at=t_adam - .6, k="pop")
    art += G(fig(0, 0, .8, PRIEST) + fig(260, 0, .8, PRIEST) + ark(130, -150, .8), 760, 940, 1.0, at=t_pr, walk=f"{t_pr:.2f},{t_pr + 2.5:.2f},-400,0")
    for i in range(6):
        art += fig(160 + i * 140, 1010 - (i % 2) * 30, .68, CROWD[i % 6], pose="walk", prop="staff" if i % 2 else None, at=t_cross + i * .15, walk=f"{t_cross:.2f},{t_cross + 5:.2f},-300,0")
    art += G(sheep(60, 1000, .55) + sheep(1060, 1020, .5), at=t_cross + .6, walk=f"{t_cross:.2f},{t_cross + 5:.2f},-300,0")
    ov = (kicker("Joshua 3:14-17", at=t) + label(960, 170, "The Jordan at harvest: overflowing all its banks", at=t_harv + .2, size=44, w=1500, out=t_adam - .8) +
          pill(1500, 470, "Jericho", size=32, at=t + .6) + pill(1770, 280, "Adam", size=40, color=C["terra"], at=t_adam + .2) +
          label(960, 170, "The river stands up in a heap, far upstream", at=t_adam, size=44, w=1500))
    return page(svg(art), overlay=ov)

def w11b():
    t, t_roll, t_josh, t_name, t_adam, t_q = (T("Notice the name of that"), T("The river rolled back"), T("And centuries later, another Joshua"),
                                             T("In Greek, Joshua and"), T("He came to roll back"), T("As in Adam all die"))
    river = "M380,80 C460,200 300,300 380,420 C460,540 300,640 390,760 C460,860 340,940 380,1000"
    m = (bg("#EDE3CF") + D("M120,60 L640,60 L640,1040 L120,1040 Z", "#E6D8B8", sw=5) +
         D("M150,120 L260,260 L200,420 L280,600 L210,800 L260,990", "none", sw=3, stroke="#B9A47E") + D("M610,140 L520,330 L590,520 L520,720 L600,960", "none", sw=3, stroke="#B9A47E") +
         D(river, "none", sw=22, stroke=SEA) + D("M300,960 Q380,930 460,960 Q480,1040 380,1040 Q290,1040 300,960 Z", SEA, sw=4) +
         f'<circle cx="390" cy="300" r="12" fill="{C["terra"]}" stroke="{INK}" stroke-width="3"/><circle cx="440" cy="800" r="12" fill="{C["ochre"]}" stroke="{INK}" stroke-width="3"/>')
    arrow = G(D("M390,760 C300,640 460,540 380,420 C350,370 360,350 380,330", "none", sw=8, stroke=GOLD, extra='stroke-dasharray="16 12"') + D("M356,352 L382,320 L406,354", "none", sw=8, stroke=GOLD), at=t_roll, k="fade")
    right = G(glow(1340, 560, 420, GOLD, .5), at=t_adam + 1.0, k="fade")
    right += G(fig(1180, 900, 1.15, dict(robe="#9AA866", head="bare", beard=True, beardc="#4A3426"), facing=1) + G(f'<rect x="1080" y="560" width="200" height="360" fill="{NIGHT}" opacity=".45" rx="40"/>', out=t_q), at=t_adam, k="fade")
    right += G(fig(1500, 900, 1.15, JESUS, prop="reach", facing=-1), at=t_adam + .6, k="fade")
    art = m + arrow + right
    ov = (pill(500, 300, "Adam", size=36, color=C["terra"], at=t + .2) + pill(500, 840, "Jericho", size=32, at=t + .4) + pill(380, 1000, "Salt Sea", size=28, at=t + .4) +
          f'<div style="position:absolute;left:760px;width:1060px;top:240px;text-align:center"{A(t_josh, "rise", t_adam - .2)}><div class="kicker">Same name</div>'
          f'<div class="cap" style="font-size:64px;margin-top:20px">Joshua · <span style="color:{C["teal2"]}">Ἰησοῦς</span> · Jesus</div>'
          f'<div class="ref" style="margin-top:18px"{A(t_name + .4, "fade")}>Iēsous: Joshua in Hebrews 4:8 · Jesus in Matthew 1:21</div></div>' +
          label(1290, 200, "Rolling back what went wrong with the first Adam", at=t_adam + .2, size=40, w=1000, out=t_q - .3) +
          quote("As in Adam all die, so also in Christ shall all be made alive.", "1 Corinthians 15:22", x=1290, y=250, w=1000, at=t_q - .2, size=44))
    return page(svg(art), overlay=ov)

def w12():
    t, t_storm, t_thrown = T("Then there's Jonah"), T("A great storm comes"), T("when Jonah is thrown")
    stormy = G(bg(STORM) + storm_clouds("#46505F", 0, 9) + rain(80, 7) + rough_sea(760) + G(bolt(1500, 30, .9), at=t_storm + .4, k="pop", out=t_storm + .9), out=t_thrown + 1.2, k="fade")
    calm = bg("#C9D8DC") + glow(1500, 160, 300, GOLD, .45) + sway(cloud(600, 160, .8), 30, 3, 0, 14) + gulls(1300, 260, 3) + sea(760, SEA, amp=10, wl=260)
    calm += G(sway(bigfish(700, 960, .7), 120, 10, 2, 9), at=t_thrown + 1.8, k="fade")
    art = calm + stormy + G(ship(980, 780, .75, tilt=-7), out=t_thrown + 1.2, k="fade") + G(ship(980, 780, .75, crew_n=4, bob=(3, 1.5, 4)), at=t_thrown + 1.2, k="fade")
    art += G(figure(0, 0, .6, robe=C["stone2"], head="cloth", headc=C["cream"], beardc="#4A3426"), 700, 860, 1.0, walk=f"{t_thrown:.2f},{t_thrown + 1.0:.2f},60,-150", out=t_thrown + 1.1)
    ov = (kicker("Jonah 1", at=t) + label(960, 160, "Jonah, running from God", at=t + .2, size=50, w=1200, color=C["cream"], out=t_thrown) +
          pill(960, 200, "The sea goes quiet.", size=44, at=t_thrown + 1.6) + pill(960, 300, "thrown into the sea", size=36, color=C["terra"], at=t_thrown + .1))
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- Galilee
def galilee_storm(t_calm=None):
    storm = bg(STORM) + storm_clouds("#46505F", 0, 11) + galilee_hills("#4E5A52", dark=True) + rain(90, 11) + rough_sea(700)
    if t_calm is None: return storm
    calm = bg("#D8E4E0") + glow(1500, 160, 300, GOLD, .45) + sway(cloud(500, 170, .8), 30, 3, 0, 14) + gulls(1200, 280, 3) + galilee_hills() + sea(700, SEA, amp=8, wl=300)
    return calm + G(storm, out=t_calm, k="fade")

def crew(x0, y, tilt=0):
    return "".join(figure(x0 + i * 100, y, .62, **DISC[i % 4], facing=-1, prop="reach" if i == 0 else None) for i in range(4))

def w13():
    t, t_wake = T("Now jump ahead"), T("The disciples wake him")
    art = galilee_storm() + G(bolt(1600, 20, .8), at=t + 2.6, k="pop", out=t + 3.1)
    art += crewboat(960, 760, boat(0, 0, 1.25, bob=None) + crew(40, -40) + sleeper(-60, -62, .9), bob=(12, 5, 2.2), tilt=-4)
    art += sway("".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{FOAM}" opacity=".9"/>' for x, y, r in [(700, 640, 8), (730, 610, 5), (1240, 620, 7), (1270, 590, 4), (760, 600, 4)]), 10, 20, 0, 1.4)
    ov = (kicker("Mark 4:35-41 · Sea of Galilee", at=t) + pill(560, 470, "asleep in the stern, on a cushion", size=36, at=T("And Jesus is asleep") + .3) +
          bubble(1080, 200, "“Teacher, do you not care that we are perishing?”", w=640, tail="left", at=t_wake + .6, size=38))
    return page(svg(art), overlay=ov, cam_keys=f"0,960,600,1.15;{t_wake:.2f},960,560,1.05")

def w14():
    t, t_q = T("He stands up, rebukes"), T("Peace! Be still")
    t_calm = T("And the wind stops") if False else t_q + 1.4
    art = galilee_storm(t_calm) + crewboat(960, 760, boat(0, 0, 1.25, bob=None) + crew(10, -40) + figure(-200, -40, .8, **JESUS, prop="reach"), bob=(6, 2, 3))
    ov = bubble(360, 200, "“Peace! Be still!”", w=520, tail="right", at=t_q - .1, size=58) + kicker("Mark 4:39", at=t)
    return page(svg(art), overlay=ov, cam_keys=f"0,820,600,1.2;{t_q:.2f},900,560,1.1;{t_q + 2:.2f},960,540,1")

def w15():
    t, t_mz, t_dem = T("In Greek, \"be still\" is"), T("Literally, be muzzled"), T("It's the same verb")
    art = bg("#D8E4E0") + glow(1500, 160, 300, GOLD, .4) + gulls(300, 220, 3) + galilee_hills() + sea(760, SEA, amp=8, wl=300) + boat(1500, 860, .6, bob=(3, 1, 4))
    ov = (wordcard("Be muzzled", "πεφίμωσο", "pephimōso · “be still”", "Greek · Mark 4:39", x=620, y=430, w=860, at=t + .2) +
          f'<div style="position:absolute;left:1140px;top:260px;width:640px"{A(t_dem + .2)}><div class="kicker">Mark 1:25</div>'
          f'<div class="cap" style="font-size:44px;margin-top:14px">“Be silent!” Same verb, spoken to a demon.</div></div>' +
          pill(960, 690, "He speaks to the storm the way he speaks to an enemy.", at=T("He speaks to the storm") + .2, size=40, color=C["teal2"]))
    return page(svg(art), overlay=ov)

def w16():
    t, t_af, t_q = T("And the wind stops"), T("And the disciples are"), T("Who then is this")
    art = bg("#D8E4E0") + glow(1500, 160, 300, GOLD, .45) + sway(cloud(500, 170, .8), 30, 3, 0, 14) + gulls(1200, 280, 3) + galilee_hills() + sea(700, SEA, amp=6, wl=320)
    art += crewboat(960, 760, boat(0, 0, 1.25, bob=None) + crew(10, -40) + figure(-200, -40, .8, **JESUS), bob=(3, 1, 4))
    ov = (label(960, 150, "Dead calm.", at=t + .3, size=60, w=900) + kicker("Mark 4:41", at=t_q - .4) +
          quote("Who then is this, that even the wind and the sea obey him?", "Mark 4:41", y=330, w=1200, at=t_q - .2, size=50))
    return page(svg(art), overlay=ov)

def w17():
    t, t_walk, t_pass = T("They get their answer"), T("And Mark says he came"), T("He meant to pass")
    art = bg(NIGHT) + dots(110, 31, y1=520) + moon(1760, 150, 36) + storm_clouds("#3A4658", -60, 4) + galilee_hills("#2E3A3A", dark=True) + rain(40, 13, o=.3)
    art += sea(680, SEA2, amp=22, wl=200)
    art += crewboat(560, 760, oar(-120, -60, -230, 70) + oar(140, -60, 250, 70) + boat(0, 0, 1.0, bob=None) + crew(-40, -40), bob=(8, 4, 2.4))
    art += G(glow(0, -100, 220, GOLD, .45) + figure(0, 0, 1.0, **JESUS, pose="walk", facing=-1), 1500, 740, 1.0, at=t_walk, walk=f"{t_walk:.2f},{t_walk + 5:.2f},300,0", k="fade")
    art += G(D("M1400,760 q100,-10 200,0", "none", sw=5, stroke=GOLD, extra='opacity=".6"'), at=t_walk + 1, k="fade")
    ov = kicker("Mark 6:45-52 · the fourth watch of the night", at=t) + quote("He meant to pass by them.", "Mark 6:48", x=1240, y=230, w=900, at=t_pass - .2, size=54)
    return page(svg(art), overlay=ov)

def w18():
    t, t_mo = T("That's the language of Job"), T("And it's the language of Moses")
    inner = bg() + G(card_box(160, 220, 720, 640, "#DCE8EA") + sea(700, SEA, amp=10, wl=160).replace("M-60,700", "M170,700") , at=t + .2, k="pop")
    left = card_box(160, 220, 720, 640, "#DCE8EA") + f'<clipPath id="lc"><rect x="160" y="220" width="720" height="640" rx="30"/></clipPath><g clip-path="url(#lc)">' + sea(700, SEA, amp=10, wl=160) + footprints(260, 760, 5, dx=120, at=t + .8) + "</g>" + card_box(160, 220, 720, 640, "none")
    right = (card_box(1040, 220, 720, 640, "#FFF4D6") + f'<clipPath id="rc"><rect x="1040" y="220" width="720" height="640" rx="30"/></clipPath><g clip-path="url(#rc)">' +
             D("M1040,860 L1260,460 L1400,560 L1520,380 L1760,860 Z", C["stone"], sw=5) + glow(1520, 400, 240, GOLD, .7) + figure(1300, 700, .6, robe=C["teal2"], head="cloth", headc=C["cream"], beardc="#B8B2A6", prop="staff") + "</g>" + card_box(1040, 220, 720, 640, "none"))
    inner = bg() + G(left, at=t + .1, k="pop") + G(right, at=t_mo, k="pop")
    ov = (label(520, 250, "Job 9:8 (Greek)", at=t + .3, size=40, w=660) + label(520, 880, "walks on the sea as on dry ground", at=t + .6, size=36, w=700) +
          label(1400, 250, "Exodus 33:22", at=t_mo + .2, size=40, w=660) + label(1400, 880, "“while my glory passes by”", at=t_mo + .5, size=36, w=700, color=C["terra"]))
    return page(svg(inner), overlay=ov)

def w19():
    t, t_q, t_gr, t_am = T("When they cry out"), T("Take heart; it is I"), T("In Greek, \"it is I\""), T("the name God gave")
    art = bg(NIGHT) + dots(60, 41, y1=560) + sea(680, SEA2, amp=14, wl=220) + crewboat(600, 760, boat(0, 0, 1.0, bob=None) + crew(-40, -40), bob=(7, 3, 2.6))
    art += G(glow(0, -100, 220, GOLD, .5) + figure(0, 0, 1.0, **JESUS, facing=-1, prop="reach"), 1060, 740, 1.0)
    ov = (bubble(1120, 160, "“Take heart; it is I. Do not be afraid.”", w=640, tail="left", at=t_q - .2, out=t_gr - .2, size=40) +
          wordcard("I am", "ἐγώ εἰμι", "egō eimi · “it is I”", "Greek · Mark 6:50", x=1400, y=270, w=760, at=t_gr) +
          pill(1400, 470, "Exodus 3:14 · the burning bush", size=34, color=C["terra"], at=t_am + .2))
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- the Jordan again
def w20():
    t, t_bap, t_dove = T("But maybe the most beautiful"), T("Jesus wades into the"), T("the Spirit descends")
    art = river_bg(h=600) + palms([150, 1760, 1860], 690, .7)
    art += G("".join(D(f"M1000,0 L{1000 + dx},700", "none", sw=18, stroke=GOLD, extra='opacity=".25"') for dx in (-360, -180, 0, 180, 360)) + glow(1000, 180, 420, GOLD, .7), at=t_dove - .3, k="fade")
    art += fig(780, 960, 1.0, JOHNB, prop="reach") + fig(1000, 960, 1.0, JESUS, prop="pray") + band(860)
    art += G(dove(1000, 300, .9), at=t_dove, walk=f"{t_dove:.2f},{t_dove + 2.2:.2f},0,-260", k="fade")
    art += "".join(fig(1320 + i * 120, 760, .7, CROWD[i % 6], facing=-1) for i in range(5)) + "".join(fig(120 + i * 110, 760, .65, CROWD[(i + 3) % 6]) for i in range(3))
    ov = kicker("Mark 1:9-11 · the Jordan", at=t_bap) + label(960, 130, "The quietest water story", at=t + .2, size=50, w=1200, out=t_bap + 1)
    return page(svg(art), overlay=ov, cam_keys=f"0,960,540,1;{t_dove:.2f},960,500,1.08")

def w21():
    t, t_gen, t_new = T("Do you see it"), T("Genesis all over again"), T("A new creation is")
    left = card_box(160, 220, 720, 640, DEEP) + f'<clipPath id="g1"><rect x="160" y="220" width="720" height="640" rx="30"/></clipPath><g clip-path="url(#g1)">' + sea(640, "#2B3D55", amp=12, wl=160) + glow(520, 420, 260, GOLD, .5) + dove(520, 440, .8, "#FFF4D6") + "</g>" + card_box(160, 220, 720, 640, "none")
    right = (card_box(1040, 220, 720, 640, C["sky"]) + f'<clipPath id="g2"><rect x="1040" y="220" width="720" height="640" rx="30"/></clipPath><g clip-path="url(#g2)">' +
             D("M1030,700 Q1400,670 1780,700 L1780,880 L1030,880 Z", SEA, sw=4) + glow(1400, 380, 240, GOLD, .7) + dove(1400, 400, .7) + fig(1400, 800, .7, JESUS, prop="pray") + band(740) + "</g>" + card_box(1040, 220, 720, 640, "none"))
    inner = bg() + G(left, at=t + .1, k="pop") + G(right, at=t + .9, k="pop")
    ov = (label(520, 880, "Genesis 1:2", at=t + .3, size=40, w=660) + label(1400, 880, "Mark 1:10", at=t + 1.1, size=40, w=660) +
          label(960, 120, "The Spirit, like a bird, over the waters", at=t + .5, size=50, w=1500) +
          label(960, 960, "A new creation is beginning.", at=t_new, size=50, w=1300, color=C["teal2"]))
    return page(svg(inner), overlay=ov)

def w22():
    t, t_q = T("On January sixth"), T("Today the nature of")
    art = bg("#DCE6EA") + glow(400, 160, 300, GOLD, .35) + dots(60, 3, y1=700, r=4, c="#FFFFFF") + D("M-20,780 Q960,740 1940,780 L1940,1090 L-20,1090 Z", "#C6D6DA", sw=0)
    art += church(1740, 760, .75) + olive_tree(1300, 760, .6) + fir(200, 760, .7, snow=False)
    art += sea(860, SEA, amp=8, wl=240)
    art += fig(820, 860, 1.05, dict(BISHOP, robe="#E8D9A8", sash=GOLD)) + D("M890,700 L890,610 M860,640 L920,640", "none", sw=9, stroke=GOLD)
    for i in range(4):
        art += fig(300 + i * 120, 860, .8, CROWD[i % 6], prop="reach") + candle(330 + i * 120, 790)
    for i in range(4):
        art += fig(1200 + i * 130, 860, .8, CROWD[(i + 2) % 6], facing=-1)
    art += G("".join(D(f"M{940 + i * 30},{820 + (i % 2) * 20} q10,-30 20,0", "none", sw=4, stroke=FOAM) for i in range(4)), at=t_q + .8, k="fade")
    art += G(dove(960, 640, .45), at=t_q + 1.2, k="fade")
    ov = (kicker("Theophany · January 6", at=t) + label(960, 170, "Many churches bless the waters", at=t + 1.4, size=48, w=1300, out=t_q - .2) +
          quote("Today the nature of the waters is sanctified.", "Hymn of the Great Blessing of the Waters", y=260, w=1200, at=t_q - .2, size=52))
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- the fathers
def w23():
    t, t_q = T("Cyril of Jerusalem taught"), T("and bound the strong")
    room = bg("#E9DCC2") + D("M0,860 L1920,860 L1920,1080 L0,1080 Z", "#C9B48F", sw=0)
    room += "".join(D(f"M{x},860 L{x + 60},860 L{x + 70},1080 L{x - 10},1080 Z", "#BFA77E", sw=2) for x in range(0, 1920, 120))                       # floor slabs
    room += D("M280,860 L280,320 Q960,140 1640,320 L1640,860 Z", "#E3D3B2", sw=4)                                                                     # apse
    room += "".join(D(f"M{x},{y} l40,0 l0,40 l-40,0 Z", c, sw=2) for x, y, c in [(700, 300, "#C9A040"), (760, 290, "#4E7A8E"), (820, 284, "#C9A040"), (1060, 284, "#C9A040"), (1120, 290, "#4E7A8E"), (1180, 300, "#C9A040")])
    room += D("M900,280 L1020,280 L1020,420 L900,420 Z", "#C9A040", sw=4) + D("M960,300 L960,400 M930,330 L990,330", "none", sw=6, stroke=C["cream"])  # mosaic cross
    room += "".join(D(f"M{x - 40},860 L{x - 40},260 L{x + 40},260 L{x + 40},860 Z", C["cream"], sw=5) + D(f"M{x - 60},260 L{x + 60},260 L{x + 60},230 L{x - 60},230 Z", C["stone"], sw=4) for x in (160, 1760))
    room += lamp_hang(560, 300) + lamp_hang(1360, 300)
    room += D("M1180,900 L1620,900 L1640,960 L1160,960 Z", "#BFDCD8", sw=5) + D("M1150,960 L1650,960 L1660,990 L1140,990 Z", "#B99A6A", sw=4) + sway(D("M1200,930 q30,-10 60,0 q30,10 60,0 q30,-10 60,0 q30,10 60,0", "none", sw=3, stroke=SEA), 10, 2, 0, 2.6)
    art = room + fig(560, 920, 1.1, BISHOP, prop="reach") + "".join(fig(860 + i * 140, 940, .8, dict(CROWD[i], robe="#F4EEE2") if i % 2 else CROWD[i], facing=-1) for i in range(4))
    ov = (kicker("Cyril of Jerusalem · Catechetical Lectures 3 · c. AD 350", at=t) +
          quote("He went down and bound the strong one in the waters…", "Cyril of Jerusalem · Lecture 3.11", y=330, w=1200, at=t_q - .2, size=52) +
          label(960, 560, "so that we could walk where he walked", at=T("so that we could walk") + .1, size=40, w=1200, color=C["teal2"]))
    return page(svg(art), overlay=ov)

def w24():
    t, t_fish = T("And around the year two hundred"), T("Christians are little fishes")
    art = bg("#DCE8EA") + glow(1500, 120, 300, GOLD, .4) + sway(cloud(400, 120, .7), 30, 3, 0, 14)
    art += D("M1100,560 Q1300,470 1560,500 Q1760,470 1940,500 L1940,600 L1100,600 Z", "#C9B48F", sw=4) + "".join(house(x, 520 + (i % 2) * 6, .3) for i, x in enumerate(range(1240, 1900, 70)))
    art += D("M1420,470 L1420,420 L1520,420 L1520,470", "#EFE6D2", sw=3) + "".join(D(f"M{x},420 l0,-40", "none", sw=6, stroke="#EFE6D2") for x in range(1430, 1520, 24))  # temple on Byrsa hill
    art += sea(560, SEA, amp=10, wl=240) + boat(1300, 590, .3, sail=True, bob=(3, 2, 3))
    art += G(ichthys(960, 760, 1.6, "#FBF6EC"), at=T("following our great Fish") - .2, k="pop")
    for i, (x, y) in enumerate([(300, 700), (520, 860), (420, 980), (700, 720), (1300, 880), (1500, 720), (1620, 960), (200, 900), (1760, 800)]):
        art += G(sway(fish(x, y, .9, [C["ochre"], C["terra"], C["sand"]][i % 3], f=-1), 40, 10, 3, 3 + (i % 3)), at=t_fish + .2 + i * .12, walk=f"{t_fish:.2f},{t_fish + 4:.2f},-260,0", k="fade")
    art += "".join(sway(D(f"M{x},1090 q-20,-60 6,-120 q20,-50 -4,-100", "none", sw=6, stroke="#4E7A5E"), 6, 0, 4, 3.5) for x in (120, 640, 1180, 1860))
    ov = (kicker("Tertullian · On Baptism 1 · Carthage, c. AD 200", at=t) +
          quote("We, little fishes, after the example of our ΙΧΘΥΣ Jesus Christ, are born in water.", "Tertullian · On Baptism", y=270, w=1300, at=t_fish - .2, size=48) +
          pill(960, 1010, "ΙΧΘΥΣ · Jesus Christ, God’s Son, Savior", size=34, color=C["teal2"], at=T("following our great Fish") + .4))
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- our call
def w25():
    t = T("So are we called")
    art = bg(NIGHT) + dots(50, 51, y1=600) + rough_sea(700, "#2B3D55", SEA2)
    ov = f'<div style="position:absolute;left:0;right:0;top:330px;text-align:center"{A(t + .1)}><div class="title" style="font-size:100px;color:{C["cream"]}">So are we called to<br>tame the waters too?</div></div>'
    return page(svg(art), overlay=ov)

def w26():
    t, t_q, t_walk, t_sink, t_hand = T("Peter thought so"), T("Lord, if it is you"), T("And for a few steps"), T("Then he looked at"), T("And Jesus immediately reached")
    art = bg(STORM) + rain(50, 61, o=.4) + crewboat(400, 740, boat(0, 0, 1.0, bob=None) + crew(-40, -40), bob=(10, 4, 2.3))
    art += G(glow(0, -100, 220, GOLD, .5) + figure(0, 0, 1.0, **JESUS, facing=-1, prop="reach"), 1300, 760, 1.0)
    pet = figure(0, 0, .95, **PETER, pose="walk", prop="reach")
    art += G(G(pet, at=t_walk, walk=f"{t_walk:.2f},{t_walk + 2.4:.2f},-260,-10", k="fade"), 960, 760, 1.0, extra=f'data-walk="{t_sink:.2f},{t_sink + 1.4:.2f},0,-70"')
    art += rough_sea(730, SEA2, SEA)
    ov = (kicker("Matthew 14:28-31", at=t) + quote("Lord, if it is you, command me to come to you on the water.", "Matthew 14:28", y=230, w=1200, at=t_q - .2, out=t_sink - .2, size=48) +
          pill(960, 200, "He looked at the wind.", size=44, color=C["terra"], at=t_sink + .2) + pill(960, 290, "Jesus reached out his hand.", size=44, color=C["teal2"], at=t_hand + .3))
    return page(svg(art), overlay=ov)

def w27():
    t, t_eyes = T("We don't calm the sea"), T("We walk on it by")
    art = bg("#F3E2C2") + glow(1340, 600, 520, GOLD, .55) + sway(cloud(400, 170, .8), 30, 3, 0, 14) + gulls(200, 300, 3) + sea(760, SEA, amp=10, wl=260) + moon_path(1340, 800, 1060).replace("#F2E8CF", GOLD)
    art += G(glow(0, -100, 260, GOLD, .5) + figure(0, 0, 1.1, **JESUS, facing=-1, prop="reach"), 1340, 790, 1.0)
    art += fig(720, 790, 1.05, PETER, prop="reach") + D("M800,620 L1250,600", "none", sw=4, stroke=GOLD, extra='stroke-dasharray="10 12"')
    ov = label(960, 170, "Not by our own strength", at=t + .2, size=54, w=1300) + label(960, 260, "Eyes on him.", at=t_eyes + .3, size=60, w=1300, color=C["terra"])
    return page(svg(art), overlay=ov)

def w28():
    t, t_ins, t_ang, t_boat, t_asleep, t_wake, t_still = (T("Saint Augustine saw"), T("When you hear an insult"), T("When you get angry"), T("Your heart is the boat"),
                                                          T("Because Christ is asleep"), T("So wake him up"), T("Let him speak"))
    hippo = (bg("#E9DCC2") + D("M0,860 L1920,860 L1920,1080 L0,1080 Z", "#B99A6A", sw=0) + D("M1300,860 L1300,520 L1640,520 L1640,860 Z", "#6B4E36") +
             fig(1470, 860, 1.0, dict(BISHOP, sash=C["plum"], beardc="#6B6258"), prop="reach"))
    sea_heart = (bg(STORM) + G(bg("#D8E4E0") + sea(760, SEA, amp=8, wl=300), at=t_still + .4, k="fade") +
                 G(rain(40, 71, o=.5) + rough_sea(740, SEA2, SEA), out=t_still + .4, k="fade") +
                 G(heart(960, 640, 6.5, "#8C3B2E") + crewboat(960, 680, boat(0, 0, .8, bob=None) + sleeper(-30, -50, .75), bob=(8, 4, 2.4)), at=t_boat, k="pop"))
    art = G(hippo, out=t_ins - .2, k="fade") + G(sea_heart, at=t_ins - .2, k="fade")
    ov = (kicker("Augustine of Hippo · Sermon 63", at=t) + pill(960, 150, "“an insult: that’s the wind”", size=44, at=t_ins + .4, out=t_ang - .1) +
          pill(960, 150, "“anger: that’s the wave”", size=44, at=t_ang + .2, out=t_boat - .1) +
          pill(960, 150, "Your heart is the boat.", size=44, at=t_boat + .2, out=t_asleep - .1) +
          pill(960, 150, "Christ asleep in you: you’ve forgotten him.", size=44, at=t_asleep + .1, out=t_wake - .1) +
          pill(960, 150, "Wake him up. Let him speak.", size=44, at=t_wake + .1))
    return page(svg(art), overlay=ov)

def w29():
    t, t_q = T("Centuries later, a Russian monk"), T("Acquire a peaceful spirit")
    forest = bg("#C9D6DC") + D("M-20,640 Q400,560 900,610 Q1400,540 1940,620 L1940,860 L-20,860 Z", "#DCE4E6", sw=4)
    forest += "".join(fir(x, 700 + (i % 2) * 20, .5) for i, x in enumerate(range(40, 1920, 140)))
    forest += D("M0,820 L1920,820 L1920,1080 L0,1080 Z", "#F4F6F2", sw=0) + "".join(fir(x, 840 - (i % 2) * 30, .9 + (i % 3) * .15) for i, x in enumerate([120, 320, 1560, 1720, 1880]))
    forest += D("M1060,820 L1060,680 L1260,620 L1460,680 L1460,820 Z", "#8A6239") + "".join(D(f"M1060,{y} L1460,{y}", "none", sw=3, stroke="#6B4E36") for y in (720, 760, 800))
    forest += D("M1040,690 L1260,600 L1480,690", "none", sw=10, stroke="#F4F6F2") + D("M1230,820 L1230,730 L1290,730 L1290,820 Z", "#5E4128") + D("M1360,640 L1360,580 L1400,580 L1400,660", "#6B4E36", sw=4)
    forest += "".join(sway(f'<circle cx="{1380 + k * 10}" cy="{560 - k * 34}" r="{14 + k * 4}" fill="#E4E8EA" opacity="{.8 - k * .15:.2f}"/>', 14, 6, 0, 3 + k) for k in range(4))   # chimney smoke
    forest += D("M1090,740 L1150,740 L1150,790 L1090,790 Z", GOLD, sw=3)
    forest += glow(700, 700, 300, GOLD, .45) + fig(700, 900, 1.05, SERAPHIM, prop="staff") + bear(880, 910, .55, f=-1)
    forest += "".join(fig(300 + i * 110, 960, .7, CROWD[i % 6], at=t_q + 1.6 + i * .2, k="fade") for i in range(3)) + "".join(fig(1000 + i * 110, 960, .7, CROWD[(i + 3) % 6], facing=-1, at=t_q + 1.8 + i * .2, k="fade") for i in range(3))
    forest += snow()
    ov = (kicker("Seraphim of Sarov · Russia, 1759-1833", at=t) +
          quote("Acquire a peaceful spirit, and around you thousands will be saved.", "Seraphim of Sarov", y=270, w=1200, at=t_q - .2, size=52))
    return page(svg(forest), overlay=ov)

def w30():
    t, t_carry, t_steady = T("That's how we tame"), T("By carrying the one"), T("steadies the people")
    art = bg("#D8E4E0") + sea(700, SEA, amp=6, wl=320)
    art += glow(960, 760, 220, GOLD, .5) + fig(960, 960, 1.0, CROWD[1], prop="pray")
    art += "".join(G(figure(x, 900, .6, **CROWD[i % 6], facing=(1 if x < 960 else -1)), at=t_steady + i * .15, k="fade") for i, x in enumerate([300, 520, 1400, 1620]))
    art += band(840)
    art += "".join(G(f'<ellipse cx="960" cy="880" rx="{140 + i * 160}" ry="{30 + i * 30}" fill="none" stroke="{FOAM}" stroke-width="5" opacity="{.9 - i * .18:.2f}"/>', at=t_carry + .4 + i * .4, k="fade") for i in range(5))
    ov = label(960, 150, "Not by force.", at=t + .4, size=56, w=1200) + label(960, 240, "His peace in us steadies the people around us.", at=t_carry + .4, size=46, w=1500, color=C["teal2"])
    return page(svg(art), overlay=ov)

def w31():
    t, t_q = T("And the story ends"), T("and the sea was no")
    city = D("M760,560 L760,420 L1160,420 L1160,560 Z", "#F3D36B") + "".join(D(f"M{x},420 l0,-40 l30,0 l0,40", "#F3D36B", sw=3) for x in range(770, 1160, 50))
    city += "".join(D(f"M{x},560 L{x},500 Q{x + 20},476 {x + 40},500 L{x + 40},560 Z", "#FFF4D6", sw=3) for x in (800, 940, 1080)) + glow(960, 480, 360, "#FFF4D6", .8)
    art = bg("#FFF4D6") + glow(960, 300, 700, GOLD, .7) + "".join("".join([sway(cloud(x, 200 + (i % 2) * 50, .7), 30, 3, 0, 14)]) for i, x in enumerate((300, 1600)))
    art += f'<g transform="translate(0,70)">{city}</g>' + hills("#9AA866", "#B4C584", 760) + "".join(olive_tree(x, 900, 1.0) for x in (220, 1700))
    art += D("M-20,860 Q960,800 1940,860 L1940,1090 L-20,1090 Z", "#B4C584", sw=5)
    art += D("M700,1090 C820,1000 1040,960 980,880 C940,830 1000,800 960,780 C1030,800 990,840 1040,880 C1110,950 940,1010 1100,1090 Z", "#7FB2C4", sw=4)
    art += olive_tree(1170, 960, .9) + "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{C["terra"]}" stroke="{INK}" stroke-width="2.5"/>' for x, y in [(1130, 840), (1200, 820), (1160, 870)])  # tree of life with fruit
    art += gulls(1300, 300, 3) + "".join(G(f'<circle cx="{x}" cy="{y}" r="5" fill="{C["terra"]}"/><circle cx="{x + 10}" cy="{y - 6}" r="5" fill="{C["sand"]}"/>', at=t + 1 + i * .2, k="pop") for i, (x, y) in enumerate([(300, 960), (520, 990), (1500, 970), (1760, 1000)]))
    ov = kicker("Revelation 21:1-2", at=t) + quote("…and the sea was no more.", "Revelation 21:1", y=230, w=1000, at=t_q - .2, size=64)
    return page(svg(art), overlay=ov)
def w32():
    t = T("If you know someone")
    art = bg(C["teal2"]) + sea(800, SEA2, amp=10, wl=260) + glow(960, 700, 260, GOLD, .5) + boat(960, 820, .8)
    ov = (f'<div style="position:absolute;left:260px;width:1400px;top:220px;text-align:center"{A(t)}><div class="kicker" style="color:{C["ochre"]}">Share this</div>'
          f'<div class="title" style="font-size:88px;color:{C["cream"]};margin-top:24px">Know someone caught in a storm?</div>'
          f'<div class="cap" style="font-size:48px;color:{C["sand"]};margin-top:30px">Send this to them.</div></div>')
    return page(svg(art), overlay=ov)

def w33():
    t0 = T("Say it with me"); t_q1 = T("When I pass through"); t_r1 = T("Isaiah forty-three"); t_q2 = T("God is my refuge"); t_r2 = T("Psalm forty-six")
    inner = bg(DEEP) + sea(860, SEA2, amp=10, wl=260) + glow(1700, 1000, 300, GOLD, .4)
    ov = (f'<div class="kicker" style="position:absolute;left:0;right:0;top:120px;text-align:center;color:{GOLD}"{A(t0)}>Say it with me</div>' +
          f'<div style="position:absolute;left:260px;width:1400px;top:270px;text-align:center"{A(t_q1, "rise", t_q2 - .3)}><div class="cap" style="font-size:64px;color:{C["cream"]}">“When I pass through the waters, you will be with me; and through the rivers, they shall not overwhelm me.”</div>'
          f'<div class="ref" style="color:{C["sand"]};margin-top:30px"{A(t_r1, "fade")}>Isaiah 43:2</div></div>' +
          f'<div style="position:absolute;left:260px;width:1400px;top:270px;text-align:center"{A(t_q2, "rise")}><div class="cap" style="font-size:62px;color:{C["cream"]}">“God is my refuge and strength, a very present help in trouble. Therefore I will not fear, though its waters roar and foam.”</div>'
          f'<div class="ref" style="color:{C["sand"]};margin-top:30px"{A(t_r2, "fade")}>Psalm 46:1-3</div></div>')
    return page(svg(inner), overlay=ov)

TITLE_AT = q(E("the water obeys him") + .3)
SCENES = [
    ("w01", 0.0, w01), ("title", TITLE_AT, title), ("w02", max(T("It starts on the"), TITLE_AT + 2.4), w02), ("w03", T("In Hebrew, the deep"), w03),
    ("w04", T("But look what's already"), w04), ("w05", T("The Hebrew word is"), w05), ("w06", T("Then he speaks"), w06), ("w07", T("Centuries later, God answers"), w07),
    ("w08", T("Job himself had said"), w08), ("w09", T("The sea keeps showing"), w09), ("w10", T("A psalm looks back"), w10), ("w11", T("Forty years later"), w11), ("w11b", T("Notice the name of that"), w11b),
    ("w12", T("Then there's Jonah"), w12), ("w13", T("Now jump ahead"), w13), ("w14", T("He stands up, rebukes"), w14), ("w15", T("In Greek, \"be still\" is"), w15),
    ("w16", T("And the wind stops"), w16), ("w17", T("They get their answer"), w17), ("w18", T("That's the language of Job"), w18), ("w19", T("When they cry out"), w19),
    ("w20", T("But maybe the most beautiful"), w20), ("w21", T("Do you see it"), w21), ("w22", T("On January sixth"), w22), ("w23", T("Cyril of Jerusalem taught"), w23),
    ("w24", T("And around the year two hundred"), w24), ("w25", T("So are we called"), w25), ("w26", T("Peter thought so"), w26), ("w27", T("We don't calm the sea"), w27),
    ("w28", T("Saint Augustine saw"), w28), ("w29", T("Centuries later, a Russian monk"), w29), ("w30", T("That's how we tame"), w30), ("w31", T("And the story ends"), w31),
    ("w32", T("If you know someone"), w32), ("w33", T("Say it with me"), w33),
]
SCENES = [(n, 0.0 if n == "w01" else (q(t) if n == "title" else q(max(0, t - .35))), f) for n, t, f in SCENES]
TAG_AT = json.load(open(os.path.join(os.environ["PROJ"], "timeline.json")))["tag_at"]
