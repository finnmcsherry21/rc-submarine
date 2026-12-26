"""Run Mechvane Checks 0.2.0 (FDM 0.4 mm profile) on every printed part in its print direction. Writes analysis/mechvane.json and .txt"""
import sys,json,os,collections
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H); sys.path[:0]=[ROOT+'/cad']
from sc import run,PD
Z=ROOT+'/_plugins/mechvane-checks-0.2.0.zip'
r=run([('plugin.install',{'path':Z,'dry_run':True})]); a=r[1][0]
if not os.path.exists(PD+'/mechvane-checks'):
    r=run([('plugin.install',{'path':Z,'approval':a['approval'],'archive':a['archive'],'replace':True,'approve':{'command_groups':[],'folders':[]}})]); print('install',r[0],r[2][:300])
AP=a['approval']
UP={'clamp_ring_upper':'+X','clamp_ring_lower':'+X','side_plate':'+Y','deck_casing':'-Z','sail':'-Z','sled_bulkhead':'+X','camera_mast':'+X','ethernet_bridge':'-Z'}
NAMES=['clamp_ring_upper','clamp_ring_lower','side_plate','deck_casing','sail','keel_tray','tether_clamp_base','tether_clamp_cap','sled_deck','sled_bulkhead','battery_cradle','ethernet_bridge','w5500_shim','camera_mast','fit_coupon']
def go(n):
    r=run([('plugin.run',{'path':PD+'/mechvane-checks','entry':'all-rules','approval':AP,'params':{'profile':'fdm_0.4','build_direction':UP.get(n,'+Z')}})],inp=ROOT+'/cad/parts/'+n+'.sc'); return n,r[0],r[1][0] if r[0]==0 else r[2][:300]
with ThreadPoolExecutor(3) as ex: R=list(ex.map(go,NAMES))
json.dump({n:x for n,_,x in R},open(H+'/mechvane.json','w'),indent=1,default=str)
for n,c,x in R[:1]: print(n,c,json.dumps(x)[:3500])
for n,c,x in R: print(n,c,json.dumps(x)[:160])
