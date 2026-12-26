import json,os,collections
H=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(H+'/mechvane.json'))
L=['MECHVANE CHECKS 0.2.0, profile fdm_0.4, each printed part in its print direction']; T=collections.Counter(); seen=[]
for n,x in D.items():
    rs=x['result'] if isinstance(x,dict) else {}; c=collections.Counter()
    for r,v in rs.items():
        if not isinstance(v,dict): continue
        for f in v.get('findings',[]):
            c[(r,f['status'])]+=1; T[(r,f['status'])]+=1; seen.append((n,r,f['status'],f.get('value'),f.get('threshold'),f['message']))
    L.append('  %-18s %s'%(n,', '.join('%s %s x%d'%(r,s,k) for (r,s),k in sorted(c.items())) or 'no findings')+('; NOT RUN (over the plugin compute limit): '+', '.join(x['not_run']) if isinstance(x,dict) and x.get('not_run') else ''))
json.dump(seen,open(H+'/../_work/mv_find.json','w')); open(H+'/mechvane.txt','w').write('\n'.join(L)+'\n'); print('\n'.join(L)); print(T)
import re
g=collections.defaultdict(list)
for n,r,s,v,t,m in seen: g[(r,s,re.sub(r'[\d.]+','#',m)[:90])].append((n,v,t))
for k,v in g.items(): print(k,len(v),sorted({(a,round(b,2) if isinstance(b,(int,float)) else b) for a,b,_ in v},key=str)[:14])
