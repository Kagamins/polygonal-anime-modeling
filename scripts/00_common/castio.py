"""GLB editing with original texture bytes, names, skin hierarchy, motion and target order preserved."""
from pathlib import Path
import numpy as np, json, struct, copy, os, sys
from collections import Counter, defaultdict
R=Path(__file__).resolve().parents[1]
A=R.parents[1]/'game/assets'
roster=[]
DT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class Glb:
 def __init__(self,path):
  buf=Path(path).read_bytes()
  size=struct.unpack_from('<I',buf,12)[0]
  self.j=json.loads(buf[20:20+size])
  self.raw=bytearray(buf[28+size:])
  self.skin=self.j['skins'][0]
  self.nodes=self.j['nodes']
  self.names=[self.nodes[i]['name'] for i in self.skin['joints']]
  self.bind=self.get(self.skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
  self.world=np.linalg.inv(self.bind)
  self.pos={n:m[:3,3] for n,m in zip(self.names,self.world)}
 def read(self,idx,offset,dtype,n,size):
  view=self.j['bufferViews'][idx];off=view.get('byteOffset',0)+offset
  return np.ndarray((n,size),dtype,self.raw,off,strides=(view.get('byteStride',size*np.dtype(dtype).itemsize),np.dtype(dtype).itemsize)).copy()
 def get(self,idx):
  a=self.j['accessors'][idx];n=a['count'];size=NC[a['type']];dtype=DT[a['componentType']]
  out=self.read(a['bufferView'],a.get('byteOffset',0),dtype,n,size) if 'bufferView' in a else np.zeros((n,size),dtype)
  if 'sparse'in a:
   s=a['sparse'];i=s['indices'];v=s['values']
   ix=self.read(i['bufferView'],i.get('byteOffset',0),DT[i['componentType']],s['count'],1)
   out[ix[:,0]]=self.read(v['bufferView'],v.get('byteOffset',0),dtype,s['count'],size)
  if a.get('normalized'):out=out.astype('f')/np.iinfo(dtype).max
  return out
 def put(self,x,kind=None,typ=5126,bounds=False):
  x=np.asarray(x,dtype=DT[typ]);n=len(x);x=x.reshape(n,-1)
  if typ==5126:assert np.isfinite(x).all()
  if not kind:kind={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[x.shape[1]]
  self.raw.extend(bytes((-len(self.raw))%4))
  self.j['bufferViews'].append(dict(buffer=0,byteOffset=len(self.raw),byteLength=x.nbytes))
  self.raw.extend(x.tobytes())
  d=dict(bufferView=len(self.j['bufferViews'])-1,componentType=typ,type=kind,count=n)
  if bounds:d.update(min=x.min(0).tolist(),max=x.max(0).tolist())
  self.j['accessors'].append(d)
  return len(self.j['accessors'])-1
 def add_joint(self,name,parent,center):
  assert name not in self.names
  p=self.names.index(parent);mat=np.eye(4,dtype='f');mat[:3,3]=center
  local=self.bind[p]@mat
  self.nodes[self.skin['joints'][p]].setdefault('children',[]).append(len(self.nodes))
  self.skin['joints'].append(len(self.nodes));self.nodes.append(dict(name=name,matrix=local.T.flatten().tolist()))
  self.names.append(name);self.bind=np.concatenate([self.bind,np.linalg.inv(mat)[None]]);self.world=np.concatenate([self.world,mat[None]])
  self.pos[name]=np.array(center)
  return len(self.names)-1
 def finish_joints(self):
  self.skin['inverseBindMatrices']=self.put(self.bind.transpose(0,2,1))
 def save(self,path,light=False):
  j=copy.deepcopy(self.j)
  if light:j.pop('animations',None)
  acc=[];views=[];data=bytearray();lookup={};tab={}
  def remap(v):
   if v in tab:return tab[v]
   view=j['bufferViews'][v].copy();data.extend(bytes((-len(data))%4))
   start=view.get('byteOffset',0);view['byteOffset']=len(data)
   data.extend(self.raw[start:start+view['byteLength']]);tab[v]=len(views);views.append(view);return tab[v]
  def use(obj,key):
   if key not in obj:return
   i=obj[key]
   if i not in lookup:
    a=copy.deepcopy(j['accessors'][i]);lookup[i]=len(acc);acc.append(a)
    if 'bufferView'in a:a['bufferView']=remap(a['bufferView'])
    if 'sparse'in a:
     for k in ('indices','values'):
      q=a['sparse'][k];q['bufferView']=remap(q['bufferView'])
   obj[key]=lookup[i]
  for m in j['meshes']:
   for p in m['primitives']:
    use(p,'indices')
    for a in [p['attributes']]+p.get('targets',[]):
     for k in a:use(a,k)
  for skin in j['skins']:use(skin,'inverseBindMatrices')
  for im in j.get('images',[]):
   if 'bufferView'in im:im['bufferView']=remap(im['bufferView'])
  for a in j.get('animations',[]):
   for s in a['samplers']:use(s,'input');use(s,'output')
  data.extend(bytes((-len(data))%4))
  j.update(buffers=[{'byteLength':len(data)}],accessors=acc,bufferViews=views)
  enc=json.dumps(j,separators=(',',':'),allow_nan=False).encode()
  enc+=b' '*((-len(enc))%4)
  path.write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(enc)+len(data),len(enc),0x4e4f534a)+enc+struct.pack('<I4s',len(data),b'BIN\0')+data)

