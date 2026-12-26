# new forehead rows between two corners of the edge
"""forehead_new.py: cut the crumpled strip above the eyes away, lay new rows from brow to crown on one smooth surface, then close the back (head_shape.back) from the new clean edge.
Order taken from 2AM's face video: the face ends in one clean line, forehead and sides are rows of their own, the back comes last."""
import sys;from head_shape import *;from headlib import *;import rim as R_,cv2;exec(open('m2.py').read().split('R={}')[0])
from scipy.sparse import coo_matrix
CUT=dict(silver=1.17,cyber=1.15);SIDE=dict(silver=.60,cyber=.56);COLS=14;ROWS=6;TOP=1.78;HALF=dict(silver=.70,cyber=.66)   # half width of the forehead in E
# section of a good forehead: distance to the side -> depth behind the centre line (E). Silver's own cheeks end near .7 E
PEN=dict(silver=.0,cyber=.9);LIM=dict(silver=.62,cyber=.60)
FX=np.array([0,.2,.4,.5,.6,.66,.70,.72]);FD=np.array([0,.014,.066,.118,.205,.30,.42,.55])
def zipper(A,B):
    """triangles between two open chains of point numbers running the same way; P gives positions"""
    out=[];i=j=0
    ta=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[A],axis=0),axis=1))];tb=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[B],axis=0),axis=1))];ta/=ta[-1];tb/=tb[-1]
    while i<len(A)-1 or j<len(B)-1:
        if j==len(B)-1 or (i<len(A)-1 and ta[i+1]<=tb[j+1]):out.append((A[i],B[j],A[i+1]));i+=1
        else:out.append((A[i],B[j],B[j+1]));j+=1
    return out
def outward(P,f,c):
    n=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);b=((P[f].mean(1)-c)*n).sum(1)<0;f=f.copy();f[b]=f[b][:,::-1];return f
if __name__=='__main__':
    rows=[]
    for k in('silver','cyber'):
        p,g=H[k];G=Glb(U+p);S,F=G.part('01 Skull');E,_=G.part(g);hv,hf=G.part('Hair');v,f,inv=R_.weld(S,F);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];old=len(f);c=R_.comps(len(v),f);ids,n=np.unique(c[f[:,0]],return_counts=True);cand=[q for q,m in zip(ids,n) if m>1000];face=max(cand,key=lambda q:v[c==q][:,2].max());f=f[c[f[:,0]]==face]
        fr=fc.frame(v,f,E);e=fr['e'];X=(v[:,0]-fr['x0'])/e;h=(v[:,1]-fr['chin'])/e;brow=np.nanmax(fc.depth(fr,0,np.arange(1.2,1.45,.02)));back_=(brow-v[:,2])/e
        # keep: below a line that arches over the eye and drops at the temple; sides end at an even depth
        line=CUT[k]-.0*X-.16*ss(SIDE[k],SIDE[k]+.10,np.abs(X));lim=LIM[k]-(.16 if k=='cyber' else .04)*ss(.75,1.05,h);keep=(h<line)&(back_<lim);f=f[keep[f].all(1)];cc=R_.comps(len(v),f)[f[:,0]];f=f[cc==np.bincount(cc).argmax()]
        L=max(boundary(f),key=lambda l:np.ptp(v[l],axis=0).sum());L=np.array(L);hl=h[L];xl=X[L]
        # corners of the cut: highest-side points where the line over the brows meets the side edge
        cs=[];
        for s in(-1,1):
            q=np.where(hl>.98)[0];cs.append(q[np.argmax(s*xl[q]-PEN[k]*back_[L][q])])
        a,b=cs;n=len(L);r1=[(a+i)%n for i in range((b-a)%n+1)];r2=[(b+i)%n for i in range((a-b)%n+1)][::-1];up=r1 if hl[r1].mean()>hl[r2].mean() else r2;up=L[up]
        if X[up[0]]>X[up[-1]]:up=up[::-1]
        # smooth the cut edge itself
        Pu=v[up].copy()
        for _ in range(25):Pu[1:-1]+=.5*((Pu[:-2]+Pu[2:])/2-Pu[1:-1])
        far=ss(.004,.010,cKDTree(v[np.concatenate([l for l in boundary(f) if 15<len(l)<40])]).query(Pu)[0]);v=v.copy();v[up]+=(Pu-v[up])*far[:,None]
        # new surface
        hs=np.arange(.9,2.3,.01);cl=fc.depth(fr,0,hs);ok=np.isfinite(cl);cl=np.interp(hs,hs[ok],cl[ok]);c0=np.interp(1.35,hs,cl);cen=lambda q:np.where(q>1.35,np.minimum(np.interp(q,hs,cl),c0-e*np.interp(q,*CROWN)),np.interp(q,hs,cl))
        w=np.linspace(0,1,200);fx=np.interp(w,np.r_[0,np.cumsum(np.hypot(np.diff(FX),np.diff(FD)))]/np.hypot(np.diff(FX),np.diff(FD)).sum(),FX)
        u=np.linspace(-1,1,COLS+1);xs=np.sign(u)*np.interp(np.abs(u),w,fx)*np.abs(X[up[[0,-1]]]).mean()/FX[-1]*1.02;t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v[up],axis=0),axis=1))];Q=np.c_[[np.interp(xs,X[up],v[up][:,i]) for i in range(3)]].T;hq=(Q[:,1]-fr['chin'])/e;new=[]
        d0=None
        for r in range(1,ROWS+1):
            s=r/ROWS;hr=hq+(TOP-hq-.20*np.abs(xs/xs[-1])**2.2)*s;wide=np.sign(u)*np.interp(np.abs(u),w,fx)*max(HALF[k],np.abs(xs[-1]))/FX[-1];xr=(xs+(wide-xs)*ss(0,.4,s))*(1-.10*s**2);z=cen(hr)-e*np.interp(np.abs(xr)/wide[-1]*FX[-1],FX,FD)*(1+.25*np.clip(hr-1.35,0,None));base=cen(hq)-e*np.interp(np.abs(xs)/xs[-1]*FX[-1],FX,FD);z=z+(Q[:,2]-base)*(1-ss(0,.55,s));new.append(np.c_[fr['x0']+xr*e,fr['chin']+hr*e,z])
        m0=len(v);P=np.r_[v,np.concatenate(new)];at=lambda r,j:m0+r*(COLS+1)+j;tr=zipper(list(up),[at(0,j) for j in range(COLS+1)]);quads=[(at(r,j),at(r,j+1),at(r+1,j+1),at(r+1,j)) for r in range(ROWS-1) for j in range(COLS)];tr+=[t_ for q in quads for t_ in((q[0],q[1],q[2]),(q[0],q[2],q[3]))]
        cen3=np.array([fr['x0'],fr['chin']+1.0*e,brow-.9*e]);nf=outward(P,np.array(tr),cen3);f2=np.r_[f,nf];Lp=max(boundary(f2),key=lambda l:np.ptp(P[l],axis=0).sum());N,bf,info=back(P,Lp,fr,hair=hv[np.unique(hf)])
        v3=np.r_[P,N[len(Lp):]];v3[Lp]=N[:len(Lp)];mp=np.r_[np.array(Lp),len(P)+np.arange(len(N)-len(Lp))];f3=np.r_[f2,mp[bf]]
        ey=[l for l in boundary(f3) if 15<len(l)<40];h3=(v3[:,1]-fr['chin'])/e;W=np.where(np.arange(len(v3))>=m0,.8,0.);W[up]=1.;adj=np.unique(f3[np.isin(f3,up).any(1)]);W[adj]=np.maximum(W[adj],.8);adj2=np.unique(f3[np.isin(f3,adj).any(1)]);W[adj2]=np.maximum(W[adj2],.5);W[Lp]=np.where(h3[Lp]>.2,1,0);W=W*ss(.003,.008,cKDTree(v3[np.concatenate(ey)]).query(v3)[0]);v3=settle(v3,f3,W,30)
        rr,_=fc.measure(v3,f3,E);r0,_=fc.measure(*(lambda a:(a[0],a[1]))(R_.weld(S,F)),E);fn=np.cross(v3[f3[:,1]]-v3[f3[:,0]],v3[f3[:,2]]-v3[f3[:,0]]);print(k,'corner x',X[up[[0,-1]]].round(2),'cut edge',len(up),'round/step before',np.round((r0['round'],r0['step']),3),'after',np.round((rr['round'],rr['step']),3),rr['at'],'tris',old,'->',len(f3),'new quads',len(quads)+info['quads'],'open edges',[len(l) for l in boundary(f3)],'turned',info['turned'])
        np.savez(k+'_head2.npz',v=v3,f=f3,m0=m0);o=np.load(k+'_head.npz');cc=np.array([fr['x0'],fr['chin']+1.0*e,.01]);sets=[(R_.weld(S,F)[0],R_.weld(S,F)[1]),(o['v'],o['f']),(v3,f3)]
        for A_,B_ in sets:
            rows.append((k,np.hstack([shade(A_,B_,y,c=cc,half=.14,mm=.0006)[0] for y in(0,-40,-90,-150)])))
    cv2.imwrite('t2.jpg',np.vstack([r for _,r in rows]))
