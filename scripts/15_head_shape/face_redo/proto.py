"""proto.py: the clean Leon head (2AM layout, own work) as one bundle in unit E: x from the middle, y up from the chin, z from the iris plane."""
import json;from headlib import *;import rim as R_;from head_shape import boundary
import numpy as np
PARTS=('Head','Ears','Eyebrows','Eyelashes','Eyelid_Crease','Eye_Highlights','Irises','Pupils','Mouth_Line','Teeth','Tongue')
def load(p='work/redo/gd/leonproto.glb'):
    G=Glb(p);j=G.j;O={};neck=[i for i,q in enumerate(j['skins'][0]['joints']) if 'neck' in j['nodes'][q]['name'] or 'spine' in j['nodes'][q]['name']]
    for nd in j['nodes']:
        if nd.get('name') not in PARTS or 'mesh' not in nd:continue
        m=j['meshes'][nd['mesh']];nm=m.get('extras',{}).get('targetNames',[]);V=[];F=[];M=[];NW=[];S={a:[] for a in nm};o=0
        for q in m['primitives']:
            v=G.acc(q['attributes']['POSITION']).astype(float);V.append(v);J_=G.acc(q['attributes']['JOINTS_0']);W_=G.acc(q['attributes']['WEIGHTS_0']).astype(float);W_/=W_.sum(1,keepdims=True);NW.append((W_*np.isin(J_,neck)).sum(1));f=G.acc(q['indices']).reshape(-1,3).astype(int);F.append(f+o);M+=[j['materials'][q['material']]['name']]*len(f);o+=len(v)
            for a,t in zip(nm,q.get('targets',[])):S[a].append(G.acc(t['POSITION']).astype(float) if 'POSITION' in t else np.zeros_like(v))
        O[nd['name']]=dict(v=np.concatenate(V),f=np.concatenate(F),mat=np.array(M),neck=np.concatenate(NW),s={a:np.concatenate(b) for a,b in S.items()})
    I=O['Irises']['v'];x0=(I[:,0].min()+I[:,0].max())/2;r=I[I[:,0]>x0];iy=(r[:,1].min()+r[:,1].max())/2;H=O['Head'];sk=np.unique(H['f'][H['mat']=='skin']);v=H['v'];m=sk[(np.abs(v[sk,0]-x0)<.004)&(v[sk,2]>I[:,2].min())&(v[sk,1]<O['Mouth_Line']['v'][:,1].min())];ch=v[m][:,1].min();e=iy-ch;o=np.array([x0,ch,r[:,2].mean()])
    for d in O.values():
        d['v']=(d['v']-o)/e
        for a in d['s']:d['s'][a]=d['s'][a]/e
    O['e']=e;return O
if __name__=='__main__':
    from land import *;import forehead_check as fc
    O=load();print('E',O['e']);H=O['Head'];mk=H['mat']=='skin';V=H['v'];F=H['f'][mk]
    lo=np.array([-1.2,-.3]);D,_=raster(V,F,[[1,0,0],[0,1,0],[0,0,1]],lo,[1.2,2.4],.005);hs=[0,.03,.08,.15,.25,.33,.37,.42,.5,.58,.64,.7,.8,.9,1,1.1,1.2,1.35,1.5,1.7,1.9];z=lambda D,h:D[int((h+.3)/.005),240];bz=np.nanmax([z(D,h) for h in(1.2,1.25,1.3)])
    print('h      ',hs);print('proto  ',[round(z(D,h)-bz,3) for h in hs],'iris',round(-bz,3))
    print(' width ',[round(np.nanmax(np.where(np.isfinite(D[int((h+.3)/.005)]),np.abs(np.arange(D.shape[1])*.005-1.2),np.nan)),3) if h>0 else 0 for h in hs])
    for k in NM:
        l=L(k);v=(l.v-[l.x0,l.chin,0])/l.e;D2,_=raster(v,l.f,[[1,0,0],[0,1,0],[0,0,1]],lo,[1.2,2.4],.005);b=np.nanmax([z(D2,h) for h in(1.2,1.25,1.3)]);print(k.ljust(7),[round(z(D2,h)-b,3) for h in hs],'iris',round(l.gr[:,2].mean()/l.e-b,3))
    for n in PARTS:p=O[n]['v'];r=p[p[:,0]>0];print(n,r.min(0).round(3),r.max(0).round(3))
