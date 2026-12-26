import json, os, re, numpy as np, trimesh
import os; ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); MD=ROOT+'/_work/rend/mesh'
MAN=json.load(open(ROOT+'/_work/rend/manifest.json'))
def srgb(c):
    return tuple(float(x) for x in c)  # OCCT colours are already linear-ish? keep as is
ITEMS=[]
for m in MAN:
    top=m['path'][0]
    for p in m['parts']:
        ITEMS.append(dict(top=top, file=os.path.join(MD,p['file']), color=p['color'] or m['refcolor'], idx=m['idx']))
def bounds(items):
    lo=np.full(3,1e9); hi=-lo
    for it in items:
        b=bb(it); lo=np.minimum(lo,b[0]); hi=np.maximum(hi,b[1])
    return lo,hi
BB={}
def bb(it):
    f=it['file']
    if f not in BB: BB[f]=trimesh.load(f).bounds
    return BB[f]
def is_ext(it):
    if not it['top'].startswith('Wire harness'): return False
    if 'EXT' not in it:
        b=bb(it); it['EXT']=bool(b[0][0]<-125 or np.abs(b[:,1]).max()>46 or np.abs(b[:,2]).max()>46)
    return it['EXT']
if __name__=='__main__':
    lo,hi=bounds(ITEMS); print('overall', lo.round(1), hi.round(1), (hi-lo).round(1))
    tops={}
    for it in ITEMS: tops.setdefault(it['top'],[]).append(it)
    for t,its in tops.items():
        lo,hi=bounds(its); cols={tuple(np.round(i['color'],2)) if i['color'] else None for i in its}
        print(f"{t:36s} n={len(its):3d} bb {lo.round(1)} {hi.round(1)} cols {list(cols)[:3]}")
