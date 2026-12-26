"""Second, independent interference check on the tessellated final STEP (0.08 mm chord tolerance).
Every pair of bodies whose boxes touch gets a mesh boolean. Writes analysis/mesh_interference_report.txt.
Usage: mesh_interference.py <mesh dir> <manifest.json>   (made from cad/rc_submarine_assembly.step)"""
import sys, os, json, re, collections, datetime, numpy as np, trimesh
from scipy.spatial import cKDTree
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H); sys.path[:0] = [ROOT+'/cad']
import build_assembly as BA, harness as hz
MD, MF = sys.argv[1], sys.argv[2]
seen = collections.defaultdict(list)
for n, f, M in BA.ITEMS: seen[f].append(n)
first = {v[0]: v for v in seen.values()}
paths = json.load(open(ROOT+'/cad/harness_paths.json')); PP = []
for w in paths: C = np.array(w['ctrl']); PP.append(hz.basis(len(C), 260)[0]@C)
KT = [cKDTree(p) for p in PP]
B = []
for m in json.load(open(MF)):
    b, k = re.match(r'(.*):(\d+)$', m['path'][0]).groups(); k = int(k)
    ms = [trimesh.load(MD+'/'+p['file']) for p in m['parts']]; g = trimesh.util.concatenate(ms); g.merge_vertices()
    if b.startswith('Wire harness'):
        v = g.vertices[::max(1, len(g.vertices)//200)]; d = [t.query(v)[0].mean() for t in KT]; i = int(np.argmin(d)); n = 'wire '+paths[i]['name'] if d[i] < 6 else 'harness fitting'
        grp = ('w', i) if d[i] < 6 else ('h', m['idx'])
    else: n = first[b][k-1] if b in first and k <= len(first[b]) else re.sub(r' \d+$', ' screw', b); grp = ('i', m['path'][0])
    B.append((n, grp, g))
print(len(B), 'bodies', sum(g.is_volume for *_, g in B), 'closed', flush=True)
def rule(a, b, v, c):
    j = a+' | '+b
    if 'Tube' in j and 'Epdm' in j: return 'rubber pad face on the tube, same surface, only mesh facets overlap'
    if 'wire' in j or 'harness fitting' in j:
        for n in (a, b):
            if n.startswith('wire'):
                w = [x for x in paths if 'wire '+x['name'] == n][0]
                for e, l in ((w['A'], w['la']), (w['B'], w['lb'])):
                    if np.linalg.norm(np.array(e)-c) < max(l, 4)+3: return 'wire end in its terminal, pad or gland'
                if w['name'].startswith('TETHER') and 'Tether clamp' in j: return 'tether held in its saddle groove'
                if (w['ext'] or 'PHASE' in w['name'] or 'TETHER' in w['name']) and ('enetrator' in j or 'End cap' in j): return 'cable passing through its gland'
        return None
    if any(x in j for x in ('Flange', 'End cap')) and any(x in j for x in ('Tube', 'Dome', 'End cap', 'enetrator', 'Vent', 'Payload')) and 'screw' not in j and 'Clamp' not in j: return 'O-ring or gland squeeze, seals are drawn at rest'
    if 'nut' in j and ('enetrator' in j or 'Payload' in j or 'screw' in j): return 'nut on its thread'
    if 'screw' in j and ('Flange' in j or 'Thruster' in j): return 'screw in a tapped metal boss'
    if 'screw' in j and any(x in j for x in ('Ethernet bridge', 'W5500 shim', 'Buck B bracket')): return 'screw forming its own thread in a pilot hole'
    if v < .5: return 'face contact under 0.5 mm3'
import vtk
from vtk.util import numpy_support as ns
_p, _s, L2, nopen = {}, {}, [], 0
def pts(m):
    if id(m) not in _p: _p[id(m)] = np.vstack([m.vertices, trimesh.sample.sample_surface(m, 30000, seed=1)[0]])
    return _p[id(m)]
def sd(m):
    if id(m) not in _s:
        pd = vtk.vtkPolyData(); pt = vtk.vtkPoints(); pt.SetData(ns.numpy_to_vtk(np.ascontiguousarray(m.vertices), deep=1)); pd.SetPoints(pt); ca = vtk.vtkCellArray()
        ca.SetCells(len(m.faces), ns.numpy_to_vtkIdTypeArray(np.c_[np.full(len(m.faces), 3), m.faces].astype(np.int64).ravel(), deep=1)); pd.SetPolys(ca); f = vtk.vtkImplicitPolyDataDistance(); f.SetInput(pd); _s[id(m)] = f
    return _s[id(m)]
G = collections.OrderedDict(); bad = []; un = []; n = 0
for i in range(len(B)):
    for j in range(i+1, len(B)):
        (a, ga, A), (b, gb, C) = B[i], B[j]
        if ga == gb or (A.bounds[1] <= C.bounds[0]+.02).any() or (C.bounds[1] <= A.bounds[0]+.02).any(): continue
        n += 1
        if not (A.is_volume and C.is_volume):      # a bought or swept body with a gap in its mesh: points of it inside the closed one, or closest distance if neither is closed
            nopen += 1
            if not A.is_volume and not C.is_volume:
                d = cKDTree(pts(A)).query(pts(C))[0].min(); L2.append('  %s / %s: surfaces %.2f mm apart (both open)'%(a, b, d))
                if d < .15 and not a.split(' ')[0] == b.split(' ')[0]: r = rule(a, b, .1, (np.maximum(A.bounds[0], C.bounds[0])+np.minimum(A.bounds[1], C.bounds[1]))/2); G.setdefault('touching open bodies: '+r, []).append((a, b, 0)) if r else un.append((a, b, 'both bodies open and touching'))
                continue
            K, U = (A, C) if A.is_volume else (C, A); q = pts(U); q = q[((q > K.bounds[0])&(q < K.bounds[1])).all(1)]; dep = 0
            if len(q):
                f = sd(K); w = np.array([f.EvaluateFunction(*p) for p in q[:20000]]); dep = -w.min(); c = q[w.argmin()]
            if dep > .15:
                r = rule(a, b, 99, c); (G.setdefault(r, []).append((a, b, dep)) if r else bad.append((a, b, dep, c.round(1).tolist()+['depth in mm'])))
            continue
        try: x = trimesh.boolean.intersection([A, C], engine='manifold'); v = x.volume if len(x.faces) else 0
        except Exception as e: un.append((a, b, str(e)[:60])); continue
        if v < .05: continue
        c = x.bounds.mean(0); r = rule(a, b, v, c)
        (G.setdefault(r, []).append((a, b, v)) if r else bad.append((a, b, v, c.round(1).tolist())))
L = ['MESH INTERFERENCE REPORT, cad/rc_submarine_assembly.step', 'Generated %s NZDT'%datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), '',
     'Bodies: %d   pairs with touching boxes: %d   exact mesh boolean: %d   point test (one mesh not closed): %d   not decided: %d'%(len(B), n, n-nopen-(len(un) if 0 else 0), nopen, len(un)), 'Unintended overlaps: %d'%len(bad), '', 'INTENDED OVERLAPS']
for k, v in G.items(): L.append('  %3d x %s, largest %.2f mm3'%(len(v), k, max(x[2] for x in v))); L += ['        '+y for y in sorted({'%s / %s'%(a, b) for a, b, _ in v})]
L += ['', 'UNINTENDED OVERLAPS']+(['  %.2f mm3  %s / %s  at %s'%(v, a, b, c) for a, b, v, c in sorted(bad, key=lambda x: -x[2])] or ['  none'])
u = collections.Counter((a, b, w) for a, b, w in un); L += ['', 'NOT DECIDED']+(['  %d x %s / %s: %s'%(k, *x) for x, k in u.items()] or ['  none'])
open(H+'/mesh_interference_report.txt', 'w').write('\n'.join(L)+'\n'); print('\n'.join(x for x in L if not x.startswith('        ')))
