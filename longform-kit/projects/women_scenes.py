from lbase import *
from timing import T, E, END
import json, os

q = lambda t: round(t * 24) / 24
C = P
NIGHT = "#2E3A4F"
HL = "#F3D36B"   # highlighter yellow

JUDAH = dict(robe=C["terra"], sash=C["ochre"], head="cloth", headc=C["cream"], beardc="#5A4636")
TAMAR = dict(robe=C["plum"], head="veil", headc=C["rose"])
RAHAB = dict(robe=C["terra"], head="veil", headc=C["ochre"])
RUTH = dict(robe=C["olive"], head="veil", headc=C["sand"])
NAOMI = dict(robe=C["plum"], head="veil", headc=C["stone"])
BOAZ = dict(robe=C["teal2"], sash=C["ochre"], head="cloth", headc=C["cream"], beardc="#8A8074")
BATH = dict(robe=C["rose"], head="veil", headc=C["cream"])
DAVID = dict(robe=C["plum"], sash=C["ochre"], head="cloth", headc=C["cream"], beardc="#6B4E36")
URIAH = dict(robe=C["stone2"], sash=C["terra"], head="cloth", headc=C["stone"], beardc="#2E2018")
NATHAN = dict(robe=C["stone2"], head="cloth", headc=C["cream"], beardc="#C9C3B6")
SPY = dict(robe=C["stone2"], head="cloth", headc=C["sand"], beardc="#3A2A1E")
MARY = dict(robe=C["teal"], head="veil", headc=C["sky"])
JOSEPH = dict(robe=C["stone2"], sash=C["ochre"], head="cloth", headc=C["sand"], beardc="#3A2A1E")

def fig(x, y, s, cast, at=None, out=None, walk=None, k="rise", **kw):
    d = dict(cast); d.update(kw)
    return G(figure(0, 0, 1, **d), x, y, s, at=at, k=k, out=out, walk=walk)

def node(x, y, name, w=230, at=None, out=None, woman=False, faded=False, hl=False, size=34):
    """a name in the family tree"""
    fill = C["rose"] if woman else C["cream"]
    st = f"opacity:.35;" if faded else ""
    glow = f'box-shadow:0 0 0 10px {HL};' if hl else ""
    a = A(at, "pop", out) if at is not None else ""
    return (f'<div style="position:absolute;left:{x - w/2}px;top:{y - 34}px;width:{w}px;height:68px;{st}"{a}><div class="cap" style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;'
            f'font-size:{size}px;background:{fill};border:4px solid {INK};border-radius:34px;{glow}">{name}</div></div>')

def link(x1, y1, x2, y2, at=None, dash=False, c=None):
    ex = 'stroke-dasharray="10 12"' if dash else ""
    return G(D(f"M{x1},{y1} L{x2},{y2}", "none", sw=5, stroke=c or INK, extra=ex), at=at, k="fade")

def manger(x, y, s=1.0):
    g = (D("M-130,-30 L-110,40 M130,-30 L110,40 M-120,40 L-90,-30 M120,40 L90,-30", "none", sw=10, stroke=C["terra"]) +
         D("M-140,-110 L140,-110 L110,-30 L-110,-30 Z", C["terra"]) +
         D("M-134,-108 l20,-26 l16,24 l18,-30 l14,30 l22,-24 l12,26 l20,-28 l16,28 l22,-24 l12,26 l22,-26 l18,26 Z", "#E3C26A", sw=3) +
         D("M-70,-132 Q-70,-176 0,-172 Q70,-176 70,-132 Q0,-120 -70,-132 Z", C["cream"]) +
         D("M38,-160 a28,26 0 1,0 56,0 a28,26 0 1,0 -56,0", "#C98F6B") + D("M40,-168 Q66,-196 94,-166", C["cream"], sw=4) +
         f'<path d="M58,-156 q4,4 8,0 M74,-156 q4,4 8,0" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def stone_marker(x, y, s=1.0):
    return f'<g transform="translate({x},{y}) scale({s})">' + D("M-40,0 L-40,-80 Q0,-120 40,-80 L40,0 Z", C["stone"]) + "</g>"

def medallion(x, y, r, inner, at=None, k="pop", c=None):
    return G(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c or C["cream"]}" stroke="{INK}" stroke-width="5"/>' + inner, at=at, k=k)

def walls(x0, x1, y, h=180, broken=False):
    g = D(f"M{x0},{y} L{x0},{y - h} L{x1},{y - h} L{x1},{y} Z", C["sand"])
    for xx in range(x0, x1, 120): g += D(f"M{xx},{y - h} l0,-30 l60,0 l0,30", C["sand"], sw=4)
    for r, yy in enumerate(range(y - h + 40, y, 50)):
        g += D(f"M{x0},{yy} L{x1},{yy}", "none", sw=2, stroke=C["stone2"])
        g += "".join(D(f"M{xx},{yy} l0,50", "none", sw=2, stroke=C["stone2"]) for xx in range(x0 + (40 if r % 2 else 90), x1, 110))
    g += f'<path d="M{x0},{y - h} L{x1},{y - h} L{x1},{y - h + 18} L{x0},{y - h + 18} Z" fill="{INK}" opacity=".08"/>'
    return g

def seal(x, y, s=1.0):
    return f'<g transform="translate({x},{y}) scale({s})">' + D("M-30,0 a30,30 0 1,0 60,0 a30,30 0 1,0 -60,0", C["stone"]) + D("M-14,-4 l14,-14 l14,14 l-14,14 z", "none", sw=3) + "</g>"

# ---------------------------------------------------------------- cold open
def w01():
    t, t_hid, t_one, t_two, t_three, t_four, t_mat = (T("The very first page"), T("But hidden in"), T("One disguised"), T("One was a prostitute"),
                                                      T("One came from"), T("And one isn't"), T("Matthew put all four"))
    page_ = (bg(C["paper2"]) + D("M360,120 L1560,120 L1560,1000 L360,1000 Z", C["cream"], sw=5) +
             "".join(D(f"M440,{y} L{1480 - (y * 37) % 260},{y}", "none", sw=6, stroke="#C9BFAE") for y in range(200, 960, 46)))
    hl = "".join(G(D(f"M{x - 70},{y} L{x + 70},{y}", "none", sw=30, stroke=HL, extra='opacity=".85"'), at=t_hid + 1.2 + i * .35, k="fade")
                 for i, (x, y) in enumerate([(700, 338), (1080, 476), (820, 568), (1180, 706)]))
    meds = (medallion(330, 560, 150, figure(330, 690, .9, **dict(TAMAR, headc=C["rose"])) + D("M300,500 Q330,520 360,500 L360,540 Q330,556 300,540 Z", C["rose"], sw=3), at=t_one) +
            medallion(730, 560, 150, figure(730, 690, .9, **RAHAB) + D("M820,460 Q800,560 830,660", "none", sw=8, stroke="#C0392B"), at=t_two) +
            medallion(1130, 560, 150, figure(1130, 690, .9, **RUTH) + "".join(D(f"M{x},690 q-4,-80 6,-130", "none", sw=5, stroke=C["ochre"]) for x in (1040, 1060, 1210)), at=t_three) +
            medallion(1530, 560, 150, figure(1530, 690, .9, **dict(BATH, robe="#D9CFC0", headc="#E8E0D2"), facing=-1), at=t_four))
    inner = svg(G(page_ + hl, out=t_one - .2) + G(bg() + meds, at=t_one - .2, k="fade"))
    ov = (label(330, 740, "disguised", at=t_one + .3, size=34, w=300) + label(730, 740, "a prostitute", at=t_two + .3, size=34, w=300) +
          label(1130, 740, "a Moabite", at=t_three + .3, size=34, w=300) + label(1530, 740, "“the wife of Uriah”", at=t_four + .3, size=32, w=340) +
          label(960, 200, "Four women who “shouldn’t” be there", at=t_one - .1, size=50, w=1400) +
          label(960, 880, "Matthew put them there on purpose.", at=t_mat, size=48, w=1400, color=C["terra"]))
    return page(inner, overlay=ov, cam_keys=f"0,960,540,1;{t_one - .25:.2f},960,560,1.06;{t_one:.2f},960,540,1")

def title():
    art = bg(C["plum"]) + "".join(f'<circle cx="{x}" cy="{y}" r="16" fill="{c}" stroke="{INK}" stroke-width="4"/>' for x, y, c in [(660, 760, C["rose"]), (860, 760, C["rose"]), (1060, 760, C["rose"]), (1260, 760, C["rose"])])
    art += D("M560,760 L1360,760", "none", sw=4, stroke=C["cream"], extra='stroke-dasharray="6 14"')
    ov = (f'<div style="position:absolute;left:0;right:0;top:250px;text-align:center"><div class="title" style="font-size:170px;color:{C["cream"]}">The Four Women</div>'
          f'<div class="kicker" style="color:{C["sand"]};margin-top:24px">Matthew 1 · The family tree of Jesus</div></div>')
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- the drumbeat
def w02():
    t, t_q, t_39, t_gr = T("Matthew chapter one"), T("Abraham was the father"), T("Thirty-nine times"), T("In the Greek")
    names = [("Abraham", T("Abraham was")), ("Isaac", T("of Isaac")), ("Jacob", T("the father of Jacob")), ("Judah", T("the father of Judah"))]
    ov = kicker("Matthew 1:2", at=t)
    inner = bg()
    for i, (n, at) in enumerate(names):
        x = 330 + i * 420
        ov += node(x, 300, n, at=at)
        if i: inner += link(x - 420 + 120, 300, x - 120, 300, at=at)
    inner += "".join(G(f'<circle cx="{240 + i * 37}" cy="560" r="12" fill="{C["teal2"]}"/>', at=t_39 + i * .03, k="pop") for i in range(39))
    ov += (label(960, 610, "39 × “the father of”", at=t_39 + .3, size=48, w=900) +
           wordcard("Fathered", "ἐγέννησεν", "egennēsen · “he fathered”", "Greek · Matthew 1:2", y=850, w=880, at=t_gr))
    return page(svg(inner), overlay=ov)

def w03():
    t, t_stop = T("Genealogies in the Bible"), T("So when the drumbeat")
    inner = bg()
    ov = ""
    for i in range(7):
        x = 170 + i * 265
        woman = (i == 4)
        at = (t_stop + .6) if woman else (t + .2 + i * .25)
        ov += node(x, 520, "?" if not woman else "a woman", w=210, woman=woman, at=at, hl=woman)
        if i: inner += link(x - 265 + 105, 520, x - 105, 520, at=at)
    ov += label(960, 300, "Father, son, father, son", at=t + .3, size=56, w=1200) + label(960, 680, "Then the drumbeat stops.", at=t_stop + .8, size=52, w=1200, color=C["terra"])
    return page(svg(inner), overlay=ov)

# ---------------------------------------------------------------- Tamar
def w04():
    t, t_q = T("The first is Tamar"), T("Judah the father of Perez")
    art = bg() + fig(1480, 900, 1.3, TAMAR, facing=-1)
    ov = (kicker("Tamar · Genesis 38", at=t) + label(700, 280, "1. Tamar", at=t + .1, size=90, w=900) +
          quote("Judah the father of Perez and Zerah by Tamar", "Matthew 1:3", x=700, y=560, w=1000, at=t_q - .2, size=46))
    return page(svg(art), overlay=ov)

def w05():
    t, t_ref, t_jp = T("Tamar married"), T("He refused"), T("Judah promised")
    p = lambda x, at, art, cap: (G(card_box(x - 260, 220, 520, 560) + art, at=at, k="pop"), label(x, 810, cap, at=at + .2, size=36, w=520))
    a1, c1 = p(400, t, stone_marker(400, 640, 1.4) + figure(260, 700, .8, **TAMAR), "Er dies")
    a2, c2 = p(960, t_ref, stone_marker(960, 640, 1.4) + D("M880,360 l160,0", "none", sw=10, stroke=C["terra"]), "The next brother refuses, and dies")
    a3, c3 = p(1520, t_jp, figure(1440, 700, .9, **JUDAH) + D("M1560,420 l60,0 m-30,-30 l0,60", "none", sw=8, stroke=C["stone2"]) + D("M1520,380 L1640,520 M1640,380 L1520,520", "none", sw=10, stroke=C["terra"]), "A promise Judah never kept")
    return page(svg(bg() + a1 + a2 + a3), overlay=kicker("Genesis 38:6-14", x=120, y=110, at=t) + c1 + c2 + c3)

def w06():
    t, t_jt, t_preg, t_seal = T("So Tamar took off"), T("Judah thought"), T("Months later"), T("his own seal")
    road = (desert(horizon=700) + D("M0,900 Q960,820 1920,900 L1920,960 Q960,880 0,960 Z", C["dune"], sw=3) +
            fig(760, 930, 1.05, TAMAR, pose="sit", headc=C["rose"], at=t) + D("M738,742 Q760,770 782,742 L784,792 Q760,808 736,792 Z", C["rose"], sw=3) +
            fig(1400, 940, 1.05, JUDAH, pose="walk", facing=-1, at=t_jt - .2, walk=f"{t_jt - .2:.2f},{t_jt + 2:.2f},360,0"))
    items = G(card_box(560, 200, 800, 340) + seal(720, 350, 1.6) + D("M880,290 Q960,420 1040,290", "none", sw=8, stroke=C["terra"]) +
              D("M1180,250 L1200,440", "none", sw=10, stroke="#6B4E36"), at=t_seal, k="pop")
    ov = (kicker("Genesis 38:14-25", at=t) + label(720, 470, "seal", at=t_seal + .3, size=34, w=200) + label(960, 470, "cord", at=t_seal + .5, size=34, w=200) +
          label(1190, 470, "staff", at=t_seal + .7, size=34, w=200) + label(960, 160, "“Bring her out, and let her be burned.”", at=t_preg + 2.0, size=40, w=1300, out=t_seal - .2))
    return page(svg(road + items), overlay=ov)

def w07():
    t, t_perez = T("And Judah said"), T("Her son Perez")
    chain = [("Judah", 0), ("Perez", 0), ("…", 0), ("Boaz", 0), ("…", 0), ("David", 0), ("…", 0), ("Jesus", 0)]
    inner = bg(); ov = ""
    for i, (n, _) in enumerate(chain):
        x = 150 + i * 232; at = t_perez + .3 + i * .25
        ov += node(x, 760, n, w=190, at=at, hl=(n == "Perez"), size=30)
        if i: inner += link(x - 232 + 95, 760, x - 95, 760, at=at)
    ov += quote("She is more righteous than I.", "Genesis 38:26 · Judah", y=360, w=1100, at=t + .2, size=62)
    return page(svg(inner), overlay=ov)

# ---------------------------------------------------------------- Rahab
def w08():
    t, t_q, t_jer, t_spies = T("The second is Rahab"), T("Salmon the father"), T("Rahab was a prostitute"), T("When two Israelite")
    city = (desert(horizon=760) + palm(240, 820, 1.1) + palm(1700, 840, 1.0) + walls(420, 1500, 900, 260) +
            house(700, 640, .9, C["sand"]) + house(960, 620, 1.1, C["stone"]) + house(1240, 640, .9, C["sand"]) +
            fig(1000, 500, .55, SPY, at=t_spies + .8, k="pop") + fig(1060, 500, .55, SPY, robe=C["olive"], at=t_spies + .9, k="pop") +
            fig(920, 500, .6, RAHAB, at=t_spies + 1.2, k="pop"))
    intro = bg() + fig(1480, 900, 1.3, RAHAB, facing=-1)
    inner = svg(G(intro, out=t_jer - .2) + G(city, at=t_jer - .2, k="fade"))
    ov = (label(700, 280, "2. Rahab", at=t, size=90, w=900, out=t_jer - .2) +
          quote("Salmon the father of Boaz by Rahab", "Matthew 1:5", x=700, y=560, w=1000, at=t_q - .2, out=t_jer - .2, size=46) +
          kicker("Jericho · Joshua 2", at=t_jer))
    return page(inner, overlay=ov)

def w09():
    t = T("and said, The Lord your God")
    art = bg(NIGHT) + dots(70, 4, y1=600) + walls(200, 1720, 1080, 260) + fig(960, 820, 1.0, RAHAB)
    return page(svg(art), overlay=quote("The Lord your God, he is God in the heavens above and on the earth beneath.", "Joshua 2:11 · Rahab", y=330, w=1300, at=t, size=52))

def w10():
    t, t_word, t_hope = T("They told her"), T("The Hebrew word"), T("It's the same word")
    win = (bg(C["sand"]) + D("M1060,140 L1700,140 L1700,1000 L1060,1000 Z", C["stone"]) + D("M1220,300 L1540,300 L1540,620 L1220,620 Z", NIGHT) +
           G(D("M1380,300 Q1340,520 1400,700 Q1440,860 1390,1000", "none", sw=14, stroke="#C0392B", t=t + .6, dur=1.6), at=t + .5, k="fade"))
    ov = (wordcard("Cord", "תִּקְוָה", "tikvah · cord", "Hebrew · Joshua 2:18", x=520, y=400, w=780, at=t_word, rtl=True) +
          f'<div style="position:absolute;left:130px;width:780px;top:690px;text-align:center"{A(t_hope)}><div class="cap" style="font-size:56px">the same word as <span style="color:{C["terra"]}">hope</span></div>'
          f'<div class="ref" style="margin-top:14px">Jeremiah 29:11</div></div>')
    return page(svg(win), overlay=ov)

def w11():
    t, t_saved, t_boaz = T("When Jericho fell"), T("the house with the scarlet"), T("And according to Matthew")
    rubble = "".join(D(f"M{x},{y} l50,-10 l20,40 l-60,10 z", C["sand"], sw=4) for x, y in [(300, 950), (420, 980), (560, 940), (1300, 960), (1450, 990), (1600, 950), (700, 990), (1150, 985)])
    art = (desert(horizon=760, sky="#E9C99A") + rubble + walls(840, 1080, 960, 300) + house(960, 660, 1.0, C["stone"]) +
           D("M960,560 Q940,700 970,800", "none", sw=10, stroke="#C0392B"))
    tree = (bg() + G(card_box(460, 260, 1000, 520), at=t_boaz, k="pop"))
    inner = svg(G(art, out=t_boaz - .2) + G(tree, at=t_boaz - .2, k="fade"))
    ov = (label(960, 160, "Saved", at=t_saved + .6, size=64, w=600, out=t_boaz - .2) +
          node(700, 380, "Salmon", at=t_boaz + .3) + node(1220, 380, "Rahab", woman=True, at=t_boaz + .5) + node(960, 640, "Boaz", at=t_boaz + 1.2, hl=True) +
          f'<div{A(t_boaz + .9, "fade")}>' + svg(D("M820,380 L1100,380 M960,380 L960,600", "none", sw=5)) + "</div>" +
          label(960, 820, "According to Matthew, Rahab was Boaz’s mother", at=t_boaz + 1.6, size=38, w=1400) + kicker("Joshua 6:22-25 · Matthew 1:5", at=t))
    return page(inner, overlay=ov)

# ---------------------------------------------------------------- Ruth
def w12():
    t, t_q, t_moab, t_law, t_wid = T("Which brings us"), T("Boaz the father of Obed"), T("Ruth was a Moabite"), T("The law of Moses"), T("And Ruth was a widow")
    intro = bg() + fig(1480, 900, 1.3, RUTH, facing=-1)
    law = bg(C["paper2"]) + fig(1500, 920, 1.2, RUTH, facing=-1)
    inner = svg(G(intro, out=t_moab - .2) + G(law, at=t_moab - .2, k="fade"))
    ov = (label(700, 280, "3. Ruth", at=t, size=90, w=900, out=t_moab - .2) +
          quote("Boaz the father of Obed by Ruth", "Matthew 1:5", x=700, y=560, w=1000, at=t_q - .2, out=t_moab - .2, size=46) +
          label(700, 200, "A Moabite", at=t_moab, size=80, w=900) +
          quote("No Ammonite or Moabite may enter the assembly of the Lord. Even to the tenth generation…", "Deuteronomy 23:3", x=700, y=520, w=1050, at=t_law, size=42) +
          label(700, 800, "and a widow, with nothing", at=t_wid + .2, size=44, w=900, color=C["terra"]))
    return page(inner, overlay=ov)

def w13():
    t, t_q = T("But when her mother-in-law"), T("Where you go")
    art = (bg(C["sky"]) + hills(h=760) + fig(1200, 980, 1.05, NAOMI, pose="walk", facing=-1, walk=f"{t:.2f},{t + 6:.2f},300,0") +
           fig(1340, 990, 1.0, RUTH, pose="walk", facing=-1, walk=f"{t:.2f},{t + 6:.2f},300,0"))
    ov = (kicker("Ruth 1", at=t) + quote("Where you go I will go, and where you lodge I will lodge. Your people shall be my people, and your God my God.", "Ruth 1:16", y=330, w=1400, at=t_q - .2, size=48))
    return page(svg(art), overlay=ov)

def w14():
    t, t_go = T("In Bethlehem she gleaned"), T("Boaz became her")
    barley = "".join(D(f"M{x},{y} q-6,-90 8,-150", "none", sw=5, stroke=C["ochre"]) + f'<ellipse cx="{x + 8}" cy="{y - 160}" rx="9" ry="20" fill="{C["ochre"]}" stroke="{INK}" stroke-width="3"/>'
                     for x, y in [(x, 1000 - (x * 13) % 60) for x in range(60, 1900, 55)])
    art = bg(C["sky"]) + D("M0,760 L1920,760 L1920,1080 L0,1080 Z", "#E2C67F", sw=0) + barley + fig(700, 980, 1.05, RUTH) + fig(1240, 980, 1.1, BOAZ, facing=-1)
    ov = kicker("Ruth 2-4", at=t) + wordcard("Redeemer", "גֹּאֵל", "go’el · kinsman-redeemer", "Hebrew · Ruth 3:9", y=330, w=900, at=t_go, rtl=True)
    return page(svg(art), overlay=ov)

def w15():
    t, t_now = T("And think about this"), T("Now he takes")
    inner = bg()
    ov = (node(700, 300, "Rahab", woman=True, at=t + .4) + label(700, 360, "Canaanite", at=t + .8, size=30, w=300, color=C["terra"]) +
          node(960, 560, "Boaz", at=t + 1.2, hl=True) + node(1300, 560, "Ruth", woman=True, at=t_now + .3) + label(1300, 620, "Moabite", at=t_now + .6, size=30, w=300, color=C["terra"]) +
          node(1130, 820, "Obed", at=t_now + 1.4) +
          f'<div{A(t + 1.0, "fade")}>' + svg(D("M760,340 L920,520", "none", sw=5)) + "</div>" +
          f'<div{A(t_now + .9, "fade")}>' + svg(D("M1080,560 L1180,560 M1130,560 L1130,780", "none", sw=5)) + "</div>" +
          label(960, 120, "The son of an outsider marries an outsider", at=t_now, size=48, w=1500))
    return page(svg(inner), overlay=ov)

# ---------------------------------------------------------------- the wife of Uriah
def w16():
    t, t_q = T("The fourth woman"), T("David was the father of Solomon")
    art = bg() + G(figure(0, 0, 1, **dict(BATH, robe="none", headc="none")), 1480, 900, 1.3, extra='stroke-dasharray="10 10" opacity=".6"')
    art = bg() + D("M1446,900 L1456,750 Q1480,734 1504,750 L1514,900 Z", "none", sw=5, extra='stroke-dasharray="12 12"') + D("M1450,714 a30,32 0 1,0 60,0 a30,32 0 1,0 -60,0", "none", sw=5, extra='stroke-dasharray="12 12"')
    ov = (label(700, 280, "4. “The wife of Uriah”", at=t, size=78, w=1100) +
          quote("David was the father of Solomon by the wife of Uriah", "Matthew 1:6", x=700, y=560, w=1000, at=t_q - .2, size=46) +
          label(1480, 940, "no name given", at=t + 1.2, size=32, w=360, color=C["stone2"]))
    return page(svg(art), overlay=ov)

def w17():
    t, t_ur = T("Her name was Bathsheba"), T("Uriah was one")
    palace = (bg("#E9C99A") + D("M0,560 L1920,560 L1920,1080 L0,1080 Z", C["sand"], sw=0) + D("M220,560 L220,260 L820,260 L820,560 Z", C["stone"]) +
              D("M200,260 L840,260", "none", sw=10) + fig(520, 260, .85, DAVID) + house(1400, 600, 1.2, C["sand"]))
    soldier = (bg(C["paper2"]) + fig(960, 940, 1.3, URIAH, prop="staff") + D("M1010,900 a70,90 0 1,0 0,-180 a70,90 0 1,0 0,180", C["terra"], sw=5) +
               D("M1012,712 L1022,560 l12,-30 l12,30", "none", sw=6))
    inner = svg(G(palace, out=t_ur - .2) + G(soldier, at=t_ur - .2, k="fade"))
    ov = (kicker("2 Samuel 11", at=t) + label(960, 120, "Uriah the Hittite: a loyal soldier", at=t_ur + .3, size=50, w=1300))
    return page(inner, overlay=ov)

def throne(x, y, s=1.0):
    g = D("M-70,0 L-70,-120 L-60,-230 L60,-230 L70,-120 L70,0", C["ochre"], sw=5)
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def palace_bg():
    g = bg("#E9DCC2") + D("M0,860 L1920,860 L1920,1080 L0,1080 Z", "#CDB894", sw=0)
    for x in (180, 520, 1400, 1740):
        g += D(f"M{x - 40},860 L{x - 40},180 L{x + 40},180 L{x + 40},860 Z", C["cream"], sw=5) + D(f"M{x - 60},180 L{x + 60},180 L{x + 60},150 L{x - 60},150 Z", C["stone"], sw=5)
    return g + D("M0,150 L1920,150", "none", sw=6)

def w18():
    t = T("Then the prophet Nathan")
    art = palace_bg() + throne(1300, 900, 1.2) + fig(1300, 880, 1.15, DAVID, pose="sit", facing=-1) + fig(560, 900, 1.2, NATHAN, prop="staff", walk=f"{t:.2f},{t + 2.2:.2f},-300,0")
    return page(svg(art), overlay=kicker("2 Samuel 12", at=t) + label(960, 220, "Nathan brings the king a story", at=t + .6, size=56, w=1300))

def w18b():
    t, t_poor, t_lamb, t_dau = T("There were two men"), T("The poor man had"), T("He raised it"), T("It was like a daughter")
    left = (bg(C["sky"]) + hills(h=760) + "".join(sheep(x, y, .7, (-1) ** i) for i, (x, y) in enumerate([(120, 900), (230, 930), (340, 890), (180, 1000), (300, 1010), (420, 960), (520, 1000), (600, 920)])) +
            fig(700, 960, 1.05, dict(robe=C["plum"], sash=C["ochre"], head="cloth", headc=C["ochre"], beardc="#2E2018"), facing=-1) +
            "".join(D(f"M{x - 30},{y} l0,-60 l60,0 l0,60 z", C["ochre"], sw=4) for x, y in [(860, 1000)]))
    right = (G(card_box(1000, 180, 860, 860, C["paper2"]) +
               figure(1280, 920, 1.1, robe=C["stone2"], head="cloth", headc=C["sand"], beardc="#4A3426", prop="reach") +
               G(sheep(0, 0, .75), 1370, 830, 1, at=t_poor + 1.0, k="pop") +
               figure(1520, 940, .7, robe=C["rose"], head="bare") + figure(1640, 940, .62, robe=C["teal"], head="veil", headc=C["sand"]) +
               G(heart(1440, 640, .9), at=t_dau + .2, k="pop"), at=t_poor, k="fade"))
    ov = (kicker("2 Samuel 12:1-3", at=t) + label(460, 230, "The rich man", at=t + .6, size=50, w=600) + label(1430, 230, "The poor man", at=t_poor + .2, size=50, w=600) +
          label(1430, 300, "one little ewe lamb", at=t_poor + 1.2, size=36, w=600, color=C["terra"]) +
          label(1430, 980, "like a daughter to him", at=t_dau + .3, size=36, w=600, color=C["terra"]))
    return page(svg(left + right), overlay=ov)

def w18c():
    t, t_took = T("When a traveler"), T("He took the poor")
    art = (bg(C["paper2"]) + house(380, 880, 1.4, C["stone"]) +
           fig(820, 920, 1.05, dict(robe=C["plum"], sash=C["ochre"], head="cloth", headc=C["ochre"], beardc="#2E2018"), prop="reach", at=t) +
           fig(620, 920, 1.0, dict(robe=C["olive"], head="cloth", headc=C["cream"], beardc="#6B4E36"), prop="staff", at=t + .3) +
           G(sheep(0, 0, .75), 940, 880, 1, at=t_took, walk=f"{t_took:.2f},{t_took + 2:.2f},500,0") +
           fig(1520, 920, 1.05, dict(robe=C["stone2"], head="cloth", headc=C["sand"], beardc="#4A3426"), prop="reach", facing=-1, at=t_took + .4))
    ov = label(960, 200, "He took the poor man’s lamb", at=t_took + .3, size=56, w=1400)
    return page(svg(art), overlay=ov)

def w18d():
    t, t_q = T("David burned with anger"), T("As the Lord lives")
    art = palace_bg() + f'<rect x="0" y="0" width="1920" height="1080" fill="{C["terra"]}" opacity=".12"/>' + throne(1300, 900, 1.2) + fig(1300, 880, 1.15, DAVID, pose="sit", facing=-1) + fig(560, 900, 1.2, NATHAN, prop="staff")
    ov = kicker("2 Samuel 12:5", at=t) + quote("As the Lord lives, the man who has done this deserves to die!", "2 Samuel 12:5 · David", y=300, w=1200, at=t_q - .2, size=52)
    return page(svg(art), overlay=ov)

def w18e():
    t = T("And Nathan said to David")
    art = palace_bg() + throne(1300, 900, 1.2) + fig(1300, 880, 1.15, DAVID, pose="sit", facing=-1) + fig(560, 900, 1.2, NATHAN, prop="reach")
    ov = kicker("2 Samuel 12:7", at=t) + f'<div style="position:absolute;left:0;right:0;top:220px;text-align:center"{A(T("You are the man") - .1, "pop")}><div class="title" style="font-size:130px;color:{C["terra"]}">“You are the man!”</div></div>'
    return page(svg(art), overlay=ov, cam_keys=f"{t:.2f},960,540,1;{T('You are the man'):.2f},1100,560,1.12")

def w18f():
    t, t_ps = T("David confessed"), T("And he wrote Psalm")
    art = bg() + fig(960, 960, 1.3, DAVID, pose="sit", prop="pray")
    ov = (quote("I have sinned against the Lord.", "2 Samuel 12:13 · David", y=260, w=1100, at=t + .2, out=t_ps - .1, size=56) +
          quote("Create in me a clean heart, O God.", "Psalm 51:10", y=260, w=1100, at=t_ps + .6, size=56))
    return page(svg(art), overlay=ov)

def w19():
    t, t_line = T("By calling her"), T("The greatest king")
    crown = D("M760,420 L800,300 L860,380 L960,260 L1060,380 L1120,300 L1160,420 Z", C["ochre"])
    art = bg() + G(crown, at=t_line, k="pop") + G(D("M720,520 L1200,520", "none", sw=10, stroke=C["terra"]), at=t_line + 1.4, k="fade")
    ov = (label(960, 160, "Matthew won’t let us forget", at=t + .3, size=56, w=1400) + label(960, 580, "his greatest king", at=t_line + .3, size=48, w=800) +
          label(960, 650, "and his worst sin", at=t_line + 1.6, size=48, w=800, color=C["terra"]))
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- why these four
def w20():
    t, t_every = T("So why these four"), T("Every one of them")
    meds = [("Tamar", "a scandal", TAMAR, T("Tamar's story")), ("Rahab", "a Canaanite", RAHAB, T("Rahab was a Canaanite")),
            ("Ruth", "a Moabite", RUTH, T("Ruth was a Moabite", t_every)), ("Bathsheba", "married to a Hittite", BATH, T("Bathsheba was married"))]
    inner = bg(); ov = label(960, 120, "Why these four?", at=t, size=72, w=1200)
    for i, (n, tag, cast, at) in enumerate(meds):
        x = 330 + i * 420
        inner += medallion(x, 520, 160, figure(x, 650, .9, **cast), at=t + .3 + i * .15)
        ov += label(x, 720, n, at=t + .5 + i * .15, size=44, w=380) + label(x, 780, tag, at=at, size=32, w=380, color=C["terra"])
    return page(svg(inner), overlay=ov)

def w21():
    t, t_hl = T("They aren't hidden"), T("They're highlighted")
    names = ["Judah", "Tamar", "Perez", "Salmon", "Rahab", "Boaz", "Ruth", "Obed", "David", "Uriah’s wife", "Solomon"]
    inner = bg(); ov = ""
    for i, n in enumerate(names):
        x = 180 + (i % 6) * 310; y = 400 if i < 6 else 640
        w_ = n in ("Tamar", "Rahab", "Ruth", "Uriah’s wife")
        ov += node(x, y, n, w=250, woman=w_, at=t - .2 + i * .05, hl=False, size=30)
        if w_: inner += G(f'<rect x="{x - 140}" y="{y - 46}" width="280" height="92" rx="46" fill="{HL}"/>', at=t_hl + .1 + i * .02, k="pop")
    ov += label(960, 160, "Not hidden. Highlighted.", at=t_hl, size=64, w=1300)
    return page(svg(inner), overlay=ov)

# ---------------------------------------------------------------- Mary
def w22():
    t, t_exp, t_but = T("Then the drumbeat reaches"), T("And you expect"), T("But Matthew writes")
    inner = bg()
    ov = (node(400, 300, "Jacob", at=t + .3) + node(960, 300, "Joseph", at=t + 1.2) + f'<div{A(t + 1.0, "fade")}>' + svg(D("M520,300 L840,300", "none", sw=5)) + "</div>" +
          f'<div{A(t_exp + .3, "fade", t_but)}>' + svg(D("M1080,300 L1400,300", "none", sw=5, extra='stroke-dasharray="10 12"')) + "</div>" +
          node(1520, 300, "Jesus", at=t_exp + .6, out=t_but, faded=True) +
          quote("Joseph the husband of Mary, of whom Jesus was born, who is called Christ.", "Matthew 1:16", y=660, w=1400, at=t_but + .2, size=50))
    return page(svg(inner), overlay=ov)

def w23():
    t, t_first, t_mary = T("In Greek, of whom"), T("For the first time"), T("He was born of Mary")
    inner = bg()
    ov = (wordcard("Of whom", "ἐξ ἧς", "ex hēs · feminine: “of her”", "Greek · Matthew 1:16", x=620, y=420, w=880, at=t + .2) +
          node(1440, 300, "Joseph", at=t_first) + node(1440, 520, "Mary", woman=True, hl=True, at=t_mary - .4) + node(1440, 760, "Jesus", at=t_mary) +
          f'<div{A(t_mary, "fade")}>' + svg(D("M1440,560 L1440,720", "none", sw=6) + D("M1440,340 L1440,480", "none", sw=4, extra='stroke-dasharray="8 10"')) + "</div>" +
          label(620, 800, "The pattern breaks.", at=t_first + 1.2, size=52, w=900, color=C["terra"]))
    return page(svg(inner), overlay=ov)

def w24():
    t = T("A young woman from Nazareth")
    whispers = "".join(G(D(f"M{x},{y} q20,-20 40,0 t40,0", "none", sw=5, stroke=C["stone2"]), at=t + 1.5 + i * .2, k="fade") for i, (x, y) in enumerate([(380, 420), (1420, 380), (300, 600), (1500, 620)]))
    art = bg(C["sky"]) + hills(h=820) + house(300, 860, .9) + house(1650, 880, .8, C["stone"]) + fig(960, 980, 1.3, MARY) + whispers
    ov = label(960, 160, "A young woman from Nazareth", at=t + .2, size=58, w=1400)
    return page(svg(art), overlay=ov)

# ---------------------------------------------------------------- close
def w25():
    t, t_paul = T("That's how Christmas begins"), T("Paul puts it")
    nodes_ = [(300, 320), (620, 260), (940, 320), (1260, 260), (1580, 320), (460, 520), (780, 560), (1100, 520), (1420, 560)]
    art = (bg(NIGHT) + dots(60, 6, y1=900) + D("M960,1080 L960,760", "none", sw=16, stroke="#6B4E36") +
           "".join(D(f"M960,780 Q{(x + 960) / 2},{y + 260} {x},{y}", "none", sw=6, stroke="#8A6D45") for x, y in nodes_) +
           "".join(f'<circle cx="{x}" cy="{y}" r="26" fill="{C["rose"] if i in (1, 3, 5, 8) else C["cream"]}" stroke="{INK}" stroke-width="4"/>' for i, (x, y) in enumerate(nodes_)) +
           manger(1620, 1010, .75))
    ov = (label(960, 640, "a family tree full of people who didn’t belong", at=t + 1.5, size=44, w=1500, color=C["cream"], out=t_paul - .2) +
          quote("When the fullness of time had come, God sent forth his Son, born of woman.", "Galatians 4:4", x=860, y=800, w=1300, at=t_paul + .4, size=48))
    return page(svg(art), overlay=ov)

def w26():
    t, t_yours = T("He didn't come through"), T("He came through one")
    fam = "".join(fig(360 + i * 200, 960, .9, c, facing=(1 if i < 4 else -1)) for i, c in enumerate([JUDAH, TAMAR, RAHAB, BOAZ, RUTH, DAVID, MARY, JOSEPH]))
    art = bg() + fam
    ov = (label(960, 220, "Not a perfect family.", at=t, size=72, w=1400) + label(960, 330, "One like yours.", at=t_yours + .3, size=72, w=1400, color=C["terra"]))
    return page(svg(art), overlay=ov)

def w27():
    t = T("If you know someone")
    art = bg(C["plum"]) + "".join(f'<circle cx="{x}" cy="880" r="18" fill="{C["rose"]}" stroke="{INK}" stroke-width="4"/>' for x in (720, 880, 1040, 1200))
    ov = (f'<div style="position:absolute;left:260px;width:1400px;top:250px;text-align:center"{A(t)}><div class="kicker" style="color:{C["ochre"]}">Share this</div>'
          f'<div class="title" style="font-size:84px;color:{C["cream"]};margin-top:24px">Know someone who thinks their story disqualifies them?</div>'
          f'<div class="cap" style="font-size:48px;color:{C["sand"]};margin-top:30px">Send this to them.</div></div>')
    return page(svg(art), overlay=ov)

def w28():
    t0 = T("Say it with me"); t_q1 = T("Your people shall be", t0); t_r1 = T("Ruth one, sixteen"); t_q2 = T("For my father and"); t_r2 = T("Psalm twenty-seven")
    inner = bg(C["teal2"]) + "".join(f'<circle cx="{x}" cy="1000" r="14" fill="{C["rose"]}" stroke="{INK}" stroke-width="4"/>' for x in (1600, 1660, 1720, 1780))
    ov = (f'<div class="kicker" style="position:absolute;left:0;right:0;top:120px;text-align:center;color:{C["ochre"]}"{A(t0)}>Say it with me</div>' +
          f'<div style="position:absolute;left:260px;width:1400px;top:300px;text-align:center"{A(t_q1, "rise", t_q2 - .3)}><div class="cap" style="font-size:72px;color:{C["cream"]}">“Your people shall be my people, and your God my God.”</div>'
          f'<div class="ref" style="color:{C["sand"]};margin-top:30px"{A(t_r1, "fade")}>Ruth 1:16</div></div>' +
          f'<div style="position:absolute;left:260px;width:1400px;top:300px;text-align:center"{A(t_q2, "rise")}><div class="cap" style="font-size:66px;color:{C["cream"]}">“For my father and my mother have forsaken me, but the Lord will take me in.”</div>'
          f'<div class="ref" style="color:{C["sand"]};margin-top:30px"{A(t_r2, "fade")}>Psalm 27:10</div></div>')
    return page(svg(inner), overlay=ov)

TITLE_AT = q(E("on purpose") + .3)
SCENES = [
    ("w01", 0.0, w01), ("title", TITLE_AT, title), ("w02", max(T("Abraham was"), TITLE_AT + 2.4), w02), ("w03", T("Genealogies in the Bible"), w03),
    ("w04", T("The first is Tamar"), w04), ("w05", T("Tamar married"), w05), ("w06", T("So Tamar took off"), w06), ("w07", T("And Judah said"), w07),
    ("w08", T("The second is Rahab"), w08), ("w09", T("and said, The Lord your God"), w09), ("w10", T("They told her"), w10), ("w11", T("When Jericho fell"), w11),
    ("w12", T("Which brings us"), w12), ("w13", T("But when her mother-in-law"), w13), ("w14", T("In Bethlehem she gleaned"), w14), ("w15", T("And think about this"), w15),
    ("w16", T("The fourth woman"), w16), ("w17", T("Her name was Bathsheba"), w17), ("w18", T("Then the prophet Nathan"), w18), ("w18b", T("There were two men"), w18b), ("w18c", T("When a traveler"), w18c), ("w18d", T("David burned with anger"), w18d), ("w18e", T("And Nathan said to David"), w18e), ("w18f", T("David confessed"), w18f), ("w19", T("By calling her"), w19),
    ("w20", T("So why these four"), w20), ("w21", T("They aren't hidden"), w21), ("w22", T("Then the drumbeat reaches"), w22), ("w23", T("In Greek, of whom"), w23),
    ("w24", T("A young woman from Nazareth"), w24), ("w25", T("That's how Christmas begins"), w25), ("w26", T("He didn't come through"), w26),
    ("w27", T("If you know someone"), w27), ("w28", T("Say it with me"), w28),
]
SCENES = [(n, 0.0 if n == "w01" else (q(t) if n == "title" else q(max(0, t - .35))), f) for n, t, f in SCENES]
TAG_AT = json.load(open(os.path.join(os.environ["PROJ"], "timeline.json")))["tag_at"]
