"""Studio renders of the RC submarine from the tessellated final assembly."""
import re, sys, os, json, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_lib import *
from scene import ITEMS, bounds, ROOT, bb, is_ext
OUT = ROOT + '/renders/'
INK = (20, 22, 26)

def lin2s(c):
    c = np.asarray(c, float)
    return tuple(np.where(c <= 0.0031308, 12.92*c, 1.055*np.power(c, 1/2.4)-0.055))

DEF = {  # fallback colours for bodies without a STEP colour
 'Tether penetrator': (.75,.22,.17), 'Penetrator': (.75,.22,.17), 'Raspberry Pi Zero': (.10,.45,.25), 'ESP32': (.12,.12,.14),
 'LM2596': (.10,.30,.62), 'W5500': (.10,.35,.65), 'GY-521': (.12,.25,.60), 'Camera Module': (.10,.35,.20), 'ESC': (.10,.10,.12),
 'SOS leak': (.10,.35,.62), 'Capacitor': (.15,.18,.30), 'Buck B': (.93,.60,.12), 'WAGO': (.85,.86,.88), 'Thruster': (.16,.17,.19), 'Flange': (.55,.57,.60),
}
def classify(top):
    t = top
    if t.startswith('Tube'): return 'tube'
    if t.startswith('Dome:'): return 'dome'
    if t.startswith('Wire harness'): return 'wire'
    if t.startswith('Side plate stbd') or t.startswith('Side plate port:2'): return 'side_stbd'
    if t.startswith('Side plate'): return 'side_port'
    return 'solid'

def color_of(it):
    if it['color'] is not None: return lin2s(it['color'])
    for k, v in DEF.items():
        if k.lower() in it['top'].lower(): return v
    return (.6, .62, .65)

def add_item(s, it, T=None, opacity=1.0, color=None, edges=None):
    c = color or color_of(it)
    kind = classify(it['top'])
    if edges is None: edges = kind not in ('wire',)
    a = s.add(it['file'], c, T, edges=edges)
    if opacity < 1: a.GetProperty().SetOpacity(opacity)
    return a

def build(w, h, show=lambda it: True, opacity=lambda it: 1.0, offset=lambda it: None, ss=2):
    s = Scene(w, h, ss=ss)
    for it in ITEMS:
        if not show(it): continue
        T = offset(it)
        add_item(s, it, T, opacity(it))
    return s

def title(im, a, b, hd=150):
    o = Image.new('RGB', (im.width, im.height+hd), (255, 255, 255)); o.paste(im, (0, hd)); im = o
    d = ImageDraw.Draw(im); d.text((50, 36), a, font=font(46, True), fill=INK); d.text((50, 100), b, font=font(27), fill=(85, 90, 100)); return im

def tags(im, s, items, size=25):
    d = ImageDraw.Draw(im); f = font(size, True)
    for t, p3, xy, an in items: label(d, xy, s.px(p3) if p3 is not None else None, t, f, anchor=an)
    return d

TRANSP = {'tube': .22, 'dome': .25}
def ext_opacity(it):
    return TRANSP.get(classify(it['top']), 1.0)

which = sys.argv[1:] or ['iso']
if 'iso' in which:
    s = build(2200, 1600, opacity=ext_opacity)
    s.camera((0, 0, 0), (1.0, -1.25, 0.75), 330, persp=True)
    im = s.shot()
    if len(sys.argv) > 2 and sys.argv[1] == 'iso':
        pass
    im.save(OUT + 'assembly_iso.png')

HIDE_FOR_INSIDE = ('Tube', 'Dome:', 'Dome ring', 'Flange', 'Side plate', 'Deck casing', 'Foam', 'Sail', 'Clamp ring', 'Epdm', 'Keel tray', 'End cap')
def inside_show(it):
    t = it['top']
    if any(t.startswith(h) for h in HIDE_FOR_INSIDE): return False
    if is_ext(it) or t.startswith('Guard'): return False
    if t.startswith('M4'): return False
    if t.startswith('Thruster') or t.startswith('Ballast') or t.startswith('Penetrator') or t.startswith('Tether penetrator') or t.startswith('Vent') or t.startswith('Payload'): return False
    if t.startswith('M4x14') or t.startswith('M3x16') or t.startswith('M4x18'): return False
    if t.startswith('Tether clamp'): return False
    if t.startswith('M3x12') or t.startswith('M3x20'): return False
    return True
if 'inside' in which:
    s = build(2200, 1500, show=inside_show)
    s.camera((-5, 0, 5), (0.55, -1.0, 1.05), 250, persp=True)
    im = s.shot(); im.save(OUT + 'internal_harness_closeup.png')
if 'rear' in which:
    s = build(2000, 1600, opacity=ext_opacity)
    s.camera((-120, 0, 15), (-1.0, -0.75, 0.55), 200, persp=True)
    im = s.shot(); im.save(OUT + 'rear_bulkhead_tether.png')

def trans3(d):
    T = np.eye(4); T[:3, 3] = d; return T

def explode_offset(it):
    t = it['top']; i = it['idx']; d = np.zeros(3)
    if t.startswith('Wire harness'):
        if is_ext(it): d = [0, 0, 0]
        else: d = [0, 0, -95]
    elif t.startswith('Side plate port:1'): d = [0, 130, 30]
    elif t.startswith('Side plate'): d = [0, -175, -20]
    elif t.startswith(('Deck casing', 'Foam deck', 'Sail', 'Tether clamp')): d = [0, 0, 80]
    elif t.startswith('Foam saddle'): d = [0, 0, 45]
    elif t.startswith(('Keel tray', 'Ballast', 'Foam keel')): d = [0, 0, -75]
    elif t.startswith('Clamp ring') or t.startswith('Epdm'):
        d = [55 if ('fwd:1' in t) else -55, 0, 0]
    elif t.startswith('Thruster'):
        port = t.endswith(':1') or t.endswith(':2')
        d = [0, 150 if port else -150, -30 if port else -30]
    elif t.startswith('Guard'):
        c = bb(it).mean(0); port = c[1] > 0; k = 45
        horiz = c[0] < -20 and abs(c[2]) < 12
        d = [k*(1 if c[0] > -73 else -1), 150 if port else -150, -30] if horiz else [0, 150 if port else -150, -30+k*(1 if c[2] > 0 else -1)]
    elif t.startswith(('Dome', 'Flange fwd:1')): d = [95, 0, 0]
    elif t.startswith(('End cap', 'Flange fwd:2', 'Penetrator', 'Tether penetrator', 'Vent', 'Payload')): d = [-95, 0, 0]
    elif t.startswith(('Sled', 'Battery', 'Ethernet bridge', 'W5500', 'Camera m', 'Raspberry', 'ESP32', 'LM2596', 'GY-521', 'Bus', 'Fuse', 'ESC', 'Buck B', 'SOS', 'Capacitor')):
        d = [0, 0, -95]
    # screws: follow their neighbours roughly
    if re.match(r'M\d', t):
        c = bb(it).mean(0)
        if c[2] > 60: d = [0, 0, 80]
        elif c[2] < -45: d = [0, 0, -75]
        elif abs(c[1]) > 40: d = [0, 95*np.sign(c[1]), 0]
        elif c[0] > 115: d = [95, 0, 0]
        elif c[0] < -115: d = [-95, 0, 0]
        elif abs(c[1]) > 38 or (abs(c[0]) > 92 and abs(c[0]) < 114 and abs(c[1]) > 38): d = [0, 0, 0]
        else: d = [0, 0, -95]
    return trans3(d)

if 'exploded' in which:
    s = build(2000, 1900, show=lambda it: not re.match(r'M\d', it['top']), opacity=lambda it: 0.35 if classify(it['top']) in ('tube', 'dome') else 1.0, offset=explode_offset)
    s.camera((0, 0, -10), (0.8, -1.35, 0.62), 640, persp=False)
    im = s.shot(); im.save(OUT + 'assembly_exploded.png')

def dim_line(d, p1, p2, text, f, off=(0, 0), ext=None):
    d.line([p1, p2], fill=INK, width=3)
    for p in (p1, p2):
        d.line([(p[0], p[1]-12), (p[0], p[1]+12)] if abs(p1[1]-p2[1]) < 2 else [(p[0]-12, p[1]), (p[0]+12, p[1])], fill=INK, width=3)
    mx, my = (p1[0]+p2[0])/2+off[0], (p1[1]+p2[1])/2+off[1]
    b = d.textbbox((mx, my), text, font=f, anchor='mm'); pad = 6
    d.rectangle([b[0]-pad, b[1]-pad, b[2]+pad, b[3]+pad], fill=(255, 255, 255))
    d.text((mx, my), text, font=f, fill=INK, anchor='mm')

if 'ortho' in which:
    W, Hh = 1200, 900
    views = [('Top', (0, 0, 1), (1, 0, 0)), ('Side (starboard)', (0, -1, 0), (0, 0, 1)), ('Front (from the dome)', (1, 0, 0), (0, 0, 1)), ('Isometric', (0.9, -1.2, 0.75), (0, 0, 1))]
    sheet = Image.new('RGB', (2*W+60, 2*Hh+170), (255, 255, 255)); D = ImageDraw.Draw(sheet)
    D.text((50, 40), 'Overall size', font=font(48, True), fill=INK)
    veh = [i for i in ITEMS if not i['top'].startswith('Wire')]
    lo, hi = bounds(veh)
    for k, (nm, dr, up) in enumerate(views):
        s = build(W, Hh, opacity=ext_opacity)
        s.camera(((lo[0]+hi[0])/2, 0, (lo[2]+hi[2])/2), dr, 470 if k < 3 else 440, up, persp=(k == 3))
        im = s.shot(); d = ImageDraw.Draw(im); f = font(28, True)
        d.text((30, 24), nm, font=font(34, True), fill=INK)
        if k == 0:   # top: length X vertical, width Y horizontal
            a = s.px((lo[0], lo[1], 0)); b = s.px((hi[0], lo[1], 0)); c2 = s.px((lo[0], hi[1], 0)); xb = min(a[0], b[0], c2[0]) - 70
            dim_line(d, (xb, a[1]), (xb, b[1]), f'{hi[0]-lo[0]:.0f} mm', f, (-64, 0))
            a = s.px((hi[0], lo[1], 0)); b = s.px((hi[0], hi[1], 0)); yb = min(a[1], b[1]) - 60
            dim_line(d, (a[0], yb), (b[0], yb), f'{hi[1]-lo[1]:.0f} mm', f, (0, -26))
        if k == 1:   # side: length, height
            a = s.px((lo[0], 0, lo[2])); b = s.px((hi[0], 0, lo[2])); yb = max(a[1], b[1]) + 60
            dim_line(d, (a[0], yb), (b[0], yb), f'{hi[0]-lo[0]:.0f} mm', f, (0, 26))
            a = s.px((lo[0], 0, lo[2])); b = s.px((lo[0], 0, hi[2])); xb = min(a[0], b[0]) - 60
            dim_line(d, (xb, a[1]), (xb, b[1]), f'{hi[2]-lo[2]:.0f} mm', f, (-62, 0))
        if k == 2:   # front: width, height
            a = s.px((0, lo[1], lo[2])); b = s.px((0, hi[1], lo[2])); yb = max(a[1], b[1]) + 60
            dim_line(d, (a[0], yb), (b[0], yb), f'{hi[1]-lo[1]:.0f} mm', f, (0, 26))
            a = s.px((0, lo[1], lo[2])); b = s.px((0, lo[1], hi[2])); c2 = s.px((0, hi[1], lo[2])); xb = max(a[0], b[0], c2[0]) + 70
            dim_line(d, (xb, a[1]), (xb, b[1]), f'{hi[2]-lo[2]:.0f} mm', f, (64, 0))
        ox = 20 + (k % 2)*(W+20); oy = 150 + (k//2)*(Hh+10)
        sheet.paste(im, (ox, oy))
    D.text((2*W+10, 60), f'{hi[0]-lo[0]:.0f} x {hi[1]-lo[1]:.0f} x {hi[2]-lo[2]:.0f} mm overall, tether tail not included', font=font(28), fill=(70, 75, 85), anchor='rm')
    sheet.save(OUT + 'assembly_ortho.png')
