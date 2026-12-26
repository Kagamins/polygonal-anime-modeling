"""Sample five poses per animation in one Blender GLB. Requires NumPy. No spring simulation."""
import json,struct,sys
from pathlib import Path
import numpy as np
path=Path(sys.argv[1])
d=path.read_bytes();n=struct.unpack_from('<I',d,12)[0];a=json.loads(d[20:n+20]);buf=d[n+28:]
def read(k):
 ac=a['accessors'][k];v=a['bufferViews'][ac['bufferView']]
 assert 'sparse' not in ac and 'byteStride' not in v and not ac.get('normalized')
 return np.frombuffer(buf,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[ac['componentType']],offset=v.get('byteOffset',0)+ac.get('byteOffset',0),count=ac['count']*{'VEC3':3,'SCALAR':1,'MAT4':16,'VEC4':4}[ac['type']]).reshape(ac['count'],-1)
nodes=a['nodes'];skin=a['skins'][0];js=skin['joints'];names=[nodes[j]['name'] for j in js]
ib=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
assert len(a['skins'])==1 and all('matrix' not in x for x in nodes)
def poses(anim):
 fields={k:np.tile(np.array([node.get(k,v) for node in nodes],float),(5,1,1)) for k,v in [('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])]}
 tm=np.linspace(0,max(a['accessors'][s['input']]['max'][0] for s in anim['samplers']),5)
 for ch in anim['channels']:
  s=anim['samplers'][ch['sampler']];tar=ch['target'];k=tar['path']
  t=read(s['input']).ravel();v=read(s['output']);i=(np.searchsorted(t,tm+1e-7,'right')-1).clip(0,len(t)-1);j=(i+1).clip(0,len(t)-1)
  u=v[i];w=v[j]
  if s['interpolation']=='LINEAR':
   r=((tm-t[i])/np.maximum(t[j]-t[i],1e-9)).clip(0,1)[:,None]
   if k=='rotation':
    dot=(u*w).sum(1)[:,None];w=w*np.where(dot<0,-1,1);theta=np.arccos(np.minimum(.9999999,abs(dot)))
    u=(u*np.sin(theta*(1-r))+w*np.sin(theta*r))/np.sin(theta)
   else:u=u*(1-r)+w*r
  else:assert s['interpolation']=='STEP'
  fields[k][:,tar['node']]=u
 q=fields['rotation'];q/=np.linalg.norm(q,axis=2,keepdims=True);x,y,z,w=np.moveaxis(q,2,0)
 mat=np.tile(np.eye(4),(5,len(nodes),1,1))
 mat[:,:,:3,:3]=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],axis=-1).reshape(5,-1,3,3)*fields['scale'][:,:,None,:]
 mat[:,:,:3,3]=fields['translation']
 def walk(i):
  for c in nodes[i].get('children',[]):mat[:,c]=mat[:,i]@mat[:,c];walk(c)
 for i in a['scenes'][a.get('scene',0)]['nodes']:walk(i)
 return (mat[:,js]@ib)[:,:,:3].astype('f')
trans=np.concatenate([poses(c) for c in a['animations']]);out={}
for obj,groups in [('Hands',{'thumb':['thumb']}),('Body',{'neck':['neck_','head'],'knee':['calf','thigh']}),('Armor',{'toe':['ball_','foot_']})]:
 p=next(m for m in a['meshes'] if m['name']=='SM_Silver_'+obj)['primitives'][0];at=p['attributes'];v=read(at['POSITION']);j=read(at['JOINTS_0']);w=read(at['WEIGHTS_0'])
 f=read(p['indices']).reshape(-1,3);e=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1),axis=0)
 for nm,prefixes in groups.items():
  chosen=np.array([name.startswith(tuple(prefixes)) for name in names])[j]
  mask=np.sum(chosen*w,1)>.1
  if nm=='knee':mask&=abs(v[:,1]-.60)<.095
  edges=e[mask[e].any(1)];ids,local=np.unique(edges.ravel(),return_inverse=True);l,r=local.reshape(-1,2).T
  pos=np.column_stack([v[ids],np.ones(len(ids),'f')])
  new=sum(np.einsum('tnij,nj->tni',trans[:,j[ids,k]],pos)*w[None,ids,k,None] for k in range(4))
  length=np.linalg.norm(pos[l]-pos[r],axis=1);assert length.min()>0
  ratio=np.linalg.norm(new[:,l]-new[:,r],axis=2)/length
  assert np.all(np.isfinite(ratio))
  def summary(arr):
   t,edge=np.unravel_index(arr.argmax(),arr.shape)
   return [a['animations'][t//5]['name'],int(t%5),edges[edge].tolist(),round(float(ratio[t,edge]),3),round(float(length[edge]*1000),3)]
  out[nm]={'edges':len(l),'below_half_pct':float(np.average((ratio<.5).mean(0),weights=length)*100),'above_1.5_pct':float(np.average((ratio>1.5).mean(0),weights=length)*100),'shortest':summary(-ratio),'longest':summary(ratio)}
print(out)
path.with_name('stretch.json').write_text(json.dumps(out,indent=2))
