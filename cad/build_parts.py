"""Build every native part: cad/parts/<name>.sc plus STEP/STL. Usage: build_parts.py [NAME ...]"""
import sys,os,json
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H); sys.path[:0]=[H]
from sc import run
import parts
os.makedirs(H+'/parts',exist_ok=True); os.makedirs(ROOT+'/_work/pstl',exist_ok=True)
def go(p):
    st=p.steps+[('appearance.assign',{'bodies':[p.name],'color':p.color}),('inspect.measure',{'body':p.name}) if 0 else ('appearance.assign',{'bodies':[p.name],'color':p.color})]
    f=H+'/parts/'+p.name.lower()
    r=run(st,save=f+'.sc',outs=[ROOT+'/_work/pstl/'+p.name.lower()+'.stl',ROOT+'/_work/pstl/'+p.name.lower()+'.step'],plug=False)
    return p.name,r[0],r[2][-400:] if r[0] else '', '' if r[0]==0 else str(r[1])[-500:]
L=[p for p in parts.all_parts() if len(sys.argv)<2 or p.name in sys.argv[1:]]
bad=0
with ThreadPoolExecutor(6) as ex:
    for x in ex.map(go,L):
        if x[1]: bad+=1; print('FAIL',x)
print(len(L),'parts',bad,'failed')
import trimesh
for p in L:
    f=ROOT+'/_work/pstl/'+p.name.lower()+'.stl'
    if os.path.exists(f):
        m=trimesh.load(f); print('%-18s wt=%s bodies=%d vol=%.1f cm3 bb=%s'%(p.name,m.is_watertight,len(m.split(only_watertight=False)),m.volume/1000,m.bounds.round(1).tolist()))
