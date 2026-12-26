"""read and change a .glb without Blender, so every part that is not replaced stays exactly as it is in the game"""
import json,struct,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class G:
    def __init__(s,p):
        b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+n]);m=struct.unpack('<I',b[20+n:24+n])[0];s.b=bytearray(b[28+n:28+n+m])
    def acc(s,i):
        a=s.j['accessors'][i];d=CT[a['componentType']];c=NC[a['type']]
        if 'bufferView' not in a:x=np.zeros((a['count'],c),d);return s.sparse(a,x)
        v=s.j['bufferViews'][a['bufferView']];d=CT[a['componentType']];c=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',0);z=np.dtype(d).itemsize*c
        if st and st!=z:x=np.stack([np.frombuffer(s.b,d,c,o+k*st) for k in range(a['count'])])
        else:x=np.frombuffer(s.b,d,a['count']*c,o).reshape(-1,c)
        x=s.sparse(a,x.copy())
        if a.get('normalized'):x=x/np.iinfo(d).max
        return x
    def sparse(s,a,x):
        if 'sparse' in a:
            q=a['sparse'];I,V=q['indices'],q['values'];d=CT[I['componentType']];o=s.j['bufferViews'][I['bufferView']].get('byteOffset',0)+I.get('byteOffset',0);i=np.frombuffer(s.b,d,q['count'],o).astype(int);o=s.j['bufferViews'][V['bufferView']].get('byteOffset',0)+V.get('byteOffset',0);x[i]=np.frombuffer(s.b,x.dtype,q['count']*x.shape[1],o).reshape(-1,x.shape[1])
        return x
    def add(s,x,ty,target=None,mm=False,norm=False):
        x=np.ascontiguousarray(x);ct={v:k for k,v in CT.items()}[x.dtype.type]
        while len(s.b)%4:s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=x.nbytes)
        if target:v['target']=target
        s.b+=x.tobytes();s.j['bufferViews'].append(v);a=dict(bufferView=len(s.j['bufferViews'])-1,componentType=ct,count=len(x),type=ty)
        if mm:a['min']=x.min(0).tolist();a['max']=x.max(0).tolist()
        if norm:a['normalized']=True
        s.j['accessors'].append(a);return len(s.j['accessors'])-1
    def names(s):return [n.get('name') for n in s.j['nodes']]
    def world(s):
        N=s.j['nodes'];W=[None]*len(N)
        def loc(n):
            if 'matrix' in n:return np.array(n['matrix']).reshape(4,4).T
            t=np.array(n.get('translation',(0,0,0)));x,y,z,w=n.get('rotation',(0,0,0,1));sc=np.array(n.get('scale',(1,1,1)))
            R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);M=np.eye(4);M[:3,:3]=R*sc;M[:3,3]=t;return M
        def go(i,P):
            W[i]=P@loc(N[i]);[go(c,W[i]) for c in N[i].get('children',())]
        for r in s.j['scenes'][s.j.get('scene',0)]['nodes']:go(r,np.eye(4))
        return W
    def save(s,p):
        # drop what nothing uses any more
        J=s.j;dead={i for i,n in enumerate(J['nodes']) if str(n.get('name','')).endswith('(removed)')}
        for n in J['nodes']:
            if 'children' in n:
                n['children']=[c for c in n['children'] if c not in dead]
                if not n['children']:n.pop('children')
        for q in J['scenes']:q['nodes']=[c for c in q['nodes'] if c not in dead]
        um=sorted({n['mesh'] for n in J['nodes'] if 'mesh' in n});mm={a:b for b,a in enumerate(um)};J['meshes']=[J['meshes'][i] for i in um]
        for n in J['nodes']:
            if 'mesh' in n:n['mesh']=mm[n['mesh']]
        use=set()
        for m in J['meshes']:
            for q in m['primitives']:
                use|=set(q['attributes'].values())
                if 'indices' in q:use.add(q['indices'])
                for t in q.get('targets',()):use|=set(t.values())
        for k in J.get('skins',()):use.add(k['inverseBindMatrices'])
        for a in J.get('animations',()):
            for q in a['samplers']:use|={q['input'],q['output']}
        us=sorted(use);am={a:b for b,a in enumerate(us)};old=J['accessors'];J['accessors']=[old[i] for i in us]
        for m in J['meshes']:
            for q in m['primitives']:
                q['attributes']={k:am[v] for k,v in q['attributes'].items()}
                if 'indices' in q:q['indices']=am[q['indices']]
                if 'targets' in q:q['targets']=[{k:am[v] for k,v in t.items()} for t in q['targets']]
        for k in J.get('skins',()):k['inverseBindMatrices']=am[k['inverseBindMatrices']]
        for a in J.get('animations',()):
            for q in a['samplers']:q['input'],q['output']=am[q['input']],am[q['output']]
        vu=sorted({a['bufferView'] for a in J['accessors'] if 'bufferView' in a}|{i['bufferView'] for i in J.get('images',()) if 'bufferView' in i}|{a['sparse'][k]['bufferView'] for a in J['accessors'] if 'sparse' in a for k in('indices','values')});vm={a:b for b,a in enumerate(vu)};nb=bytearray();nv=[]
        for i in vu:
            v=dict(J['bufferViews'][i]);o=v.get('byteOffset',0)
            while len(nb)%4:nb.append(0)
            v['byteOffset']=len(nb);nb+=s.b[o:o+v['byteLength']];nv.append(v)
        for a in J['accessors']:
            if 'bufferView' in a:a['bufferView']=vm[a['bufferView']]
            for k in('indices','values') if 'sparse' in a else ():a['sparse'][k]['bufferView']=vm[a['sparse'][k]['bufferView']]
        for i in J.get('images',()):
            if 'bufferView' in i:i['bufferView']=vm[i['bufferView']]
        J['bufferViews']=nv
        while len(nb)%4:nb.append(0)
        J['buffers']=[dict(byteLength=len(nb))];t=json.dumps(J,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
        open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(t)+len(nb))+struct.pack('<II',len(t),0x4E4F534A)+t+struct.pack('<II',len(nb),0x004E4942)+bytes(nb))
B2=lambda v:np.stack([v[...,0],-v[...,2],v[...,1]],-1)     # glTF -> Blender axes
GL=lambda v:np.stack([v[...,0],v[...,2],-v[...,1]],-1)     # Blender -> glTF axes
