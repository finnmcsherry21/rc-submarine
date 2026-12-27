"""Build docs/ASSEMBLY_GUIDE.pdf: line-art steps rendered from the CAD meshes.
Needs the tessellated final assembly in _work/rend/mesh (made from cad/rc_submarine_assembly.step), see README."""
import io, os, sys, json, re, collections, numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT+'/renders/scripts', ROOT+'/_work/rend', ROOT+'/cad']
from render_lib import *
import build_assembly as BA, harness as hz
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont("R", FR)); pdfmetrics.registerFont(TTFont("B", FB))
PW, PH = 612, 792; NEW = (1.0, .80, .48); MD = ROOT+'/_work/rend/mesh/'; O = (0, 0, 0)
HY = json.load(open(ROOT+'/analysis/hydrostatics.json')); SL = json.load(open(ROOT+'/analysis/slice.json')); WP = json.load(open(ROOT+'/cad/harness_paths.json')); PM = json.load(open(ROOT+'/analysis/print_mass.json'))
WI = {w['name']: w for w in WP}
c = canvas.Canvas(HERE+"/ASSEMBLY_GUIDE.pdf", pagesize=(PW, PH)); c.setTitle("RC submarine assembly guide"); page = [0]

# ---- bodies: friendly name -> list of (stl, colour)
seen = collections.defaultdict(list)
for n, f, M in BA.ITEMS: seen[f].append(n)
first = {v[0]: v for v in seen.values()}
V = collections.defaultdict(list); SC = []
_P = [hz.basis(len(w['ctrl']), 120)[0]@np.array(w['ctrl']) for w in WP]
from scipy.spatial import cKDTree
_K = [cKDTree(p) for p in _P]; BB = {}
for m in json.load(open(ROOT+'/_work/rend/manifest.json')):
    b, k = re.match(r'(.*):(\d+)$', m['path'][0]).groups(); k = int(k); fs = [MD+p['file'] for p in m['parts']]
    if b.startswith('Wire harness'):
        v = trimesh.load(fs[0]).vertices; v = v[::max(1, len(v)//80)]; d = [t.query(v)[0].mean() for t in _K]; i = int(np.argmin(d)); n = 'W:'+WP[i]['name'] if d[i] < 6 else 'W:fitting'
    elif re.match(r'M\d', b):
        q = trimesh.load(fs[0]).bounds.mean(0); n = '%s @%d'%(b.split(' ')[0] if 'nut' not in b else 'M4 nut', len(SC)); SC.append((n, q))
    else: n = first[b][k-1] if b in first and k <= len(first[b]) else b
    V[n] += fs
def bnd(n):
    if n not in BB:
        q = [trimesh.load(f).bounds for f in V[n]]; BB[n] = np.array([np.min([x[0] for x in q], 0), np.max([x[1] for x in q], 0)])
    return BB[n]
def C(n, off=O): return bnd(n).mean(0)+np.array(off, float)
def scr(size, pred=lambda p: True): return [n for n, q in SC if n.split(' @')[0] == size and pred(q)]
RGB = dict(red=(.85, .12, .12), black=(.2, .2, .22), white=(.97, .97, .97), yellow=(.95, .80, .1), blue=(.15, .35, .85), green=(.12, .6, .25), orange=(.95, .5, .1), gray=(.6, .6, .63), purple=(.55, .25, .75))

# ---- page helpers
def T(x, y, s, size=11, b=False, a="l", col=0):
    c.setFont("B" if b else "R", size); c.setFillGray(col); {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[a](x, y, s)
def para(x, y, lines, size=10, lead=15):
    for l in lines:
        b = l.startswith("*"); s = l.lstrip("*")
        if x+pdfmetrics.stringWidth(s, "B" if b else "R", size) > PW-36: print('WIDE page', page[0]+1, s[:60])
        T(x, y, s, size, b); y -= lead
    return y
def end():
    page[0] += 1
    if page[0] > 1: T(PW/2, 26, str(page[0]), 10, True, "c")
    c.showPage()
def step(n, title, sub=None):
    T(40, PH-86, str(n), 58, True); x = 92 if n < 10 else 134; T(x, PH-64, title, 19, True)
    if sub: T(x, PH-84, sub, 10.5, col=.3)
def box(x, y, w, h, r=10, lw=1.4, fill=None):
    c.setLineWidth(lw); c.setStrokeGray(0); c.setDash()
    if fill is not None: c.setFillGray(fill)
    c.roundRect(x, y, w, h, r, fill=int(fill is not None))
def arrow(p, q, w=2.4, dash=False, head=9):
    p, q = np.array(p, float), np.array(q, float); d = (q-p)/np.linalg.norm(q-p); n = np.array([-d[1], d[0]])
    c.setStrokeGray(0); c.setFillGray(0); c.setLineWidth(w); c.setDash(4, 3) if dash else c.setDash()
    e = q-d*head; c.line(*p, *e); c.setDash(); k = c.beginPath(); k.moveTo(*q); k.lineTo(*(e+n*head*.5)); k.lineTo(*(e-n*head*.5)); k.close(); c.drawPath(k, fill=1, stroke=0)
def lead(p, q):
    c.setLineWidth(.8); c.setStrokeGray(.25); c.setDash(); c.line(*p, *q); c.setFillGray(0); c.circle(*q, 1.8, fill=1, stroke=0)
def tag(x, y, s, size=10, a="c", to=None):
    s = re.sub(r'(M\d)x', r'\1×', s); w = pdfmetrics.stringWidth(s, "B", size)+12; x0 = {"c": x-w/2, "l": x, "r": x-w}[a]
    if to is not None: lead((min(max(to[0], x0), x0+w), y+size*.35), to)
    c.setFillGray(1); c.setStrokeGray(0); c.setLineWidth(1); c.roundRect(x0, y-5, w, size+8, 5, fill=1); T(x0+6, y, s, size, True)
class Art:
    """items: [(name, offset, new?)]. Draws into the page box and maps world points to page points."""
    def __init__(s, items, bx, center, dr, height, up=(0, 0, 1), px=2.5, raw=False):
        x, y, w, h = bx; W, H = int(w*px), int(h*px); sc = Scene(W, H, line=True, ss=2)
        for it in items:
            n, off = it[0], it[1]; new = len(it) > 2 and it[2]; TT = off if isinstance(off, np.ndarray) else trans(off)
            if raw: sc.add(ROOT+"/print/stl/"+n+".stl", None, TT, shade=NEW if new else (1, 1, 1)); continue
            if n.startswith('W:'):
                w_ = WI.get(n[2:]); col = RGB.get(w_['color'], (.3, .3, .3)) if w_ else (.85, .85, .87)
                if w_ and w_['name'].startswith('TETHER') : col = (.98, .80, .2)
                for f in V[n]: sc.add(f, None, TT, edges=False, shade=col)
                continue
            for f in V[n]: sc.add(f, None, TT, shade=NEW if new else (.80, .82, .85) if n.startswith('M') and '@' in n else (1, 1, 1))
        sc.camera(center, dr, height, up); im = sc.shot(); s.sc, s.bx, s.px = sc, bx, px
        b = io.BytesIO(); im.convert('RGB').save(b, "JPEG", quality=88); b.seek(0); c.drawImage(ImageReader(b), x, y, w, h)
    def __call__(s, p):
        X, Y = s.sc.px(p); x, y, w, h = s.bx; return x+X/s.px, y+h-Y/s.px
def labels(A, L, size=9.6, gap=25, left=44, right=568):
    """Put labels in the two side columns, in the order of what they point at, so leaders do not cross."""
    x, y, w, h = A.bx; P = [(t, A(p)) for t, p in L]; mid = np.median([q[0] for _, q in P]) if len(P) > 1 else x
    P.sort(key=lambda k: k[1][0]); half = (len(P)+1)//2; sides = (P[:half], P[half:])
    for k, S in enumerate(sides):
        S = sorted(S, key=lambda q: -q[1][1]); n = len(S)
        ys = [min(max(q[1][1], y+12), y+h-20) for q in S]
        for i in range(1, n): ys[i] = min(ys[i], ys[i-1]-gap)
        if n and ys[-1] < y+8:
            ys[-1] = y+8
            for i in range(n-2, -1, -1): ys[i] = max(ys[i], ys[i+1]+gap)
        for (t, q), yy in zip(S, ys): tag(left if k == 0 else right, yy, t, size, "l" if k == 0 else "r", q)
def sk(L, d):
    c.setLineWidth(1.1); c.setStrokeGray(0); c.setFillGray(1); c.rect(-L/2-d*.9, -d*.85, d*.95, d*1.7, fill=1); c.rect(-L/2, -d/2, L, d, fill=1); k = -L/2+2.5
    while k < L/2-1: c.line(k, -d/2, k+1.2, d/2); k += 3
def ins(L, d): c.setLineWidth(1.1); c.setStrokeGray(0); c.setFillGray(1); c.rect(-L/2, -d/2, L, d, fill=1); [c.line(-L/2+k*L/8, -d/2, -L/2+k*L/8, d/2) for k in range(1, 8)]
def hw(L, y=PH-118, x=572):
    """hardware strip, right aligned: [('M3x16', 8)] or ('insert M4', 12) or ('text', 0)"""
    tot = sum(24+pdfmetrics.stringWidth('%d× %s'%(q, n.replace('x', '×')), 'B', 10)+28 for n, q in L); xx = x-tot; box(xx-10, y-13, tot+12, 30, 8, 1)
    for n, q in L:
        s = '%d× %s'%(q, n.replace('x', '×')); c.saveState(); c.translate(xx+14, y+2)
        if 'insert' in n: ins(14, 10)
        elif 'tie' in n: c.setLineWidth(1.6); c.setStrokeGray(0); c.circle(0, 0, 7, fill=0); c.rect(4, 4, 6, 5, fill=1)
        elif 'nut' in n: c.setLineWidth(1.4); p = c.beginPath(); [p.moveTo(8, 0) if k == 0 else p.lineTo(8*np.cos(k*np.pi/3), 8*np.sin(k*np.pi/3)) for k in range(6)]; p.close(); c.setStrokeGray(0); c.drawPath(p); c.circle(0, 0, 3.6)
        else: sk(min(18, 7+int(n.split('x')[1])*.6), {'2': 4.4, '3': 6, '4': 7.6}[n[1]])
        c.restoreState(); T(xx+30, y-2, s, 10, True); xx += 24+pdfmetrics.stringWidth(s, 'B', 10)+28
def warn(y, lines, h=None, x=40, w=532):
    h = h or 22+15*len(lines); box(x, y, w, h, 9, 2.2); q = c.beginPath(); q.moveTo(x+14, y+h/2-11); q.lineTo(x+27, y+h/2+12); q.lineTo(x+40, y+h/2-11); q.close(); c.setFillGray(0); c.drawPath(q, fill=1); T(x+27, y+h/2-8, "!", 14, True, "c", 1)
    para(x+52, y+h-20, lines, 10, 15)
def cw(pts, col, w=2.6, dash=False):
    for ww, cc in ((w+1.4, (0, 0, 0)), (w, RGB[col])):
        c.setStrokeColorRGB(*cc); c.setLineWidth(ww); c.setDash(5, 3) if dash else c.setDash(); c.setLineJoin(1); p = c.beginPath(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; c.drawPath(p)
    c.setDash(); c.setStrokeGray(0)
def blk(x, y, w, h, t, sub=None, fill=1, size=10.5):
    c.setLineWidth(1.6); c.setStrokeGray(0); c.setFillGray(fill); c.roundRect(x, y, w, h, 7, fill=1); T(x+w/2, y+h/2+(2 if sub else -4), t, size, True, "c")
    if sub: T(x+w/2, y+h/2-11, sub, 8, a="c")
def dot(x, y): c.setFillGray(0); c.circle(x, y, 3, fill=1)

VEH = [n for n in V if not n.startswith('W:')]
wall = ['W:'+w['name'] for w in WP]; wext = ['W:'+w['name'] for w in WP if w['ext']]; win = [n for n in wall if n not in wext and n in V]; TETH = [n for n in wext if 'TETHER' in n]
ISO = (.85, -1, .55); THR = [n for n in V if n.startswith('Thruster')]; GRD = [n for n in V if n.startswith('Guard')]; ESC = [n for n in V if n.startswith('ESC ')]
CELL = [n for n in V if n.startswith('Battery cell')]; FUS = [n for n in V if n.startswith('Fuse holder')]; BUS = [n for n in V if n.startswith('Bus ')]
tot_g = sum(v[0] for v in SL.values())
def secs(t): return sum(int(v)*{'h': 3600, 'm': 60, 's': 1, 'd': 86400}[u] for v, u in re.findall(r'(\d+)\s*([dhms])', t))
tot_s = sum(secs(v[1]) for v in SL.values()); HRS = f'{tot_s//3600} h {tot_s%3600//60} min'

_c = HY['cases']; TXT = {k: f'{v:.0f}' for k, v in zip(('net_f', 'net_ff', 'net_s', 'net_sf'), (q['net_g'] for q in _c))}; TXT['bg'] = f"{_c[0]['bg_mm']:.0f}"; TXT['trim'] = f"{abs(_c[0]['trim_deg']):.1f}° nose {'up' if _c[0]['trim_deg'] > 0 else 'down'}."
# ================================================================ cover
T(PW/2, PH-98, "RC SUBMARINE", 50, True, "c"); T(PW/2, PH-124, "Assembly guide", 15, a="c")
Art([(n, O) for n in VEH+TETH+[w for w in wext if 'CABLE' in w]], (36, 168, 540, 480), (-20, 0, 8), (1, -1.25, .7), 330)
for i, (a, b) in enumerate((("321 × 292 × 187", "mm, without the tether"), (f"{HY['mass_g']/1000:.1f} kg", "ready to dive"), (HRS, f"to print, {len(SL)} plates, {tot_g:.0f} g PLA"), ("68 wires", "inside the hull"))):
    x = 40+i*135; box(x, 80, 126, 62); T(x+63, 115, a, 13 if i else 11.5, True, "c"); T(x+63, 94, b, 7.8, a="c")
T(PW/2, 52, "Checked in software only. It has not been printed, sealed or run. Follow the test steps.", 9.5, a="c", col=.3)
end()

# ================================================================ you need
T(40, PH-70, "You need", 24, True)
def icon(i, name, sub, draw):
    x = 40+(i % 4)*135; y = PH-215-(i//4)*138; box(x, y, 126, 126); c.saveState(); c.translate(x+63, y+78); c.setLineWidth(2.4); c.setStrokeGray(0); c.setFillGray(1); c.setLineCap(1); draw(); c.restoreState(); T(x+63, y+24, name, 10, True, "c"); T(x+63, y+11, sub, 7.8, a="c")
def hexkey(): c.setLineWidth(6); c.line(-22, 26, -22, -18); c.line(-22, -18, 28, -18)
def iron(): c.setLineWidth(9); c.line(8, 8, 30, 30); c.setLineWidth(3); c.line(8, 8, -16, -16); c.setLineWidth(1.6); c.rect(-30, -26, 12, 9); c.line(-30, -21.5, -18, -21.5)
def mm(): c.roundRect(-20, -28, 40, 58, 5); c.rect(-14, 10, 28, 14); c.circle(0, -8, 9); c.line(0, -8, 5, -2)
def cut(): c.setLineWidth(5); c.line(-26, -24, 6, 8); c.line(8, -26, -12, 8); c.setLineWidth(3); c.line(6, 8, 0, 26); c.line(-12, 8, 0, 26)
def wrench(): c.setLineWidth(8); c.line(-8, -8, 26, 22); c.setLineWidth(3); c.circle(-16, -15, 12); c.setFillGray(1); c.rect(-22, -30, 11, 14, fill=1, stroke=0)
def pump(): c.rect(-30, -4, 40, 15); c.line(10, 3, 26, 3); c.circle(-14, 24, 10); c.line(-14, 24, -8, 29); c.setLineWidth(4); c.line(-20, -6, -6, -26); c.line(-4, -6, 6, -24)
def spot(): c.rect(-26, -4, 52, 26); c.setLineWidth(4); c.line(-10, -4, -6, -26); c.line(10, -4, 6, -26); c.setLineWidth(1.2); c.line(-14, 9, 14, 9)
def rj(): c.rect(-18, -20, 36, 38); [c.line(-13+k*3.7, 18, -13+k*3.7, 6) for k in range(8)]; c.rect(-7, -30, 14, 10)
for i, a in enumerate((("Hex keys", "1.5, 2, 2.5, 3 mm", hexkey), ("Soldering iron", "with M2, M3, M4 insert tips", iron), ("Multimeter", "set both LM2596, find shorts", mm), ("Wire stripper", "16 to 26 AWG", cut),
                       ("WetLink wrenches", "plug 14 mm, bulkhead M10", wrench), ("Vacuum pump", "with gauge and vacuum plug", pump), ("Spot welder", "nickel strip to cells", spot), ("RJ45 crimp tool", "two tether ends", rj))): icon(i, *a)
box(40, 86, 532, 296, 12, 3); q = c.beginPath(); q.moveTo(64, 318); q.lineTo(92, 366); q.lineTo(120, 318); q.close(); c.setFillGray(0); c.drawPath(q, fill=1); T(92, 325, "!", 28, True, "c", 1)
T(134, 346, "SEAL, TEST, THEN WATER", 18, True); T(134, 326, "Never dive without the vacuum test in step 13.", 12)
para(64, 290, ["•  Lithium cells: do not solder on them. Charge on a fireproof surface and stay with them.",
  "•  Fit the three fuses last. Pull them out to switch the sub off.",
  "•  Set both LM2596 boards to 5.1 V before anything is connected to them.",
  "•  Use only stainless screws outside the hull. The 12.9 steel screws are for inside.",
  "•  Do not grease or solvent-clean the acrylic tube. Use silicone grease on O-rings only.",
  "•  Keep fingers out of the props. Test thrusters for a few seconds at a time in air.",
  "•  PLA softens near 55 °C. Do not leave the sub in a hot car.",
  "•  Inserts go in at about 220 °C. Burn risk.",
  "•  Swimming pool or calm water first, with a hand on the tether."], 10.2, 21)
end()

# ================================================================ printed parts
T(40, PH-60, "Printed parts", 22, True)
G = [("side_plate", 2), ("keel_tray", 1), ("deck_casing", 1), ("sail", 1), ("clamp_ring_upper", 2), ("clamp_ring_lower", 2), ("tether_clamp_base", 1), ("tether_clamp_cap", 1), ("prop_guard", 8), ("sled_deck", 1), ("sled_bulkhead", 1), ("battery_cradle", 1), ("ethernet_bridge", 1), ("w5500_shim", 1), ("camera_mast", 1), ("buck_b_bracket", 1), ("fit_coupon", 1)]
NM = dict(tether_clamp_base="saddle base", tether_clamp_cap="saddle cap", sled_bulkhead="bulkhead", buck_b_bracket="buck B bracket", clamp_ring_upper="upper clamp ring", clamp_ring_lower="lower clamp ring", ethernet_bridge="Ethernet bridge", w5500_shim="W5500 shim")
for i, (n, q_) in enumerate(G):
    x = 40+(i % 5)*107; y = PH-190-(i//5)*122; box(x, y, 102, 116, 7, .9); b = trimesh.load(f"{ROOT}/print/stl/{n}.stl").bounds; e = b[1]-b[0]
    Art([(n, O)], (x+4, y+22, 94, 78), b.mean(0), (.6, -1, 1.0), max(np.hypot(e[0], e[1])*.80, e[2]*1.6, 20), px=3.2, raw=True)
    T(x+51, y+10, NM.get(n, n.replace("_", " ")), 8, True, "c"); T(x+8, y+101, f"{q_}×", 12, True)
T(40, 214, "Cut by hand", 14, True)
for i, (n, t, s) in enumerate((("Foam deck", "foam deck", "1 in XPS"), ("Foam saddle", "foam saddle", "2 layers of 1 in XPS"), ("Foam keel", "foam keel", "66 × 52 × 14 mm XPS"), ("Epdm pad upper fwd", "4 clamp pads", "1 mm silicone, 18 mm wide"))):
    x = 40+i*134; box(x, 78, 129, 124, 7, .9); bb = bnd(n); e = bb[1]-bb[0]
    Art([(n, O)], (x+5, 108, 119, 88), bb.mean(0), (.6, -1, .8), max(np.hypot(e[0], e[1])*.66, e[2]*1.9)); T(x+64, 95, t, 9, True, "c"); T(x+64, 84, s, 7.8, a="c")
T(40, 54, "Foam sizes: open cad/parts/foam_deck.sc, foam_saddle.sc and foam_keel.sc, or measure them in the STEP file.", 9)
end()

# ================================================================ hardware
T(40, PH-60, "Screws and inserts", 22, True)
def chart(x, y, L, title):
    T(x, y, title, 12, True); y -= 26
    for n, q_, w in L:
        c.saveState(); c.translate(x+34, y+4)
        if 'insert' in n: ins(18, {'2': 8, '3': 10, '4': 14}[n[1]])
        elif 'nut' in n: c.setLineWidth(1.4); p = c.beginPath(); [p.moveTo(9, 0) if k == 0 else p.lineTo(9*np.cos(k*np.pi/3), 9*np.sin(k*np.pi/3)) for k in range(6)]; p.close(); c.drawPath(p); c.circle(0, 0, 4)
        else: sk(float(n.split('x')[1])*2, {'2': 5, '3': 7.5, '4': 10}[n[1]])
        c.restoreState(); T(x+76, y, f"{q_}×", 12, True); T(x+108, y, n.replace('x', '×'), 11, True); T(x+108, y-11, w, 8, col=.3); y -= 34
chart(44, PH-92, [("M3x12", 22, "end cap, dome, keel, casing, sail"), ("M3x16", 16, "thrusters"), ("M3x20", 3, "tether saddle"), ("M4x14", 8, "side plates"), ("M4x18", 4, "clamp rings"), ("M4x20", 2, "ballast"), ("M4 lock nut", 2, "ballast")], "OUTSIDE: A2 stainless only")
chart(320, PH-92, [("M2x4", 2, "GY-521"), ("M2x6", 10, "Pi, ESP32, camera"), ("M2x8", 2, "Pi with the buck B bracket"), ("M3x4", 2, "W5500"), ("M3x8", 16, "sled and internals")], "INSIDE: 12.9 steel is fine")
chart(320, PH-300, [("M2x4 insert", 14, "sled deck 10, camera mast 4"), ("M3x4 insert", 14, "sled deck, bulkhead, cradle"), ("M3x6 insert", 10, "clamp rings 8, sail 2"), ("M3x8 insert", 3, "deck casing, for the saddle"), ("M4x6 insert", 12, "clamp rings")], "HEAT-SET INSERTS")
T(40, 266, "Bought parts to have ready", 14, True)
B1 = [("Tube 3in 240", "tube"), ("Flange fwd", "2 flanges"), ("Dome", "dome"), ("End cap 7xM10", "end cap"), ("Penetrator port_h", "5 WetLinks"), ("Thruster port horizontal", "4 thrusters"), ("Ballast 200g 1", "2 ballast")]
for i, (n, t) in enumerate(B1):
    x = 40+i*76.4; box(x, 150, 72, 100, 7, .9); bb = bnd(n); e = bb[1]-bb[0]; Art([(n, O)], (x+3, 170, 66, 72), bb.mean(0), ISO, max(np.linalg.norm(e)*1.02, 10), px=3.4); T(x+36, 158, t, 8, True, "c")
B2 = [("Raspberry Pi Zero 2 W", "Pi Zero 2 W"), ("ESP32 DevKit V1", "ESP32"), ("LM2596 buck A (Pi)", "2 LM2596"), ("W5500 Ethernet", "W5500"), ("ESC port_h", "4 ESCs"), ("SOS leak board", "SOS board"), ("Fuse holder F1 thrusters", "3 fuse holders")]
for i, (n, t) in enumerate(B2):
    x = 40+i*76.4; box(x, 44, 72, 100, 7, .9); bb = bnd(n); e = bb[1]-bb[0]; Art([(n, O)], (x+3, 64, 66, 72), bb.mean(0), (.7, -1, 1.1), max(np.linalg.norm(e)*1.0, 10), px=3.4); T(x+36, 52, t, 8, True, "c")
end()

# ================================================================ print plates
T(40, PH-60, "Print", 22, True); T(118, PH-60, "PLA, 0.4 mm nozzle, 0.20 mm layers, 4 walls, 25 % gyroid, no supports", 10.5)
PL = json.load(open(ROOT+'/_work/plates/plates.json'))
for i, (k, it) in enumerate(PL.items()):
    x = 40+(i % 3)*181; y = 446-(i//3)*262; S = Scene(420, 420, line=True, ss=2)
    for n in it: S.add(f"{ROOT}/_work/plates/placed_{n}.stl", None, shade=NEW)
    S.camera((128, 128, 0), (0, 0, 1), 268, (0, 1, 0)); b = io.BytesIO(); S.shot().save(b, "PNG"); b.seek(0); c.drawImage(ImageReader(b), x, y, 170, 170); box(x+3.5, y+3.5, 163, 163, 3, 1.6)
    T(x+2, y+180, f"Plate {i+1}", 13, True); T(x+168, y+180, f"{SL[k][0]:.0f} g   {re.sub(' ?[0-9]+s$', '', SL[k][1])}", 9.5, a="r")
    cnt = collections.Counter(NM.get(re.sub(r'_\d+$', '', n) if n not in NM else n, re.sub(r'_\d+$', '', n).replace('_', ' ')) for n in it); L = [(f"{v}× " if v > 1 else "")+kk for kk, v in cnt.items()]; txt = ", ".join(L); ln = []; cur = ""
    for w_ in txt.split(", "):
        if len(cur)+len(w_) > 36: ln.append(cur); cur = ""
        cur += w_+", "
    ln.append(cur.rstrip(", "))
    for j, l in enumerate(ln[:4]): T(x+2, y-10-j*11, l, 7.8)
box(402, 184, 170, 170, 9, 1.4); para(412, 334, ["*Print plate 3 first.", "Use the fit coupon to check", "insert, screw and tether fits.", "", "In Bambu Studio switch on", "'Bridge counterbore holes'.", "Or clear blocked screw holes", "with a 3.4 mm drill.", "", "3MF files are in print/."], 9.2, 14.6)
T(40, 60, f"Total {tot_g:.0f} g and about {HRS}, estimated with a slicer profile that imitates the P2S.", 9.5)
end()

# ================================================================ 1 inserts
step(1, "Heat-set inserts", "53 inserts, iron at about 220 °C, stop when flush")
A = Art([("Clamp ring upper fwd", (-103, 0, 40), 1), ("Clamp ring lower fwd", (-103, 0, -40), 1)], (40, 380, 262, 270), (0, 0, 0), (1, -.9, .55), 260)
labels(A, [("4× M4", (0, 41, 71)), ("2× M3x6", (0, -18, 92)), ("2× M3x6 below", (0, -22, -96)), ("4× M4 ", (0, -51, -40))], 8.6, left=40, right=302)
A = Art([("Sled deck", O, 1), ("Sled bulkhead", (-40, 0, 0), 1)], (310, 380, 262, 270), (-8, 0, 0), (.55, -1, 1.1), 215)
labels(A, [("10× M2x4", (-88.7, -30.9, 11)), ("6× M3x4", (77, -33, 4.6)), ("2× M3x4", (-133.7, -33, -4))], 8.6, left=312, right=572)
A = Art([("Battery cradle", O, 1), ("Camera mast", (28, 0, 0), 1)], (40, 130, 262, 240), (72, 0, -8), (.9, -1, .8), 125)
labels(A, [("6× M3x4", (96.2, 31, -1.5)), ("4× M2x4", (150, 10.5, 0))], 8.6, left=40, right=302)
A = Art([("Deck casing", (0, 0, -10), 1), ("Sail", (0, 0, 20), 1)], (310, 130, 262, 240), (0, 0, 72), (.5, -1, -.9), 200, up=(0, 0, -1))
labels(A, [("3× M3x8", (-54, 0, 56)), ("2× M3x6", (38, 0, 98))], 8.6, left=312, right=572)
para(48, 100, ["Push each insert in from the open end of its hole until it is flush.", "Check each one with a screw by hand before you go on."], 9.2, 16)
end()

# ================================================================ 2 battery
step(2, "Battery pack", "3 groups in series, 2 cells each. Spot weld the nickel, never solder on a cell.")
def cell(x, y, up):
    c.setLineWidth(1.6); c.setStrokeGray(0); c.setFillGray(1); c.roundRect(x, y, 44, 130, 6, fill=1); c.setFillGray(.88); c.roundRect(x, y+(100 if up else 0), 44, 30, 6, fill=1); T(x+22, y+(108 if up else 8), "+", 18, True, "c"); T(x+22, y+(8 if up else 108), "−", 18, True, "c")
for g in range(3):
    for k in range(2): cell(70+g*150+k*50, 440, g % 2 == 0)
    tag(70+g*150+47, 501, f"group {g+1}", 9)
c.setFillGray(.6)
for x, y, w in ((66, 578, 102), (66, 424, 252), (216, 578, 252), (366, 424, 102)): c.setFillGray(.72); c.setLineWidth(1.2); c.rect(x, y, w, 10, fill=1)
blk(150, 300, 240, 62, "3S 20 A protection board"); [T(x, 350, t, 8.6, True, "c") for x, t in ((170, "B+"), (230, "B2"), (300, "B1"), (370, "B−"))]; [T(x, 304, t, 8.6, True, "c") for x, t in ((200, "P+"), (340, "P−"))]
cw([(417, 424), (417, 385), (370, 385), (370, 362)], 'black'); cw([(192, 424), (192, 396), (230, 396), (230, 362)], 'yellow'); cw([(480, 583), (500, 583), (500, 372), (300, 372), (300, 362)], 'blue') ; cw([(468, 583), (482, 583)], 'blue'); cw([(66, 583), (48, 583), (48, 372), (170, 372), (170, 362)], 'red')
T(62, 594, "11.1 V", 9, True); T(150, 410, "7.4 V", 9, True); T(470, 594, "3.7 V", 9, True); T(425, 410, "0 V", 9, True)
cw([(200, 300), (200, 262)], 'red'); cw([(340, 300), (340, 262)], 'black'); T(180, 249, "to F1, F2 and F3", 9, True, "c"); T(322, 249, "to NEG bus and both bucks", 9, True, "c")
box(400, 130, 172, 112, 8, 1.2); para(410, 224, ["*Charge lead", "Solder the owned barrel", "jack lead to P+ and P−.", "Insulate it and tuck it", "beside the pack. Charge", "with the sled out."], 9.2, 15)
warn(130, ["Follow the pin names printed on your board if they differ.", "Check 9 to 12.6 V at P+ and P−. Then tape both ends.", "The protection board is not in the CAD. It must fit the", "5 mm gap at the front end of the cradle. Check first."], 100, 40, 348)
para(48, 96, ["Put insulating rings on every positive end. All six cells must be the same type, age and charge.", "Match the cells to within 0.05 V before you join them."], 9.6, 16)
end()

# ================================================================ 3 sled frame
step(3, "Sled", "bolt the bulkhead on before any board"); hw([("M3x8", 8), ("M3x8 cradle", 0)][:1])
ds = scr('M3x8', lambda p: abs(p[1]) > 30 and p[0] > 0 and p[2] < 2); bs_ = scr('M3x8', lambda p: p[0] < -90 and abs(p[1]) > 30); ms_ = scr('M3x8', lambda p: p[0] > 98 and abs(p[1]) > 15 and p[2] < -5)
A = Art([("Sled deck", O), ("Sled bulkhead", (-42, 0, -6), 1), ("Battery cradle", (0, 0, -58), 1), ("Camera mast", (48, 0, -20), 1)]+[(n, (0, 0, 34)) for n in ds+bs_]+[(n, (78, 0, -20)) for n in ms_]+[(n, (0, 0, -58)) for n in CELL], (40, 150, 532, 480), (6, 0, -18), (.75, -1, .75), 262)
labels(A, [("bulkhead", (-139, 18, 26)), ("sled deck", (-50, -30, 1)), ("camera mast", (151, -20, -10)), ("cradle with the pack", (60, -35, -72)), ("2× M3x8", C(bs_[0], (0, 0, 34))), ("4× M3x8", C(ds[0], (0, 0, 34))), ("2× M3x8 ", C(ms_[0], (78, 0, -20)))])
for p in ((-93.7, -33.4), (19.5, -31), (96.2, -31)): arrow(A((*p, 28)), A((*p, 8)))
arrow(A((60, -31, -30)), A((60, -31, -8))); arrow(A((-122, -33, -8)), A((-103, -33, -6)))
para(48, 118, ["Lay the pack in the cradle, then bolt the cradle under the deck. The mast goes on the front of the cradle.", "The Pi and ESP32 posts sit over the two bulkhead screws, so those screws must go in now."], 9.8, 17)
end()

# ================================================================ 4 power parts
step(4, "Power parts", "ESCs and buses under the deck, fuses and buck A on top"); lm = scr('M3x8', lambda p: 3 < p[2] < 8 and -20 < p[0] < 20 and p[1] > 5); hw([("M3x8", 2), ("zip tie", 4)])
base = ["Sled deck", "Sled bulkhead", "Battery cradle", "Camera mast"]+ds+bs_+ms_+CELL
A = Art([(n, O) for n in base]+[("LM2596 buck A (Pi)", (0, 0, 40), 1)]+[(n, (0, 0, 62)) for n in lm]+[(n, (0, 0, 40), 1) for n in FUS], (40, 400, 532, 235), (0, 0, 18), (.55, -1, 1.0), 158)
labels(A, [("buck A, set to 5.1 V", C("LM2596 buck A (Pi)", (0, 0, 40))), ("2× M3x8", C(lm[0], (0, 0, 62))), ("F1  15 A", C(FUS[0], (0, 0, 40))), ("F2  3 A", C(FUS[1], (0, 0, 40))), ("F3  3 A", C(FUS[2], (0, 0, 40)))])
A = Art([(n, O) for n in base]+[(n, (0, 0, -46), 1) for n in ESC+BUS], (40, 150, 532, 240), (0, 0, -26), (.55, -1, -.95), 165)
labels(A, [("ESC PH", C("ESC port_h", (0, 0, -46))), ("ESC PV", C("ESC port_v", (0, 0, -46))), ("ESC SH", C("ESC stbd_h", (0, 0, -46))), ("ESC SV", C("ESC stbd_v", (0, 0, -46))), ("POS bus", C("Bus POS WAGO 221-415", (0, 0, -46))), ("NEG bus", C("Bus NEG WAGO 221-415", (0, 0, -46)))])
para(48, 122, ["Set both LM2596 to 5.1 V on the bench first. The screw turns many times before the voltage moves.", "Zip-tie the ESC stacks through the slots in the deck. Hot-glue the fuse holders and buses in place.", "PH and SH push forward and back. PV and SV push up and down. P is port, S is starboard. Leave the fuses out."], 9.4, 16)
end()

# ================================================================ 5 boards
step(5, "Boards", "Pi, ESP32 and motion sensor"); piS = scr('M2x6', lambda p: p[1] > 25); es = scr('M2x6', lambda p: p[1] < -3 and p[2] > 8 and p[0] < 0); gy = scr('M2x4'); hw([("M2x6", 6), ("M2x4", 2)])
b5 = base+["LM2596 buck A (Pi)"]+lm+FUS+ESC+BUS
A = Art([(n, O) for n in b5]+[("Raspberry Pi Zero 2 W", (0, 0, 38), 1), ("ESP32 DevKit V1", (0, 0, 38), 1), ("GY-521 IMU", (0, 0, 38), 1)]+[(n, (0, 0, 66)) for n in piS+es+gy], (40, 150, 532, 485), (-20, 0, 20), (.45, -1, 1.05), 212)
labels(A, [("Pi Zero 2 W, pins up", C("Raspberry Pi Zero 2 W", (0, 0, 38))), ("ESP32, USB to the rear", (-85, -19, 50)), ("GY-521", C("GY-521 IMU", (0, 0, 38))), ("2× M2x6", C(piS[1], (0, 0, 66))), ("4× M2x6", C(es[0], (0, 0, 66))), ("2× M2x4", C(gy[1], (0, 0, 66)))])
for p in ((-65, -19), (-26, -33)): arrow(A((*p, 36)), A((*p, 16)))
para(48, 118, ["Leave the two inner Pi screws out. They also hold the buck B bracket in the next step.", "Flash the microSD card and test the Pi on the bench before you fit it."], 9.8, 17)
end()

# ================================================================ 6 buck B
step(6, "Second supply", "buck B, both capacitors and the leak board"); b8 = scr('M2x8'); hw([("M2x8", 2), ("zip tie", 2)])
b6 = b5+["Raspberry Pi Zero 2 W", "ESP32 DevKit V1", "GY-521 IMU"]+piS+es+gy
A = Art([(n, O) for n in b6]+[("Buck B bracket", (0, 0, 34), 1), ("LM2596 buck B (ESP32)", (0, 0, 72), 1), ("Capacitor C1", (0, 0, 62), 1), ("Capacitor C2", (0, 0, 62), 1), ("SOS leak board", (0, 0, 58), 1)]+[(n, (0, 0, 78)) for n in b8], (40, 150, 532, 485), (-20, 0, 36), (.6, -1, .75), 222)
labels(A, [("buck B, set to 5.1 V", C("LM2596 buck B (ESP32)", (0, 0, 72))), ("bracket", (-60, 5, 45)), ("C1 and C2, 1000 µF", C("Capacitor C2", (0, 0, 62))), ("SOS leak board", C("SOS leak board", (0, 0, 58))), ("2× M2x8", C(b8[0], (0, 0, 78)))])
arrow(A((-60, 4, 76)), A((-60, 4, 60))); arrow(A((-88.5, 7.5, 34)), A((-88.5, 7.5, 16)))
para(48, 118, ["Slide buck B into the slot on edge. Zip-tie the capacitors through the slots in the shelf.", "Stick the leak board to its shelf with hot glue. Capacitor stripe is minus. It must go to the black wire."], 9.8, 17)
end()

# ================================================================ 7 ethernet
step(7, "Ethernet bridge and camera"); br = scr('M3x8', lambda p: p[2] > 3 and 25 < p[0] < 90 and abs(p[1]) > 30); w3 = scr('M3x4'); cs = scr('M2x6', lambda p: p[0] > 100); hw([("M3x8", 4), ("M3x4", 2), ("M2x6", 4)])
b7 = b6+["Buck B bracket", "LM2596 buck B (ESP32)", "Capacitor C1", "Capacitor C2", "SOS leak board"]+b8
A = Art([(n, O) for n in b7]+[("Ethernet bridge", (0, 0, 36), 1), ("W5500 shim", (0, 0, 54), 1), ("W5500 Ethernet", (0, 0, 72), 1), ("Camera Module 3 Wide", (34, 0, 0), 1)]+[(n, (0, 0, 52)) for n in br]+[(n, (0, 0, 98)) for n in w3]+[(n, (54, 0, 0)) for n in cs], (40, 150, 532, 485), (34, 0, 28), (.75, -1, .75), 260)
labels(A, [("bridge", (70, -30, 50)), ("shim", (80, -12, 75)), ("W5500", C("W5500 Ethernet", (0, 0, 72))), ("Camera 3 Wide", C("Camera Module 3 Wide", (34, 0, 0))), ("4× M3x8", C(br[-1], (0, 0, 52))), ("2× M3x4", C(w3[0], (0, 0, 98))), ("4× M2x6", C(cs[0], (54, 0, 0)))])
arrow(A((60, -26, 50)), A((60, -26, 28)));
para(48, 118, ["Run the 300 mm camera cable from the Pi, under the bridge, to the camera. Check the contact side first.", "Do not cover the RJ45 socket. It faces the rear."], 9.1, 17)
end()

# ================================================================ 8 wiring
step(8, "Wire the sled", "68 wires. This is where they run; the next pages show what goes where.")
A = Art([(n, O) for n in b7+["Ethernet bridge", "W5500 shim", "W5500 Ethernet", "Camera Module 3 Wide"]+br+w3+cs+[w for w in win if w != 'W:fitting']], (40, 385, 532, 290), (8, 0, 6), (.55, -1, 1.15), 118)
labels(A, [("Pi header", (-60, 31, 15)), ("ESP32 pins", (-60, -30, 12)), ("fuses", C(FUS[0])), ("leak probe, front", (118, -6, -30)), ("W5500", (70, 0, 34))])
A = Art([(n, O) for n in b7+["Ethernet bridge", "W5500 shim", "W5500 Ethernet", "Camera Module 3 Wide"]+[w for w in win if w != 'W:fitting']], (40, 118, 532, 262), (-8, 0, -4), (.4, -1, -1.0), 112)
labels(A, [("motor wires to the end cap", (-120, -10, -12)), ("POS bus", C(BUS[0])), ("NEG bus", C(BUS[1])), ("ESCs", C(ESC[2])), ("leak probe, middle", (6, 0, -34))])
para(48, 92, ["Order: buses and fuses first, then the two 5 V supplies, then signals. Tie bundles every 40 mm.", "Leave the motor and tether ends long until step 10. Nothing may stick out past the bulkhead rim."], 9.2, 16)
end()

# ================================================================ power diagram
T(40, PH-60, "Power", 24, True); T(128, PH-60, "three fused feeds straight from the pack", 11, col=.3)
blk(40, 560, 96, 100, "Pack", "3S2P, 11.1 V"); T(88, 580, "+           −", 13, True, "c")
for y, f, a, col in ((655, "F1", "15 A", 0), (455, "F2", "3 A", 1), (300, "F3", "3 A", 1)): blk(200, y-20, 62, 40, f, a)
cw([(66, 660), (66, 690), (180, 690), (180, 655), (200, 655)], 'red', 4); T(112, 696, "BAT+  16 AWG", 8.4, True)
cw([(50, 560), (50, 455), (200, 455)], 'red', 3); T(68, 461, "FEED F2 20 AWG", 7.6, True); cw([(62, 560), (62, 300), (200, 300)], 'red', 3); T(70, 306, "FEED F3 20 AWG", 7.6, True)
cw([(262, 655), (320, 655)], 'red', 4); blk(320, 634, 84, 42, "POS bus", "5 ports"); cw([(120, 560), (120, 530), (270, 530), (270, 590), (320, 590)], 'black', 4); T(176, 518, "BAT−  16 AWG", 8.4, True); blk(320, 569, 84, 42, "NEG bus", "5 ports", .9)
for i, n in enumerate(("PH", "PV", "SH", "SV")):
    y = 688-i*44; blk(470, y-16, 46, 34, "ESC", n, size=9); c.setLineWidth(1.6); c.setFillGray(1); c.circle(560, y, 13, fill=1); T(560, y-4, "M", 10, True, "c")
    for k, cc in enumerate(('yellow', 'green', 'blue')): cw([(516, y+7-k*7), (548, y+7-k*7)], cc, 1.8)
    cw([(404, 662-i*5), (430+i*6, 662-i*5), (430+i*6, y+6), (470, y+6)], 'red', 2); cw([(404, 597-i*5), (436+(3-i)*6+18, 597-i*5), (436+(3-i)*6+18, y-6), (470, y-6)], 'black', 2)
for y, D, C_, n, load, pins in ((455, "D1", "C1", "Buck A", "Pi Zero 2 W", "pin 2 (5V), pin 6 (GND)"), (300, "D2", "C2", "Buck B", "ESP32", "VIN, GND")):
    cw([(262, y), (292, y)], 'red', 3); c.setLineWidth(1.6); c.setFillGray(1); c.rect(292, y-8, 30, 16, fill=1); c.setFillGray(.7); c.rect(312, y-8, 5, 16, fill=1); T(307, y+13, D+" SB560", 8.6, True, "c"); T(307, y-19, "band to buck", 7.4, a="c")
    cw([(322, y), (400, y)], 'red', 3); blk(400, y-34, 66, 56, n, "5.1 V"); cw([(466, y), (506, y)], 'red', 2.4); cw([(466, y-22), (506, y-22)], 'black', 2.4); blk(506, y-36, 66, 54, load, None, size=8.2); T(539, y-46, pins, 6.8, a="c")
    c.setLineWidth(2.4); x = 362; dot(x, y); c.setStrokeGray(0); c.setLineWidth(1.4); c.line(x, y, x, y-26); c.setLineWidth(2.4); c.line(x-11, y-26, x+11, y-26); c.line(x-11, y-32, x+11, y-32); c.setLineWidth(1.4); c.line(x, y-32, x, y-60); dot(x, y-60); T(x-14, y-40, C_, 9, True, "r"); T(x-14, y-50, "1000 µF", 7.4, a="r")
    cw([(130, 560), (130, 545), (150 if y > 400 else 162, 545), (150 if y > 400 else 162, y-60), (433, y-60), (433, y-34)], 'black', 2.6); T(176, y-55, "BUCK "+n[-1]+" IN−  20 AWG", 8, True)
    dot(x, y-60)
warn(116, ["Fuses out until step 9 is done. Check + to − on both buses and both bucks for shorts first.", "Diode band points at the buck. Capacitor stripe goes to minus.", "Four thrusters at full power draw more than F1 allows. Limit total throttle in firmware."], 74)
T(40, 92, "In a thruster surge the pack voltage dips. D1 and D2 stop the capacitors draining back, so both computers stay up.", 8.8); T(40, 76, "If one buck fails, only its own computer goes down.", 8.8)
end()

# ================================================================ signal diagram
T(40, PH-60, "Signals", 24, True); T(148, PH-60, "26 AWG. Join the pins with the same colour.", 11, col=.3)
def conn(x, y, w, t, rows, x2, y2, w2, t2, rows2, note=None):
    """two pin columns joined by coloured wires: rows = [(pin a, pin b, colour)]"""
    h = 20*len(rows)+26; box(x, y-h, w, h, 7, 1.5); T(x+w/2, y-15, t, 10, True, "c"); box(x2, y2-h, w2, h, 7, 1.5); T(x2+w2/2, y2-15, t2, 10, True, "c")
    for i, (a, b, col) in enumerate(rows):
        yy = y-34-i*20; T(x+w-8, yy-3, a, 8.6, a="r"); T(x2+8, yy-3, b, 8.6); cw([(x+w, yy), (x2, yy)], col, 2.6)
    if note: T(x, y-h-13, note, 8.2, col=.25)
conn(40, 710, 110, "ESCs", [("PH signal", "D25", 'white'), ("PV signal", "D26", 'yellow'), ("SH signal", "D27", 'blue'), ("SV signal", "D14", 'green')], 210, 710, 82, "ESP32", None, "ESC grounds already join at the NEG bus.")
conn(330, 710, 100, "GY-521", [("VCC", "3V3", 'red'), ("GND", "GND 2", 'black'), ("SCL", "D13", 'yellow'), ("SDA", "D33", 'blue')], 490, 710, 82, "ESP32", None)
conn(40, 566, 110, "Pi Zero", [("pin 8 TXD", "D34", 'yellow'), ("pin 10 RXD", "D32", 'green')], 210, 566, 82, "ESP32", None, "Commands between the two computers.")
conn(330, 566, 100, "Pack", [("Buck A IN+", "VP", 'orange')], 490, 566, 82, "ESP32", None, "Solder 100k in the wire and 22k from VP to GND.")
conn(40, 456, 110, "Pi Zero", [("pin 17 3V3", "3V3", 'red'), ("pin 20 GND", "GND", 'black'), ("pin 19 MOSI", "MOSI", 'blue'), ("pin 21 MISO", "MISO", 'green'), ("pin 23 SCLK", "SCLK", 'yellow'), ("pin 24 CE0", "CS", 'white'), ("pin 22", "INT", 'purple'), ("pin 18", "RST", 'gray')], 210, 456, 82, "W5500", None)
conn(330, 456, 100, "Pi Zero", [("pin 1 3V3", "VCC", 'red'), ("pin 9 GND", "GND", 'black'), ("pin 11 GPIO17", "LEAK", 'white')], 490, 456, 82, "SOS board", None)
conn(330, 352, 100, "ESP32", [("D35", "LEAK", 'orange')], 490, 352, 82, "SOS board", None, "One leak signal, read by both computers.")
box(40, 100, 532, 138, 9, 1.4); T(54, 218, "Leak probes, at the bottom of the tube", 11, True)
para(54, 198, ["*Channel A   Two SOS kit probes on the lowest line, one front, one rear.", "*Channel B   Two bare tinned tips, 5 mm apart, in the middle: VN and D4.", "Channel B needs no board, so it still works if the SOS board or the Pi fails.", "Drive D4 only while reading, so the tips do not corrode.", "Water on either channel must stop the thrusters and warn the pilot. That is a firmware job."], 9, 18)
T(40, 78, "The firmware is not part of this package. These pins are what it has to use.", 9)
end()

# ================================================================ tether wiring
T(40, PH-60, "Tether", 24, True); T(138, PH-60, "one cable, two separate links", 11, col=.3)
blk(40, 470, 120, 170, ""); blk(452, 470, 120, 170, ""); T(100, 618, "Hull end", 11, True, "c"); T(512, 618, "Surface end", 11, True, "c")
c.setLineWidth(1.6); c.setFillGray(.95); c.roundRect(190, 500, 232, 112, 40, fill=1); T(306, 596, "7.6 mm tether, 4 pairs", 9.6, True, "c")
rows = [("pair 1", 'orange', "W5500 RJ45 pins 1, 2", "RJ45 pins 1, 2"), ("pair 2", 'green', "W5500 RJ45 pins 3, 6", "RJ45 pins 3, 6"), ("pair 3", 'blue', "D17 and GND 2", "adapter RXD and GND"), ("pair 4", 'yellow', "D16", "adapter TXD")]
for i, (n, col, a, b) in enumerate(rows):
    y = 580-i*20; cw([(160, y), (452, y)], col, 3); T(306, y+4, n, 7.8, True, "c")
for x, L in ((100, [r[2] for r in rows]), (512, [r[3] for r in rows])):
    for i, s in enumerate(L): T(x, 577-i*20, s, 7.4, a="c")
c.setFillGray(1); c.setStrokeGray(0); c.setLineWidth(1.4); c.rect(166, 535, 22, 10, fill=1); c.rect(166, 515, 22, 10, fill=1); T(177, 501, "470 Ω", 7.6, True, "c")
T(100, 652, "to the Pi (video, control)", 8.6, True, "c"); T(100, 480, "to the ESP32 (backup)", 8.6, True, "c"); T(512, 652, "laptop network port", 8.6, True, "c"); T(512, 480, "CP2102 at 3.3 V, USB", 8.6, True, "c")
warn(380, ["Set the USB adapter to 3.3 V. 5 V will damage the ESP32.", "Colours are for reading this page. Use the pair colours of your cable and write them down.", "The backup link is slow. Start at 57600 baud and lower it if you see errors on a long tether."], 74)
T(40, 344, "Why two links", 13, True); para(40, 322, ["The Ethernet link needs the Pi, the W5500 and two good pairs. The backup link goes straight to the ESP32,", "which also runs the thrusters. If video or the Pi dies, the pilot can still bring the sub home.", "If both links go quiet for 2 seconds, the firmware must stop the thrusters. The sub then floats up by itself."], 9.6, 17)
T(40, 246, "Hull end, in order", 13, True); para(40, 224, ["1.  Fit the penetrator on the tether (step 10) and leave 250 mm of cable inside.", "2.  Strip 60 mm of jacket. Do not untwist pairs 1 and 2 more than 12 mm.", "3.  Crimp the RJ45 plug on pairs 1 and 2. Leave plug pins 4, 5, 7 and 8 empty.", "4.  Splice pairs 3 and 4 to the ESP32 wires with the 470 Ω resistors. Heat-shrink each joint.", "5.  Test both links on the bench with the full 10 m before you close the hull."], 9.8, 19)
end()

# ================================================================ wire list, 2 pages
INW = [w for w in WP if not w['ext']]
def wl(rows, title, k0, note):
    T(40, PH-56, title, 20, True); y = PH-84; X = (40, 66, 150, 288, 432, 486, 532)
    for x, h in zip(X, ("#", "wire", "from", "to", "AWG", "mm", "")): T(x, y, h, 8.6, True)
    c.setLineWidth(1); c.setStrokeGray(0); c.line(40, y-5, 572, y-5); y -= 18; st = min(17.4, 590/len(rows))
    for i, w in enumerate(rows):
        if i % 2: c.setFillGray(.95); c.rect(38, y-4.6, 536, st, fill=1, stroke=0)
        T(X[0], y, str(k0+i), 8.4, True); T(X[1], y, w['name'], 8.4, True); T(X[2], y, w['fr'], 8.2); T(X[3], y, w['to'], 8.2); T(X[4], y, str(w['awg']), 8.2); T(X[5], y, '%.0f'%w['length_mm'], 8.2)
        col = RGB[w['color']] if not w['name'].startswith('TETHER') else (.98, .8, .2); c.setFillColorRGB(*col); c.setStrokeGray(0); c.setLineWidth(.8); c.rect(X[6], y-1.5, 38, 7.5, fill=1); y -= st
    para(40, 58, note, 8.6, 13)
wl(INW[:34], "Wire list 1: power and control", 1, ["Lengths are the routed path in the CAD. Cut each wire 20 mm longer, then trim. 22 AWG runs can be 20 AWG."])
end()
wl(INW[34:], "Wire list 2: sensors, network, motors", 35, ["Outside the hull there are also 4 thruster cables and the tether. PROBE A uses the leads that come with the SOS board."])
end()

# ================================================================ 9 first power
step(9, "First power, on the bench", "sled open, props clear, thrusters not connected yet")
rows = [("1", "All fuses out. Beep-test + to − on the buses and both bucks.", "no short"), ("2", "Fit F3 (3 A). Only the ESP32 lights up.", "5.0 to 5.2 V at VIN"), ("3", "Fit F2 (3 A). Only the Pi starts.", "5.0 to 5.2 V at pin 2"), ("4", "Pull F2: the ESP32 stays on. Pull F3 instead: the Pi stays on.", "separate supplies"),
        ("5", "Fit F1 (15 A). The ESCs get power.", "11 to 12.6 V on POS bus"), ("6", "Touch a damp finger on each leak probe: front, rear, middle.", "3 alarms"), ("7", "Unplug the network cable. Send a command on the USB adapter.", "ESP32 answers"), ("8", "Pull all three fuses.", "sub is off")]
y = PH-150
for n, a, b in rows:
    box(40, y-34, 532, 50, 8, 1.1); T(62, y-15, n, 20, True, "c"); T(88, y-11, a, 9.8); c.setLineWidth(1.6); c.rect(430, y-17, 14, 14); T(450, y-13, b, 8.2, True); y -= 58
warn(96, ["Steps 6 and 7 need your firmware running on the ESP32 and the Pi.", "Something hot, or a fuse blows? Pull all fuses and go back to the wire list.", "Closed hull in air: 10 minutes at most, thrusters off, never in the sun."], 76)
end()

# ================================================================ 10 penetrators
PEN = [n for n in V if n.startswith('Penetrator ') or n.startswith('Tether penetrator')]
step(10, "Cable penetrators", "do the four thruster cables and the tether"); 
A = Art([("End cap 7xM10", O), ("Vent plug", O), ("Payload port blank", O), ("Payload port nut", O)]+[(n, O, 1) for n in PEN], (40, 372, 532, 275), (-140, 0, 0), (-1, .001, .06), 112)
labels(A, [("tether", (-157, 0, 21)), ("PH", (-157, 18.2, 10.5)), ("PV", (-157, 18.2, -10.5)), ("SH", (-157, -18.2, 10.5)), ("SV", (-157, -18.2, -10.5)), ("vent", (-138, 0, -21)), ("blank", (-145, 0, 0)), ("end cap", (-133, 38, 24))])
T(306, 660, "end cap seen from behind the sub", 9, a="c", col=.3)
# section of a WetLink
y = 262; c.setFillGray(.82); c.setStrokeGray(0); c.setLineWidth(1.5); c.rect(250, y-62, 26, 38, fill=1); c.rect(250, y+24, 26, 38, fill=1)
c.setFillColorRGB(*NEW); c.rect(276, y-32, 34, 64, fill=1); c.rect(216, y-22, 60, 44, fill=1); c.rect(310, y-24, 60, 48, fill=1); c.setFillGray(.5); c.rect(222, y-38, 22, 76, fill=1); c.setFillColorRGB(*NEW); c.rect(370, y-30, 26, 60, fill=1)
c.setFillGray(.15); c.roundRect(120, y-11, 380, 22, 3, fill=1); c.setFillGray(0)
for yy in (y-29, y+29): c.circle(272, yy, 4.6, fill=1)
c.setFillGray(.35); c.rect(322, y-20, 36, 9, fill=1); c.rect(322, y+11, 36, 9, fill=1)
tag(110, 318, "inside the hull", 9, "l"); tag(500, 318, "water", 9, "r"); tag(180, 196, "nut", 9, "r", (228, y-36)); tag(263, 180, "end cap", 9, "c", (263, y-56)); tag(300, 340, "O-ring, greased", 9, "c", (272, y+29)); tag(352, 196, "seal", 9, "c", (340, y-16)); tag(440, 196, "plug", 9, "c", (384, y-26)); tag(440, 340, "cable", 9, "c", (430, y+10))
para(48, 158, ["1.  Slide plug and seal on the cable. Leave 150 mm of cable inside for the motors and 250 mm for the tether.", "2.  Tighten the body in the end cap to 3.5 N·m, then the plug to about 14 N·m.", "3.  Pull hard on each cable. It must not move. Tug-test again after one day.", "4.  Fit the blank in the centre and the vent below it. Solder three motor wires to each ESC."], 9.6, 18)
T(48, 78, "Use the 7.5 mm WetLink for all five. The thruster cable is 7.0 mm and the tether 7.6 mm.", 9.6, True)
end()

# ================================================================ 11 flanges
step(11, "O-rings, flanges and dome"); fl = scr('M3x12', lambda p: p[0] < -125); fd = scr('M3x12', lambda p: p[0] > 125); hw([("M3x12", 12)])
A = Art([("Flange aft", (20, 0, 0)), ("End cap 7xM10", (-38, 0, 0), 1), ("Vent plug", (-38, 0, 0)), ("Payload port blank", (-38, 0, 0))]+[(n, (-38, 0, 0)) for n in PEN]+[(n, (-72, 0, 0)) for n in fl], (40, 390, 532, 245), (-130, 0, 0), (-1, -.95, .5), 125)
labels(A, [("aft flange", C("Flange aft", (20, -30, 20))), ("face O-ring on this side", (-107.5, 30, 24)), ("end cap", C("End cap 7xM10", (-38, 0, 38))), ("6× M3x12", C(fl[4], (-72, 0, 0)))])
A = Art([("Flange fwd", (-20, 0, 0)), ("Dome", (34, 0, 0), 1), ("Dome ring", (62, 0, 0), 1)]+[(n, (90, 0, 0)) for n in fd], (40, 140, 532, 245), (150, 0, 0), (1, -.95, .5), 125)
labels(A, [("forward flange", C("Flange fwd", (-20, -30, 20))), ("dome", C("Dome", (34, 0, 20))), ("ring", C("Dome ring", (62, -40, 0))), ("6× M3x12", C(fd[4], (90, 0, 0)))])
para(48, 112, ["Wipe every groove and O-ring with a lint-free cloth. One hair is enough to leak. Grease the O-rings thinly.", "Two radial O-rings on each flange, one face O-ring under the end cap and one under the dome.", "Tighten the six screws a little at a time, in a star, until the flange touches all round."], 9.6, 17)
end()

# ================================================================ 12 close hull
step(12, "Close the hull", "the sled bolts to the aft flange, then the tube slides over it"); bf = scr('M3x8', lambda p: p[0] < -90 and abs(p[2]) > 30); hw([("M3x8", 2)])
SLED = b7+["Ethernet bridge", "W5500 shim", "W5500 Ethernet", "Camera Module 3 Wide"]+br+w3+cs
AFT = ["Flange aft", "End cap 7xM10", "Vent plug", "Payload port blank"]+PEN+fl; FWD = ["Flange fwd", "Dome", "Dome ring"]+fd
A = Art([(n, (-42, 0, 0)) for n in AFT]+[(n, O) for n in SLED]+[(n, O) for n in win if n != 'W:fitting']+[(n, (14, 0, 0)) for n in bf], (40, 408, 532, 232), (-30, 0, 0), (.6, -1, .5), 125)
labels(A, [("aft flange", C("Flange aft", (-42, -30, 25))), ("bulkhead", (-97, -25, 26)), ("2× M3x8", C(bf[0], (14, 0, 0))), ("desiccant beside the pack", (60, -34, -6))]); arrow(A((-104, -38, -12)), A((-126, -38, -12)))
A = Art([(n, (-84, 0, 0)) for n in AFT+SLED]+[("Tube 3in 240", (150, 0, 0), 1)]+[(n, (208, 0, 0), 0) for n in FWD], (40, 150, 532, 250), (80, 0, 0), (.45, -1, .4), 250)
labels(A, [("sled", (-60, -20, 10)), ("tube", (150, -44, 0)), ("dome end", (330, -40, 10))]); arrow(A((22, -44, -52)), A((-22, -44, -52))); arrow(A((290, -44, -52)), A((262, -44, -52)))
para(48, 122, ["No wire may cross an O-ring. Slide the tube straight on. Push the locking cord into each flange.", "Leave the vent plug out while you push the last flange in, or trapped air will push it back.", "Pack 1 or 2 fresh desiccant bags. Then fit the vent."], 9.5, 17)
end()

# ================================================================ 13 vacuum
step(13, "Vacuum test", "do this every time the hull has been open")
A = Art([(n, O) for n in AFT+FWD+["Tube 3in 240"]], (40, 430, 330, 200), (0, 0, 0), (-1, -.9, .45), 190)
v = A((-139, 0, -21)); c.setLineWidth(5); c.setStrokeGray(0); p = c.beginPath(); p.moveTo(*v); p.curveTo(v[0]-10, v[1]-70, 300, 400, 420, 470); c.drawPath(p); c.setLineWidth(2.4); c.setStrokeGray(1); c.drawPath(p); c.setStrokeGray(0)
tag(60, 414, "vacuum plug in the vent port", 9.4, "l", v)
c.setLineWidth(2); c.setFillGray(1); c.circle(480, 540, 62, fill=1); T(480, 520, "inHg", 10, a="c")
for k in range(0, 31, 5):
    t = np.radians(225-k*9); c.setLineWidth(1.6); c.line(480+52*np.cos(t), 540+52*np.sin(t), 480+60*np.cos(t), 540+60*np.sin(t)); T(480+42*np.cos(t), 537+42*np.sin(t), str(k), 7.6, a="c")
t = np.radians(225-90); c.setLineWidth(3); c.line(480, 540, 480+46*np.cos(t), 540+46*np.sin(t)); dot(480, 540); c.setLineWidth(2); c.setFillGray(1); c.rect(420, 455, 90, 20, fill=1); T(465, 461, "hand pump", 8.6, True, "c")
for i, (a, b) in enumerate((("Pump to 10 inHg", "about 0.34 bar below the room"), ("Wait 15 minutes", "keep the temperature steady"), ("Loses 1 inHg or less: pass", "write the numbers down"), ("Loses more: stop", "open, clean and regrease every O-ring, repeat"))):
    y = 356-i*50; box(40, y-14, 532, 42, 8, 1.2); T(62, y, str(i+1), 18, True, "c"); T(90, y+7, a, 11.5, True); T(90, y-7, b, 9); c.setLineWidth(1.6); c.rect(540, y, 16, 16)
warn(96, ["Then test the leak alarm: put 5 drops of water at the probes with the hull open, and dry it.", "Last test: hang the closed hull with F1, F2 and F3 out in a bucket for 30 minutes. Look inside.", "Any drop inside means no dive."], 76)
end()

# ================================================================ 14 rings
RING = [n for n in V if n.startswith('Clamp ring')]; PAD = [n for n in V if n.startswith('Epdm')]; HULL = AFT+FWD+["Tube 3in 240"]
step(14, "Clamp rings"); m18 = scr('M4x18'); hw([("M4x18", 4)])
off = lambda n: (0, 0, 46) if 'upper' in n else (0, 0, -46)
A = Art([(n, O) for n in HULL]+[(n, off(n), 1) for n in RING]+[(n, tuple(np.array(off(n))*.55)) for n in PAD]+[(n, (0, 0, 84)) for n in m18], (40, 150, 532, 485), (0, 0, 10), ISO, 290)
labels(A, [("upper ring", (103, -40, 86)), ("lower ring", (103, -40, -86)), ("1 mm pad", (103, -20, 66)), ("4× M4x18", C(m18[1], (0, 0, 84))), ("103 mm from the tube middle", (-103, -44, -8))])
arrow(A((-103, -51, 96)), A((-103, -51, 66))); arrow(A((-103, 0, -110)), A((-103, 0, -80)))
para(48, 118, ["Stick a pad in each half ring. Set the rings 206 mm apart, centre to centre, 17 mm in from the tube ends.", "Tighten evenly until the pads grip and the ring cannot turn. Acrylic cracks: do not force it."], 9.4, 17)
end()

# ================================================================ 15 side plates and thrusters
SP = ["Side plate port", "Side plate stbd"]; RS = RING+PAD+m18
step(15, "Side plates and thrusters"); m16 = scr('M3x16'); m14 = scr('M4x14'); hw([("M3x16", 16), ("M4x14", 8)])
st = lambda L: [n for n in L if C(n)[1] < 0]
A = Art([(n, O) for n in HULL+RS]+[("Side plate stbd", (0, -70, 0), 1)]+[(n, (0, -175, 0), 1) for n in THR if 'stbd' in n]+[(n, (0, -30, 0)) for n in st(m16)]+[(n, (0, -92, 0)) for n in st(m14)], (40, 150, 532, 485), (-6, -128, -10), (.75, -1, .5), 400)
labels(A, [("side plate", (0, -122, 30)), ("horizontal thruster SH", C([n for n in THR if 'stbd h' in n][0], (0, -175, 0))), ("vertical thruster SV", C([n for n in THR if 'stbd v' in n][0], (0, -175, 0))), ("4× M4x14 per side", C(st(m14)[1], (0, -92, 0))), ("8× M3x16 per side, from inside", C(st(m16)[6], (0, -30, 0)))])
arrow(A((15, -160, -44)), A((15, -128, -44)))
para(48, 118, ["Bolt the two thrusters to the plate first: their screws go in from the hull side. Then bolt the plate to the rings.", "Both plates are the same part. The rear thruster lies flat, the front one stands up. Repeat on the port side.", "Use blue threadlocker on metal threads only. It can crack PLA."], 9.6, 17)
end()

# ================================================================ 16 guards
step(16, "Prop guards", "8 guards, one on each end of every duct"); hw([("zip tie", 12)])
SHn = [n for n in THR if 'stbd h' in n][0]; SVn = [n for n in THR if 'stbd v' in n][0]; ga, gb = [n for n in GRD if 'stbd h' in n]; va, vb = [n for n in GRD if 'stbd v' in n]
sgn = lambda n, ax, t: 1 if C(n)[ax] > C(t)[ax] else -1
A = Art([(SHn, O), (ga, (46*sgn(ga, 0, SHn), 0, 0), 1), (gb, (46*sgn(gb, 0, SHn), 0, 0), 1)], (40, 150, 262, 470), C(SHn), (.6, -1, .5), 330)
labels(A, [("guard A", C(ga, (46*sgn(ga, 0, SHn), 0, 38))), ("guard B", C(gb, (46*sgn(gb, 0, SHn), 0, 38))), ("tie slot", C(ga, (46*sgn(ga, 0, SHn), 0, -40)))], 9, left=40, right=302)
A = Art([(SVn, O), (va, (0, 0, 46*sgn(va, 2, SVn)), 1), (vb, (0, 0, 46*sgn(vb, 2, SVn)), 1)], (310, 150, 262, 470), C(SVn), (.75, -1, .45), 300)
labels(A, [("guard A ", C(va, (0, -30, 46*sgn(va, 2, SVn)))), ("guard B ", C(vb, (0, -30, 46*sgn(vb, 2, SVn))))], 9, left=312, right=572)
para(48, 118, ["Push one guard over each end of the duct. Turn it so the gap in the skirt clears the mounting foot.", "Join each pair of guards with 3 zip ties through the matching slots. Cut the tails flush.", "Spin the prop by hand. It must not touch the grille anywhere."], 9.8, 17)
end()

# ================================================================ 17 keel
step(17, "Keel and ballast"); m20 = scr('M4x20'); nut = scr('M4 nut'); kl = scr('M3x12', lambda p: p[2] < -55); hw([("M3x12", 4), ("M4x20", 2), ("M4 lock nut", 2), ("zip tie", 2)]); BL = ["Ballast 200g 1", "Ballast 200g 2"]
A = Art([(n, O) for n in ["Clamp ring lower fwd", "Clamp ring lower aft", "Tube 3in 240"]]+[("Keel tray", (0, 0, -84), 1)]+[(n, (0, 0, -44), 1) for n in BL]+[("Foam keel", (0, 0, -36), 1)]+[(n, (0, 0, -22)) for n in nut]+[(n, (0, 0, -118)) for n in m20+kl], (40, 150, 532, 485), (0, 0, -80), (.55, -1, .4), 275)
labels(A, [("keel tray", (90, -30, -148)), ("foam keel", C("Foam keel", (-20, -22, -36))), ("2× 200 g ballast", C(BL[0], (0, -18, -44))), ("2× M4 lock nut", C(nut[0], (0, 0, -22))), ("2× M4x20", C(m20[1], (0, 0, -118))), ("4× M3x12", C(kl[1], (0, 0, -118)))])
para(48, 118, [f"Bolt each weight through a floor slot, centred at {HY['ballast_x'][0]:.0f} mm and {HY['ballast_x'][1]:.0f} mm in front of the tube middle.", "Lock nuts on top. The bolts can slide in the slots for trim, but the weights cannot fall out or shift.", "Lay the foam keel behind the weights. Hold it with 2 zip ties through the tray slots.", "Then bolt the tray under the two lower rings."], 9.8, 17)
end()

# ================================================================ 18 deck
FR_ = HULL+RS+SP+THR+GRD+m16+m14+["Keel tray"]+BL+m20+nut+kl; dk = scr('M3x12', lambda p: 50 < p[2] < 66); sl = scr('M3x12', lambda p: 66 < p[2] < 80); 
step(18, "Foam, casing and sail"); hw([("M3x12", 6)])
A = Art([(n, O) for n in FR_]+[("Foam saddle", (0, 0, 40), 1), ("Foam deck", (0, 0, 74), 1), ("Deck casing", (0, 0, 128), 1), ("Sail", (0, 0, 168), 1)]+[(n, (0, 0, 176)) for n in dk]+[(n, (0, 0, 104)) for n in sl], (40, 150, 532, 485), (0, 0, 78), ISO, 400)
labels(A, [("foam saddle", (40, -44, 74)), ("foam deck", (46, -20, 132)), ("casing", (60, -34, 196)), ("sail", C("Sail", (0, 0, 168))), ("4× M3x12", C(dk[1], (0, 0, 176))), ("2× M3x12, from below", C(sl[0], (0, 0, 104)))])
para(48, 118, ["Screw the sail to the casing from below first. Then lay the foam in and bolt the casing to the upper rings.", "Both foam blocks stop 62 mm in front of the tube middle. The empty nose keeps the sub level.", "Keep the flood holes open so the casing fills and drains."], 9.8, 17)
end()

# ================================================================ 19 saddle
step(19, "Tether saddle"); m3 = scr('M3x20'); hw([("M3x20", 3), ("zip tie", 2)])
A = Art([(n, O) for n in ["Deck casing", "Sail", "End cap 7xM10", "Flange aft", "Tube 3in 240"]+PEN+[r for r in RING if 'aft' in r]+dk]+[("Tether clamp base", (0, 0, 14), 1), ("Tether clamp cap", (0, 0, 70), 1)]+[(n, (0, 0, 32)) for n in ['W:TETHER LOOP']]+[(n, (0, 0, 98)) for n in m3], (40, 150, 532, 485), (-66, 0, 90), (-.75, -1, .75), 235)
labels(A, [("base", (-60, -42, 97)), ("tether, half a turn", (-46, -14, 118)), ("cap", (-60, -40, 162)), ("3× M3x20", C(m3[1], (0, 0, 98))), ("tether penetrator", (-157, 0, 21)), ("zip tie slots", (-86, -42, 162))])
arrow(A((-50, 0, 150)), A((-50, 0, 126)))
para(48, 118, ["Lead the tether up from the end cap in a wide loop, half a turn round the saddle, and out to the rear.", "Bend it no tighter than 75 mm across. Zip-tie both legs through the slots, then screw the cap down.", "Pull the tether with 10 kg. The saddle must take all of it. The loop to the end cap must stay slack."], 9.8, 17)
end()

# ================================================================ 20 cables
step(20, "Tie the cables away from the props"); hw([("zip tie", 6)]); ce = [w for w in wext if 'CABLE' in w and w in V]
A = Art([(n, O) for n in FR_+["Foam saddle", "Foam deck", "Deck casing", "Sail", "Tether clamp base", "Tether clamp cap"]+dk+m3+PEN+TETH+ce], (40, 150, 532, 485), (-60, 0, -4), (-.8, -1, -.45), 285)
labels(A, [("SV cable", (-150, -48.5, -46)), ("SH cable", (-150, -68, 1)), ("tether loop", (-210, 20, 45))])
for i, (t, q) in enumerate((("tie 3", (-103, -53, -46)), ("tie 2", (-74, -53, -45)), ("tie 1", (-27, -55, -31)))): tag(215+i*70, 160, t, 9.6, "c", A(q))
para(48, 118, ["Run each vertical thruster cable along the lower edge of the side plate. Tie it at three points per side.", "Tie 1 goes round the plate through its window. Nothing may hang below the keel or reach a prop guard.", "Slip a short piece of heat-shrink or tape under each tie so it does not cut the cable."], 9.4, 17)
end()

# ================================================================ 21 trim
rw = {r['name'] if isinstance(r, dict) and 'name' in r else i: r for i, r in enumerate(HY['cases'])}
step(21, "Wet trim check", "pool or tub, fuses out, vacuum test passed")
def sub(x, y, ang, s=.48):
    c.saveState(); c.translate(x, y); c.rotate(ang); c.scale(s, s); c.setLineWidth(2.2); c.setStrokeGray(0); c.setFillGray(1); c.roundRect(-120, -36, 240, 72, 20, fill=1); c.setFillGray(.93); c.circle(124, 0, 32, fill=1); c.setFillGray(1); c.rect(-120, -40, 236, 80, fill=1); c.rect(-100, 40, 190, 24, fill=1); c.rect(-20, 64, 70, 28, fill=1); c.setFillGray(.8); c.rect(-114, -66, 228, 15, fill=1); c.setFillGray(.4); c.rect(14, -62, 50, 11, fill=1); c.setFillGray(1); c.circle(-72, 0, 32, fill=1); c.circle(18, 0, 32, fill=1); c.restoreState()
def water(x, y, w):
    c.setLineWidth(1.6); c.setStrokeColorRGB(.2, .45, .8); p = c.beginPath(); p.moveTo(x, y)
    for k in range(int(w/20)): p.curveTo(x+k*20+5, y+5, x+k*20+5, y+5, x+k*20+10, y); p.curveTo(x+k*20+15, y-5, x+k*20+15, y-5, x+k*20+20, y)
    c.drawPath(p); c.setStrokeGray(0)
for i, (t, a, d, r) in enumerate((("Level: good", 0, 0, "leave the ballast"), ("Nose up", 13, 0, "slide ballast forward"), ("Nose down", -13, 0, "slide ballast back"))):
    x = 40+i*180; box(x, 470, 172, 168, 9, 1.2); water(x+6, 588, 160); sub(x+80, 562, a); T(x+86, 492, t, 11, True, "c"); T(x+86, 478, r, 9, a="c")
fr = HY['rows'] if isinstance(HY['rows'], list) else []
for i, (a, b) in enumerate(((f"Floats by itself with about {TXT['net_f']} g of lift in fresh water, {TXT['net_s']} g in the sea", f"If water fills the prints this drops to {TXT['net_ff']} g and {TXT['net_sf']} g. It must still float."),
        ("Rolls back upright when you tip it", f"The lift acts {TXT['bg']} mm above the weight."), (f"Sits level within 2°. The CAD says {TXT['trim']}", "Moving one weight 10 mm changes the angle by about 3°."), ("No bubbles for 10 minutes", "Bubbles from the hull seals: take it out. Bubbles from the casing are trapped air: rock it."), ("Leak alarm quiet, vacuum still held", "Then fit F3, F2, F1, close the hull, vacuum test again, and drive."))):
    y = 432-i*50; box(40, y-14, 532, 42, 8, 1.1); T(62, y, str(i+1), 18, True, "c"); T(90, y+8, a, 10.4, True); T(90, y-6, b, 8.8); c.setLineWidth(1.6); c.rect(546, y, 15, 15)
warn(96, ["Keep some lift. If power or both links fail, lift is what brings the sub back up.", "Soak it 30 minutes, then check the lift: 50 g or more. If less, add foam."], 58)
T(40, 72, "Trim numbers are calculated, not measured.", 9, col=.3)
end()

# ================================================================ before every dive
T(40, PH-70, "Before every dive", 24, True)
L = ["O-rings clean, greased, no hair or grit", "Pack charged, 12.0 V or more", "Desiccant fresh", "F1, F2, F3 pushed home", "Vacuum test passed: 10 inHg, 15 minutes", "Leak alarm tested on both channels", "Ethernet link up, backup link answers", "Both links unplugged for 2 seconds: thrusters stop", "Saddle cap tight, tether slack to the end cap", "8 guards on, no cable near a prop", "All outside screws and both ballast nuts tight", "Someone holds the tether and keeps it slack", "Tape on the tether at 4 m: never deeper, the foam crushes"]
for i, s in enumerate(L):
    y = PH-122-i*36; c.setLineWidth(1.8); c.setStrokeGray(0); c.rect(48, y-3, 17, 17); T(82, y, s, 12.5)
warn(150, ["Leak alarm in the water: stop the thrusters, let it float up, pull it in by the tether.", "Power off, open it dome up, and do not charge the pack."], 58)
para(48, 122, ["After the dive: rinse in fresh water, dry, then open. Look at the lowest point first."], 10.5, 17)
end()
c.save(); print('pages', page[0])
