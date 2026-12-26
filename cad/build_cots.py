"""Convert each downloaded STEP to a SolidCraft part (geometry untouched, look only) for reuse in the assembly."""
import os,sys,time
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
from sc import run
LOOK={'apisqueen_u2_mini_thruster':'#3b3f45','br_3in_acrylic_tube_240':('#bfe3f5',.28),'br_3in_locking_flange':'#8b929a','br_3in_end_cap_7xm10':'#5c6570','br_3in_dome':('#bfe3f5',.28),
'br_3in_retaining_ring':'#2b2f33','br_wetlink_m10_7p5':'#c0392b','br_wetlink_m10_4p5':'#c0392b','br_wetlink_m10_nut':'#9aa0a6','br_m10_blank_penetrator':'#9aa0a6','br_m10_penetrator_nut':'#9aa0a6','br_vent_plug':'#1f6fd1',
'br_ballast_200g':'#7d8790','cell_18650':'#2f7d4f','fuse_mini_10a':'#e03131','fuse_holder_keystone_3568':'#22252a','wago_221_415':None,'br_basic_esc_r3':None,'esp32_devkit_v1_30pin':None,'raspberry_pi_zero_2_w':None,'raspberry_pi_camera_module_3_wide':None,'w5500_module':None,'lm2596_buck':None,'gy521_mpu6050':None}
os.makedirs(H+'/cots/sc',exist_ok=True)
def go(n):
    t=time.time(); f=[x for x in os.listdir(H+'/cots') if x.startswith(n+'.')][0]
    st=[('file.insert_step',{'path':H+'/cots/'+f,'name':n,'link':False})]
    r=run(st,plug=False)
    b=r[1][0].get('bodies') if r[0]==0 else None
    if b and LOOK[n]:
        c=LOOK[n]; c,o=c if isinstance(c,tuple) else (c,1); st.append(('appearance.assign',{'bodies':b,'color':c,'opacity':o}))
        if 'flange' in n:
            pass
    r=run(st,save=H+'/cots/sc/'+n+'.sc',plug=False)
    return n,r[0],len(b or []),round(time.time()-t,1),r[2][-200:] if r[0] else '',[ (w if isinstance(w,str) else str(w))[:80] for w in (r[1][0].get('warnings') or [])] if r[0]==0 else ''
with ThreadPoolExecutor(6) as ex:
    for x in ex.map(go,[n for n in LOOK if len(sys.argv)<2 or n in sys.argv[1:]]): print(x)
