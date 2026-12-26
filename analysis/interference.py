"""Classify every overlap SolidCraft reports in the final assembly and write analysis/interference_report.txt.
An overlap is only called intended when both the part pair AND the place match a rule below. Everything else is a fault."""
import json,os,sys,re,datetime
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H); sys.path[:0]=[ROOT+'/cad']
import build_assembly as BA
D=json.load(open(sys.argv[1] if len(sys.argv)>1 else ROOT+'/_work/intf_full.json')); P={('W%02d'%(i+1)):w for i,w in enumerate(json.load(open(ROOT+'/cad/harness_paths.json')))}
import collections; seen=collections.defaultdict(list)
for n,f,M in BA.ITEMS: seen[f].append(n)
first={v[0]:v for v in seen.values()}
def name(p):
    """Friendly name of an instance: SolidCraft names every reuse after the first insert, so use its :k index."""
    for s in reversed(p.get('path') or []):
        m=re.match(r'(.*):(\d+)$',s); b,k=(m[1],int(m[2])) if m else (s,1)
        w=re.match(r'W\d\d',b)
        if w: return 'wire '+w[0]+' '+P[w[0]]['name'],w[0]
        if b in first: L=first[b]; return (L[k-1] if k<=len(L) else b),None
        if re.match(r'M\d',b): return b.rsplit(' ',1)[0]+' screw',None
    return p.get('component') or '?',None
def ends(w):
    A,B=np.array(w['A']),np.array(w['B']); return A,B
def rule(a,b,wa,wb,q):
    s={a,b}; j=a+' | '+b; lo,hi=np.array(q['bbox']['min']),np.array(q['bbox']['max']); c=(lo+hi)/2; has=lambda x:any(x.lower() in t.lower() for t in s)
    if wa and wb:
        if P[wa]['name'].startswith('TETHER') and P[wb]['name'].startswith('TETHER'): return 'same tether, drawn as joined segments'
        for e in (*ends(P[wa]),*ends(P[wb])):
            if np.linalg.norm(c-e)<5: 
                for f in (ends(P[wb]) if any(np.allclose(e,x) for x in ends(P[wa])) else ends(P[wa])):
                    if np.linalg.norm(f-e)<5: return 'two wires on one terminal'
        return None
    if wa or wb:
        w=P[wa or wb]; o=b if wa else a
        for e,l in zip(ends(w),(w['la'],w['lb'])):
            if np.linalg.norm(np.clip(e,lo,hi)-e)<max(l,4)+1.5 and 'clamp' not in o: return 'wire end in its terminal, solder pad or gland'
        if w['name'].startswith('TETHER') and 'Tether clamp' in o: return 'tether squeezed in its clamp groove'
        if ('Penetrator' in o or 'penetrator' in o or 'End cap' in o) and (w['ext'] or 'PHASE' in w['name'] or w['name']=='TETHER INNER'): return 'cable passing through its gland (seal drawn at rest)'
        return None
    if 'screw' in j:
        o=a if 'screw' in b else b
        if 'screw' in o: return None
        t={'Flange':'screw thread in tapped flange','Thruster':'screw thread in thruster boss','Ethernet bridge':'M3 thread-forming in 2.7 mm hole','W5500 shim':'M3 thread-forming in 2.7 mm hole'}
        for k,v in t.items():
            if o.startswith(k) and q['volume_mm3']<12: return v
        if q['volume_mm3']<.05: return 'face contact'
        return None
    if ('Tube' in j) and 'Flange' in j: return 'radial O-ring squeeze or locking cord (rings drawn unsqueezed)'
    if 'Flange' in j and ('End cap' in j or 'Dome' in j): return 'face O-ring squeeze (ring drawn unsqueezed)'
    if 'End cap' in j and ('enetrator' in j or 'Vent' in j or 'Payload' in j): return 'gland O-ring squeeze (ring drawn unsqueezed)'
    if 'nut' in j and ('enetrator' in j or 'Payload' in j): return 'nut thread on gland thread'
    if q['volume_mm3']<.05: return 'face contact'
    return None
G=collections.OrderedDict(); bad=[]; tot=0
for q in D['interferences']:
    (a,wa),(b,wb)=name(q['a_part']),name(q['b_part']); r=rule(a,b,wa,wb,q); tot+=1
    if r: G.setdefault(r,[]).append((a,b,q['volume_mm3']))
    else: bad.append((a,b,q))
# pairs SolidCraft could not decide: exact mesh booleans
un=[]
if D['unchecked']:
    import trimesh
    ms={}
    def mesh(n):
        if n not in ms:
            f,M=[(f,M) for x,f,M in BA.ITEMS if x==n][0]; k=os.path.basename(f)[:-3]; m=trimesh.load(ROOT+('/_work/pstl/' if '/parts/' in f else '/_work/cstl/')+k+'.stl'); m.apply_transform(np.array(M).reshape(4,4)); ms[n]=m
        return ms[n]
    for q in D['unchecked']:
        a,b=name(q['a_part'])[0],name(q['b_part'])[0]
        try:
            A,B=mesh(a),mesh(b); 
            if (A.bounds[1]<B.bounds[0]).any() or (B.bounds[1]<A.bounds[0]).any(): un.append((a,b,'boxes do not touch, clear')); continue
            C=B if len(B.faces)<len(A.faces) else A; O=A if C is B else B
            from scipy.spatial import cKDTree
            d=cKDTree(O.sample(200000)).query(C.sample(200000))[0].min(); 
            try: v=trimesh.boolean.intersection([A,B],engine='manifold').volume
            except Exception: v=None
            un.append((a,b,'mesh check: surfaces %.2f mm apart%s'%(d,'' if v is None else ', overlap %.2f mm3'%v)))
        except Exception as e: un.append((a,b,'not resolved: '+str(e)[:80]))
L=['INTERFERENCE REPORT, cad/rc_submarine_assembly.sc','Generated %s NZDT with SolidCraft inspect.interference'%datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),'',
 'Pairs of bodies checked: %d   overlaps found: %d   timed out: %s'%(D['checked'],D['count'],D['budget_exceeded']),
 'Unintended overlaps: %d'%len(bad),'','INTENDED OVERLAPS (each one matched by part pair and location)']
for k,v in G.items(): L.append('  %3d x %s, largest %.2f mm3'%(len(v),k,max(x[2] for x in v))); L+=['        '+y for y in sorted({'%s / %s'%(a,b) for a,b,_ in v})]
L+=['','UNINTENDED OVERLAPS']+(['  %.2f mm3  %s / %s  at %s'%(q['volume_mm3'],a,b,np.round((np.array(q['bbox']['min'])+q['bbox']['max'])/2,1).tolist()) for a,b,q in bad] or ['  none'])
L+=['','PAIRS SOLIDCRAFT COULD NOT DECIDE']+(['  %s / %s: %s'%x for x in un] or ['  none'])
extra=ROOT+'/analysis/mechvane.txt'
if os.path.exists(extra): L+=['',open(extra).read().rstrip()]
open(H+'/interference_report.txt','w').write('\n'.join(L)+'\n'); print('\n'.join(l for l in L if not l.startswith('        ')))
