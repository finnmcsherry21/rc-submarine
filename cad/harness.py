"""Harness definition and router for the CableCauldron build.
Vessel frame: X fwd, Y port, Z up (mm). Each wire: end A, direction out of A, end B, direction out of B, via points.
route() relaxes the via points against a voxel distance field of the assembly and against every other wire,
and writes cad/harness_paths.json, which build_harness.py turns into native CableCauldron cables."""
import json,math,os,sys
import numpy as np
from scipy.interpolate import BSpline
from scipy.spatial import cKDTree
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H)
OD={16:2.5,18:2.1,20:1.8,22:1.5,26:1.0}; CU={16:1.4,18:1.1,20:.9,22:.72,26:.46}
W=[]
def wire(name,fr,to,awg,color,A,dA,B,dB,via=(),la=2.5,lb=2.5,od=None,cores=1,ext=False):
    W.append(dict(name=name,fr=fr,to=to,awg=awg,color=color,A=A,dA=dA,B=B,dB=dB,via=list(via),la=la,lb=lb,od=od or OD[awg],cores=cores,ext=ext))
X_,x_,Y_,y_,Z_,z_=(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)
port=[.6+v for v in (3.65,9.35,14.9,20.5,26.05)]; BX,BZ=-1.0,-4.2
EX=-27.6
wire('BAT+','Battery +','Fuse in',16,'red',(25.2,-16,11),x_,(8.0,-21.7,2.95),X_,[(18,-17,9),(18,-20,4)],1.5,1.5)
wire('BAT-','Battery -','NEG bus 1',16,'black',(25.2,-8,11),x_,(BX,3.1,BZ),x_,[(8,-6,12),(-10,1,12),(-20,3,5),(-20,3,-3)],1.5,4)
wire('FUSED+','Fuse out','POS bus 5',16,'red',(-3.95,-21.7,2.95),x_,(BX,-port[4],BZ),x_,[(-9,-21.7,3.6),(-13,-22.6,2),(-14,-24.2,-.8),(-13,-25.9,-3.8),(-9,-26.6,-4.9)],1.5,2.5)
for n,y,z,b,via,c in (('PH V+',2.95,-6.95,-port[0],[(-15,-1,-5)],'red'),('PV V+',2.95,-14.95,-port[1],[(-19,2,-14.5),(-12,-9,-11)],'red'),('SH V+',-15.15,-6.95,-port[2],[],'red'),('SV V+',-15.15,-14.95,-port[3],[(-14,-20,-10)],'red'),
                    ('PH V-',15.05,-6.95,port[3],[],'black'),('PV V-',15.05,-14.95,port[4],[(-14,24,-11)],'black'),('SH V-',-3.05,-6.95,port[1],[(-19,-2,-9),(-12,8,-9)],'black'),('SV V-',-3.05,-14.95,port[2],[(-19,-1,-18),(-12,13,-14)],'black')):
    wire(n,'ESC '+n[:2],('POS' if c=='red' else 'NEG')+' bus %d'%(1+min(range(5),key=lambda i:abs(port[i]-abs(b)))),18,c,(EX,y,z),X_,(BX,b,BZ),x_,via,2,4)
wire('BUCK IN+','Fuse out','LM2596 IN+',20,'red',(-3,-19.5,3.0),Y_,(19.6,10.6,7.9),Z_,[(-2,-8,4),(6,0,8),(17,6,13)],1.5,2.5)
wire('BUCK IN-','NEG bus 1','LM2596 IN-',20,'black',(BX,5.35,BZ),x_,(19.6,27.4,7.9),Z_,[(-9,6,-4),(-14,6,0),(-10,5,5),(4,4,12),(12,8,22),(19,24,21)],4,2.5)
wire('5V PI','LM2596 OUT+','Pi pin 2 (5V)',20,'red',(-19.6,10.6,7.9),Z_,(-83.63,31.77,14.6),Z_,[(-22,4,13),(-40,2,10),(-65,2,10),(-80,8,16),(-83,24,20)],2.5,1.6,od=1.5)
wire('5V ESP','LM2596 OUT+','ESP32 VIN',22,'red',(-21.3,10.6,7.9),Z_,(-80.66,-6.3,14.2),Z_,[(-25,1,8),(-45,0,6),(-70,0,7),(-79,-2,16)],2.5,2)
wire('GND PI','LM2596 OUT-','Pi pin 6 (GND)',20,'black',(-19.6,27.4,7.9),Z_,(-78.55,31.77,14.6),Z_,[(-22,28,14),(-35,25,18),(-60,24,18),(-76,28,20)],2.5,1.6,od=1.5)
wire('GND ESP','LM2596 OUT-','ESP32 GND',22,'black',(-21.3,27.4,7.9),Z_,(-78.12,-6.3,14.2),Z_,[(-24,22,20),(-35,8,18),(-60,3,18),(-77,-1,18)],2.5,2)
wire('VBAT SENSE','LM2596 IN+','ESP32 VP (ADC1)',26,'orange',(18.1,10.6,7.9),Z_,(-47.64,-6.3,14.2),Z_,[(12,4,16),(-5,0,18),(-30,-2,18),(-46,-4,18)],2.5,2)
def pin(i): return -45.1-2.54*i
G={7:'D25',8:'D26',9:'D27',10:'D14'}
for n,y,z,i,c,via in (('PH SIG',9.0,-6.3,7,'white',[(-20,5,-5),(-20,0,2),(-30,-1,8),(-55,-2,9)]),('PV SIG',9.0,-14.3,8,'yellow',[(-18,7,-14),(-15,0,-8),(-16,-1,1),(-30,-1,4),(-58,-1,5)]),
                      ('SH SIG',-9.1,-6.3,9,'blue',[(-21,-9,-6),(-20,-7,1),(-30,-3,6),(-60,-3,8)]),('SV SIG',-9.1,-14.3,10,'green',[(-19,-9,-14),(-16,-8,-7),(-17,-6,1),(-30,-3,3.5),(-62,-1,4)])):
    wire(n,'ESC '+n[:2],'ESP32 '+G[i],26,c,(EX,y,z),X_,(pin(i),-6.3,14.2),Z_,[*via,(pin(i)+1,-3,16)],2,2)
def pi(p): c=(p-1)//2; return -83.63+2.54*c, (29.23 if p%2 else 31.77)
wire('UART TX','Pi pin 8 (TXD)','ESP32 D34 (RX)',26,'yellow',(*pi(8),14.6),Z_,(pin(3),-6.3,14.2),Z_,[(-74,26,19),(-65,12,17),(-55,0,17)],1.6,2)
wire('UART RX','Pi pin 10 (RXD)','ESP32 D32 (TX)',26,'green',(*pi(10),14.6),Z_,(pin(5),-6.3,14.2),Z_,[(-71,26,18),(-66,12,14),(-59,0,15)],1.6,2)
IX=lambda i:-16-1.3-2.54*i
wire('IMU SCL','GY-521 SCL','ESP32 D13',26,'yellow',(IX(2),-18.6,5.8),Z_,(pin(12),-6.3,14.2),Z_,[(-28,-10,12),(-36,-3,12),(-60,-2,12),(-74,-3,14)],2,2)
wire('IMU SDA','GY-521 SDA','ESP32 D33',26,'blue',(IX(3),-18.6,5.8),Z_,(pin(6),-6.3,14.2),Z_,[(-30,-10,10),(-37,-4,10),(-50,-3,11),(-59,-3,14)],2,2)
wire('IMU VCC','GY-521 VCC','LM2596 OUT+',26,'red',(IX(0),-18.6,5.8),Z_,(-18.0,10.6,7.9),Z_,[(-17,-8,14),(-18,4,14)],2,2.5)
wire('IMU GND','GY-521 GND','LM2596 OUT-',26,'black',(IX(1),-18.6,5.8),Z_,(-18.0,27.4,7.9),Z_,[(-19,-6,18),(-18,10,21),(-18,22,20)],2,2.5)
wire('LEAK PROBE','Tube low point','ESP32 D35',26,'white',(-15,-6,-35.6),Z_,(pin(4),-6.3,14.2),Z_,[(-14,-5,-20),(-13,-4,-6),(-14,-3,2),(-25,-1,13),(-50,-1,15)],4,2)
pad={'3V3':(80.2,11.75),'MOSI':(80.2,9.2),'MISO':(80.2,6.65),'SCLK':(80.2,4.1),'GND':(77.7,11.75),'RST':(77.7,9.2),'INT':(77.7,6.65),'CS':(77.7,4.1)}
for i,(n,p,c) in enumerate((('GND',20,'black'),('RST',18,'gray'),('INT',22,'purple'),('CS',24,'white'),('3V3',17,'red'),('MOSI',19,'blue'),('MISO',21,'green'),('SCLK',23,'yellow'))):
    a,b=i//4,i%4; y,z=30.5-1.5*b,(18.5+1.5*b if a==0 else 16.8+1.5*b)
    px,py=pad[n]
    wire('ETH '+n,'Pi pin %d'%p,'W5500 '+n,26,c,(*pi(p),14.6),Z_,(px,py,22.9),Z_,[(-45,y,z),(-20,y-1,z+1.5),(10,y-2,z+3),(40,y-5,z+5),(66,y-8,z+6),(px,py+3,27)],1.6,2)
PEN={'PH':(18.2,10.5),'PV':(18.2,-10.5),'SH':(-18.2,10.5),'SV':(-18.2,-10.5)}; ESCP={'PH':(17.6,-6.7),'PV':(17.6,-14.7),'SH':(-.5,-6.7),'SV':(-.5,-14.7)}
for k in PEN:
    cy,cz=PEN[k]; oy,oz=ESCP[k]
    for j,(lx,c) in enumerate(((-2.7,'yellow'),(-8.6,'green'),(-14.3,'blue'))):
        a=math.radians((30,270,150)[j]); ey,ez=cy+1.42*math.cos(a),cz+1.42*math.sin(a); y=oy+lx
        wire('%s PHASE %s'%(k,'ABC'[j]),'ESC '+k,'Thruster '+k,18,c,(-79.3,y,oz),x_,(-130.5,ey,ez),X_,[(-92,y,oz),(-103,(y+ey)/2,(oz+ez)/2)],2.5,17.5)
for s,k in ((1,'P'),(-1,'S')):
    wire(k+'H CABLE','Thruster '+k+'H','Penetrator '+k+'H',18,'black',(-101.2,s*76.1,0),(0,-s,0),(-154.6,s*18.2,10.5),x_,[(-104,s*64,0),(-120,s*60,0),(-150,s*68,1),(-185,s*74,3),(-212,s*62,5),(-216,s*42,7),(-204,s*24,9),(-184,s*18.5,10.5)],2,6,od=7.0,cores=3,ext=True)
    wire(k+'V CABLE','Thruster '+k+'V','Penetrator '+k+'V',18,'black',(14.95,s*76.1,-29.2),(0,-s,0),(-154.6,s*18.2,-10.5),x_,[(11,s*60,-31),(-8,s*50,-40),(-42,s*46,-46.5),(-100,s*46,-46.5),(-150,s*46,-47),(-188,s*46,-48),(-212,s*40,-42),(-217,s*30,-27),(-206,s*21,-14),(-184,s*18.5,-10.5)],2,6,od=7.0,cores=3,ext=True)
wire('TETHER','Penetrator','Clamp pass 1',26,'blue',(-149,0,21),x_,(-46,16,86),x_,[(-180,0,21),(-204,1,28),(-216,6,48),(-212,12,72),(-192,16,85),(-165,16,86),(-120,16,86)],3,45,od=4.0,cores=4,ext=True)
wire('TETHER LOOP','Clamp pass 1','Clamp pass 2',26,'blue',(-46,16,86),X_,(-46,-16,86),X_,[(-31,15,86),(-27,0,86),(-31,-15,86)],3,3,od=4.0,cores=4,ext=True)
wire('TETHER OUT','Clamp pass 2','Surface laptop',26,'blue',(-46,-16,86),x_,(-235,-25,114),X_,[(-130,-16,86),(-170,-18,92),(-205,-22,104)],45,4,od=4.0,cores=4,ext=True)
wire('TETHER INNER','Penetrator','RJ45 plug',26,'blue',(-130.5,0,21),X_,(2.6,0,29),x_,[(-104,0,22),(-88,0,26),(-60,0,26.5),(-30,0,27),(-12,0,29)],17.5,4,od=4.0,cores=4)

def basis(m,n):
    k=3; t=np.concatenate([[0]*k,np.linspace(0,1,m-k+1),[1]*k]); u=np.linspace(0,1,n)
    f=lambda d:np.column_stack([BSpline(t,np.eye(m)[i],k).derivative(d)(u) if d else BSpline(t,np.eye(m)[i],k)(u) for i in range(m)])
    return f(0),f(1),f(2)
def setup(w,sp):
    A,B=np.array(w['A'],float),np.array(w['B'],float); dA,dB=np.array(w['dA'],float),np.array(w['dB'],float)
    a,b=A+dA*w['la'],B+dB*w['lb']; e=max(1.0,.8*w['od']) if not w['ext'] else 14/3
    P=[a+dA*e]+[np.array(v,float) for v in w['via']]+[b+dB*e]; P=np.array(P); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    n=max(4,int(L[-1]/sp)+1); q=np.linspace(0,L[-1],n); P=np.column_stack([np.interp(q,L,P[:,i]) for i in range(3)])
    return np.vstack([a,P,b]),A,B
def signed(meshes,lo,hi,h):
    from scipy.ndimage import distance_transform_edt as edt
    N=np.ceil((hi-lo)/h).astype(int); occ=np.zeros(N,bool)
    for m in meshes:
        if (m.bounds[0]>hi).any() or (m.bounds[1]<lo).any(): continue
        v=m.voxelized(h,max_iter=100)
        try: v=v.fill()
        except Exception: pass
        p=np.round((v.points-lo)/h-.5).astype(int); ok=((p>=0)&(p<N)).all(1); occ[tuple(p[ok].T)]=True
    return (edt(~occ)-edt(occ))*h
class Field:
    def __init__(s,d,lo,h,tube):
        s.d,s.lo,s.h,s.tube=d,lo,h,tube; s.g=np.gradient(d,h)
    def __call__(s,p):
        from scipy.ndimage import map_coordinates as mc
        q=((p-s.lo)/s.h-.5).T; d=mc(s.d,q,order=1,mode='nearest'); g=np.column_stack([mc(c,q,order=1,mode='nearest') for c in s.g]); return d,g
def meshes():
    import trimesh
    sys.path[:0]=[H]; import build_assembly as BA
    L=[]
    for n,f,M in BA.ITEMS:
        s=ROOT+('/_work/pstl/' if '/parts/' in f else '/_work/cstl/')+os.path.basename(f)[:-3]+'.stl'
        m=trimesh.load(s); m.apply_transform(np.array(M).reshape(4,4)); m.metadata['n']=n; L.append(m)
    for s,Ln,pts,d,w in BA.F:
        for p in pts:
            dd=np.array(d); r=float(s[1:])/2
            for (h0,h1,rr) in ((0,2*r,r*1.85),(-Ln,0,r)):
                c=trimesh.creation.cylinder(rr,abs(h1-h0)); c.apply_transform(trimesh.geometry.align_vectors([0,0,1],dd)); c.apply_translation(np.array(p)+dd*(h0+h1)/2); L.append(c)
    b=trimesh.creation.box((21.5,11.7,8.3)); b.apply_translation((13.6,0,29)); L.append(b)
    import build_harness as BH
    for bx in BH.FFC_BOXES: c=trimesh.creation.box(np.subtract(bx[1],bx[0])); c.apply_translation(np.add(bx[0],bx[1])/2); L.append(c)
    return L
def route(it=900,which=(False,True)):
    ms=meshes(); out=json.load(open(H+'/harness_paths.json')) if len(which)==1 else [None]*len(W)
    for ext in which:
        ids=[i for i,w in enumerate(W) if w['ext']==ext]
        lo,hi,h=(np.array([-135.,-39,-39]),np.array([100.,39,39]),.4) if not ext else (np.array([-245.,-150,-90]),np.array([130.,150,125]),1.0)
        F=Field(signed(ms,lo,hi,h),lo,h,not ext)
        st=[]
        for i in ids:
            C,A,B=setup(W[i],5.0 if not ext else 14.0); n=max(30,int(len(C)*(5 if not ext else 14)/ (1.0 if not ext else 2.5))); st.append([C,A,B,basis(len(C),n),np.zeros_like(C),np.zeros_like(C)])
        rad=[W[i]['od']/2 for i in ids]; R=np.concatenate([np.full(len(s[3][0]),r) for s,r in zip(st,rad)]); O=np.concatenate([np.full(len(s[3][0]),k) for k,s in enumerate(st)])
        lead=[]; lo_=[]; lr=[]
        for k,s in enumerate(st):
            for a,b in ((s[1],s[0][0]),(s[2],s[0][-1])):
                q=a+(b-a)*np.linspace(0,1,max(3,int(np.linalg.norm(b-a))))[:,None]; lead.append(q); lo_+= [k]*len(q); lr+=[rad[k]]*len(q)
        lead=np.vstack(lead); lo_=np.array(lo_); lr=np.array(lr)
        mg=.35 if not ext else 1.0; J=[W[i]['name'].startswith('TETHER') and ext for i in ids]
        for t in range(it):
            S=[s[3][0]@s[0] for s in st]; A=np.vstack(S); G=np.zeros_like(A)
            d,g=F(A); need=R+mg+h*.5; v=np.maximum(0,need-d); G-=(2*v)[:,None]*g*1.0
            if not ext:
                r=np.hypot(A[:,1],A[:,2]); lim=np.where(A[:,0]>-100,37.6,35.6)-R; v=np.maximum(0,r-lim); G[:,1:]+=(4*v/np.maximum(r,1e-6))[:,None]*A[:,1:]
            Q=np.vstack([A,lead]); qo=np.r_[O,lo_]; qr=np.r_[R,lr]; T=cKDTree(Q); pr=T.query_pairs(2*max(rad)+mg,output_type='ndarray')
            if len(pr):
                a,b=pr[:,0],pr[:,1]; m=(qo[a]!=qo[b])
                if ext: jj=np.array(J); m&=~(jj[qo[a]]&jj[qo[b]])
                a,b=a[m],b[m]; D=Q[a]-Q[b]; dd=np.linalg.norm(D,axis=1); v=np.maximum(0,qr[a]+qr[b]+(.45 if not ext else 2)-dd); f=(2*v/np.maximum(dd,1e-3))[:,None]*D
                GG=np.zeros_like(Q); np.add.at(GG,a,-f); np.add.at(GG,b,f); G+=GG[:len(A)]
            p=0
            for k,s in enumerate(st):
                n=len(S[k]); B0,B1,B2=s[3]; g=B0.T@G[p:p+n]*(1.0); p+=n
                L=np.linalg.norm(np.diff(S[k],axis=0),axis=1).sum(); c1,c2=B1@s[0]/L,B2@s[0]/L**2     # near arc length derivatives
                sp=np.linalg.norm(c1,axis=1)[:,None]; kv=c2/np.maximum(sp,.3)**2; km=np.linalg.norm(kv,axis=1); Rm=(2.2 if W[ids[k]]['od']<4 else 3.4)*W[ids[k]]['od']*(1.0)
                Rm=max(Rm,1.7); ex=np.maximum(0,km-1/Rm)/np.maximum(km,1e-6)
                g+= (B2.T@(kv*(ex[:,None]*Rm**2*(5.0 if not ext else 12.0)+.4*Rm)))/L**2*1.0 *(1.0) + (B1.T@(c1*(np.maximum(0,sp-1.35)-2*np.maximum(0,.75-sp)/np.maximum(sp,.1))))/L*(12 if not ext else 30)
                g[[0,1,-2,-1]]=0
                s[4]=.9*s[4]+.1*g; s[5]=.99*s[5]+.01*g*g; mh=s[4]/(1-.9**(t+1)); vh=s[5]/(1-.99**(t+1)); lr_=(.25 if not ext else .5)*(1-t/it)+.01
                s[0]=s[0]-lr_*mh/(np.sqrt(vh)+1e-4)
        for k,i in enumerate(ids): out[i]=dict(W[i],ctrl=st[k][0].round(4).tolist())
        report([out[i] for i in ids],F,ext)
    # the fused feed is a plain half turn through its slot: set it exactly instead of relaxing it
    w=next(o for o in out if o['name']=='FUSED+'); a,b=np.array(w['A'])+np.array(w['dA'])*w['la'],np.array(w['B'])+np.array(w['dB'])*w['lb']; x0=min(a[0],b[0])-.5
    p,q=np.array([x0,*a[1:]]),np.array([x0,*b[1:]]); r=np.linalg.norm(p-q)/2; u=(p-q)/(2*r); th=np.linspace(0,np.pi,60)[:,None]
    path=np.vstack([a+(p-a)*np.linspace(0,1,8)[:-1,None],(p+q)/2+r*(np.cos(th)*u+np.sin(th)*np.array([-1.,0,0])),q+(b-q)*np.linspace(0,1,12)[1:,None]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; path=np.column_stack([np.interp(np.linspace(0,s[-1],200),s,path[:,i]) for i in range(3)])
    B=basis(9,200)[0]; rhs=path-B[:,[0]]*a-B[:,[-1]]*b; C=np.vstack([a,np.linalg.lstsq(B[:,1:-1],rhs,rcond=None)[0],b]); C[1,1:]=a[1:]; C[-2,1:]=b[1:]; w['ctrl']=C.round(4).tolist()
    report([o for o in out if not o['ext']],F if False in which else Field(signed(ms,np.array([-135.,-39,-39]),np.array([100.,39,39]),.4),np.array([-135.,-39,-39]),.4,True),False)
    json.dump(out,open(H+'/harness_paths.json','w'))
def report(L,F,ext):
    cs=[]
    for w in L:
        C=np.array(w['ctrl']); B0,B1,B2=basis(len(C),400); c=B0@C; d1,d2=B1@C,B2@C; k=np.linalg.norm(np.cross(d1,d2),axis=1)/np.linalg.norm(d1,axis=1)**3; R=1/max(k.max(),1e-9)
        w['min_bend_mm']=round(R,2); w['length_mm']=round(np.linalg.norm(np.diff(c,axis=0),axis=1).sum()+w['la']+w['lb'],1)
        A,B=np.array(w['A']),np.array(w['B']); f=lambda a,b:a+(b-a)*np.linspace(0,1,20)[:,None]; full=np.vstack([f(A,C[0]),c,f(C[-1],B)]); cs.append(full)
        d,_=F(c); q=int(np.argmin(d)); rr=np.hypot(c[:,1],c[:,2]).max()
        if R<1.9*w['od'] or d[q]<w['od']/2+.05: print('%-14s bend %.1f mm (%.1f OD) at %s  part gap %.2f at %s'%(w['name'],R,R/w['od'],c[int(k.argmax())].round(0).tolist(),d[q]-w['od']/2,c[q].round(1).tolist()))
    n=0
    for i in range(len(L)):
        T=cKDTree(cs[i])
        for j in range(i+1,len(L)):
            if ext and 'TETHER' in L[i]['name'] and 'TETHER' in L[j]['name']: continue
            d,_=T.query(cs[j]); q=int(np.argmin(d)); g=d[q]-(L[i]['od']+L[j]['od'])/2
            if g<.02: n+=1; print('CLASH %s / %s %.2f at %s'%(L[i]['name'],L[j]['name'],g,cs[j][q].round(1).tolist()))
    print(len(L),'routed, wire clashes',n,' min bend',sorted((round(w['min_bend_mm']/w['od'],1),w['name']) for w in L)[:6])
if __name__=='__main__': route(int(sys.argv[1]) if len(sys.argv)>1 else 900,*([(sys.argv[2]=='ext',)] if len(sys.argv)>2 else []))
