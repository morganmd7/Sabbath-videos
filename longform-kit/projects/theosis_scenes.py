from lbase import *
from timing import T, E, END
import json, os

q = lambda t: round(t * 24) / 24
C = P
NIGHT = "#2E3A4F"
GOLD = "#F3D36B"

JESUS = dict(robe=C["cream"], head="jesus")
PETER = dict(robe=C["ochre"], sash=C["teal2"], head="cloth", headc=C["cream"], beardc="#2E2018")
CROWD = [dict(robe=c, head=h, headc=C["cream"], **({"beardc": b} if b else {})) for c, h, b in
         [(C["terra"], "cloth", "#4A3426"), (C["olive"], "veil", None), (C["stone2"], "cloth", "#2E2018"), (C["plum"], "veil", None), (C["ochre"], "cloth", "#6B4E36"), (C["teal2"], "cloth", "#8A8074")]]
BISHOP = dict(robe=C["cream"], sash=C["terra"], head="cloth", headc=C["cream"], beardc="#B8B2A6")
ADAM = dict(robe="#9AA866", head="bare")
EVE = dict(robe="#8C9B60", head="veil", headc="#6B4E36")

def fig(x, y, s, cast, at=None, out=None, walk=None, k="rise", **kw):
    d = dict(cast); d.update(kw)
    return G(figure(0, 0, 1, **d), x, y, s, at=at, k=k, out=out, walk=walk)

def colonnade(y=860, c=None):
    g = bg(c or "#EDE3CF") + D(f"M0,{y} L1920,{y} L1920,1080 L0,1080 Z", "#D9C9A6", sw=0) + D(f"M0,{y + 40} L1920,{y + 40}", "none", sw=3, stroke=C["stone2"])
    for x in range(120, 1920, 280):
        g += D(f"M{x - 34},{y} L{x - 34},170 L{x + 34},170 L{x + 34},{y} Z", C["cream"], sw=5)
        g += D(f"M{x - 14},180 L{x - 14},{y - 10} M{x + 14},180 L{x + 14},{y - 10}", "none", sw=2, stroke=C["stone"])
        g += D(f"M{x - 54},170 L{x + 54},170 L{x + 54},140 L{x - 54},140 Z", C["stone"], sw=5) + D(f"M{x - 50},{y} L{x + 50},{y} L{x + 50},{y - 20} L{x - 50},{y - 20} Z", C["stone"], sw=4)
    return g + D("M0,140 L1920,140", "none", sw=6) + D("M0,110 L1920,110 L1920,140 L0,140 Z", C["sand"], sw=0)

def glow(x, y, r, c=GOLD, o=.55):
    return (f'<defs><radialGradient id="gl{x}{y}"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#gl{x}{y})"/>')

def study_bg():
    """a writer's room: plastered wall, a shelf of scrolls, a small window"""
    g = bg("#E8D9BC") + D("M0,900 L1920,900 L1920,1080 L0,1080 Z", "#B08A5E", sw=0) + D("M0,900 L1920,900", "none", sw=5)
    g += "".join(D(f"M{x},900 l60,180", "none", sw=2, stroke="#8A6A44") for x in range(40, 1920, 160))
    g += D("M1240,330 L1720,330 L1720,350 L1240,350 Z M1240,520 L1720,520 L1720,540 L1240,540 Z", "#7A5536", sw=4)
    for row, y in enumerate((330, 520)):
        for i, x in enumerate(range(1270, 1700, 62)):
            g += f'<ellipse cx="{x}" cy="{y - 26}" rx="{24 + (i % 2) * 4}" ry="26" fill="{["#EADFC6", "#DCC9A2", "#E8D5B0"][(i + row) % 3]}" stroke="{INK}" stroke-width="3.5"/>'
            g += f'<circle cx="{x}" cy="{y - 26}" r="7" fill="none" stroke="{C["stone2"]}" stroke-width="2.5"/>'
    g += D("M300,200 Q380,120 460,200 L460,420 L300,420 Z", "#BFDCD8", sw=5) + D("M380,150 L380,420 M300,300 L460,300", "none", sw=3)
    return g

def rome_bg():
    """Peter, traditionally in Rome near the end of his life (2 Peter 1:14): a plain room at night, stone arch onto the city"""
    g = bg("#C9B48F") + D("M0,900 L1920,900 L1920,1080 L0,1080 Z", "#8E8676", sw=0) + D("M0,900 L1920,900", "none", sw=5)
    g += "".join(D(f"M{x},900 L{x - 40},1080", "none", sw=3, stroke="#6E675A") for x in range(120, 1920, 220))       # stone flags
    g += D("M0,990 L1920,990", "none", sw=3, stroke="#6E675A")
    # arched window: night sky, moon, Roman arches and rooftops
    w0 = len(g)
    g += D("M1220,560 L1220,260 Q1460,60 1700,260 L1700,560 Z", "#2E3A52", sw=6)
    g += '<clipPath id="rw"><path d="M1220,560 L1220,260 Q1460,60 1700,260 L1700,560 Z"/></clipPath><g clip-path="url(#rw)">'
    g += dots(30, 11, 1220, 1700, 140, 400, 2.5, "#F2E8CF") + f'<circle cx="1590" cy="250" r="34" fill="#F2E8CF" stroke="{INK}" stroke-width="3"/>'
    g += D("M1200,560 L1200,470 L1700,470 L1720,560 Z", "#5A5E6E", sw=4)
    g += "".join(D(f"M{x},470 L{x},410 Q{x + 30},380 {x + 60},410 L{x + 60},470", "#2E3A52", sw=4) for x in range(1230, 1700, 90))   # aqueduct arches
    g += D("M1200,410 L1720,410 L1720,392 L1200,392 Z", "#6A6E7E", sw=4)
    g += D("M1240,560 L1240,500 L1330,470 L1420,500 L1420,560 Z M1500,560 L1500,510 L1600,480 L1700,510 L1700,560 Z", "#4A4E5C", sw=4)
    g += '</g>' + D("M1200,560 L1720,560 L1720,590 L1200,590 Z", "#B8A27C", sw=5)
    g = g[:w0] + '<g transform="translate(40,270)">' + g[w0:] + '</g><g transform="translate(-60,300)">'
    # a fisherman's net hung on a peg, a water jar, a cloak on a hook
    g += D("M300,220 L320,200", "none", sw=8) + D("M310,210 Q230,330 250,520 M310,210 Q390,330 370,520 M250,520 Q310,560 370,520", "none", sw=4, stroke="#6B4E36")
    g += "".join(D(f"M{250 + i * 24},{300 + (i % 2) * 6} L{262 + i * 24},520", "none", sw=2.5, stroke="#6B4E36") for i in range(5))
    g += "".join(D(f"M260,{y} Q310,{y + 14} 362,{y}", "none", sw=2.5, stroke="#6B4E36") for y in range(300, 520, 44))
    g += '</g>' + jar(140, 900, 1.1, "#B5774A") + jar(220, 900, .8, "#9A6A44")
    return g + glow(1080, 760, 520, "#F0A040", .28)

def lyon_bg():
    """Irenaeus, bishop of Lugdunum in Gaul: timber-framed wall, window onto green hills and the river"""
    g = bg("#EFE4CC") + D("M0,900 L1920,900 L1920,1080 L0,1080 Z", "#A07A50", sw=0) + D("M0,900 L1920,900", "none", sw=5)
    g += "".join(D(f"M0,{y} L1920,{y}", "none", sw=2, stroke="#86643E") for y in (940, 990, 1040))                 # floorboards
    beam = "#6B4E36"
    g += D("M0,470 L1920,470 L1920,500 L0,500 Z", beam, sw=4)
    for x in (80, 640, 1160, 1800):
        g += D(f"M{x},0 L{x + 34},0 L{x + 34},900 L{x},900 Z", beam, sw=4)
    g += D("M114,860 L640,520 L640,560 L114,900 Z", beam, sw=4)                                   # diagonal brace
    w0 = len(g)
    # window: green Gaulish hills, the river, a cool sky
    g += D("M1260,260 L1700,260 L1700,560 L1260,560 Z", "#CFE2EA", sw=6)
    g += '<clipPath id="lw"><path d="M1260,260 L1700,260 L1700,560 L1260,560 Z"/></clipPath><g clip-path="url(#lw)">'
    g += cloud(1380, 320, .5) + D("M1240,560 L1240,420 Q1380,360 1500,420 Q1620,380 1720,410 L1720,560 Z", "#7E9A5E", sw=4)
    g += D("M1240,560 L1240,470 Q1420,440 1560,480 Q1650,470 1720,470 L1720,560 Z", "#93AE6A", sw=4)
    g += D("M1240,540 Q1460,500 1720,520 L1720,560 L1240,560 Z", "#7FB2C4", sw=4)                # the Rhône
    g += "".join(f'<ellipse cx="{x}" cy="{y}" rx="16" ry="22" fill="#5F7A44" stroke="{INK}" stroke-width="3"/>' for x, y in [(1300, 430), (1330, 440), (1620, 415), (1650, 420)])
    g += '</g>' + D("M1480,260 L1480,560 M1260,410 L1700,410", "none", sw=5, stroke=beam) + D("M1240,560 L1720,560 L1720,586 L1240,586 Z", beam, sw=5)
    g = g[:w0] + '<g transform="translate(-40,280)">' + g[w0:] + '</g>'
    # a wooden chest with bound codices, a small bishop's cross on the wall
    g += D("M150,900 L150,780 L430,780 L430,900 Z", "#7A5536", sw=5) + D("M150,820 L430,820", "none", sw=4)
    g += "".join(D(f"M{x},780 L{x},720 L{x + 60},720 L{x + 60},780 Z", c, sw=4) for x, c in [(180, "#8C3B2E"), (250, "#4E6A7A"), (320, "#7A6A3A")])
    g += D("M360,560 L360,660 M326,594 L394,594", "none", sw=10, stroke=beam)
    return g

def alexandria_bg():
    """Athanasius, bishop of Alexandria: sunlit whitewashed room, scroll pigeonholes, a view of the harbour and the Pharos"""
    g = bg("#F3EBDA") + D("M0,900 L1920,900 L1920,1080 L0,1080 Z", "#D9C29A", sw=0) + D("M0,900 L1920,900", "none", sw=5)
    for i, x in enumerate(range(0, 1920, 120)):                                                    # tiled floor
        g += D(f"M{x},900 L{x + 120},900 L{x + 140},990 L{x + 20},990 Z", ["#D9C29A", "#C9A97A"][i % 2], sw=2.5)
        g += D(f"M{x + 20},990 L{x + 140},990 L{x + 165},1080 L{x + 45},1080 Z", ["#C9A97A", "#D9C29A"][i % 2], sw=2.5)
    g += D("M0,470 L1920,470 L1920,496 L0,496 Z", "#3E7C8C", sw=0)                                 # painted band
    w0 = len(g)
    # wide opening between columns onto the sea
    g += D("M1160,240 L1760,240 L1760,620 L1160,620 Z", "#BFE0EE", sw=6)
    g += '<clipPath id="aw"><path d="M1160,240 L1760,240 L1760,620 L1160,620 Z"/></clipPath><g clip-path="url(#aw)">'
    g += D("M1140,500 L1780,500 L1780,640 L1140,640 Z", "#4F9DB8", sw=4)
    g += "".join(D(f"M{x},{y} q14,-8 28,0", "none", sw=2.5, stroke="#EAF4F7") for x, y in [(1200, 540), (1300, 580), (1450, 530), (1560, 590), (1680, 550)])
    g += D("M1560,500 L1560,470 L1700,470 L1700,500 Z", "#E8DCC0", sw=4)                           # Pharos island and lighthouse
    g += D("M1600,470 L1608,370 L1652,370 L1660,470 Z M1612,370 L1618,320 L1642,320 L1648,370 Z", "#F2EAD6", sw=4)
    g += f'<circle cx="1630" cy="306" r="14" fill="#F0A040" stroke="{INK}" stroke-width="3"/>'
    g += D("M1240,520 L1300,520 L1290,540 L1250,540 Z M1270,520 L1270,470 L1300,510", "#F2EAD6", sw=3)   # a sail
    g += '</g>'
    g = g[:w0] + '<g transform="translate(0,280)">' + g[w0:] + '</g>'
    for x in (1130, 1760):
        g += D(f"M{x},510 L{x + 40},510 L{x + 40},900 L{x},900 Z", "#F7F1E4", sw=5) + D(f"M{x - 10},500 L{x + 50},500 L{x + 50},520 L{x - 10},520 Z", "#F7F1E4", sw=4)
    g += palm(1060, 900, .9)
    # pigeonholes of scrolls (Alexandria's book trade)
    g += '<g transform="translate(0,170)">' + D("M120,300 L520,300 L520,720 L120,720 Z", "#9A7048", sw=5)
    for r in range(3):
        for c in range(4):
            x0, y0 = 130 + c * 98, 310 + r * 136
            g += D(f"M{x0},{y0} l88,0 l0,126 l-88,0 Z", "#5E4128", sw=3)
            g += "".join(f'<circle cx="{x0 + 26 + k * 36}" cy="{y0 + 90 - (k % 2) * 30}" r="17" fill="#EFE3C4" stroke="{INK}" stroke-width="3"/>' for k in range(2))
    return g + '</g>' + glow(1460, 700, 520, GOLD, .25)

def desk_scene(x, cast):
    """seated at an old wooden writing desk, quill on the scroll, by lamplight"""
    fx = x - 230; sc = 1.15
    hx, hy = fx + 78 * sc, 900 - 78 * sc                                     # writing hand
    g = D(f"M{fx - 70},900 L{fx - 70},852 L{fx + 30},852 L{fx + 30},900", "#7A5536", sw=5)        # low bench behind the robe
    g += figure(fx, 900, sc, pose="sit", prop="reach", **cast)
    L, R = hx - 50, hx + 300; yl, yr = hy + 22, hy - 6                       # slanted desk top just under the hand
    g += D(f"M{L + 20},900 L{L + 30},{yl + 20} M{R - 20},900 L{R - 30},{yr + 20} M{L + 26},860 L{R - 24},860", "none", sw=12, stroke="#6B4E36")
    g += D(f"M{L},{yl} L{R},{yr} L{R + 4},{yr + 22} L{L + 4},{yl + 22} Z", "#8A6239", sw=5)
    g += D(f"M{L + 30},{yl - 2} l90,-7 M{L + 170},{yl - 14} l90,-7", "none", sw=2.5, stroke="#5E4128", extra='transform="translate(0,14)"')
    g += D(f"M{hx - 30},{hy + 14} L{hx + 130},{hy + 2} L{hx + 132},{hy + 16} L{hx - 28},{hy + 28} Z", C["cream"], sw=3)              # scroll
    g += D(f"M{hx - 40},{hy + 8} a9,13 0 1,0 0,26 M{hx + 140},{hy - 2} a9,13 0 1,1 0,26", "none", sw=4)
    g += "".join(D(f"M{hx + 30 + i * 32},{hy + 12 - i * 2.4} l20,-1.6", "none", sw=2.5, stroke=C["stone2"]) for i in range(3))   # writing
    nib = (hx + 16, hy + 14)                                                  # quill: nib on the page, feather up and back
    g += D(f"M{nib[0]},{nib[1]} L{hx - 30},{hy - 74}", "none", sw=3)
    g += D(f"M{hx - 18},{hy - 52} Q{hx - 64},{hy - 96} {hx - 50},{hy - 128} Q{hx - 22},{hy - 92} {hx - 18},{hy - 52} Z", C["cream"], sw=3)
    g += D(f"M{hx + 150},{hy + 2} L{hx + 150},{hy - 20} Q{hx + 168},{hy - 34} {hx + 186},{hy - 20} L{hx + 186},{hy} Z", "#3A3A44", sw=4)    # ink pot
    g += D(f"M{R - 70},{yr - 2} Q{R - 40},{yr - 24} {R},{yr - 8} L{R - 10},{yr} Z", C["ochre"], sw=4)                                     # oil lamp
    g += D(f"M{R - 40},{yr - 20} Q{R - 50},{yr - 46} {R - 36},{yr - 62} Q{R - 28},{yr - 42} {R - 40},{yr - 20} Z", "#F0A040", sw=3)
    g += glow(int(R - 38), int(yr - 50), 180, "#F0A040", .35)
    return g

def tree(x, y, s=1.0, fruit=True):
    g = D("M-20,0 Q-10,-120 -30,-220 M20,0 Q10,-120 30,-220 M0,-160 Q40,-200 90,-210", "#6B4E36", sw=14)
    g += "".join(f'<ellipse cx="{dx}" cy="{dy}" rx="{rx}" ry="{ry}" fill="{c}" stroke="{INK}" stroke-width="4"/>' for dx, dy, rx, ry, c in
                 [(-90, -250, 110, 70, "#7E8F55"), (80, -270, 120, 76, "#8C9B60"), (0, -330, 130, 80, "#7E8F55")])
    if fruit: g += "".join(f'<circle cx="{dx}" cy="{dy}" r="14" fill="{C["terra"]}" stroke="{INK}" stroke-width="3"/>' for dx, dy in [(-110, -240), (60, -250), (10, -320), (120, -290)])
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def serpent(x, y, s=1.0):
    return f'<g transform="translate({x},{y}) scale({s})">' + D("M0,0 C30,-40 -30,-80 0,-120 C30,-160 -20,-200 20,-230", "none", sw=18, stroke=C["olive"]) + f'<circle cx="24" cy="-234" r="6" fill="{INK}"/></g>'

def cross(x, y, s=1.0, c=None):
    return f'<g transform="translate({x},{y}) scale({s})">' + D("M-14,0 L-14,-260 L14,-260 L14,0 Z M-80,-200 L80,-200 L80,-172 L-80,-172 Z", c or "#6B4E36") + "</g>"

def manger(x, y, s=1.0):
    g = (D("M-130,-30 L-110,40 M130,-30 L110,40 M-120,40 L-90,-30 M120,40 L90,-30", "none", sw=10, stroke=C["terra"]) +
         D("M-140,-110 L140,-110 L110,-30 L-110,-30 Z", C["terra"]) +
         D("M-134,-108 l20,-26 l16,24 l18,-30 l14,30 l22,-24 l12,26 l20,-28 l16,28 l22,-24 l12,26 l22,-26 l18,26 Z", "#E3C26A", sw=3) +
         D("M-70,-132 Q-70,-176 0,-172 Q70,-176 70,-132 Q0,-120 -70,-132 Z", C["cream"]) +
         D("M38,-160 a28,26 0 1,0 56,0 a28,26 0 1,0 -56,0", "#C98F6B") + D("M40,-168 Q66,-196 94,-166", C["cream"], sw=4) +
         f'<path d="M58,-156 q4,4 8,0 M74,-156 q4,4 8,0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

# ---------------------------------------------------------------- cold open
def t01():
    t, t_q, t_scr, t_mean = T("Once, standing in"), T("You are gods", 0), T("He was quoting"), T("So what did he mean")
    art = colonnade() + "".join(fig(1120 + i * 130, 940, .85, CROWD[i], facing=-1) for i in range(5)) + fig(700, 940, 1.15, JESUS, prop="reach")
    ov = (bubble(560, 260, "“You are gods.”", w=440, at=t_q, size=50) + kicker("John 10", y=190, at=t) +
          pill(1380, 300, "He was quoting Scripture.", size=44, at=t_scr + .2) + pill(1380, 390, "So what did he mean?", size=44, color=C["terra"], at=t_mean))
    return page(svg(art), overlay=ov, cam_keys=f"0,860,560,1.1;{t_scr:.2f},960,540,1")

def title():
    art = bg(NIGHT) + dots(80, 7, y1=1080) + glow(960, 640, 520, GOLD, .45) + D("M760,860 L960,600 L1160,860 Z", "none", sw=0)
    ov = (f'<div style="position:absolute;left:0;right:0;top:190px;text-align:center"><div class="title" style="font-size:190px;color:{C["cream"]}">Theosis</div>'
          f'<div class="kicker" style="color:{GOLD};margin-top:24px">“You are gods” · John 10 · 2 Peter 1:4</div></div>')
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- John 10 and Psalm 82
def t02():
    t, t_st, t_q = T("It's winter in Jerusalem"), T("The crowd picks up"), T("Because you, being a man")
    art = (colonnade(c="#DCE6E6") + dots(50, 3, y1=860, r=4, c="#FFFFFF") +
           "".join(fig(1000 + i * 140, 940, .9, CROWD[i], facing=-1, prop="reach") for i in range(6)) +
           "".join(G(f'<ellipse cx="{1080 + i * 140}" cy="{820 - (i % 2) * 20}" rx="16" ry="12" fill="{C["stone"]}" stroke="{INK}" stroke-width="3"/>', at=t_st + .4 + i * .1, k="pop") for i in range(6)) +
           fig(560, 940, 1.15, JESUS))
    ov = (kicker("John 10:22-33 · Feast of Dedication", y=190, at=t) + label(560, 260, "Winter in Jerusalem", at=t + .3, size=44, w=700, out=t_q - .2) +
          quote("Because you, being a man, make yourself God.", "John 10:33", y=330, w=1100, at=t_q - .2, size=52))
    return page(svg(art), overlay=ov)

def t03():
    t = T("And Jesus answers")
    art = colonnade() + fig(760, 940, 1.2, JESUS, prop="reach") + "".join(fig(1240 + i * 140, 940, .85, CROWD[i], facing=-1) for i in range(4))
    return page(svg(art), overlay=quote("Is it not written in your Law, ‘I said, you are gods’?", "John 10:34", y=320, w=1200, at=t + .3, size=56))

def t04():
    t, t_q = T("He's quoting Psalm"), T("You are gods, sons")
    ring = "".join(figure(960 + 520 * __import__("math").cos(a), 900 - 60 * __import__("math").sin(a) * 0, .7, **CROWD[i % 6]) for i, a in enumerate([3.0, 2.5, 0.64, 0.14]))
    art = bg(NIGHT) + dots(90, 9, y1=1080) + glow(960, 560, 380, GOLD, .7) + ring
    ov = (kicker("Psalm 82 · the divine council", at=t) +
          quote("I said, ‘You are gods, sons of the Most High, all of you; nevertheless, like men you shall die.’", "Psalm 82:6-7", y=320, w=1300, at=t_q - .3, size=46))
    return page(svg(art), overlay=ov)

def t05():
    t, t_more = T("His point is simple"), T("how much more")
    inner = bg() + G(card_box(160, 300, 720, 460), at=t + .2, k="pop") + G(card_box(1040, 300, 720, 460, "#FFF4D6"), at=t_more, k="pop")
    inner += G(fig(520, 690, .9, CROWD[0]), at=t + .3) + G(fig(1400, 700, 1.0, JESUS) + glow(1400, 540, 220, GOLD, .5), at=t_more + .2)
    ov = (label(520, 330, "Received the word of God", at=t + .4, size=36, w=660) + label(520, 780, "called “gods”", at=t + 1.4, size=40, w=600, color=C["terra"]) +
          label(1400, 330, "Sent by the Father", at=t_more + .2, size=36, w=660) + label(1400, 780, "how much more?", at=t_more + .6, size=40, w=600, color=C["terra"]) +
          kicker("John 10:35-36", at=t))
    return page(svg(inner), overlay=ov)

# ---------------------------------------------------------------- Peter
def t06():
    t, t_q = T("But the apostle Peter"), T("so that through them")
    art = rome_bg() + desk_scene(860, PETER)
    ov = kicker("2 Peter 1:3-4", at=t) + quote("…so that through them you may become partakers of the divine nature.", "2 Peter 1:4", y=280, w=1300, at=t_q - .3, size=52)
    return page(svg(art), overlay=ov)

def t07():
    t, t_sh = T("In Greek, that's"), T("Sharers in the divine")
    art = bg() + glow(960, 860, 300, GOLD, .5) + "".join(G(fig(760 + i * 200, 1000, .8, c), at=t_sh + i * .2, k="pop") for i, c in enumerate([CROWD[1], CROWD[0], CROWD[3]]))
    ov = wordcard("Partakers of the divine nature", "κοινωνοὶ θείας φύσεως", "koinōnoi theias physeōs", "Greek · 2 Peter 1:4", y=380, w=1300, at=t + .2)
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- the early saints
def t08():
    t, t_q = T("The early church took"), T("that he might bring us")
    art = lyon_bg() + desk_scene(860, BISHOP)
    ov = (kicker("Irenaeus of Lyon · c. AD 180", at=t) +
          quote("…became what we are, that He might bring us to be even what He is Himself.", "Irenaeus · Against Heresies, Book 5", y=280, w=1300, at=T("Irenaeus of Lyon wrote") + .4, size=48))
    return page(svg(art), overlay=ov)

def t09():
    t, t_q, t_gr = T("About a century and"), T("He was made man"), T("The Greek word is")
    art = alexandria_bg() + desk_scene(860, dict(BISHOP, sash=C["teal2"], beardc="#E0DACE"))
    ov = (kicker("Athanasius of Alexandria · On the Incarnation 54", at=t) +
          quote("He was made man that we might be made God.", "Athanasius · c. AD 335", y=280, w=1200, at=t_q - .3, out=t_gr - .2, size=58) +
          wordcard("Made God", "θεοποιηθῶμεν", "theopoiēthōmen · theosis", "Greek · Athanasius, On the Incarnation 54.3", y=330, w=1100, at=t_gr))
    return page(svg(art), overlay=ov)

def t10():
    t, t_one, t_clear = T("Now, here's what"), T("There is one God"), T("The early church was clear")
    inner = bg()
    inner += G(f'<circle cx="620" cy="560" r="230" fill="#FFF4D6" stroke="{INK}" stroke-width="5"/>' + glow(620, 560, 220, GOLD, .6), at=t_one, k="pop")
    inner += G(f'<circle cx="1300" cy="560" r="170" fill="{C["cream"]}" stroke="{INK}" stroke-width="5"/>' + figure(1300, 680, .8, **CROWD[1]), at=t_one + .6, k="pop")
    inner += G(D("M880,560 L1110,560", "none", sw=8, stroke=C["terra"], extra='stroke-dasharray="14 12"'), at=t_one + 1.0, k="fade")
    ov = (label(960, 160, "Never God by nature", at=t + .3, size=64, w=1300, color=C["terra"]) +
          label(620, 820, "The one God", at=t_one + .2, size=44, w=500) + label(1300, 760, "his creature, forever", at=t_one + .8, size=40, w=500))
    return page(svg(inner), overlay=ov)

def t11():
    t, t_glow, t_iron = T("Think of iron"), T("it glows"), T("But it's still iron")
    fire = "".join(D(f"M{x},900 Q{x - 40},{780 - (i % 3) * 30} {x},{700 - (i % 2) * 40} Q{x + 40},{780 - (i % 3) * 30} {x},900 Z", c, sw=3) for i, (x, c) in enumerate([(780, "#E07A3A"), (880, "#F0A040"), (980, "#E07A3A"), (1080, "#F0A040"), (1160, "#E07A3A")]))
    coals = D("M700,900 L1240,900 L1220,960 L720,960 Z", "#5B4A3E")
    bar_cold = D("M560,800 L1300,780 L1300,820 L560,840 Z", "#7E8F9E")
    bar_hot = G(D("M560,800 L1300,780 L1300,820 L560,840 Z", "#F08A3A") + glow(1000, 800, 260, "#F0A040", .6), at=t_glow, k="fade")
    art = bg(C["paper2"]) + glow(970, 820, 420, "#F0A040", .35) + coals + fire + bar_cold + bar_hot
    ov = (label(960, 200, "Iron in the fire", at=t + .2, size=64, w=1000) + label(960, 280, "glows with the fire’s heat and light", at=t_glow + .3, size=40, w=1200) +
          label(960, 350, "but it’s still iron", at=t_iron + .2, size=44, w=1200, color=C["terra"]) +
          label(960, 1000, "Filled with God’s life, not replacing him", at=T("Theosis means being") + .2, size=40, w=1400, color=C["teal2"]))
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- C. S. Lewis
def t12():
    t, t_ser = T("And it changes how"), T("In nineteen forty-one")
    church = (bg("#E9DCC2") + D("M700,140 Q960,-40 1220,140 L1220,620 L700,620 Z", "#BFDCD8", sw=6) + D("M960,40 L960,620 M700,330 L1220,330", "none", sw=4) +
              D("M0,860 L1920,860 L1920,1080 L0,1080 Z", "#8A6D45", sw=0) + D("M820,860 L820,700 L1100,700 L1100,860 Z", "#6B4E36") +
              figure(960, 700, .9, robe="#3A3A44", head="bare", skin="#E8C4A8") +
              "".join(D(f"M{x},1080 L{x},960 L{x + 260},960 L{x + 260},1080", "#7A5536", sw=4) for x in (80, 420, 1240, 1580)))
    ov = (kicker("C. S. Lewis · “The Weight of Glory” · Oxford, 1941", at=t_ser) + label(960, 200, "It changes how you see everyone", at=t + .2, size=52, w=1400, out=t_ser - .2))
    return page(svg(church), overlay=ov)

def t13():
    t, t_glory, t_terr = T("He said the dullest"), T("tempted to worship"), T("Or, he warned")
    town = bg(C["sky"]) + D("M0,760 L1920,760 L1920,1080 L0,1080 Z", "#D9C9A6", sw=0) + "".join(house(x, 760, s, c) for x, s, c in [(160, 1.1, C["sand"]), (420, .9, C["stone"]), (1500, 1.0, C["sand"]), (1780, 1.1, C["stone"])])
    people = "".join(fig(300 + i * 190, 980, .85, CROWD[i % 6], facing=(1 if i % 2 else -1)) for i in range(8) if i != 4)
    one = G(glow(1060, 820, 260, GOLD, .75), at=t_glory - .4, k="fade") + fig(1060, 980, .85, CROWD[3])
    dark = G(f'<rect width="1920" height="1080" fill="{NIGHT}" opacity=".25"/>', at=t_terr, k="fade", out=t_terr + 2.6)
    ov = label(960, 140, "the dullest, most uninteresting person…", at=t + .2, size=48, w=1500)
    return page(svg(town + people + one + dark), overlay=ov)

def t14():
    t, t_img = T("There are no ordinary"), T("Every person you meet")
    art = bg(NIGHT) + dots(80, 12, y1=1080) + "".join(G(glow(400 + i * 280, 780, 170, GOLD, .5) + figure(400 + i * 280, 960, .85, **CROWD[i]), at=t_img + i * .2, k="fade") for i in range(5))
    ov = (f'<div style="position:absolute;left:0;right:0;top:200px;text-align:center"{A(t + .1)}><div class="title" style="font-size:110px;color:{C["cream"]}">“There are no ordinary people.”</div>'
          f'<div class="ref" style="color:{C["sand"]};margin-top:24px">C. S. Lewis · The Weight of Glory</div></div>' +
          label(960, 470, "Made in God’s image. Invited to share his life.", at=t_img + .4, size=44, w=1500, color=GOLD))
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- becoming like the Son
def t15():
    t, t_son = T("So how does it"), T("By becoming like")
    art = bg(C["sky"]) + glow(960, 0, 700, GOLD, .7) + hills(h=820) + fig(960, 1000, 1.3, JESUS, prop="pray")
    ov = label(960, 220, "So how does it happen?", at=t + .1, size=56, w=1300) + label(960, 310, "By becoming like the Son.", at=t_son + .2, size=64, w=1300, color=C["terra"])
    return page(svg(art), overlay=ov)

def t16():
    t, t_q = T("In John chapter five"), T("The Son can do")
    art = bg(C["paper2"]) + glow(960, 0, 600, GOLD, .6) + fig(960, 1000, 1.2, JESUS, prop="reach")
    ov = quote("The Son can do nothing of his own accord, but only what he sees the Father doing.", "John 5:19", y=340, w=1300, at=t_q - .3, size=50)
    return page(svg(art), overlay=ov)

def t17():
    t, t_q, t_beh = T("And John writes"), T("We know that when"), T("We become what")
    art = bg() + glow(960, 840, 360, GOLD, .5) + fig(960, 1020, 1.0, CROWD[1])
    ov = (quote("We know that when he appears we shall be like him, because we shall see him as he is.", "1 John 3:2", y=320, w=1300, at=t_q - .3, size=48) +
          label(960, 620, "We become what we behold.", at=t_beh + .1, size=52, w=1200, color=C["terra"]))
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- grasping vs emptying
def t18():
    t = T("But look where that")
    art = bg("#E9C99A") + D("M0,760 L1920,760 L1920,1080 L0,1080 Z", C["sand"], sw=0) + D("M200,1080 Q700,880 1100,800 Q1300,760 1440,560", "none", sw=10, stroke=C["dune"]) + \
          D("M1300,760 Q1440,520 1600,760 Z", C["dune"]) + cross(1440, 560, .9) + fig(420, 1000, 1.0, JESUS, pose="walk", walk=f"{t:.2f},{t + 3:.2f},-200,0")
    return page(svg(art), overlay=label(960, 180, "Look where that path led.", at=t + .2, size=56, w=1300))

def t19():
    t, t_q, t_took = T("In the garden"), T("You will be like God"), T("And they reached out")
    art = (bg(C["sky"]) + hills("#7E8F55", "#9AA866", 780) + tree(960, 920, 1.3) + serpent(1180, 900, .9) +
           fig(720, 1000, 1.0, ADAM, prop="reach", facing=1) + fig(1300, 1000, .95, EVE, prop="reach", facing=-1))
    ov = (kicker("Genesis 3:5", at=t) + quote("You will be like God.", "Genesis 3:5 · the serpent", y=170, w=900, at=t_q - .2, size=54) +
          pill(960, 1030, "They grabbed for it.", size=40, color=C["terra"], at=t_took + .3))
    return page(svg(art), overlay=ov)

def t20():
    t, t_q1, t_q2 = T("The Son did the"), T("did not count equality"), T("humbled himself by")
    steps = "".join(D(f"M{300 + i * 160},{240 + i * 110} L{460 + i * 160},{240 + i * 110} L{460 + i * 160},{350 + i * 110}", "none", sw=5, stroke=C["stone2"]) for i in range(6))
    art = (bg(C["paper2"]) + glow(300, 200, 260, GOLD, .7) + steps + G(cross(1420, 960, .9), at=t_q2 + 1.0, k="pop") +
           fig(380, 240, .6, JESUS, at=t, out=t_q2 - .2) + fig(900, 680, .75, JESUS, at=t_q2 - .3, k="fade"))
    ov = (kicker("Philippians 2:5-8", at=t) +
          quote("…did not count equality with God a thing to be grasped, but emptied himself…", "Philippians 2:6-7", x=1240, y=300, w=1000, at=t_q1 - .3, out=t_q2 - .3, size=44) +
          quote("…he humbled himself by becoming obedient to the point of death, even death on a cross.", "Philippians 2:8", x=1240, y=300, w=1000, at=t_q2 - .2, size=44))
    return page(svg(art), overlay=ov)

def t21():
    t, t_son = T("Adam grabbed at"), T("The Son came down")
    inner = bg()
    inner += G(card_box(160, 220, 720, 640) + figure(520, 760, 1.0, **ADAM, prop="reach") + D("M700,700 L700,360", "none", sw=10, stroke=C["terra"]) + D("M670,400 L700,340 L730,400", "none", sw=10, stroke=C["terra"]), at=t, k="pop")
    inner += G(card_box(1040, 220, 720, 640, "#FFF4D6") + glow(1400, 300, 200, GOLD, .7) + figure(1400, 760, 1.0, **JESUS, prop="reach") + D("M1580,340 L1580,680", "none", sw=10, stroke=C["teal2"]) + D("M1550,640 L1580,700 L1610,640", "none", sw=10, stroke=C["teal2"]), at=t_son, k="pop")
    ov = (label(520, 880, "Adam grabbed, and lost everything", at=t + .4, size=38, w=700) + label(1400, 880, "The Son came down, and gave it away", at=t_son + .4, size=38, w=760, color=C["teal2"]))
    return page(svg(inner), overlay=ov)

def t22():
    t, t_one = T("That's the gift"), T("God became one")
    art = bg(NIGHT) + dots(90, 14, y1=760) + glow(960, 760, 420, GOLD, .55) + D("M0,880 L1920,880 L1920,1080 L0,1080 Z", "#5B5A6A", sw=0) + manger(960, 880, 1.4)
    ov = (label(960, 180, "The gift we just celebrated", at=t + .2, size=52, w=1300, color=C["cream"]) +
          label(960, 270, "God became one of us, so we could share his life.", at=t_one + .2, size=46, w=1500, color=GOLD))
    return page(svg(art), overlay=ov)

def t23():
    t = T("If you know someone")
    art = bg(C["plum"]) + glow(960, 880, 240, GOLD, .6) + figure(960, 1000, .9, **CROWD[3])
    ov = (f'<div style="position:absolute;left:260px;width:1400px;top:240px;text-align:center"{A(t)}><div class="kicker" style="color:{C["ochre"]}">Share this</div>'
          f'<div class="title" style="font-size:88px;color:{C["cream"]};margin-top:24px">Know someone who feels ordinary?</div>'
          f'<div class="cap" style="font-size:48px;color:{C["sand"]};margin-top:30px">Send this to them.</div></div>')
    return page(svg(art), overlay=ov)

def t24():
    t0 = T("Say it with me"); t_q1 = T("It is no longer"); t_r1 = T("Galatians two"); t_q2 = T("As for me"); t_r2 = T("Psalm seventeen")
    inner = bg(C["teal2"]) + glow(1700, 1000, 300, GOLD, .4)
    ov = (f'<div class="kicker" style="position:absolute;left:0;right:0;top:120px;text-align:center;color:{GOLD}"{A(t0)}>Say it with me</div>' +
          f'<div style="position:absolute;left:260px;width:1400px;top:300px;text-align:center"{A(t_q1, "rise", t_q2 - .3)}><div class="cap" style="font-size:74px;color:{C["cream"]}">“It is no longer I who live, but Christ who lives in me.”</div>'
          f'<div class="ref" style="color:{C["sand"]};margin-top:30px"{A(t_r1, "fade")}>Galatians 2:20</div></div>' +
          f'<div style="position:absolute;left:260px;width:1400px;top:290px;text-align:center"{A(t_q2, "rise")}><div class="cap" style="font-size:62px;color:{C["cream"]}">“As for me, I shall behold your face in righteousness; when I awake, I shall be satisfied with your likeness.”</div>'
          f'<div class="ref" style="color:{C["sand"]};margin-top:30px"{A(t_r2, "fade")}>Psalm 17:15</div></div>')
    return page(svg(inner), overlay=ov)

TITLE_AT = q(E("So what did he mean") + .3)
SCENES = [
    ("t01", 0.0, t01), ("title", TITLE_AT, title), ("t02", max(T("It's winter in Jerusalem"), TITLE_AT + 2.4), t02), ("t03", T("And Jesus answers"), t03),
    ("t04", T("He's quoting Psalm"), t04), ("t05", T("His point is simple"), t05), ("t06", T("But the apostle Peter"), t06), ("t07", T("In Greek, that's"), t07),
    ("t08", T("The early church took"), t08), ("t09", T("About a century and"), t09), ("t10", T("Now, here's what"), t10), ("t11", T("Think of iron"), t11),
    ("t12", T("And it changes how"), t12), ("t13", T("He said the dullest"), t13), ("t14", T("There are no ordinary"), t14), ("t15", T("So how does it"), t15),
    ("t16", T("In John chapter five"), t16), ("t17", T("And John writes"), t17), ("t18", T("But look where that"), t18), ("t19", T("In the garden"), t19),
    ("t20", T("The Son did the"), t20), ("t21", T("Adam grabbed at"), t21), ("t22", T("That's the gift"), t22), ("t23", T("If you know someone"), t23), ("t24", T("Say it with me"), t24),
]
SCENES = [(n, 0.0 if n == "t01" else (q(t) if n == "title" else q(max(0, t - .35))), f) for n, t, f in SCENES]
TAG_AT = json.load(open(os.path.join(os.environ["PROJ"], "timeline.json")))["tag_at"]
