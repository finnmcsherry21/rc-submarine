"""Mass, displacement, CG and CB of the whole vessel from the assembly table. Writes analysis/hydrostatics.json.
Frame: X forward, Y port, Z up, origin on the tube axis at mid length. Volumes come from the CAD meshes, masses from the
datasheet where there is one (src 'ds'), from volume x density ('vol'), or from an estimate ('est')."""
import json,os,sys,re
import numpy as np, trimesh
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H); sys.path[:0]=[ROOT+'/cad']
import build_assembly as BA, harness as HN
CABLE_GM,CABLE_CUT=65,.90      # thruster cable: estimated g/m, and metres cut off the 1.5 m supplied
AL,PLA,XPS,EPDM,SS=2.70,1.24,.030,1.2,7.9
FILL=json.load(open(H+'/print_mass.json')) if os.path.exists(H+'/print_mass.json') else {}   # sliced grams per part
DS={'br_3in_acrylic_tube_240':(442,'ds'),'br_3in_locking_flange':(81,'ds'),'br_3in_end_cap_7xm10':(93,'ds'),'br_3in_dome':(29,'ds'),'br_3in_retaining_ring':(10,'ds'),
 'apisqueen_u2_mini_thruster':(210,'ds'),'br_basic_esc_r3':(16.3,'ds'),'br_ballast_200g':(200,'ds'),'cell_18650':(46,'ds'),
 'raspberry_pi_zero_2_w':(16,'est'),'esp32_devkit_v1_30pin':(10,'est'),'lm2596_buck':(11,'est'),'gy521_mpu6050':(2,'est'),'w5500_module':(12,'est'),
 'raspberry_pi_camera_module_3_wide':(4,'est'),'wago_221_415':(5,'est'),'fuse_holder_keystone_3568':(4,'est')}
DRY_SIDE=('sled_','battery_cradle','ethernet_bridge','w5500_shim','camera_mast','buck_b_bracket','sos_leak_board','cap_1000uf')
OWN={'sos_leak_board':(5,'est'),'cap_1000uf_1':(2.5,'est'),'cap_1000uf_2':(2.5,'est')}   # bought parts drawn as simple native bodies
HULL=('br_3in_','br_wetlink','br_m10','br_vent')
rows=[]
def add(name,group,m,vol,cg,cb,src,wet): rows.append(dict(name=name,group=group,mass=float(m),vol=float(vol),cg=list(map(float,cg)),cb=list(map(float,cb)),src=src,wet=wet))
hull=[]
for n,f,M in BA.ITEMS:
    k=os.path.basename(f)[:-3]; own='/parts/' in f
    m=trimesh.load(ROOT+('/_work/pstl/' if own else '/_work/cstl/')+k+'.stl'); m.apply_transform(np.array(M).reshape(4,4))
    v=abs(m.volume)/1000; c=m.center_mass if m.is_watertight else m.bounds.mean(0); wet=not(k.startswith(DRY_SIDE) or k in DS and not k.startswith('br_3in') and k not in('apisqueen_u2_mini_thruster','br_ballast_200g'))
    if k.startswith(HULL):
        hull.append(m); mass,src=DS.get(k,(v*AL,'vol')); add(n,'Pressure hull',mass,0,c,c,src,False); continue
    if k in OWN: add(n,'Electronics',OWN[k][0],0,c,c,OWN[k][1],False); continue
    if own:
        rho=XPS if 'foam' in k else EPDM if 'epdm' in k else PLA; mass=FILL.get(k,v*rho); g='Foam' if 'foam' in k else 'Printed, wet' if wet else 'Printed, dry'
        add(n,g,mass,v,c,c,'slice' if k in FILL else 'vol',wet)
    else:
        mass,src=DS[k]; g='Thrusters' if 'thruster' in k else 'Ballast' if 'ballast' in k else 'Battery' if 'cell' in k else 'Electronics'
        if g=='Thrusters': mass-=CABLE_GM*CABLE_CUT
        add(n,g,mass,v if wet else 0,c,c,src,wet)
# sealed displacement: voxel fill of the closed hull, with the bore of the tube, dome and glands treated as solid
h=.8; lo,hi=np.array([-165.,-50,-50]),np.array([170.,50,50]); N=np.ceil((hi-lo)/h).astype(int); occ=np.zeros(N,bool)
for m in hull:
    p=np.floor((m.voxelized(h).fill().points-lo)/h).astype(int); ok=((p>=0)&(p<N)).all(1); occ[tuple(p[ok].T)]=True
ax=[lo[i]+h*(np.arange(N[i])+.5) for i in range(3)]; X,Y,Z=np.meshgrid(*ax,indexing='ij'); R=np.hypot(Y,Z)
occ|=(R<43.6)&(X>-133.2)&(X<127.6); dm=trimesh.load(ROOT+'/_work/cstl/br_3in_dome.stl'); 
xd=[m for (n,f,M),m in zip([i for i in BA.ITEMS if os.path.basename(i[1])[:-3].startswith(HULL)],hull) if n=='Dome'][0].bounds[1][0]
occ|=(np.sqrt((X-(xd-34.35))**2+R**2)<34.3)&(X>127)
for (y,z) in [*BA.PORTS.values(),BA.TETHER]: occ|=(np.hypot(Y-y,Z-z)<4)&(X<-130)&(X>-155)
V=occ.sum()*h**3/1000; cb=np.array([X[occ].mean(),Y[occ].mean(),Z[occ].mean()]); add('Sealed hull envelope','Pressure hull',0,V,cb,cb,'vol',True)
# fasteners
for s,L,pts,d,w in BA.F:
    r=float(s[1:])/2; v=(np.pi*r*r*L*.9+np.pi*(1.75*r)**2*2*r*.85)/1000
    for p in pts: add('%sx%d'%(s,L),'Fasteners',v*SS,v if w else 0,p,p,'vol',bool(w))
for x in BA.BALLAST: add('M4 lock nut','Fasteners',1.1,.14,(x,0,-54),(x,0,-54),'est',True)
# harness, g per m
GM={16:19,18:12.5,20:8,22:5,26:2.2}
if os.path.exists(ROOT+'/cad/harness_paths.json'):
    for w in json.load(open(ROOT+'/cad/harness_paths.json')):
        C=np.array(w['ctrl']); c=C.mean(0); L=w['length_mm']/1000; e=w['ext']; g=(65 if w['cores']==3 else 43 if w['od']>5 else 9) if w['cores']>1 else GM[w['awg']]
        if w['name']=='TETHER OUT': continue
        if w['cores']==3: add(w['name'],'Thrusters',0,np.pi*(w['od']/2)**2*L,c,c,'vol',True)      # cable mass already in the 210 g
        else: add(w['name'],'Wiring',g*L,np.pi*(w['od']/2)**2*L if e else 0,c,c,'est',e)
add('Pack nickel, wrap, connector','Battery',25,0,(55,0,-3),(0,0,0),'est',False); add('RJ45 plug, solder, desiccant, sensor','Electronics',15,0,(10,0,15),(0,0,0),'est',False)
m=np.array([r['mass'] for r in rows]); v=np.array([r['vol'] for r in rows]); cg=(m[:,None]*np.array([r['cg'] for r in rows])).sum(0)/m.sum(); cb=(v[:,None]*np.array([r['cb'] for r in rows])).sum(0)/v.sum()
G={}
for r in rows: g=G.setdefault(r['group'],[0,0]); g[0]+=r['mass']; g[1]+=r['vol']
wetpla=[r for r in rows if r['group']=='Printed, wet']; void=sum(r['vol']-r['mass']/PLA for r in wetpla); void=max(0,void)
def case(rho,flood):
    vv=v.copy(); 
    if flood:
        for i,r in enumerate(rows):
            if r['group']=='Printed, wet': vv[i]=min(vv[i],r['mass']/PLA)
    B=rho*vv.sum(); W=m.sum(); c=(vv[:,None]*np.array([r['cb'] for r in rows])).sum(0)/vv.sum(); 
    return dict(rho=rho,flooded=flood,buoyancy_g=B,net_g=B-W,bg_mm=c[2]-cg[2],dx_mm=c[0]-cg[0],dy_mm=c[1]-cg[1],trim_deg=float(np.degrees(np.arctan2(c[0]-cg[0],c[2]-cg[2]))),righting_Nmm_per_deg=float(W/1000*9.81*(c[2]-cg[2])*np.radians(1)))
out=dict(mass_g=m.sum(),volume_cm3=v.sum(),hull_cm3=V,cg=cg.tolist(),cb=cb.tolist(),void_cm3=void,groups=G,cases=[case(a,b) for a in (1.0,1.025) for b in (False,True)],ballast_x=BA.BALLAST)
json.dump(dict(out,rows=rows),open(H+'/hydrostatics.json','w'),indent=1,default=float)
if __name__=='__main__':
    for k,(a,b) in G.items(): print('%-16s %7.0f g %7.0f cm3'%(k,a,b))
    print({k:(np.round(x,1).tolist() if not isinstance(x,(dict,)) else '') for k,x in out.items() if k not in('groups','cases')})
    for c in out['cases']: print({k:round(x,2) if not isinstance(x,bool) else x for k,x in c.items()})
