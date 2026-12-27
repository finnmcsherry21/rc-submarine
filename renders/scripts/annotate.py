"""Titles and callouts for the submarine renders."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_all import *

def crop_content(im, pad=40, bg_tol=12):
    a = np.asarray(im).astype(int)
    # background is light gradient; detect non-background by deviation from local? use darkness or saturation
    mx = a.max(2); mn = a.min(2)
    dark = (mx < 225) | ((mx-mn) > 18)
    ys, xs = np.where(dark)
    if len(xs) == 0: return im, (0, 0)
    x0, x1 = max(xs.min()-pad, 0), min(xs.max()+pad, im.width)
    y0, y1 = max(ys.min()-pad, 0), min(ys.max()+pad, im.height)
    return im.crop((x0, y0, x1, y1)), (x0, y0)

def put_labels(im, s, shift, items, size=26):
    d = ImageDraw.Draw(im); f = font(size, True)
    for text, p3, xy, an in items:
        tip = None
        if p3 is not None:
            px = s.px(p3); tip = (px[0]-shift[0], px[1]-shift[1])
        label(d, xy, tip, text, f, anchor=an)
    return im

def tp(n, f):
    w = [x for x in json.load(open(ROOT+'/cad/harness_paths.json')) if x['name'] == n][0]; C = np.array(w['ctrl'])
    sys.path.insert(0, ROOT+'/cad'); import harness as hz
    return tuple((hz.basis(len(C), 100)[0]@C)[int(f*99)])

def wc(n):
    lo, hi = bounds([it for it in ITEMS if it['top'] == n]); return tuple((lo+hi)/2)

def header(im, a, b):
    return title(im, a, b, hd=150)

which = sys.argv[1:]

def bg_of(im):
    return im.getpixel((2, 2))

def compose(im, left, right, top, bottom):
    canvas = Image.new('RGB', (im.width+left+right, im.height+top+bottom), bg_of(im))
    canvas.paste(im, (left, top))
    return canvas

if 'iso' in which:
    s = build(2200, 1600, opacity=ext_opacity)
    s.camera((0, 0, 0), (1.0, -1.25, 0.75), 330, persp=True)
    im = s.shot(); im, sh = crop_content(im, 36)
    left, right, top, bot = 430, 760, 30, 150
    canvas = compose(im, left, right, top, bot)
    ox, oy = left, top
    def C(p):
        px = s.px(p); return (px[0]-sh[0]+ox, px[1]-sh[1]+oy)
    items = [
        ('7.6 mm four pair tether', tp('TETHER OUT', .75), (36, oy+70), 'lm'),
        ('Tether saddle, 75 mm bend', (-65, -12, 91), (36, oy+170), 'lm'),
        ('Horizontal thruster', (-73, -125, 8), (36, oy+im.height-210), 'lm'),
        ('Vertical thruster', (15, -120, 30), (36, oy+im.height-90), 'lm'),
        ('Prop guards, both sides of each', (-25, -120, 25), (36, oy+im.height-330), 'lm'),
        ('Sail', (18, 0, 108), (ox+im.width+24, oy+80), 'lm'),
        ('Foam deck under printed casing', (10, -38, 70), (ox+im.width+24, oy+200), 'lm'),
        ('3 in cast acrylic tube', (55, -43, 0), (ox+im.width+24, oy+340), 'lm'),
        ('Polycarbonate dome, Pi Camera 3 Wide', (152, -18, 8), (ox+im.width+24, oy+500), 'lm'),
        ('Keel tray and 2 x 200 g ballast', (50, -39, -68), (ox+im.width-30, oy+im.height+70), 'rm'),
    ]
    put_labels(canvas, s, (sh[0]-ox, sh[1]-oy), items, 28)
    canvas = header(canvas, 'RC submarine', '3 in acrylic pressure hull, four guarded thrusters, Ethernet tether with a serial backup')
    canvas.save(OUT+'assembly_iso.png'); print('iso', canvas.size)

if 'inside' in which:
    s = build(2200, 1500, show=inside_show)
    s.camera((-5, 0, 5), (0.55, -1.0, 1.05), 250, persp=True)
    im = s.shot(); im, sh = crop_content(im, 28)
    left, right, top, bot = 400, 460, 24, 120
    canvas = compose(im, left, right, top, bot)
    ox, oy = left, top
    items = [
        ('Sled bulkhead', (-95, -20, 28), (30, oy+40), 'lm'),
        ('Raspberry Pi Zero 2 W', (-60, 24, 14), (30, oy+150), 'lm'),
        ('ESP32 DevKit V1', (-68, -26, 14), (30, oy+260), 'lm'),
        ('GY-521 / MPU6050', (-26, -30, 7), (30, oy+370), 'lm'),
        ('Fuses F1, F2, F3', wc('Fuse holder F1 thrusters:1'), (30, oy+480), 'lm'),
        ('Buck B (ESP32 supply)', wc('LM2596 buck A (Pi):2'), (ox+im.width+20, oy+50), 'lm'),
        ('SOS leak sensor board', wc('SOS leak board:1'), (ox+im.width+20, oy+160), 'lm'),
        ('W5500 Ethernet', wc('W5500 Ethernet:1'), (ox+im.width+20, oy+270), 'lm'),
        ('6 x 18650 pack', (62, -16, 6), (ox+im.width+20, oy+380), 'lm'),
        ('Pi Camera 3 Wide', (126, -6, 2), (ox+im.width+20, oy+500), 'lm'),
        ('WAGO 221-415 buses under sled', (5, 28, -6), (ox+im.width*0.42, oy+im.height+55), 'mm'),
    ]
    put_labels(canvas, s, (sh[0]-ox, sh[1]-oy), items, 26)
    canvas = header(canvas, 'Electronics sled and internal harness', 'Tube, dome, side plates and deck hidden; 68 internal wires, two separate 5 V supplies')
    canvas.save(OUT+'internal_harness_closeup.png'); print('inside', canvas.size)

if 'rear' in which:
    s = build(2000, 1600, opacity=ext_opacity)
    s.camera((-120, 0, 15), (-1.0, -0.75, 0.55), 200, persp=True)
    im = s.shot(); im, sh = crop_content(im, 24)
    left, right, top, bot = 430, 500, 20, 40
    canvas = compose(im, left, right, top, bot)
    ox, oy = left, top
    items = [
        ('Tether saddle, 75 mm bend', (-65, -8, 90), (ox+im.width+20, oy+70), 'lm'),
        ('7.6 mm four pair tether', tp('TETHER', .5), (ox+im.width+20, oy+200), 'lm'),
        ('6 mm aluminum 7-hole end cap', (-133.6, -20, 20), (30, oy+280), 'lm'),
        ('Spare M10 payload blank', (-145.6, 0, 0), (30, oy+430), 'lm'),
        ('WetLink M10 penetrators', (-150, -12, 8), (30, oy+580), 'lm'),
        ('Thruster cables', tp('SV CABLE', .85), (30, oy+im.height-60), 'lm'),
    ]
    put_labels(canvas, s, (sh[0]-ox, sh[1]-oy), items, 26)
    canvas = header(canvas, 'Rear bulkhead and tether', 'Aluminum end cap, WetLink penetrators, thruster cables and strain relief')
    canvas.save(OUT+'rear_bulkhead_tether.png'); print('rear', canvas.size)

if 'exploded' in which:
    s = build(2000, 1900, show=lambda it: not re.match(r'M\d', it['top']), opacity=lambda it: 0.35 if classify(it['top']) in ('tube', 'dome') else 1.0, offset=explode_offset)
    s.camera((0, 0, -10), (0.8, -1.35, 0.62), 640, persp=False)
    im = s.shot(); im, sh = crop_content(im, 20)
    left, right, top, bot = 360, 470, 16, 70
    canvas = compose(im, left, right, top, bot)
    ox, oy = left, top
    def wp(pred):
        its=[it for it in ITEMS if pred(it)]
        lo,hi=bounds(its)
        return tuple((lo+hi)/2 + explode_offset(its[0])[:3,3])
    items = [
        ('Tether clamp', wp(lambda it: it['top'].startswith('Tether clamp cap')), (ox+im.width+18, oy+40), 'lm'),
        ('Deck casing, foam and sail', wp(lambda it: it['top'].startswith('Deck casing')), (ox+im.width+18, oy+140), 'lm'),
        ('Side plate, port', wp(lambda it: it['top'].startswith('Side plate port:1')), (ox+im.width+18, oy+250), 'lm'),
        ('Dome and forward flange', wp(lambda it: it['top'].startswith('Dome:')), (ox+im.width+18, oy+430), 'lm'),
        ('3 in acrylic tube', wp(lambda it: it['top'].startswith('Tube')), (ox+im.width+18, oy+560), 'lm'),
        ('Electronics sled and harness', wp(lambda it: it['top'].startswith('Sled deck')), (ox+im.width+18, oy+700), 'lm'),
        ('Keel tray, foam and ballast', wp(lambda it: it['top'].startswith('Keel tray')), (ox+im.width+18, oy+860), 'lm'),
        ('Clamp rings', wp(lambda it: it['top'].startswith('Clamp ring upper fwd:2')), (28, oy+120), 'lm'),
        ('Aft flange and end cap', wp(lambda it: it['top'].startswith('End cap')), (28, oy+300), 'lm'),
        ('Prop guard', wp(lambda it: it['top'] == 'Guard A port horizontal:5'), (28, oy+500), 'lm'),
        ('Thrusters', wp(lambda it: it['top'].startswith('Thruster port horizontal:3')), (28, oy+620), 'lm'),
        ('Side plate, starboard', (40, -230, -35), (28, oy+900), 'lm'),
    ]
    put_labels(canvas, s, (sh[0]-ox, sh[1]-oy), items, 26)
    canvas = header(canvas, 'Exploded assembly', 'Screws not shown')
    canvas.save(OUT+'assembly_exploded.png'); print('exploded', canvas.size)

if 'plates' in which:
    PL = json.load(open(ROOT+'/_work/plates/plates.json'))
    SL = json.load(open(ROOT+'/analysis/slice.json'))
    PM = json.load(open(ROOT+'/analysis/print_mass.json'))
    S = 900
    NR=(len(PL)+2)//3; RH=S+400; sheet = Image.new('RGB', (3*S+240, 130+NR*RH), (255, 255, 255)); D = ImageDraw.Draw(sheet)
    D.text((50, 36), 'Bambu Lab P2S print plates', font=font(46, True), fill=INK)
    D.text((50, 100), 'PLA, 0.4 mm nozzle, 0.20 mm layers, no supports', font=font(27), fill=(85, 90, 100))
    tot_g = 0; tot_s = 0
    def secs(t):
        h=m=sec=0
        import re
        for v,u in re.findall(r'(\d+)\s*([hms])', t):
            if u=='h': h=int(v)
            elif u=='m': m=int(v)
            else: sec=int(v)
        return h*3600+m*60+sec
    for i, (k, it) in enumerate(PL.items()):
        s = Scene(S, S); s.r.GradientBackgroundOff(); s.r.SetBackground(.95, .955, .965)
        for n in it:
            s.add(f"{ROOT}/_work/plates/placed_{n}.stl", (.93, .72, .16))
        s.camera((128, 128, 0), (0, 0, 1), 270, (0, 1, 0)); im = s.shot(); d = ImageDraw.Draw(im)
        a, b = s.px((0, 0, 0)), s.px((256, 256, 0)); d.rectangle([a[0], b[1], b[0], a[1]], outline=(60, 65, 75), width=3)
        for g, (nme, bb) in enumerate(it.items(), 1):
            m = trimesh.load(f"{ROOT}/_work/plates/placed_{nme}.stl")
            up = (m.face_normals[:, 2] > .98)&(m.area_faces > .05); c3 = m.triangles_center[up]; w = m.area_faces[up]; cc = m.bounds[:, :2].mean(0)
            if not len(c3): c3, w = m.triangles_center, m.area_faces
            q = c3[np.argmin(np.linalg.norm(c3[:, :2]-cc, axis=1)-np.minimum(w, 40)*.25)]
            c = s.px(q); r = 16
            d.ellipse([c[0]-r, c[1]-r, c[0]+r, c[1]+r], fill=(255, 255, 255), outline=INK, width=2)
            d.text(c, str(g), font=font(18, True), fill=INK, anchor='mm')
        ox = 40+(i%3)*(S+80); oy = 230+(i//3)*RH; sheet.paste(im, (ox, oy))
        grams, t = SL[k]; tot_g += grams; tot_s += secs(t)
        nice = k.split('_', 1)[1].replace('_', ' ')
        D.text((ox, oy-45), f'Plate {i+1}: {nice}', font=font(30, True), fill=INK, anchor='lm')
        D.text((ox+S, oy-45), f'{grams:.0f} g, {t}', font=font(24), fill=(70, 75, 85), anchor='rm')
        for g, nme in enumerate(it, 1):
            base = re.sub(r'_\d+$', '', nme) if PM.get(nme) is None else nme
            qty = ''
            mass = PM.get(base)
            lab = nme.replace('_', ' ')
            if mass is not None: lab += f'   {mass:.1f} g'
            D.text((ox+((g-1)//7)*430, oy+S+32+((g-1)%7)*36), f'{g}   {lab}', font=font(22), fill=(30, 33, 38), anchor='lm')
    hh, rem = divmod(tot_s, 3600); mm = rem//60
    D.text((3*S+180, 100), f'{tot_g:.0f} g PLA, about {hh} h {mm} min total', font=font(26), fill=(70, 75, 85), anchor='rm')
    sheet.save(OUT+'plate_layout.png')
    print('plates', sheet.size, tot_g, hh, mm)
