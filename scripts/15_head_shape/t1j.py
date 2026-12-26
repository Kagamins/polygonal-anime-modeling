# whole order for Scarlet
import sys;from jawface import *;from headlib import *;import rim as R_,cv2,importlib;exec(open('m2.py').read().split('R={}')[0])
rows=[]
for k in('scarlet',):
    p,g=H[k];G=Glb(U+p);S,F=G.part('01 Skull');E,_=G.part(g)
    hv,hf=G.part({'scarlet':'02 Hair'}.get(k,'Hair'));v,f,inv=R_.weld(S,F);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];c=R_.comps(len(v),f)
    ids,n=np.unique(c[f[:,0]],return_counts=True);cand=[q for q,m in zip(ids,n) if m>1000];face=max(cand,key=lambda q:v[c==q][:,2].max());old=len(f);f=f[c[f[:,0]]==face];used=np.unique(f)
    r0,_=fc.measure(v,f,E);dz,fr=forehead(v,f,E);dz=smooth(dz,f,len(v));v2=v.copy();v2[:,2]+=dz;r1,_=fc.measure(v2,f,E)
    f=trim(v2,f,fr,*dict(scarlet=(.80,.80),silver=(.58,.27),cyber=(.62,.25))[k]);cc_=R_.comps(len(v2),f)[f[:,0]];f=f[cc_==np.bincount(cc_).argmax()];v2,f,ji=jawface(k,v2,f,fr);print('   cheek moved up to %.1f mm, mouth nose eyes %.2f mm'%(ji['moved'],ji['held']));L=max(boundary(f),key=lambda l:np.ptp(v2[l],axis=0).sum());N,nf,info=back(v2,L,fr,hair=hv[np.unique(hf)],clean=True);print(k,'before',{a:np.round(r0[a],3) for a in('round','step')},'after',{a:np.round(r1[a],3) for a in('round','step')},'max move mm',round(-dz.min()*1000,1),'rim moved max mm',round(np.linalg.norm(N[:len(L)]-v2[L],axis=1).max()*1000,1),info,'old tris',old)
    v3=np.r_[v2,N[len(L):]];v3[L]=N[:len(L)];mp=np.r_[np.array(L),len(v2)+np.arange(len(N)-len(L))];f3=np.r_[f,mp[nf]]
    h_=(v3[:,1]-fr['chin'])/fr['e'];x_=np.abs(v3[:,0]-fr['x0'])/fr['e'];w_=np.where(np.arange(len(v3))>=len(v2),1.,ss(1.45,1.7,h_)*.9);near=np.zeros(len(v3));near[L]=1;adj=np.unique(f[np.isin(f,L).any(1)]);near[adj]=np.maximum(near[adj],.6);w_=np.maximum(w_,near*np.where(h_>.2,1,0));w_=np.maximum(w_,ss(.52,.64,x_)*ss(1.04,1.14,h_)*.9);w_=np.maximum(w_,ss(1.24,1.36,h_)*.9);eye_=[l for l in boundary(f3) if 15<len(l)<40];from scipy.spatial import cKDTree;ep=v3[np.concatenate(eye_)];w_=w_*ss(.004,.011,cKDTree(ep).query(v3)[0]);v3=settle(v3,f3,w_,45);rr,_=fc.measure(v3,f3,E);print('   final',{a:np.round(rr[a],3) for a in('round','step','at')},'tris',len(f3),'depth/height',np.round(np.ptp(v3[h_>1.05][:,2])/(np.ptp(v3[:,1])),2))
    v3=tuck(k,v3,fr,np.arange(len(v2),len(v3)));v3=tuck(k,v3,fr,np.arange(len(v2)),0.);np.savez(k+'_head4.npz',v=v3,f=f3,n0=len(v2),dz=dz,face=f,vold=v,inv=inv)
    e=fr['e'];cc=np.array([fr['x0'],fr['chin']+1.0*e,0.01]);ims=[]
    for A_,B_ in((v,f if k!='scarlet' else R_.weld(S,F)[1]),(v3,f3)):
        for yaw in(-40,-90,-150):
            im,_,_=shade(A_,B_,yaw,c=cc,half=.15,mm=.0006);ims.append(im)
    rows.append(np.hstack(ims))
cv2.imwrite('t4.jpg',np.vstack(rows))
