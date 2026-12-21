"""Line-drawn explainer style for the long-form 16:9 videos: warm paper, ink outlines, flat palette,
smooth 24 fps motion. Rebuilt Dec 2026 (keep a copy in the sabbath-videos repo under longform-kit/)."""
import os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))

P = dict(paper="#F2E9D8", paper2="#E8DCC4", ink="#2C2622", ochre="#D9A441", sand="#E6C98F", dune="#D7B57A",
         teal="#3F7F86", teal2="#2F6168", sky="#BFDCD8", terra="#C8613E", rose="#E3A48E", olive="#7C8F4E",
         cream="#FBF6EC", plum="#6E4A5E", stone="#B9AE9C", stone2="#9C917F")
INK = P["ink"]

def _faces():
    out = []
    for f in sorted(os.listdir(os.path.join(HERE, "fonts"))):
        fam = "Fraunces" if f.startswith("fraunces") else ("Inter" if f.startswith("inter") else "NotoSerifHebrew")
        w = f.split("-")[-2]
        out.append(f"@font-face{{font-family:'{fam}';src:url('fonts/{f}') format('woff2');font-weight:{w};}}")
    return "\n".join(out)

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden;background:%(paper)s}
body{font-family:'Inter',sans-serif;color:%(ink)s}
#cam{position:absolute;inset:0;transform-origin:0 0}
.grain{position:absolute;inset:0;pointer-events:none;z-index:40;mix-blend-mode:multiply;opacity:.35}
.vig{position:absolute;inset:0;pointer-events:none;z-index:41;background:radial-gradient(ellipse at 50%% 50%%,rgba(0,0,0,0) 60%%,rgba(60,40,20,.12) 100%%)}
.title{font-family:'Fraunces',serif;font-weight:700;letter-spacing:-1px;line-height:.95}
.kicker{font-family:'Inter';font-weight:600;letter-spacing:4px;text-transform:uppercase;font-size:22px;color:%(terra)s}
.cap{font-family:'Fraunces',serif;font-weight:600;font-size:46px;line-height:1.2}
.word{position:absolute;text-align:center}
.word .en{font-family:'Fraunces',serif;font-weight:700;font-size:96px;line-height:1}
.word .orig{font-family:'NotoSerifHebrew','Fraunces','Inter',serif;font-weight:600;font-size:86px;color:%(teal2)s;margin-top:10px}
.word .tr{font-family:'Inter';font-weight:600;letter-spacing:3px;text-transform:uppercase;font-size:24px;color:%(terra)s;margin-top:12px}
.ref{font-family:'Inter';font-weight:600;letter-spacing:3px;font-size:20px;text-transform:uppercase;color:%(teal2)s}
[data-at]{transform-box:fill-box;transform-origin:center}
[data-sway],[data-rock]{transform-box:fill-box;transform-origin:center}
""" % P

GRAIN = """<svg class="grain" width="1920" height="1080"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="5"/>
<feColorMatrix values="0 0 0 0 .45  0 0 0 0 .35  0 0 0 0 .25  0 0 0 -1.1 .62"/></filter><rect width="1920" height="1080" filter="url(#g)"/></svg>"""

# felt look: a wool-fibre texture laid over the artwork (inside the camera, so it moves with the scene; text stays crisp)
FELT = "<div style='position:absolute;inset:-40px;background:url(felt.png);background-size:960px 540px;mix-blend-mode:soft-light;opacity:.95;pointer-events:none'></div>"

JS = r"""<script>
const ease=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;
function lerp(a,b,u){return a+(b-a)*u}
window.setT=function(t){
  document.querySelectorAll('[data-draw]').forEach(el=>{
    const [a,d]=el.dataset.draw.split(',').map(Number);
    const L=el.getTotalLength?el.getTotalLength():1000; el.style.strokeDasharray=L;
    const u=Math.max(0,Math.min(1,(t-a)/d)); el.style.strokeDashoffset=L*(1-ease(u));
    el.style.opacity = t<a?0:1;
  });
  document.querySelectorAll('[data-fill]').forEach(el=>{
    const a=+el.dataset.fill; el.style.fillOpacity=Math.max(0,Math.min(1,(t-a)/.4));
  });
  document.querySelectorAll('[data-at]').forEach(el=>{
    const a=+el.dataset.at, k=el.dataset.k||'rise', d=.5; let u=Math.max(0,Math.min(1,(t-a)/d)); u=ease(u);
    let o=u, ty=0, s=1;
    if(k==='rise') ty=(1-u)*24; if(k==='pop') s=.85+.15*u;
    if(el.dataset.out){const b=+el.dataset.out; const v=Math.max(0,Math.min(1,(t-b)/.4)); o*=1-v;}
    el.style.opacity=o; el.style.translate=`0 ${ty}px`; el.style.scale=s;
  });
  document.querySelectorAll('[data-walk]').forEach(el=>{
    const [a,b,dx,dy]=el.dataset.walk.split(',').map(Number); const u=Math.max(0,Math.min(1,(t-a)/(b-a)));
    const bob= (u>0&&u<1)? Math.abs(Math.sin(t*6))*-6:0;
    el.style.translate=`${lerp(dx,0,u).toFixed(1)}px ${(lerp(dy,0,u)+bob).toFixed(1)}px`;
  });
  // continuous motion: waves, bobbing boats, hovering birds, falling rain and snow
  document.querySelectorAll('[data-sway]').forEach(el=>{
    const [ax,ay,rot,per,ph]=el.dataset.sway.split(',').map(Number); const w=2*Math.PI*(t/per+ph);
    el.style.transform=`translate(${(ax*Math.sin(w)).toFixed(2)}px,${(ay*Math.sin(w*1.31+1)).toFixed(2)}px) rotate(${(rot*Math.sin(w+.6)).toFixed(3)}deg)`;
  });
  document.querySelectorAll('[data-rock]').forEach(el=>{
    const [amp,per,ph]=el.dataset.rock.split(',').map(Number);
    el.style.transform=`rotate(${(amp*Math.sin(2*Math.PI*(t/per+ph))).toFixed(2)}deg)`;
  });
  document.querySelectorAll('[data-loop]').forEach(el=>{
    const [vx,vy,per]=el.dataset.loop.split(',').map(Number); const u=((t%per)+per)%per/per;
    el.style.transform=`translate(${(vx*u).toFixed(1)}px,${(vy*u).toFixed(1)}px)`;
  });
  const cam=document.getElementById('cam');
  if(cam&&cam.dataset.keys){
    const K=cam.dataset.keys.split(';').map(s=>s.split(',').map(Number));
    let k=K[0]; let x=k[1],y=k[2],z=k[3];
    for(let i=0;i<K.length-1;i++){ if(t>=K[i][0]&&t<=K[i+1][0]){const u=ease((t-K[i][0])/(K[i+1][0]-K[i][0]));
      x=lerp(K[i][1],K[i+1][1],u);y=lerp(K[i][2],K[i+1][2],u);z=lerp(K[i][3],K[i+1][3],u);} if(t>K[i+1][0]){x=K[i+1][1];y=K[i+1][2];z=K[i+1][3];}}
    cam.style.transform=`translate(${960-x*z}px,${540-y*z}px) scale(${z})`;
  }
};
</script>"""

def page(inner, cam_keys=None, overlay=""):
    keys = f' data-keys="{cam_keys}"' if cam_keys else ""
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{_faces()}{CSS}</style></head><body>"
            f"<div id='cam'{keys}>{inner}{FELT if os.environ.get('FELT') else ''}</div>{overlay}{GRAIN}<div class='vig'></div>{JS}</body></html>")

def svg(inner, w=1920, h=1080):
    return f'<svg style="position:absolute;left:0;top:0" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{inner}</svg>'

def D(d, fill="none", t=None, dur=1.2, sw=5, stroke=INK, extra=""):
    da = f' data-draw="{t:.2f},{dur:.2f}"' if t is not None else ""
    fa = f' data-fill="{t+dur*0.7:.2f}"' if (t is not None and fill != "none") else ""
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{da}{fa} {extra}/>'

def A(t, k="rise", out=None):
    return f' data-at="{t:.2f}" data-k="{k}"' + (f' data-out="{out:.2f}"' if out is not None else "")

# ---------------- figures ----------------
def figure(x, y, s=1.0, robe=P["teal"], sash=None, head="cloth", headc=P["cream"], skin="#C98F6B", pose="stand",
           facing=1, t=None, prop=None, beard=None, beardc="#4A3426", crown=None):
    """Robed figure, (x,y) = feet. head: 'cloth' (man, bearded unless beard=False), 'veil' (woman), 'bare' (youth), 'jesus'."""
    g = []
    f = facing
    if pose == "stand":
        g.append(D(f"M{-34*f},0 L{-24*f},-150 Q0,-166 {24*f},-150 L{34*f},0 Z", robe, t))
        if sash: g.append(D(f"M{-26*f},-92 L{26*f},-98", "none", t, sw=10, stroke=sash))
        g.append(D(f"M{-6*f},-150 L{-12*f},-10", "none", t, sw=3))
        hx, hy = 0, -186
    elif pose == "sit":
        g.append(D(f"M{-30*f},-20 L{-22*f},-130 Q0,-146 {22*f},-130 L{30*f},-60 L{78*f},-50 L{80*f},0 L{40*f},0 L{36*f},-20 Z", robe, t))
        if sash: g.append(D(f"M{-24*f},-82 L{24*f},-88", "none", t, sw=10, stroke=sash))
        hx, hy = 0, -166
    else:  # walk
        g.append(D(f"M{-40*f},0 L{-18*f},-150 Q4,-166 {28*f},-148 L{30*f},0 Z", robe, t))
        hx, hy = 8*f, -186
    HAIR = "#5A3B26"
    band = sash or {"veil": P["terra"], "jesus": P["terra"]}.get(head, P["stone2"])
    if pose == "stand":
        g.append(f'<path d="M{-34*f},0 L{-24*f},-150 Q{-10*f},-160 {-4*f},-150 L{-10*f},0 Z" fill="{INK}" opacity=".12"/>')   # shadow side
        g.append(D(f"M{10*f},-138 Q{14*f},-80 {12*f},-16 M{-16*f},-120 L{-22*f},-24", "none", t, sw=2, stroke=INK, extra='opacity=".45"'))  # folds
        g.append(D(f"M{-32*f},-13 L{32*f},-13", "none", t, sw=8, stroke=band))                                                          # hem band
        feet = [(-14, 3), (14, 3)]
    elif pose == "walk":
        g.append(f'<path d="M{-40*f},0 L{-18*f},-150 Q{-6*f},-160 {0},-150 L{-14*f},0 Z" fill="{INK}" opacity=".12"/>')
        g.append(D(f"M{12*f},-136 L{18*f},-20", "none", t, sw=2, stroke=INK, extra='opacity=".45"'))
        g.append(D(f"M{-38*f},-13 L{30*f},-13", "none", t, sw=8, stroke=band))
        feet = [(-26, 3), (22, 3)]
    else:
        g.append(f'<path d="M{-30*f},-20 L{-22*f},-130 Q{-8*f},-140 {-2*f},-130 L{-8*f},-20 Z" fill="{INK}" opacity=".12"/>')
        feet = [(64, 3)]
    for fx_, fy_ in feet:   # sandals
        g.append(f'<ellipse cx="{fx_*f}" cy="{fy_}" rx="13" ry="6" fill="{skin}" stroke="{INK}" stroke-width="3"/>'
                 f'<path d="M{fx_*f-8},{fy_-2} L{fx_*f+8},{fy_-2}" stroke="#6B4E36" stroke-width="3"/>')
    if head == "cloth":     # headcloth tail over the shoulder (behind the face)
        g.append(D(f"M{hx-20*f},{hy+20} Q{hx-40*f},{hy+40} {hx-36*f},{hy+76} L{hx-20*f},{hy+70} Q{hx-22*f},{hy+44} {hx-10*f},{hy+28} Z", headc, t, sw=3.5))
    if head == "jesus":   # red mantle over one shoulder, long hair behind the face
        top = -130 if pose == "sit" else -150
        g.append(D(f"M{-24*f},{top+2} L{4*f},{top-8} L{30*f},{top+64} L{26*f},{top+104} Q{2*f},{top+60} {-26*f},{top+26} Z", P["terra"], t, sw=4))
        g.append(D(f"M{hx-30},{hy+46} Q{hx-38},{hy-36} {hx},{hy-38} Q{hx+38},{hy-36} {hx+30},{hy+46} Q{hx},{hy+56} {hx-30},{hy+46} Z", HAIR, t, sw=4))
    g.append(D(f"M{hx-26},{hy} a26,28 0 1,0 52,0 a26,28 0 1,0 -52,0", skin, t))
    # face: brows, nose, mouth (beards cover the mouth on the men)
    g.append(f'<path d="M{hx-15+4*f},{hy-7} q6,-4 12,0 M{hx+3+4*f},{hy-7} q6,-4 12,0" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>'
             f'<path d="M{hx+4*f},{hy+3} l{3*f},8 l{-4*f},2" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" opacity=".7"/>'
             f'<path d="M{hx-6+3*f},{hy+19} q6,4 12,0" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>')
    if head == "veil":
        g.append(f'<circle cx="{hx-14}" cy="{hy+12}" r="6" fill="{P["terra"]}" opacity=".28"/><circle cx="{hx+18}" cy="{hy+12}" r="6" fill="{P["terra"]}" opacity=".28"/>')
    if head == "jesus":   # beard, moustache and parted fringe
        g.append(D(f"M{hx-26},{hy+6} Q{hx-24},{hy+42} {hx},{hy+46} Q{hx+24},{hy+44} {hx+26},{hy+4} Q{hx+18},{hy+22} {hx+8},{hy+16} Q{hx},{hy+12} {hx-8},{hy+16} Q{hx-18},{hy+22} {hx-26},{hy+6} Z", HAIR, t, sw=3.5))
        g.append(D(f"M{hx-27},{hy+2} Q{hx-28},{hy-30} {hx},{hy-30} Q{hx+28},{hy-30} {hx+27},{hy+2} Q{hx+20},{hy-16} {hx+2},{hy-20} L{hx},{hy-26} L{hx-2},{hy-20} Q{hx-20},{hy-16} {hx-27},{hy+2} Z", HAIR, t, sw=3.5))
    if head == "cloth":
        g.append(D(f"M{hx-32},{hy+30} Q{hx-36},{hy-34} {hx},{hy-36} Q{hx+36},{hy-34} {hx+32},{hy+30} L{hx+20},{hy+6} Q{hx},{hy-20} {hx-20},{hy+6} Z", headc, t))
        g.append(D(f"M{hx-30},{hy-14} Q{hx},{hy-24} {hx+30},{hy-14}", "none", t, sw=6, stroke=P["terra"]))
        if beard is not False:
            g.append(D(f"M{hx-20},{hy+8} Q{hx-19},{hy+38} {hx},{hy+40} Q{hx+19},{hy+38} {hx+20},{hy+8} Q{hx+14},{hy+22} {hx+6},{hy+17} Q{hx},{hy+14} {hx-6},{hy+17} Q{hx-14},{hy+22} {hx-20},{hy+8} Z", beardc, t, sw=3.5))
    elif head == "bare" and beard:   # bare-headed man: short hair and beard
        g.append(D(f"M{hx-26},{hy-4} Q{hx-26},{hy-32} {hx},{hy-31} Q{hx+26},{hy-32} {hx+26},{hy-4} Q{hx+14},{hy-18} {hx},{hy-18} Q{hx-14},{hy-18} {hx-26},{hy-4} Z", beardc, t, sw=3.5))
        g.append(D(f"M{hx-22},{hy+6} Q{hx-21},{hy+40} {hx},{hy+42} Q{hx+21},{hy+40} {hx+22},{hy+6} Q{hx+14},{hy+22} {hx+6},{hy+17} Q{hx},{hy+14} {hx-6},{hy+17} Q{hx-14},{hy+22} {hx-22},{hy+6} Z", beardc, t, sw=3.5))
    elif head == "veil":
        g.append(D(f"M{hx-34},{hy+60} Q{hx-40},{hy-38} {hx},{hy-38} Q{hx+40},{hy-38} {hx+34},{hy+60} L{hx+22},{hy+8} Q{hx},{hy-22} {hx-22},{hy+8} Z", headc, t))
        g.append(D(f"M{hx-21},{hy-2} Q{hx-4},{hy-26} {hx+21},{hy-2} Q{hx+6},{hy-14} {hx-21},{hy-2} Z", HAIR, t, sw=2.5))   # hair under the veil
    if crown:   # gold band crown with points and jewels, sitting on the headcloth
        c = crown if isinstance(crown, str) else "#E3B341"
        g.append(D(f"M{hx-28},{hy-22} L{hx-30},{hy-58} L{hx-16},{hy-42} L{hx-6},{hy-66} L{hx+6},{hy-42} L{hx+18},{hy-62} L{hx+30},{hy-56} L{hx+28},{hy-22} Q{hx},{hy-30} {hx-28},{hy-22} Z", c, t, sw=3.5))
        g.append(D(f"M{hx-28},{hy-30} Q{hx},{hy-38} {hx+28},{hy-30}", "none", t, sw=3, stroke="#B5862A"))
        for jx, jc in ((-14, P["terra"]), (0, P["teal"]), (14, P["terra"])):
            g.append(f'<circle cx="{hx+jx}" cy="{hy-28}" r="4" fill="{jc}" stroke="{INK}" stroke-width="2"/>')
    if prop == "staff":
        g.append(D(f"M{-44*f},0 L{-58*f},-230", "none", t, sw=7))
    oy = 34 if pose == "sit" else 0   # a seated torso is shorter, so the shoulder sits lower
    def arm(path, hx_, hy_):   # outlined sleeve (ink edge, robe fill) ending in a hand
        g.append(f'<g transform="translate(0,{oy})">' + D(path, "none", t, sw=22) + D(path, "none", t, sw=14, stroke=robe) +
                 f'<circle cx="{hx_}" cy="{hy_}" r="8" fill="{skin}" stroke="{INK}" stroke-width="3.5"/></g>')
    if prop == "pray":
        for sgn in (-1, 1):
            arm(f"M{16*sgn},-134 Q{44*sgn},-104 {40*sgn},-150", 40*sgn, -158)
    elif prop == "reach":
        arm(f"M{-14*f},-134 Q{18*f},-96 {70*f},-112", 78*f, -112)
    elif pose != "sit":
        arm(f"M{-18*f},-136 Q{-34*f},-104 {-28*f},-80", -28*f, -72)
    if prop == "jar":
        jx = -44*f
        g.append(D(f"M{jx-24},-40 Q{jx-34},-80 {jx-16},-100 L{jx-12},-116 L{jx+12},-116 L{jx+16},-100 Q{jx+34},-80 {jx+24},-40 Z", P["ochre"], t))
        g.append(D(f"M{jx-20},-70 Q{jx},-62 {jx+20},-70", "none", t, sw=3))
    g.append(f'<circle cx="{hx-9+4*f}" cy="{hy+2}" r="3.2" fill="{INK}"/><circle cx="{hx+9+4*f}" cy="{hy+2}" r="3.2" fill="{INK}"/>')
    return f'<g transform="translate({x},{y}) scale({s})">' + "".join(g) + "</g>"

def well(x, y, s=1.0, t=None, water=False):
    g = [D("M-150,0 L-150,-110 Q0,-140 150,-110 L150,0 Z", P["stone"], t),
         D("M-150,-110 Q0,-80 150,-110", "none", t, sw=4),
         D("M-150,-60 Q0,-40 150,-60 M-80,-110 L-80,-60 M40,-100 L40,-50 M-20,-50 L-20,0 M100,-55 L100,0", "none", t, sw=3),
         D("M-120,-118 L-120,-260 M120,-118 L120,-260 M-140,-260 L140,-260", "none", t, sw=8),
         D("M0,-260 L0,-170", "none", t, sw=3),
         D("M-22,-170 L22,-170 L16,-140 L-16,-140 Z", P["ochre"], t)]
    if water:
        g.append(D("M-120,-108 Q0,-92 120,-108", "none", t, sw=6, stroke=P["teal"]))
    return f'<g transform="translate({x},{y}) scale({s})">' + "".join(g) + "</g>"

# ---------------- props ----------------
def G(inner, x=0, y=0, s=1.0, at=None, k="rise", out=None, walk=None, extra=""):
    if at is None and out is not None: at = -10
    a = A(at, k, out) if at is not None else ""
    w = f' data-walk="{walk}"' if walk else ""
    return f'<g transform="translate({x},{y}) scale({s})"><g{a}{w} {extra}>{inner}</g></g>'

def camel(x, y, s=1.0, f=1, load=False):
    g = [D(f"M{-90*f},-120 Q{-80*f},-200 {-30*f},-190 Q{-10*f},-240 {20*f},-200 Q{50*f},-215 {70*f},-150 L{110*f},-230 L{150*f},-235 L{155*f},-215 L{125*f},-205 L{95*f},-120 Q{40*f},-90 {-60*f},-95 Z", P["dune"]),
         D(f"M{-70*f},-100 L{-75*f},0 M{-40*f},-96 L{-35*f},0 M{40*f},-98 L{35*f},0 M{70*f},-108 L{75*f},0", "none", sw=9),
         f'<circle cx="{140*f}" cy="-225" r="3.5" fill="{INK}"/>']
    if load: g.append(D(f"M{-50*f},-200 L{30*f},-210 L{25*f},-170 L{-45*f},-165 Z", P["terra"]))
    return f'<g transform="translate({x},{y}) scale({s})">' + "".join(g) + "</g>"

def sheep(x, y, s=1.0, f=1):
    body = "".join(f'<circle cx="{cx*f}" cy="{cy}" r="{r}" fill="{P["cream"]}" stroke="{INK}" stroke-width="4"/>' for cx, cy, r in
                   [(-30,-50,26),(0,-58,28),(28,-50,26),(-12,-34,24),(16,-34,24)])
    legs = D(f"M{-24*f},-20 L{-24*f},0 M{20*f},-20 L{20*f},0", "none", sw=7)
    head = D(f"M{48*f},-66 q{22*f},-4 {26*f},14 q{-4*f},18 {-24*f},14 z", P["ink"], sw=3)
    return f'<g transform="translate({x},{y}) scale({s})">{legs}{body}{head}</g>'

def house(x, y, s=1.0, c=None):
    """flat-roofed stone house: parapet, mortar lines, plank door, lattice window, outside stair"""
    c = c or P["sand"]
    g = D("M80,-10 L80,-70 L120,-10 Z", c, sw=4)                                                           # outside stair
    g += D("M88,-22 l12,0 M96,-36 l12,0 M104,-50 l10,0", "none", sw=3)
    g += D("M-80,0 L-80,-110 L80,-110 L80,0 Z", c)
    g += f'<path d="M-80,-110 L-80,0 L-50,0 L-50,-110 Z" fill="{INK}" opacity=".08"/>'
    g += D("M-70,-88 l40,0 M10,-92 l34,0 M-60,-40 l30,0 M40,-30 l30,0 M-20,-66 l24,0", "none", sw=2.5, stroke=P["stone2"])
    g += D("M-88,-110 L88,-110 L88,-126 L-88,-126 Z", c, sw=4) + D("M-60,-126 l0,-8 M-20,-126 l0,-8 M20,-126 l0,-8 M60,-126 l0,-8", "none", sw=4)
    g += D("M-20,0 L-20,-60 Q0,-76 20,-60 L20,0 Z", "#7A5536", sw=3) + D("M-7,-66 L-7,0 M7,-66 L7,0", "none", sw=2, stroke=INK)
    g += D("M34,-84 L62,-84 L62,-58 L34,-58 Z", "#3A2E28", sw=3) + D("M48,-84 L48,-58 M34,-71 L62,-71", "none", sw=2, stroke=P["sand"])
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def olive_tree(x, y, s=1.0):
    g = D("M0,0 Q-8,-40 4,-80 Q12,-100 -6,-120", "none", sw=12, stroke="#6B4E36")
    g += "".join(f'<ellipse cx="{dx}" cy="{dy}" rx="{rx}" ry="{ry}" fill="{c}" stroke="{INK}" stroke-width="3.5"/>'
                 for dx, dy, rx, ry, c in [(-40, -120, 46, 30, "#7E8F55"), (30, -134, 50, 32, "#8C9B60"), (-4, -160, 52, 32, "#7E8F55")])
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def shrub(x, y, s=1.0):
    return f'<g transform="translate({x},{y}) scale({s})">' + D("M-26,0 Q-30,-26 -8,-26 Q-2,-44 16,-30 Q34,-30 28,0 Z", "#8C9B60", sw=3.5) + "</g>"

def rock(x, y, s=1.0):
    return f'<g transform="translate({x},{y}) scale({s})">' + D("M-30,0 Q-34,-24 -6,-28 Q26,-30 32,0 Z", P["stone"], sw=3.5) + D("M-10,-18 q8,-4 16,0", "none", sw=2, stroke=P["stone2"]) + "</g>"

def cloud(x, y, s=1.0):
    # drifts gently (data-sway); harmless in stills
    return (f'<g data-sway="36,3,0,{11 + (x * 7 + y) % 6},{(x % 97) / 97:.2f}"><g transform="translate({x},{y}) scale({s})" opacity=".9">' +
            D("M-80,0 Q-90,-30 -50,-34 Q-36,-64 0,-56 Q30,-76 56,-46 Q96,-44 86,0 Z", "#FBF6EC", sw=3) + "</g></g>")

def birds(x, y, n=3, seed=1):
    R = random.Random(seed)
    return "".join(f'<g data-sway="26,10,0,{5 + i},{i * .23:.2f}">' + D(f"M{x + i * 46 + R.randint(-8, 8)},{y + R.randint(-14, 14)} q10,-10 20,0 q10,-10 20,0", "none", sw=3, stroke=P["ink"]) + "</g>" for i in range(n))

def tent(x, y, s=1.0, c=None):
    c = c or P["terra"]
    return f'<g transform="translate({x},{y}) scale({s})">' + D("M-160,0 L-110,-120 L0,-150 L110,-120 L160,0 Z", c) + D("M-30,0 L0,-110 L30,0 Z", P["ink"], sw=3) + D("M-110,-120 L-100,0 M110,-120 L100,0", "none", sw=3) + "</g>"

def _palm(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})">' + D("M0,0 Q-10,-120 14,-230", "none", sw=10) +
            "".join(D(f"M14,-230 q{dx},{dy-20} {dx*2},{dy+40}", "none", sw=14, stroke=P["olive"]) for dx, dy in [(60,-30),(-60,-30),(55,8),(-55,8)]) + "</g>")

def palm(x, y, s=1.0, *a, **k):
    # fronds sway a little in the wind
    return f'<g data-rock="1.6,{4.2 + (x % 5) * .3:.1f},{(x % 53) / 53:.2f}" style="transform-origin:50% 100%">' + _palm(x, y, s, *a, **k) + "</g>"

def jar(x, y, s=1.0, c=None, tilt=0):
    c = c or P["ochre"]
    return (f'<g transform="translate({x},{y}) rotate({tilt}) scale({s})">' +
            D("M-24,0 Q-40,-40 -16,-60 L-12,-76 L12,-76 L16,-60 Q40,-40 24,0 Z", c) + D("M-20,-30 Q0,-22 20,-30", "none", sw=3) + "</g>")

def heart(x, y, s=1.0, c=None):
    return f'<g transform="translate({x},{y}) scale({s})">' + D("M0,30 C-60,-10 -30,-60 0,-25 C30,-60 60,-10 0,30 Z", c or P["terra"]) + "</g>"

def rings(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><circle cx="-26" cy="0" r="40" fill="none" stroke="{P["ochre"]}" stroke-width="12"/>'
            f'<circle cx="26" cy="0" r="40" fill="none" stroke="{P["ochre"]}" stroke-width="12"/></g>')

def desert(sky=None, sand=None, dune=None, horizon=700, detail=True):
    sky = sky or P["sky"]; sand = sand or P["sand"]; dune = dune or P["dune"]; h = horizon
    extra = ""
    if detail:   # distant ridge, a few clouds, rocks and scrub on the near ground
        R = random.Random(h)
        extra_back = (D(f"M-10,{h-90} L160,{h-190} L300,{h-120} L470,{h-230} L640,{h-140} L820,{h-210} L1000,{h-120} L1180,{h-200} L1380,{h-130} L1560,{h-220} L1760,{h-140} L1930,{h-180} L1930,{h} L-10,{h} Z", "#CDBB98", sw=3, stroke="#A89878") +
                      cloud(R.randint(560, 900), R.randint(170, 250), .9) + cloud(R.randint(1100, 1700), R.randint(100, 200), 1.1))
        extra = "".join((rock if i % 2 else shrub)(R.randint(40, 1880), R.randint(h + 120, 1060), R.uniform(.6, 1.1)) for i in range(10))
    else:
        extra_back = ""
    return (D(f"M0,0 L1920,0 L1920,{h} L0,{h} Z", sky, sw=0) + extra_back +
            D(f"M-10,{h-40} Q220,{h-160} 420,{h-90} Q600,{h-180} 820,{h-100} Q1040,{h-200} 1260,{h-110} Q1500,{h-180} 1930,{h-90} L1930,{h+60} L-10,{h+60} Z", dune) +
            D(f"M-10,{h+20} Q300,{h-40} 640,{h} T1280,{h-10} T1930,{h} L1930,1090 L-10,1090 Z", sand) + extra)

def sun(x, y, r=60, c=None):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c or P["ochre"]}" stroke="{INK}" stroke-width="5"/>'

def kicker(text, x=120, y=110, at=None):
    a = A(at, "fade") if at is not None else ""
    return f'<div class="kicker" style="position:absolute;left:{x}px;top:{y}px"{a}>{text}</div>'

def quote(text, ref, x=960, y=540, w=1300, at=None, out=None, size=60, bg=True):
    a = A(at, "rise", out) if at is not None else ""
    box = f'background:{P["cream"]};border:5px solid {INK};border-radius:28px;padding:50px 70px;' if bg else ""
    return (f'<div style="position:absolute;left:{x - w/2}px;top:{y}px;width:{w}px;transform:translateY(-50%);text-align:center;{box}"{a}>'
            f'<div class="cap" style="font-size:{size}px">“{text}”</div><div class="ref" style="margin-top:22px">{ref}</div></div>')

def wordcard(en, orig, tr, lang_ref, x=960, y=540, w=900, at=None, out=None, bg=True, rtl=False):
    a = A(at, "rise", out) if at is not None else ""
    box = f'background:{P["cream"]};border:5px solid {INK};border-radius:28px;padding:44px 40px;' if bg else ""
    d = ' dir="rtl"' if rtl else ""
    return (f'<div class="word" style="left:{x - w/2}px;top:{y}px;width:{w}px;transform:translateY(-50%);{box}"{a}>'
            f'<div class="tr">{lang_ref}</div><div class="en">{en}</div><div class="orig"{d}>{orig}</div>'
            f'<div class="tr" style="color:{P["teal2"]}">{tr}</div></div>')

def bubble(x, y, text, w=420, tail="left", at=None, out=None, size=40):
    a = A(at, "pop", out) if at is not None else ""
    tx = 60 if tail == "left" else w - 100
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px"{a}>'
            f'<div style="background:{P["cream"]};border:5px solid {INK};border-radius:40px;padding:22px 30px;text-align:center" class="cap"><span style="font-size:{size}px">{text}</span></div>'
            f'<svg width="60" height="44" style="position:absolute;left:{tx}px;top:100%;margin-top:-5px"><path d="M8,0 L4,38 L50,0" fill="{P["cream"]}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M10,-2 L48,-2" stroke="{P["cream"]}" stroke-width="6"/></svg></div>')

def label(x, y, text, at=None, size=34, w=360, color=None, out=None):
    if at is None and out is not None: at = -10
    a = A(at, "fade", out) if at is not None else ""
    return f'<div class="cap" style="position:absolute;left:{x - w/2}px;top:{y}px;width:{w}px;text-align:center;font-size:{size}px;color:{color or INK}"{a}>{text}</div>'

def pill(x, y, text, size=36, color=None, at=None, out=None):
    if at is None and out is not None: at = -10
    a = A(at, "fade", out) if at is not None else ""
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;transform:translate(-50%,-50%)"{a}><span class="cap" style="display:inline-block;white-space:nowrap;'
            f'font-size:{size}px;color:{color or INK};background:rgba(251,246,236,.92);border:3px solid {INK};border-radius:999px;padding:4px 20px">{text}</span></div>')

def dots(n=60, seed=3, x0=0, x1=1920, y0=0, y1=500, r=3, c=None):
    R = random.Random(seed)
    return "".join(f'<circle cx="{R.uniform(x0, x1):.0f}" cy="{R.uniform(y0, y1):.0f}" r="{R.uniform(r * .5, r):.1f}" fill="{c or P["cream"]}"/>' for _ in range(n))

def bg(c=None): return D("M0,0 L1920,0 L1920,1080 L0,1080 Z", c or P["paper"], sw=0)

def hills(c1=None, c2=None, h=700, detail=True):
    g = (D(f"M-10,{h} Q300,{h-160} 620,{h-60} Q900,{h-200} 1260,{h-80} Q1600,{h-180} 1930,{h-60} L1930,1090 L-10,1090 Z", c1 or P["olive"]))
    if detail:   # terraces and olive trees on the far hills, a stone wall on the near one
        g += "".join(D(f"M{x0},{y0} q140,-24 280,0", "none", sw=3, stroke="#5E6E3A", extra='opacity=".6"') for x0, y0 in [(160, h - 30), (1340, h - 40), (700, h - 70)])
        g += "".join(olive_tree(x, h - 40 + (x * 7) % 50, .45) for x in (240, 520, 1180, 1500, 1760))
    g += D(f"M-10,{h+80} Q400,{h-10} 900,{h+60} Q1400,{h} 1930,{h+60} L1930,1090 L-10,1090 Z", c2 or "#9AA866")
    if detail:
        g += "".join(D(f"M{x},{h + 150 + (x * 3) % 20} q12,-16 24,0", "none", sw=3, stroke="#6E7E45") for x in range(60, 1900, 140))
    return g

def card_box(x, y, w, h, c=None):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="30" fill="{c or P["cream"]}" stroke="{INK}" stroke-width="5"/>'
