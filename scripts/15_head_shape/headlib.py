# reads a packed .glb, draws a depth map
"""read head parts of a packed .glb, bind-space metres, front = +z, up = +y"""
import json,struct,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class Glb:
    def __init__(s,p):
        b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+n]);s.b=b[28+n:]
    def acc(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];t=CT[a['componentType']];c=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',0) or np.dtype(t).itemsize*c
        if st==np.dtype(t).itemsize*c:return np.frombuffer(s.b,t,a['count']*c,o).reshape(a['count'],c)
        return np.array([np.frombuffer(s.b,t,c,o+k*st) for k in range(a['count'])])
    def part(s,name):
        V=[];F=[];o=0
        for nd in s.j['nodes']:
            if nd.get('name')==name and 'mesh' in nd:
                for q in s.j['meshes'][nd['mesh']]['primitives']:
                    v=s.acc(q['attributes']['POSITION']).astype(float);V.append(v);F.append(s.acc(q['indices']).reshape(-1,3).astype(int)+o);o+=len(v)
        return np.concatenate(V),np.concatenate(F)
def raster(V,F,ax,lo,hi,mm=.0005):
    """front-most depth map; ax=(u,v,depth) as unit vectors rows. nan where empty; also face index"""
    P=V@np.array(ax,float).T;w=int((hi[0]-lo[0])/mm);h=int((hi[1]-lo[1])/mm);D=np.full((h,w),-np.inf);I=np.full((h,w),-1)
    q=(P[:,:2]-lo)/mm
    for k,(a,b,c) in enumerate(F):
        x0=max(int(np.floor(min(q[a,0],q[b,0],q[c,0]))),0);x1=min(int(np.ceil(max(q[a,0],q[b,0],q[c,0]))),w-1);y0=max(int(np.floor(min(q[a,1],q[b,1],q[c,1]))),0);y1=min(int(np.ceil(max(q[a,1],q[b,1],q[c,1]))),h-1)
        if x1<x0 or y1<y0:continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));d=(q[b,1]-q[c,1])*(q[a,0]-q[c,0])+(q[c,0]-q[b,0])*(q[a,1]-q[c,1])
        if abs(d)<1e-12:continue
        l=((q[b,1]-q[c,1])*(X-q[c,0])+(q[c,0]-q[b,0])*(Y-q[c,1]))/d;m=((q[c,1]-q[a,1])*(X-q[c,0])+(q[a,0]-q[c,0])*(Y-q[c,1]))/d;n=1-l-m
        ok=(l>=-1e-6)&(m>=-1e-6)&(n>=-1e-6);z=l*P[a,2]+m*P[b,2]+n*P[c,2];s=D[y0:y1+1,x0:x1+1];t=I[y0:y1+1,x0:x1+1];u=ok&(z>s);s[u]=z[u];t[u]=k
    D[~np.isfinite(D)]=np.nan;return D,I
