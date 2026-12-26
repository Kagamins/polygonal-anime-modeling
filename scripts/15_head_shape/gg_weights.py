# line data and fold strips for cloth: python gg_weights.py "14 Coat" "17 Train" ...
"""gg_weights.py: line data for cloth, after Arc System Works' lecture on toon lines.
Per point: width (0 none, .5 normal, 1 double) and step back (0-1).
 fold floor (dent)      -> thin, down to .1: closes the gap that makes lines float
 fold ridge, hem corner -> a little heavier
 opening rim / hem edge -> 0 on the inner side, so the line sits on the cloth and does not double
 lining                 -> width .15, full step back: its black hull cannot show through a twisted sheet
Writes res://gg_<part>.json: points in the order of the .glb"""
import sys,json;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from headlib import *;import numpy as np
from scipy.sparse import coo_matrix,diags
G=Glb('cyber.glb');out={}
for name in sys.argv[1:]:
    V,F=G.part(name);q=np.round(V/1e-5).astype(np.int64);_,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();v=V[i];f=inv[F];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    n=len(v);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N=np.zeros((n,3))
    for k in range(3):np.add.at(N,f[:,k],fn)
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
    e=np.r_[f[:,:2],f[:,1:],f[:,[2,0]]];ue=np.unique(np.sort(e,1),axis=0);L=np.linalg.norm(v[ue[:,0]]-v[ue[:,1]],axis=1)
    A=coo_matrix((np.ones(2*len(ue)),(np.r_[ue[:,0],ue[:,1]],np.r_[ue[:,1],ue[:,0]])),(n,n)).tocsr();d=np.maximum(np.asarray(A.sum(1)).ravel(),1);M=diags(1/d)@A
    # signed bend: + ridge, - dent, in 1/m, averaged over the neighbours
    c=np.zeros(n);w=np.zeros(n)
    for a,b in((0,1),(1,0)):
        t=v[ue[:,b]]-v[ue[:,a]];k=-(t*N[ue[:,a]]).sum(1)*2/np.maximum(L**2,1e-10);k=np.clip(k,-200,200);np.add.at(c,ue[:,a],k*L);np.add.at(w,ue[:,a],L)
    c/=np.maximum(w,1e-9);cs=c.copy()
    for _ in range(2):cs=.4*cs+.6*(M@cs)
    # edges of the sheet: where the skin turns by more than 70 degrees within one row
    mn=np.full(n,1.);dn=(N[ue[:,0]]*N[ue[:,1]]).sum(1);np.minimum.at(mn,ue[:,0],dn);np.minimum.at(mn,ue[:,1],dn);rim=(mn<.55)
    # inside or outside: rays along the normal hit the other layer of the same cloth?
    from scipy.spatial import cKDTree
    t=cKDTree(v);ins=np.zeros(n)
    axis=np.array([v[:,0].mean(),0,v[:,2].mean()]);r=v-axis;r[:,1]=0;r/=np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-9);out_=(r*N).sum(1);
    for a in range(n):
        nb=[b for b in t.query_ball_point(v[a],.022) if (N[a]*N[b]).sum()<-.6]
        if nb:
            j=nb[int(np.argmin(np.linalg.norm(v[nb]-v[a],axis=1)))];s=((v[j]-v[a])*N[a]).sum();ins[a]=1 if (np.linalg.norm((v[j]-axis)[[0,2]])>np.linalg.norm((v[a]-axis)[[0,2]])) else 0
    lining=ins>.5
    width=np.interp(cs,[-60,-18,-4,4,25,70],[.10,.18,.42,.50,.62,.70]);back=np.interp(cs,[-40,-12,-4],[.6,.35,0.]);width=np.where(lining,.12,width);back=np.where(lining,1.,back);width=np.where(rim&lining,0.,width)
    for _ in range(1):width=np.where(lining,width,.6*width+.4*(M@width))
    # taper along the hang: thin where the cloth is held, heavy at the free edge (y is up)
    y=(v[:,1]-v[:,1].min())/np.ptp(v[:,1]);hang=dict([('17 Train',(1.55,.55)),('14 Coat',(1.0,.8)),('13 Stand collar',(.8,1.35))]).get(name,(1.,1.));width=np.where(lining,width,np.clip(width*np.interp(y,[0,.25,1],[hang[0],hang[0]*.85,hang[1]]),0,1))
    # second normals, only for the line: at a free edge they also point out of the sheet, so hem and front edge get a line
    outer=~lining;t_=v-(M@v);t_-=(t_*N).sum(1)[:,None]*N;t_/=np.maximum(np.linalg.norm(t_,axis=1,keepdims=True),1e-9);r_=rim if name in('17 Train','14 Coat','13 Stand collar') else rim&outer;any_=np.cross(N,[0.,1.,0.]);bad=np.linalg.norm(any_,axis=1)<.1;any_[bad]=np.cross(N[bad],[1.,0.,0.]);any_/=np.linalg.norm(any_,axis=1,keepdims=True);on=any_;
    # free edges only: where coat top and skirt overlap there is no line at all
    y_=v[:,1];joint=np.zeros(n,bool)
    if name=='17 Train':joint=rim&(y_>y_.max()-.05)
    if name=='14 Coat':joint=rim&(y_<y_.min()+.06)
    if name=='13 Stand collar':joint=rim&(y_<y_.min()+.05)
    r_=r_&~joint;B_=np.cross(N,any_);code=np.argmax(np.c_[(t_*B_).sum(1),-(t_*B_).sum(1),(t_*any_).sum(1),-(t_*any_).sum(1)],axis=1)+1;width=np.where(r_,.62,width);back=np.where(r_,-code,back);width=np.where(joint,0.,width)
    out[name]=dict(w=np.round(width[inv],3).tolist(),b=np.round(back[inv],3).tolist(),n=np.round(on[inv],3).tolist());print(name,'points',n,'dent %d ridge %d lining %d rim %d'%((cs<-4).sum(),(cs>25).sum(),lining.sum(),rim.sum()),'bend 5/50/95 %',np.percentile(cs,[5,50,95]).round(1))
# inner fold lines, the sharp kind: thin tapered strips laid on the cloth along its own columns, never painted
def strips(name,angles,up=.62,w0=.0056,lift=.0011):
    V,F=G.part(name);n=len(V);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros((n,3))
    for k in range(3):np.add.at(N,F[:,k],fn)
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12);y0,y1=V[:,1].min(),V[:,1].max();cx,cz=V[:,0].mean(),V[:,2].mean()
    J=[];o=[];cen=V[F].mean(1);ang=np.degrees(np.arctan2(cen[:,0]-cx,-(cen[:,2]-cz)))
    for a,u,bend in angles:
        P=[];Nn=[];src=[]
        for t in np.linspace(0,1,15):
            y=y0+.012+(y1-y0)*u*t;aa=np.radians(a+bend*np.sin(t*np.pi*.5));d=np.array([np.sin(aa),0,-np.cos(aa)]);O=np.array([cx,y,cz]);A=V[F[:,0]];e1=V[F[:,1]]-A;e2=V[F[:,2]]-A;h=np.cross(d,e2);det=(e1*h).sum(1);ok=np.abs(det)>1e-12;iv=np.where(ok,1/np.where(ok,det,1),0);s_=O-A;uu=iv*(s_*h).sum(1);q=np.cross(s_,e1);vv=iv*(q@d);tt=iv*(e2*q).sum(1);hit=ok&(uu>=-1e-4)&(vv>=-1e-4)&(uu+vv<=1.0001)&(tt>0)
            if not hit.any():continue
            k=np.where(hit)[0][np.argmax(tt[hit])];P.append(O+d*tt[k]);b=np.array([1-uu[k]-vv[k],uu[k],vv[k]]);nn=(N[F[k]]*b[:,None]).sum(0);Nn.append(nn/np.linalg.norm(nn));src.append((F[k].tolist(),b.tolist()))
        P=np.array(P);Nn=np.array(Nn);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);S=np.cross(T,Nn);m=len(P);w=w0*(1-np.linspace(0,1,m)**1.6)*np.interp(np.linspace(0,1,m),[0,.06,1],[.55,1,1]);base=len(o)
        for i in range(m):
            for sd in(-1,1):o.append(dict(p=(P[i]+Nn[i]*lift+S[i]*sd*w[i]/2).round(5).tolist(),n=Nn[i].round(4).tolist(),t=src[i][0],b=src[i][1]))
        for i in range(m-1):J+=[base+2*i,base+2*i+1,base+2*i+3,base+2*i,base+2*i+3,base+2*i+2]
    return dict(pts=o,idx=J)
out['_lines']=strips('17 Train',[(-62,.62,10),(-47,.20,3),(-20,.36,5),(9,.70,-7),(17,.16,1),(48,.45,-9),(-95,.42,8),(84,.58,-10)])
json.dump(out,open('gg_cloth.json','w'))
