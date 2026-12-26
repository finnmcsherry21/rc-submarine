
"""Hand-placed route for the two vertical thruster cables: along the lower edge of the side plates, above the keel. Run after harness.py, with 'save'."""
import sys,json,os,numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0,'cad')
import harness as hz
from scipy.spatial import cKDTree
P=json.load(open('cad/harness_paths.json')); W={w['name']:w for w in P}
def dens(p,n=600):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; return np.column_stack([np.interp(np.linspace(0,s[-1],n),s,p[:,i]) for i in range(3)])
def path(s):
    # corner points with fillet radius; the last turn is a tilted half circle into the penetrator
    a=np.array([14.95,74.1,-29.2]); e=np.array([-160.6,18.2,-10.5])
    c0=np.array([-162.,48.5,-46.]); d=e-c0; d[0]=0; r=np.linalg.norm(d)/2; u=d/(2*r)
    th=np.linspace(0,np.pi,60)[:,None]; mid=(c0+np.array([-162,18.2,-10.5]))/2
    arc=mid-r*np.cos(th)*u+r*np.sin(th)*np.array([-1.,0,0])
    pts=[a,(14.95,53,-30.2),(-46,51.5,-30.5),(-74,50,-46),tuple(c0)]; rad=[0,17,40,40,0]
    out=[a]; pts=[np.array(p,float) for p in pts]
    for i in range(1,len(pts)-1):
        p,q,n=pts[i-1],pts[i],pts[i+1]; d1=(p-q)/np.linalg.norm(p-q); d2=(n-q)/np.linalg.norm(n-q); ang=np.arccos(np.clip(d1@d2,-1,1)); t=rad[i]/np.tan(ang/2); R=rad[i]
        bis=(d1+d2); bis/=np.linalg.norm(bis); c=q+bis*R/np.sin(ang/2); A,B=q+d1*t,q+d2*t; va,vb=(A-c)/R,(B-c)/R; w=np.pi-ang
        k=np.linspace(0,1,30)[:,None]; out+=list(c+R*(np.sin((1-k)*w)*va+np.sin(k*w)*vb)/np.sin(w))
    return np.vstack([out,arc,e])*np.array([1,s,1])
ms=hz.meshes(); lo,hi=np.array([-215.,-90,-80]),np.array([40.,90,30]); F=hz.Field(hz.signed(ms,lo,hi,1.0),lo,1.0,False)
for k,s in (('P',1),('S',-1)):
    w=W[k+'V CABLE']; p=dens(path(s)); n=26; B=hz.basis(n,600)[0]
    # least squares spline with clamped ends and end tangents
    C=np.vstack([p[0],np.linalg.lstsq(B[:,1:-1],p-B[:,[0]]*p[0]-B[:,[-1]]*p[-1],rcond=None)[0],p[-1]])
    C[1,[0,2]]=C[0,[0,2]]; C[-2,1:]=C[-1,1:]
    w['ctrl']=C.round(4).tolist(); w['via']=[]
    q=hz.basis(n,400)[0]@C; d,_=F(q); i=np.argsort(d)[:1]; print(k,'min part gap',round(float(d.min()-3.5),2),q[d.argmin()].round(1).tolist(),'zmin',q[:,2].min().round(1),'xmin',q[:,0].min().round(1),'fit err',np.abs(q-dens(path(s),400)).max().round(2))
    for o in P:
        if o is w or not o['ext']: continue
        g=cKDTree(q).query(hz.basis(len(o['ctrl']),400)[0]@np.array(o['ctrl']))[0].min()-(o['od']+7)/2
        if g<6: print('  gap to',o['name'],round(g,2))
hz.report([o for o in P if o['ext']],F,True)
if 'save' in sys.argv: json.dump(P,open('cad/harness_paths.json','w'))
