"""Pack all printed parts on P2S plates (256 x 256) and write + verify the 3MF files."""
import json, os, zipfile, itertools
import numpy as np, trimesh
from xml.etree import ElementTree as ET
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
S = os.path.join(ROOT, "print/stl"); BED, EDGE, GAP, H = 256, 6, 6, 1.0
QTY = dict(side_plate=2, clamp_ring_upper=2, clamp_ring_lower=2, prop_guard=8)
PLATES = {
 "plate1_side_plates_and_keel": ["side_plate", "keel_tray"],
 "plate2_deck_and_sled": ["deck_casing", "sled_deck", "clamp_ring_upper"],
 "plate3_rings_and_internals": ["clamp_ring_lower", "sail", "battery_cradle", "sled_bulkhead", "ethernet_bridge", "w5500_shim", "camera_mast", "buck_b_bracket", "fit_coupon"],
 "plate4_prop_guards_a": ["prop_guard*6"],
 "plate5_prop_guards_b_and_saddle": ["prop_guard*2", "tether_clamp_base", "tether_clamp_cap"]}
CNT = lambda s: (s.split("*")[0], int(s.split("*")[1]) if "*" in s else QTY.get(s, 1))
# print orientation: vessel axes to bed axes
UPX=[[0,0,-1],[0,1,0],[1,0,0]]; UPY=[[1,0,0],[0,0,-1],[0,1,0]]; FLIP=[[1,0,0],[0,-1,0],[0,0,-1]]; KEEP=[[1,0,0],[0,1,0],[0,0,1]]
ROT=dict(clamp_ring_upper=UPX,clamp_ring_lower=UPX,side_plate=UPY,deck_casing=FLIP,sail=FLIP,sled_bulkhead=UPX,camera_mast=UPX,ethernet_bridge=FLIP,prop_guard=[[1,0,0],[0,0,1],[0,-1,0]],tether_clamp_cap=FLIP,buck_b_bracket=[[1,0,0],[0,0,1],[0,-1,0]])
def orient():
    os.makedirs(S,exist_ok=True)
    for n in sorted({CNT(n)[0] for v in PLATES.values() for n in v}):
        m=trimesh.load(f"{ROOT}/_work/pstl/{n}.stl"); T=np.eye(4); T[:3,:3]=ROT.get(n,KEEP); m.apply_transform(T); m.apply_translation([*(-m.bounds.mean(0)[:2]),-m.bounds[0][2]]); m.merge_vertices()
        assert m.is_watertight and m.volume>0,n; m.export(f"{S}/{n}.stl")
        c=m.triangles_center[:,2]; nz=m.face_normals[:,2]; bad=(nz<-np.cos(np.radians(44)))&(c>.3); print(f"{n:18s} {np.round(m.extents,1)} bed area {m.area_faces[(nz<-.99)&(c<.05)].sum()/100:.1f} cm2, down-facing over 45 deg {m.area_faces[bad].sum()/100:.2f} cm2")

def mask(m, pad):
    """Plan-view occupancy grid, dilated by pad mm."""
    from shapely.geometry import MultiPoint
    from shapely.ops import unary_union
    from shapely import contains_xy, polygons, union_all
    t = m.triangles[:, :, :2]
    ar = np.abs(np.cross(np.c_[t[:, 1]-t[:, 0], np.zeros(len(t))], np.c_[t[:, 2]-t[:, 0], np.zeros(len(t))])[:, 2])
    poly = union_all(polygons(t[ar > 1e-6]), grid_size=1e-3).buffer(pad)
    x0, y0, x1, y1 = poly.bounds
    gx, gy = np.arange(np.floor(x0), np.ceil(x1)+1), np.arange(np.floor(y0), np.ceil(y1)+1)
    X, Y = np.meshgrid(gx, gy, indexing="ij")
    return contains_xy(poly.buffer(.7), X, Y), np.array([gx[0], gy[0]]), poly.buffer(-pad)

def pack(names):
    from scipy.signal import fftconvolve
    occ = np.zeros((BED+1, BED+1)); out = []
    lim = int(EDGE)
    border = np.ones_like(occ); border[lim:BED+1-lim, lim:BED+1-lim] = 0
    items = [(n if i == 0 else f"{n}_{i+1}", trimesh.load(f"{S}/{n}.stl")) for n, q in map(CNT, names) for i in range(q)]
    for _, m in items: m.merge_vertices()
    items.sort(key=lambda i: -np.prod(i[1].extents[:2]))
    for n, m in items:
        best = None
        for rot in (0, 90):
            q = m.copy(); q.apply_transform(trimesh.transformations.rotation_matrix(np.radians(rot), (0, 0, 1)))
            q.apply_translation([-q.bounds[0][0], -q.bounds[0][1], -q.bounds[0][2]])
            big, o, _ = mask(q, GAP); small, o2, _ = mask(q, 0)
            c1 = fftconvolve(occ, big[::-1, ::-1].astype(float), "full"); c2 = fftconvolve(border, small[::-1, ::-1].astype(float), "full")
            for tx in range(lim, BED-lim-int(q.extents[0])):
                for ty in range(lim, BED-lim-int(q.extents[1])):
                    if best and tx+ty*1.001+0.2*max(tx, ty) >= best[0]: continue
                    i1 = (int(o[0])+tx+big.shape[0]-1, int(o[1])+ty+big.shape[1]-1)
                    i2 = (int(o2[0])+tx+small.shape[0]-1, int(o2[1])+ty+small.shape[1]-1)
                    if i2[0] >= c2.shape[0] or i2[1] >= c2.shape[1] or c2[i2] > .5: continue
                    if i1[0] < c1.shape[0] and i1[1] < c1.shape[1] and i1[0] >= 0 and i1[1] >= 0 and c1[i1] > .5: continue
                    best = (tx+ty*1.001+0.2*max(tx, ty), q, tx, ty, small, o2)
        assert best, f"{n} does not fit"
        _, q, tx, ty, small, o2 = best; q.apply_translation([tx, ty, 0])
        ii = np.argwhere(small)+o2.astype(int)+[tx, ty]; ii = ii[(ii >= 0).all(1) & (ii <= BED).all(1)]; occ[ii[:, 0], ii[:, 1]] = 1
        out.append((n, q))
    return out

def write_3mf(path, items):
    ns = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
    o, b = [], []
    for i, (n, m) in enumerate(items, 1):
        c = m.bounds[0]; v = m.vertices-c
        vs = "".join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in v)
        ts = "".join(f'<triangle v1="{a}" v2="{b_}" v3="{c_}"/>' for a, b_, c_ in m.faces)
        o.append(f'<object id="{i}" name="{n}" type="model"><mesh><vertices>{vs}</vertices><triangles>{ts}</triangles></mesh></object>')
        b.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {c[0]:.4f} {c[1]:.4f} {c[2]:.4f}"/>')
    xml = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="{ns}">'
           f'<metadata name="Title">{os.path.basename(path)[:-4]}</metadata><resources>{"".join(o)}</resources><build>{"".join(b)}</build></model>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", xml)

def verify(path):
    N = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
    z = zipfile.ZipFile(path); assert z.testzip() is None
    assert {"[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model"} <= set(z.namelist())
    r = ET.fromstring(z.read("3D/3dmodel.model")); assert r.get("unit") == "millimeter"
    ob = {o.get("id"): o for o in r.iter(N+"object")}; P = []
    for it in r.iter(N+"item"):
        o = ob[it.get("objectid")]; t = np.array([float(x) for x in it.get("transform").split()]).reshape(4, 3)
        v = np.array([[float(a.get(k)) for k in "xyz"] for a in o.iter(N+"vertex")])@t[:3]+t[3]
        f = np.array([[int(a.get(k)) for k in ("v1", "v2", "v3")] for a in o.iter(N+"triangle")])
        m = trimesh.Trimesh(v, f, process=False); assert m.is_watertight, o.get("name")
        assert v[:, :2].min() >= 5 and v[:, :2].max() <= BED-5 and abs(v[:, 2].min()) < 1e-3 and v[:, 2].max() < 256
        P.append((o.get("name"), mask(m, 0)[2]))
    gap = min(a[1].distance(b[1]) for a, b in itertools.combinations(P, 2))
    assert gap >= 6, gap
    print(f"OK {os.path.basename(path)}: {len(P)} parts, min part gap {gap:.1f} mm, all on Z=0, edge margin >= 5 mm")

orient(); os.makedirs(ROOT+"/_work/plates", exist_ok=True)
lay = {}
for k, names in PLATES.items():
    it = pack(names); f = f"{ROOT}/print/{k}.3mf"; write_3mf(f, it); verify(f)
    lay[k] = {n: m.bounds.tolist() for n, m in it}
    trimesh.util.concatenate([m for _, m in it]).export(f"{ROOT}/_work/plates/{k}.stl")
    for n, m in it: m.export(f"{ROOT}/_work/plates/placed_{n}.stl")
json.dump(lay, open(f"{ROOT}/_work/plates/plates.json", "w"), indent=1)

# test slice: whole plates for time, each part alone for grams
import subprocess, re
def slc(src, out):
    subprocess.run(["prusa-slicer","--export-gcode","--load",f"{ROOT}/print/slice_check.ini","-o",out,src],check=True,capture_output=True); s=open(out).read(); assert "support_material = 0" in s
    return float(re.search(r"total filament used \[g\] = ([\d.]+)", s)[1]), re.search(r"printing time \(normal mode\) = (.*)", s)[1]
r={k:slc(f"{ROOT}/print/{k}.3mf",f"{ROOT}/_work/plates/{k}.gcode") for k in PLATES}; g={n:slc(f"{S}/{n}.stl",f"{ROOT}/_work/plates/{n}.gcode")[0] for n in ROT|dict.fromkeys(CNT(n)[0] for v in PLATES.values() for n in v)}
json.dump(r,open(ROOT+"/analysis/slice.json","w"),indent=1); json.dump(g,open(ROOT+"/analysis/print_mass.json","w"),indent=1); print(r); print(g)
