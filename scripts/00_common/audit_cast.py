"""Run with Python and numpy against a cast folder containing roster.json and models/."""
from castio import *
def motions(g):
 return {a['name']:max(float(g.get(s['input']).max()) for s in a['samplers']) for a in g.j.get('animations',[])}
def shapes(g):
 return Counter(n for m in g.j['meshes'] for n in m.get('extras',{}).get('targetNames',[]))
def inspect(root,row):
 name=row['id']
 old=Glb(root/row['source'])
 new=Glb(root/'models'/(name+'.glb'))
 warnings=[]
 def check(test,label):
  if not test and label not in warnings:warnings.append(label)
 before=motions(old);after=motions(new)
 check(all(abs(after.get(n,-1)-d)<.001 for n,d in before.items()),'clip names or duration changed')
 check(set(old.names)<=set(new.names),'source joints missing')
 check(not (shapes(old)-shapes(new)),'check shape target counts')
 check(np.isfinite(new.world).all(),'bind pose')
 active=set();tri=0
 for m in new.j['meshes']:
  for p in m['primitives']:
   a=p['attributes']; xyz=new.get(a['POSITION'])
   check(np.isfinite(xyz).all(),'positions')
   ids=new.get(p['indices']) if 'indices' in p else np.arange(len(xyz))
   check(ids.max()<len(xyz),'indices')
   tri+=ids.size//3
   for t in p.get('targets',[]):
    for i in t.values():
     arr=new.get(i);check(len(arr)==len(xyz) and np.isfinite(arr).all(),'morph')
   if 'WEIGHTS_0' not in a:continue
   w=new.get(a['WEIGHTS_0']);j=new.get(a['JOINTS_0'])
   check(j.max()<len(new.names),'joint range')
   check(np.isfinite(w).all() and w.min()>=0 and np.max(abs(w.sum(1)-1))<.001,'weights')
   active.update(np.unique(j[w>0]).tolist())
 chains=[n for i,n in enumerate(new.names) if n.startswith('Acc_') and n.endswith('_0') and i in active]
 unweighted=[n for i,n in enumerate(new.names) if n.startswith('Acc_') and n.endswith('_0') and i not in active and n not in old.names]
 check(not unweighted,'inactive '+str(unweighted))
 check(tri<=90000,'over budget')
 return dict(id=name,triangles=tri,joints=len(new.names),clips=len(after),added=sorted(after.keys()-before.keys()),chains=chains,issues=warnings)
if __name__=='__main__':
 root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R
 entries=sum([json.loads((root/f).read_text(encoding='utf-8-sig')) for f in ['roster.json','extras.json'] if (root/f).exists()],[])
 assert entries
 result=[]
 for row in entries:
  d=inspect(root,row);result.append(d)
  if d['issues']:print(d['id'],d['issues'])
 (root/'catalog.json').write_text(json.dumps(result,indent=1))
 print(len(result),max(d['triangles'] for d in result),sum(d['clips'] for d in result),Counter(s for d in result for s in d['added']))
 print(Counter(s for d in result for s in {n.split('_')[1] for n in d['chains']}))
