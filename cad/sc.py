import json,subprocess,os
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CLI=ROOT+'/_tools/solidcraft-cli'; PD=ROOT+'/_plugins/installed'
def run(steps,inp=None,save=None,outs=(),timeout=700,plug=True,extra=()):
    st=[{'command':c,'params':p} for c,p in steps]
    a=[CLI,'run','-','--results','--quiet']
    if inp: a+=['--in',inp]
    if save: a+=['--save',save]
    for o in outs: a+=['--out',o]
    if plug: a+=['--plugins-dir',PD,'--keep-plugin-approvals']
    p=subprocess.run(a+list(extra),input=json.dumps(st),text=True,capture_output=True,timeout=timeout,cwd=ROOT)
    try: d=json.loads(p.stdout)
    except Exception: d=p.stdout[-3000:]
    return p.returncode,d,p.stderr
