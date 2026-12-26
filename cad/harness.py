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
def wire(name,fr,to,awg,color,A,dA,B,dB,via=(),la=2.5,lb=2.5,od=None,cores=1,ext=False,rm=None,note=''):
    W.append(dict(rm=rm,note=note,name=name,fr=fr,to=to,awg=awg,color=color,A=A,dA=dA,B=B,dB=dB,via=list(via),la=la,lb=lb,od=od or OD[awg],cores=cores,ext=ext))
X_,x_,Y_,y_,Z_,z_=(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)
port=[.6+v for v in (3.65,9.35,14.9,20.5,26.05)]; BX,BZ=-1.0,-4.2
EX=-27.6
wire('BAT+','Battery +','Fuse in',16,'red',(25.2,-16,11),x_,(8.0,-21.7,2.95),X_,[(18,-17,9),(18,-20,4)],1.5,1.5)
wire('BAT-','Battery -','NEG bus 1',16,'black',(25.2,-8,11),x_,(BX,3.1,BZ),x_,[(8,-6,12),(-10,1,12),(-20,3,5),(-20,3,-3)],1.5,4)
wire('FUSED+','Fuse out','POS bus 5',16,'red',(-3.95,-21.7,2.95),x_,(BX,-port[4],BZ),x_,[(-9,-21.7,3.6),(-13,-22.6,2),(-14,-24.2,-.8),(-13,-25.9,-3.8),(-9,-26.6,-4.9)],1.5,2.5)
for n,y,z,b,via,c in (('PH V+',2.95,-6.95,-port[0],[(-15,-1,-5)],'red'),('PV V+',2.95,-14.95,-port[1],[(-19,2,-14.5),(-12,-9,-11)],'red'),('SH V+',-15.15,-6.95,-port[2],[],'red'),('SV V+',-15.15,-14.95,-port[3],[(-14,-20,-10)],'red'),
                    ('PH V-',15.05,-6.95,port[3],[],'black'),('PV V-',15.05,-14.95,port[4],[(-14,24,-11)],'black'),('SH V-',-3.05,-6.95,port[1],[(-19,-2,-9),(-12,8,-9)],'black'),('SV V-',-3.05,-14.95,port[2],[(-19,-1,-18),(-12,13,-14)],'black')):
    wire(n,'ESC '+n[:2],('POS' if c=='red' else 'NEG')+' bus %d'%(1+min(range(5),key=lambda i:abs(port[i]-abs(b)))),18,c,(EX,y,z),X_,(BX,b,BZ),x_,via,2,4)
# logic feeds: each LM2596 has its own fuse and its own wires from the pack, so nothing on the thruster bus can take it down
wire('FEED F2','Battery +','Fuse F2 in',20,'red',(25.2,-13.6,11),x_,(8.0,-13.2,2.95),X_,[(17,-13.5,8)],1.5,1.5)
wire('FEED F3','Battery +','Fuse F3 in',20,'red',(25.2,-11.4,11),x_,(8.0,-4.7,2.95),X_,[(17,-8,8)],1.5,1.5)
wire('BUCK A IN+','Fuse F2 out','Buck A IN+',20,'red',(-3.95,-13.2,2.95),x_,(19.6,10.6,7.9),Z_,[(-9,-12.5,8),(-4,-8,14),(8,2,15),(18,8,14)],1.5,2.5,note='D1 SB560 in line')
wire('BUCK A IN-','Battery -','Buck A IN-',20,'black',(25.2,-5.6,11),x_,(19.6,27.4,7.9),Z_,[(19,-2,13),(20,6,17),(21,20,21),(20,26,18)],1.5,2.5)
wire('BUCK B IN+','Fuse F3 out','Buck B IN+',20,'red',(-3.95,-4.7,2.95),x_,(-40.4,1.1,30.2),y_,[(-10,-5,8),(-20,-8,15),(-34,-13,20),(-41,-9,27),(-41,-4,30)],1.5,2,note='D2 SB560 in line')
wire('BUCK B IN-','Battery -','Buck B IN-',20,'black',(25.2,-3.4,11),x_,(-40.4,1.1,13.4),y_,[(15,-2,14),(0,-3,15),(-20,-4,13),(-36,-5,12),(-41,-4,13)],1.5,2)
wire('C1+','C1 +','Buck A IN+',22,'red',(-19.6,8.5,27),X_,(17.7,10.6,7.9),Z_,[(-16.6,10,28),(-8,11,28),(4,9,24),(15,10,18)],1.2,2.5)
wire('C1-','C1 -','Buck A IN-',22,'black',(-19.6,3.5,27),X_,(17.7,27.4,7.9),Z_,[(-16.6,6,29),(-10,12,29),(4,18,27),(14,24,20)],1.2,2.5)
wire('C2+','C2 +','Buck B IN+',22,'red',(-36.6,-1.8,27),x_,(-42.4,1.1,30.2),y_,[(-40,-2.2,28.5)],1.0,1.2,od=1.0)
wire('C2-','C2 -','Buck B IN-',22,'black',(-36.6,-6.8,27),x_,(-42.4,1.1,13.4),y_,[(-40,-7,25),(-43,-6.5,19),(-43,-4,14)],1.0,1.2,od=1.0)
wire('5V PI','Buck A OUT+','Pi pin 2 (5V)',20,'red',(-19.6,10.6,7.9),Z_,(-83.63,31.77,14.6),Z_,[(-23,14,11),(-34,17,10),(-60,18,10),(-78,24,16),(-83,29,20)],2.5,1.6,od=1.5)
wire('GND PI','Buck A OUT-','Pi pin 6 (GND)',20,'black',(-19.6,27.4,7.9),Z_,(-78.55,31.77,14.6),Z_,[(-22,28,14),(-35,25,18),(-60,24,18),(-76,28,20)],2.5,1.6,od=1.5)
wire('5V ESP','Buck B OUT+','ESP32 VIN',22,'red',(-79.6,1.1,30.2),y_,(-80.66,-6.3,14.2),Z_,[(-80,-5,29),(-81,-7,22)],1.5,2)
wire('GND ESP','Buck B OUT-','ESP32 GND',22,'black',(-79.6,1.1,13.4),(0,-.6,.8),(-78.12,-6.3,14.2),Z_,[(-79.3,-1.8,17.4),(-78.8,-3.9,19.4),(-78.2,-5.8,18.4)],1.2,1.2)
wire('VBAT SENSE','Buck A IN+','ESP32 VP (ADC1)',26,'orange',(21.1,10.6,7.9),Z_,(-47.64,-6.3,14.2),Z_,[(18,4,15),(5,-4,16),(-15,-10,16),(-40,-9,18),(-46,-7,18)],2.5,2,note='100k / 22k divider in heatshrink')
def pin(i): return -45.1-2.54*i
G={7:'D25',8:'D26',9:'D27',10:'D14'}
for n,y,z,i,c,via in (('PH SIG',9.0,-6.3,7,'white',[(-20,5,-5),(-20,0,2),(-30,-1,8),(-55,-2,9)]),('PV SIG',9.0,-14.3,8,'yellow',[(-18,7,-14),(-15,0,-8),(-16,-1,1),(-30,-1,4),(-58,-1,5)]),
                      ('SH SIG',-9.1,-6.3,9,'blue',[(-21,-9,-6),(-20,-7,1),(-30,-3,6),(-60,-3,8)]),('SV SIG',-9.1,-14.3,10,'green',[(-19,-9,-14),(-16,-8,-7),(-17,-6,1),(-30,-3,3.5),(-62,-1,4)])):
    wire(n,'ESC '+n[:2],'ESP32 '+G[i],26,c,(EX,y,z),X_,(pin(i),-6.3,14.2),Z_,[*via,(pin(i)+1,-3,16)],2,2)
def pi(p): c=(p-1)//2; return -83.63+2.54*c, (29.23 if p%2 else 31.77)
wire('UART TX','Pi pin 8 (TXD)','ESP32 D34 (RX)',26,'yellow',(*pi(8),14.6),Z_,(pin(3),-6.3,14.2),Z_,[(-73,25,17),(-55,20,12),(-36,14,14),(-33,2,15),(-40,-4,16),(-51,-6,18)],1.6,2)
wire('UART RX','Pi pin 10 (RXD)','ESP32 D32 (TX)',26,'green',(*pi(10),14.6),Z_,(pin(5),-6.3,14.2),Z_,[(-71,25,16),(-55,19,10),(-37,13,12),(-34,1,13),(-42,-4,14),(-56,-5,18)],1.6,2)
IX=lambda i:-16-1.3-2.54*i
wire('IMU SCL','GY-521 SCL','ESP32 D13',26,'yellow',(IX(2),-18.6,5.8),Z_,(pin(12),-6.3,14.2),Z_,[(-28,-10,12),(-36,-3,12),(-60,-2,12),(-74,-3,14)],2,2)
wire('IMU SDA','GY-521 SDA','ESP32 D33',26,'blue',(IX(3),-18.6,5.8),Z_,(pin(6),-6.3,14.2),Z_,[(-30,-10,10),(-37,-4,10),(-50,-3,11),(-59,-3,14)],2,2)
def pin2(i): return (pin(i),-31.7,14.2)
wire('IMU VCC','GY-521 VCC','ESP32 3V3',26,'red',(IX(0),-18.6,5.8),Z_,pin2(14),Z_,[(-22,-24,14),(-36,-26,18),(-60,-26,19),(-78,-28,18)],2,2)
wire('IMU GND','GY-521 GND','ESP32 GND 2',26,'black',(IX(1),-18.6,5.8),Z_,(pin(13),-31.1,14.2),Z_,[(-24,-23,12),(-38,-24,17),(-60,-24,17),(-76,-28,18)],2,2)
# leak channel B: bare tinned pair at the low point, powered from D4 only while it is read
wire('LEAK B SENSE','Tube low point, middle','ESP32 VN (ADC1)',26,'white',(-15,-6,-35.6),Z_,(pin(2),-6.3,14.2),Z_,[(-14,-5,-20),(-13,-4,-6),(-14,-6,3),(-28,-7,13),(-46,-5,17)],4,2)
wire('LEAK B DRIVE','Tube low point, middle','ESP32 D4',26,'gray',(-15,-9,-35.6),Z_,pin2(10),Z_,[(-16,-9,-20),(-15,-9,-6),(-18,-11,4),(-34,-14,14),(-55,-22,19),(-69,-29,18)],4,2)
# leak channel A: Blue Robotics SOS board, powered by the Pi, read by the Pi and by the ESP32
wire('SOS VCC','Pi pin 1 (3V3)','SOS VCC',26,'red',(-83.63,29.23,14.6),Z_,(-9,7.5,31.0),Z_,[(-82,25,19),(-60,21,20),(-38,21,24),(-22,16,28),(-12,12,31)],1.6,1.4)
wire('SOS GND','Pi pin 9 (GND)','SOS GND',26,'black',(-73.47,29.23,14.6),Z_,(-11.54,7.5,31.0),Z_,[(-71,25,19),(-50,20,18),(-36,19,23),(-22,14,29),(-14,11,31)],1.6,1.4)
wire('SOS SIG PI','SOS LEAK','Pi pin 11 (GPIO17)',26,'white',(-6.46,8.1,31.0),Z_,(-70.93,29.23,14.6),Z_,[(-9,14,30),(-22,19,26),(-38,23,22),(-60,24,20),(-70,27,19)],1.4,1.6)
wire('SOS SIG ESP','SOS LEAK','ESP32 D35',26,'orange',(-6.46,6.9,31.0),Z_,(pin(4),-6.3,14.2),Z_,[(-8,2,31),(-16,-6,32),(-20,-14,30),(-36,-14,25),(-52,-9,19)],1.4,2)
wire('PROBE A FWD','SOS probe 1','Low point, forward',22,'blue',(-2.7,-5.1,25.6),X_,(107,-10,-33.5),Z_,[(2,-10,22),(8,-20,22),(20,-28,21),(50,-30,20.5),(80,-29,20.5),(94,-26,16),(106,-21,10),(110,-20,-8),(108,-14,-24)],1.5,4,od=1.6)
wire('PROBE A AFT','SOS probe 2','Low point, aft',22,'blue',(-2.7,-11.5,25.6),X_,(-90,0,-35),Z_,[(2,-15,22),(-4,-18,17),(-12,-13,13),(-16,-10,4),(-15,-8,-8),(-18,-6,-20),(-34,-3,-26),(-60,0,-27),(-84,0,-27)],1.5,4,od=1.6)
pad={'3V3':(80.2,11.75),'MOSI':(80.2,9.2),'MISO':(80.2,6.65),'SCLK':(80.2,4.1),'GND':(77.7,11.75),'RST':(77.7,9.2),'INT':(77.7,6.65),'CS':(77.7,4.1)}
for i,(n,p,c) in enumerate((('GND',20,'black'),('RST',18,'gray'),('INT',22,'purple'),('CS',24,'white'),('3V3',17,'red'),('MOSI',19,'blue'),('MISO',21,'green'),('SCLK',23,'yellow'))):
    a,b=i//4,i%4; y,z=30.5-1.5*b,(18.5+1.5*b if a==0 else 16.8+1.5*b)
    px,py=pad[n]
    wire('ETH '+n,'Pi pin %d'%p,'W5500 '+n,26,c,(*pi(p),14.6),Z_,(px,py,22.9),Z_,[(-45,y,z),(-20,y-1,z+1.5),(10,y-2,z+3),(40,y-5,z+5),(66,y-8,z+6),(px,py+3,27)],1.6,2)
PEN={'PH':(18.2,10.5),'PV':(18.2,-10.5),'SH':(-18.2,10.5),'SV':(-18.2,-10.5)}; ESCP={'PH':(17.6,-6.7),'PV':(17.6,-14.7),'SH':(-.5,-6.7),'SV':(-.5,-14.7)}
# backup control link: tether pairs 3 and 4 go straight to the second ESP32 UART, not through the Pi or the W5500
for n,c,a,p,via in (('BK TX','green',(-.9,20.0),pin2(8),[(-104,-3,21),(-92,-10,24),(-78,-18,22),(-66,-28,19)]),('BK RX','yellow',(.9,20.0),pin2(9),[(-104,-2,20),(-94,-9,21),(-80,-17,20),(-69,-28,18)]),('BK GND','black',(0,18.9),(pin(13),-32.2,14.2),[(-104,-4,18),(-94,-12,19),(-82,-20,19),(-78,-29,18)])):
    wire(n,'Tether pair '+('3' if n!='BK RX' else '4'),'ESP32 '+{'BK TX':'TX2 (D17)','BK RX':'RX2 (D16)','BK GND':'GND 2'}[n],26,c,(-130.5,a[0],a[1]),X_,p,Z_,via,17.5,2,note='470 ohm in line' if n!='BK GND' else '')
for k in PEN:
    cy,cz=PEN[k]; oy,oz=ESCP[k]
    for j,(lx,c) in enumerate(((-2.7,'yellow'),(-8.6,'green'),(-14.3,'blue'))):
        a=math.radians((30,270,150)[j]); ey,ez=cy+1.42*math.cos(a),cz+1.42*math.sin(a); y=oy+lx
        wire('%s PHASE %s'%(k,'ABC'[j]),'ESC '+k,'Thruster '+k,18,c,(-79.3,y,oz),x_,(-130.5,ey,ez),X_,[(-92,y,oz),(-103,(y+ey)/2,(oz+ez)/2)],2.5,17.5)
for s,k in ((1,'P'),(-1,'S')):
    wire(k+'H CABLE','Thruster '+k+'H','Penetrator '+k+'H',18,'black',(-101.2,s*76.1,0),(0,-s,0),(-154.6,s*18.2,10.5),x_,[(-104,s*64,0),(-120,s*60,0),(-150,s*68,1),(-185,s*74,3),(-212,s*62,5),(-216,s*42,7),(-204,s*24,9),(-184,s*18.5,10.5)],2,6,od=7.0,cores=3,ext=True)
    wire(k+'V CABLE','Thruster '+k+'V','Penetrator '+k+'V',18,'black',(14.95,s*76.1,-29.2),(0,-s,0),(-154.6,s*18.2,-10.5),x_,[(11,s*60,-31),(-8,s*50,-40),(-42,s*46,-46.5),(-100,s*46,-46.5),(-150,s*46,-47),(-188,s*46,-48),(-212,s*40,-42),(-217,s*30,-27),(-206,s*21,-14),(-184,s*18.5,-10.5)],2,6,od=7.0,cores=3,ext=True)
for w in W:
    if w['cores']==3: w['rm']=17
TZ,TX,TR=86,-82.0,37.5       # saddle, see parts.tether_clamp
wire('TETHER','Penetrator','Saddle leg 1',26,'blue',(-154.6,0,21),x_,(TX,TR,TZ),x_,[(-180,1,21),(-208,6,28),(-226,14,48),(-222,24,74),(-196,32,94),(-160,37,96),(-120,37.5,88)],6,14,od=7.6,cores=4,ext=True,rm=38)
wire('TETHER LOOP','Saddle leg 1','Saddle leg 2',26,'blue',(TX,TR,TZ),X_,(TX,-TR,TZ),X_,[(TX+26,26.5,TZ),(TX+37.5,0,TZ),(TX+26,-26.5,TZ)],.05,.05,od=7.6,cores=4,ext=True,rm=37)
wire('TETHER OUT','Saddle leg 2','Surface laptop',26,'blue',(TX,-TR,TZ),x_,(-240,-46,112),X_,[(-120,-37.5,86),(-160,-39,89),(-200,-42,98)],14,4,od=7.6,cores=4,ext=True,rm=38)
wire('TETHER ETH','Penetrator (pairs 1 and 2)','RJ45 plug',26,'blue',(-130.5,0,22.3),X_,(2.6,0,29),x_,[(-104,-1,23),(-92,-5,27),(-78,-9,30),(-60,-10,30),(-42,-12,29),(-28,-15,28),(-18,-17,29),(-8,-8,31)],17.5,3.4,od=2.8,cores=4)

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
        lo,hi,h=(np.array([-135.,-39,-39]),np.array([126.,39,39]),.4) if not ext else (np.array([-260.,-155,-90]),np.array([130.,155,135]),1.0)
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
                r=np.hypot(A[:,1],A[:,2]); lim=np.where(np.abs(A[:,0])<100,37.4,35.6)-R; v=np.maximum(0,r-lim); G[:,1:]+=(4*v/np.maximum(r,1e-6))[:,None]*A[:,1:]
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
                sp=np.linalg.norm(c1,axis=1)[:,None]; kv=c2/np.maximum(sp,.3)**2; km=np.linalg.norm(kv,axis=1); Rm=W[ids[k]]['rm'] or 2.8*W[ids[k]]['od']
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
    def fit(w,path):
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; q=np.column_stack([np.interp(np.linspace(0,s[-1],400),s,path[:,i]) for i in range(3)]); B=basis(13,400)[0]
        w['ctrl']=np.vstack([q[0],np.linalg.lstsq(B[:,1:-1],q-B[:,[0]]*q[0]-B[:,[-1]]*q[-1],rcond=None)[0],q[-1]]).round(4).tolist()
    th2=np.linspace(np.pi/2,-np.pi/2,200); fit(next(o for o in out if o['name']=='TETHER LOOP'),np.column_stack([TX+.05+TR*np.cos(th2),TR*np.sin(th2),np.full(200,float(TZ))]))
    B=basis(9,200)[0]; rhs=path-B[:,[0]]*a-B[:,[-1]]*b; C=np.vstack([a,np.linalg.lstsq(B[:,1:-1],rhs,rcond=None)[0],b]); C[1,1:]=a[1:]; C[-2,1:]=b[1:]; w['ctrl']=C.round(4).tolist()
    report([o for o in out if not o['ext']],F if False in which else Field(signed(ms,np.array([-135.,-39,-39]),np.array([126.,39,39]),.4),np.array([-135.,-39,-39]),.4,True),False)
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
