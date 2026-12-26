"""reads the arrays written by dumpnpz.gd"""
import json,numpy as np
def T(x):
    x=np.array(x,float);M=np.eye(4);M[:3,0]=x[0:3];M[:3,1]=x[3:6];M[:3,2]=x[6:9];M[:3,3]=x[9:];return M
class Scene:
    def __init__(s,d):
        s.d=d;J=s.J=json.load(open(d+'/meta.json'));s.names=[b[0] for b in J['bones']];s.par=[b[1] for b in J['bones']];s.rest={b[0]:T(b[2]) for b in J['bones']}
        import os
        s.duo=np.fromfile(d+'/duo.f',np.float32) if os.path.exists(d+'/duo.f') else None
        s.m=[]
        for m in J['meshes']:
            r=lambda e,t=np.float32:np.fromfile(d+'/'+m['f']+'.'+e,t)
            o=dict(name=m['name'],mat=m['mat'],v=r('v').reshape(-1,3).astype(float),n=r('n').reshape(-1,3).astype(float),uv=r('uv').reshape(-1,2),b=r('b',np.int32).reshape(-1,m['stride']),w=r('w').reshape(-1,m['stride']),f=r('i',np.int32).reshape(-1,3),binds=[(n,T(x)) for n,x in m['binds']],shapes={n:r('s%02d'%i).reshape(-1,3) for i,n in enumerate(m['shapes'])},mode=m['mode'])
            s.m.append(o)
    def pose(s,o,g=None):
        g=g or s.rest;M=np.array([g[n]@B for n,B in o['binds']]);A=np.einsum('vk,vkij->vij',o['w'],M[o['b']])
        return np.einsum('vij,vj->vi',A,np.c_[o['v'],np.ones(len(o['v']))])[:,:3]
