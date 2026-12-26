"""Stage 2: native CableCauldron harness (cad/harness.sc) from harness_paths.json, plus the camera flat cable and RJ45 plug."""
import os,sys,json,time
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H); sys.path[:0]=[H]
from sc import run,PD
AP='d1297b250280bb42d4b42a143b741aa24be2997fd52ede4f9c9df905792f76a5'
T=.3
# camera flat cable: folded, box runs along X/Y/Z (y0..y1 = 11.5 wide)
FFC_BOXES=[((-26.0,13.25,6.7),(-23.6,24.75,7.0)),((-23.9,13.25,7.0),(-23.6,24.75,20.2)),((-23.6,13.25,19.9),(22.6,24.75,20.2)),((22.3,13.25,16.3),(22.6,24.75,19.9)),((22.6,13.25,16.0),(112.0,24.75,16.3)),
 ((100.5,-5.75,16.3),(112.0,24.75,16.6)),((100.5,-5.75,16.6),(120.9,5.75,16.9)),((120.6,-5.75,9.4),(120.9,5.75,16.6))]
if __name__=='__main__':
    CU={16:1.4,18:1.1,20:.9,22:.72,26:.46}
    P=json.load(open(H+'/harness_paths.json')); COL=dict(white='white')
    os.makedirs(ROOT+'/_work/w',exist_ok=True)
    def steps(i,w,n):
        A,B,C=w['A'],w['B'],w['ctrl']; nm='W%02d'%(i+1)
        s=[('sketch.create',{'plane':'XY','name':nm}),('sketch.options',{'sketch_3d':True}),('sketch.line3d',{'points':[A,C[0]]}),('sketch.spline3d.control_point',{'points':C}),('sketch.line3d',{'points':[C[-1],B]}),('sketch.finish',{})]
        p=dict(path=[{'type':'external_sketch_curve','sketch':n,'id':'w1'}],name='%s %s'%(nm,w['name']))
        if w['cores']==1: p.update(cable_type='c1',jacket=False,jacket_color=w['color'],sizes='custom',conductor_diameter=CU[w['awg']],insulation_diameter=w['od'],strip_a_insulation=0,strip_b_insulation=0)
        else: p.update(cable_type='c3' if w['cores']==3 else 'c4',jacket=True,jacket_color='black' if w['cores']==3 else 'yellow',sizes='custom',conductor_diameter=1.1 if w['cores']==3 else .36,insulation_diameter=2.1 if w['cores']==3 else .9,jacket_diameter=w['od'])
        return s,[('plugin.run',{'path':PD+'/cablecauldron','entry':'route','approval':AP,'params':p})]
    if len(sys.argv)>1:   # one-wire test
        i=[w['name'] for w in P].index(sys.argv[1]); r=run(sum(steps(i,P[i],1),[]),save=ROOT+'/_work/w/t.sc'); print(r[0],r[2][-600:],json.dumps(r[1][-1])[:1500]); sys.exit()
    t=time.time(); S=[steps(i,w,i+1) for i,w in enumerate(P)]   # all sketches first, so sketch ids are 1..n
    st=sum((a for a,b in S),[])+sum((b for a,b in S),[])
    r=run(st,save=ROOT+'/_work/harness_w.sc',timeout=770); print('cables',r[0],r[2][-600:],round(time.time()-t,1),'s')
    if r[0]: sys.exit(1)
    rs=[x for x in r[1] if isinstance(x,dict) and 'length_mm' in json.dumps(x)]
    json.dump(r[1],open(ROOT+'/_work/harness_res.json','w')); print(len(rs),json.dumps(rs[0])[:500])
    ex=[('solid.box',dict(corner=list(a),length=b[0]-a[0],width=b[1]-a[1],height=b[2]-a[2],**({'operation':'new','body_name':'CAMERA_FLAT_CABLE'} if k==0 else {'operation':'join','targets':['CAMERA_FLAT_CABLE']}))) for k,(a,b) in enumerate(FFC_BOXES)]
    ex+=[('solid.box',dict(corner=[2.85,-5.85,24.85],length=21.5,width=11.7,height=8.3,operation='new',body_name='RJ45_PLUG')),('solid.box',dict(corner=[12,-1.6,33.15],length=10,width=3.2,height=1.2,operation='join',targets=['RJ45_PLUG'])),
         ('appearance.assign',{'bodies':['CAMERA_FLAT_CABLE'],'color':'#f8f0d8'}),('appearance.assign',{'bodies':['RJ45_PLUG'],'color':'#cfd8dc','opacity':.8})]
    r=run(ex,inp=ROOT+'/_work/harness_w.sc',save=H+'/harness.sc'); print('harness.sc',r[0],r[2][-400:])
