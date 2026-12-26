# weld, loose parts, open edges
import numpy as np;from headlib import *;exec(open('m1.py').read().split('for k,(p,g)')[0])
from collections import defaultdict
def weld(V,F,tol=1e-5):
    q=np.round(V/tol).astype(np.int64);_,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);return V[i],inv.ravel()[F],inv.ravel()
def comps(n,F):
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    e=np.r_[F[:,:2],F[:,1:]];return connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)[1]
def loops(F):
    c=defaultdict(int)
    for f in F:
        for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])):c[(a,b)]+=1
    nx=defaultdict(list)
    for(a,b),n in c.items():
        if (b,a) not in c:nx[a].append(b)
    out=[];
    while nx:
        s=next(iter(nx));L=[s];v=s
        while nx.get(v):
            w=nx[v].pop()
            if not nx[v]:del nx[v]
            if w==s:break
            L.append(w);v=w
        out.append(L)
        if s in nx and not nx[s]:del nx[s]
    return out
if __name__=='__main__':
    for k,(p,g) in H.items():
        S,F=Glb(U+p).part('01 Skull');v,f,_=weld(S,F);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];c=comps(len(v),f)
        for q in np.unique(c):
            m=c[f[:,0]]==q
            if m.sum()<4:print(k,'small',m.sum());continue
            L=loops(f[m]);print(k,'comp',q,'tris',m.sum(),'verts',(c==q).sum(),'loops',[(len(l),v[l].mean(0).round(3).tolist()) for l in L if len(l)>5])
