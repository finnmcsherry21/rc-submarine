"""Stage 3: final native assembly = base assembly + CableCauldron harness. Writes cad/rc_submarine_assembly.sc and .step"""
import os,sys,time
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H); sys.path[:0]=[H]
from sc import run
from build_assembly import base_steps,M,I
t=time.time()
st=base_steps()+[('component.insert_design',{'path':H+'/harness.sc','name':'Wire harness (CableCauldron)','matrix':M(I,(0,0,0)),'reuse':True})]
r=run(st,save=H+'/rc_submarine_assembly.sc',outs=[H+'/rc_submarine_assembly.step'],plug=False,timeout=770)
print('assembly',r[0],r[2][-600:],round(time.time()-t,1),'s')
for f in ('.sc','.step'): print(f,os.path.getsize(H+'/rc_submarine_assembly'+f)//1024,'kB')
