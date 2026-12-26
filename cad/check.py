"""Raw SolidCraft interference run. Usage: check.py design.sc out.json"""
import sys,json,os
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H); sys.path[:0]=[H]
from sc import run
r=run([('inspect.interference',dict(skip_within='occurrence',limit=5000,budget_s=2400))],inp=sys.argv[1],plug=False,timeout=2600)
if r[0]: print(r[2][-1500:]); sys.exit(1)
d=r[1][0]; json.dump(d,open(sys.argv[2],'w')); print({k:(v if not isinstance(v,(list,dict)) else len(v)) for k,v in d.items()})
