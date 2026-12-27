"""Stage 1: base assembly (printed parts + COTS + fasteners). Stage 2 adds the harness (build_harness.py)."""
import os,sys,json,time
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H); sys.path[:0]=[H]
from sc import run
I=((1,0,0),(0,1,0),(0,0,1))
RXPI=((1,0,0),(0,-1,0),(0,0,-1)); RZPI=((-1,0,0),(0,-1,0),(0,0,1))
def M(R,t):
    m=[]
    for r,x in zip(R,t): m+=list(r)+[x]
    d=R[0][0]*(R[1][1]*R[2][2]-R[1][2]*R[2][1])-R[0][1]*(R[1][0]*R[2][2]-R[1][2]*R[2][0])+R[0][2]*(R[1][0]*R[2][1]-R[1][1]*R[2][0])
    assert d==1,(R,d); return m+[0,0,0,1]
AFT=((0,0,-1),(1,0,0),(0,-1,0)); PEN=((0,-1,0),(1,0,0),(0,0,1)); BLK=((0,0,-1),(0,1,0),(1,0,0))
Y=102.9
PORTS={'port_h':(18.2,10.5),'port_v':(18.2,-10.5),'stbd_h':(-18.2,10.5),'stbd_v':(-18.2,-10.5)}   # (y,z) in the end cap
TETHER=(0,21); VENT=(0,-21); PAYLOAD=(0,0)
P=lambda n:H+'/parts/'+n+'.sc'
C=lambda n:H+'/cots/sc/'+n+'.sc'
WG=[M(((-1,0,0),(0,0,-1),(0,-1,0)),(14.6,-.6,-1.5)),M(((-1,0,0),(0,0,-1),(0,-1,0)),(14.6,30.4,-1.5))]
ITEMS=[ # name, file, matrix
('Tube 3in 240',C('br_3in_acrylic_tube_240'),M(I,(120,0,0))),
('Flange fwd',C('br_3in_locking_flange'),M(((0,0,1),(-1,0,0),(0,-1,0)),(100.6,0,0))),
('Flange aft',C('br_3in_locking_flange'),M(AFT,(-100.6,0,0))),
('End cap 7xM10',C('br_3in_end_cap_7xm10'),M(AFT,(-127.6,0,0))),
('Dome',C('br_3in_dome'),M(((0,1,0),(1,0,0),(0,0,-1)),(127.6,0,0))),
('Dome ring',C('br_3in_retaining_ring'),M(((0,1,0),(1,0,0),(0,0,-1)),(127.6,0,0))),
('Tether penetrator',C('br_wetlink_m10_7p5'),M(PEN,(-113.6,*TETHER))),
('Tether penetrator nut',C('br_wetlink_m10_nut'),M(I,(-123.6,*TETHER))),
('Vent plug',C('br_vent_plug'),M(BLK,(-133.6,*VENT))),
('Payload port blank',C('br_m10_blank_penetrator'),M(BLK,(-133.6,*PAYLOAD))),
('Payload port nut',C('br_m10_penetrator_nut'),M(((0,0,1),(1,0,0),(0,1,0)),(-127.6,*PAYLOAD))),
('Thruster port horizontal',C('apisqueen_u2_mini_thruster'),M(((0,-1,0),(0,0,1),(-1,0,0)),(-51.3,Y,-13.4))),
('Thruster port vertical',C('apisqueen_u2_mini_thruster'),M(((1,0,0),(0,0,1),(0,-1,0)),(28.4,Y,20.7))),
('Thruster stbd horizontal',C('apisqueen_u2_mini_thruster'),M(((0,-1,0),(0,0,-1),(1,0,0)),(-51.3,-Y,13.4))),
('Thruster stbd vertical',C('apisqueen_u2_mini_thruster'),M(((-1,0,0),(0,0,-1),(0,-1,0)),(1.6,-Y,20.7))),
('Side plate port',P('side_plate'),M(I,(0,0,0))),('Side plate stbd',P('side_plate'),M(RXPI,(0,0,0))),
('Deck casing',P('deck_casing'),M(I,(0,0,0))),('Foam deck',P('foam_deck'),M(I,(0,0,0))),('Foam saddle',P('foam_saddle'),M(I,(0,0,0))),('Foam keel',P('foam_keel'),M(I,(0,0,0))),('Sail',P('sail'),M(I,(0,0,0))),
('Tether clamp base',P('tether_clamp_base'),M(I,(0,0,0))),('Tether clamp cap',P('tether_clamp_cap'),M(I,(0,0,0))),('Keel tray',P('keel_tray'),M(I,(0,0,0))),
('Sled deck',P('sled_deck'),M(I,(0,0,0))),('Sled bulkhead',P('sled_bulkhead'),M(I,(0,0,0))),
('Battery cradle',P('battery_cradle'),M(I,(0,0,0))),('Ethernet bridge',P('ethernet_bridge'),M(I,(0,0,0))),('W5500 shim',P('w5500_shim'),M(I,(0,0,0))),('Camera mast',P('camera_mast'),M(I,(0,0,0))),
('Buck B bracket',P('buck_b_bracket'),M(I,(0,0,0))),('SOS leak board',P('sos_leak_board'),M(I,(0,0,0))),('Capacitor C1',P('cap_1000uf_1'),M(I,(0,0,0))),('Capacitor C2',P('cap_1000uf_2'),M(I,(0,0,0))),
('Raspberry Pi Zero 2 W',C('raspberry_pi_zero_2_w'),M(I,(-92,4,4.5))),
('ESP32 DevKit V1',C('esp32_devkit_v1_30pin'),M(((0,0,1),(1,0,0),(0,1,0)),(-65,-19,8.5))),
('LM2596 buck A (Pi)',C('lm2596_buck'),M(RZPI,(0,19,6.5))),
('LM2596 buck B (ESP32)',C('lm2596_buck'),M(((-1,0,0),(0,0,1),(0,1,0)),(-60,2.1,21.8))),
('GY-521 IMU',C('gy521_mpu6050'),M(RZPI,(-16,-33,4.5))),
('W5500 Ethernet',C('w5500_module'),M(RZPI,(83,14.05,22.6))),
('Camera Module 3 Wide',C('raspberry_pi_camera_module_3_wide'),M(((0,0,-1),(0,1,0),(1,0,0)),(122,-12.5,-14.4))),
('Bus POS WAGO 221-415',C('wago_221_415'),WG[0]),
('Bus NEG WAGO 221-415',C('wago_221_415'),WG[1]),
('Fuse holder F1 thrusters',C('fuse_holder_keystone_3568'),M(I,(-3,-20,4.4))),
('Fuse holder F2 Pi',C('fuse_holder_keystone_3568'),M(I,(-3,-11.5,4.4))),
('Fuse holder F3 ESP32',C('fuse_holder_keystone_3568'),M(I,(-3,-3,4.4))),
]
for sx in (1,-1):
    for nm in ('clamp_ring_upper','clamp_ring_lower','epdm_pad_upper','epdm_pad_lower'):
        ITEMS.append((nm.replace('_',' ').capitalize()+(' fwd' if sx>0 else ' aft'),P(nm),M(I,(103*sx,0,0))))
for k,(y,z) in PORTS.items():
    ITEMS+=[('Penetrator '+k,C('br_wetlink_m10_7p5'),M(PEN,(-113.6,y,z))),('Penetrator nut '+k,C('br_wetlink_m10_nut'),M(I,(-123.6,y,z)))]
ESC={'port_h':(17.6,-5.2),'port_v':(17.6,-13.2),'stbd_h':(-.5,-5.2),'stbd_v':(-.5,-13.2)}
for k,(y,z) in ESC.items(): ITEMS.append(('ESC '+k,C('br_basic_esc_r3'),M(((0,-1,0),(1,0,0),(0,0,1)),(-35.5,y,z))))
n=0
for y in (-18.4,0,18.4):
    for z in (-12.9,5.5):
        n+=1; ITEMS.append(('Battery cell %d'%n,C('cell_18650'),M(((0,1,0),(-1,0,0),(0,0,1)),(55.2,y,z))))
BALLAST=json.load(open(H+'/ballast.json')) if os.path.exists(H+'/ballast.json') else [0]
for i,x in enumerate(BALLAST): ITEMS.append(('Ballast 200g %d'%(i+1),C('br_ballast_200g'),M(((1,0,0),(0,0,-1),(0,1,0)),(x-29,-21,-67))))   # flat in the tray, on the centre line
# two prop guards per thruster: the thruster's own matrix, and the same turned 180 deg about the duct centre
GC,GY=-13.4,20.9
def mul(a,b): return [sum(a[4*i+k]*b[4*k+j] for k in range(4)) for i in range(4) for j in range(4)]
TURN=[-1,0,0,2*GC, 0,-1,0,2*GY, 0,0,1,0, 0,0,0,1]
for n,f,m in [i for i in ITEMS if i[0].startswith('Thruster ')]:
    k=n.replace('Thruster ',''); ITEMS+=[('Guard A '+k,P('prop_guard'),list(m)),('Guard B '+k,P('prop_guard'),mul(m,TURN))]
F=[]
def scr(size,L,pts,d,wet): F.append((size,L,[list(map(float,p)) for p in pts],list(d),wet))
S=(1,-1)
for s in S:
    scr('M4',14,[(103*a,56*s,31*b) for a in S for b in S],(0,s,0),1)
    scr('M3',16,[(x,50.8*s,z) for x,z in ((-57,7.5),(-57,-7.5),(-87,7.5),(-87,-7.5),(7.5,15),(7.5,-15),(22.5,15),(22.5,-15))],(0,-s,0),1)
scr('M4',18,[(103*a,51*b,9) for a in S for b in S],(0,0,1),1)
scr('M3',12,[(103*a,18*b,56) for a in S for b in S],(0,0,1),1)
scr('M3',12,[(103*a,22*b,-62) for a in S for b in S],(0,0,-1),1)
scr('M3',20,[(-84,12,90),(-84,-12,90),(-54,0,90)],(0,0,1),1)
scr('M4',20,[(x,0,-71) for x in BALLAST],(0,0,-1),1)
scr('M3',12,[(-5,0,73.5),(38,0,73.5)],(0,0,-1),1)
R6=[(0,41.3),(0,-41.3),(35.8,20.6),(35.8,-20.6),(-35.8,20.6),(-35.8,-20.6)]
scr('M3',12,[(133.6,y,z) for y,z in R6],(1,0,0),1); scr('M3',12,[(-133.6,y,z) for y,z in R6],(-1,0,0),1)
scr('M3',8,[(-96.6,0,34.3),(-96.6,0,-34.3)],(1,0,0),0)
scr('M3',8,[(x,y*s,1.5) for x,y in ((-93.7,33.4),(19.5,31),(96.25,31)) for s in S],(0,0,1),0)
scr('M3',8,[(x,33*s,7.4) for x in (30,77) for s in S],(0,0,1),0)
scr('M3',4,[(30.4,11.55,22.6),(30.4,-11.55,22.6)],(0,0,1),0)
scr('M3',8,[(103,20*s,-14) for s in S],(1,0,0),0)
scr('M2',6,[(122.7,y,z) for y in (-10.5,10.5) for z in (-12.4,.1)],(1,0,0),0)
scr('M2',6,[(x,30.5,5.9) for x in (-88.5,-30.5)],(0,0,1),0)
scr('M2',8,[(x,7.5,7.9) for x in (-88.5,-30.5)],(0,0,1),0)
scr('M2',6,[(x,y,12.4) for x in (-88.7,-41.3) for y in (-30.9,-7.1)],(0,0,1),0)
scr('M3',8,[(-15.2,27,7.7),(15.2,11,7.7)],(0,0,1),0)
scr('M2',4,[(-34.4,-31,5.5),(-18,-31,5.5)],(0,0,1),0)
def base_steps():
    st=[('component.insert_design',{'path':f,'name':n,'matrix':m,'reuse':True}) for n,f,m in ITEMS]
    for i,(s,L,pts,d,w) in enumerate(F):
        st.append(('parts.fastener',{'family':'socket_head_cap_screw','size':s,'length':L,'placements':[{'point':p,'direction':d} for p in pts],'grade':'A2' if w else '12.9','name':'%sx%d %s %d'%(s,L,'A2' if w else 'steel',i+1)}))
    st.append(('parts.insert',{'family':'hex_nut','size':'M4','placements':[{'point':[x,0,-55.75],'direction':[0,0,1]} for x in BALLAST],'grade':'A2','name':'M4 lock nut A2'}))
    return st
if __name__=='__main__':
    t=time.time(); r=run(base_steps(),save=ROOT+'/_work/base.sc',plug=False)
    print(r[0],r[2][-600:],round(time.time()-t,1),'s'); 
    if r[0]==0: json.dump(r[1],open(ROOT+'/_work/base.json','w')); print(len(r[1]),'steps', os.path.getsize(ROOT+'/_work/base.sc')); print(json.dumps(r[1][0])[:600]); print(json.dumps(r[1][-1])[:900])
