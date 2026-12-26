"""rig.py: the figure's own skeleton, rest pose, springs and clips stay; weights from the place on the body; writes the pack folder pk/ for pack_cf.gd. The character's rig_<x>.py gives: SC (dump of the live body), W_(tok, V, name, att, put, NM), place(p, V, N), springs, join, whole, mat, old_mats"""
import numpy as np,json,os,shutil
from jk import *;import gio
class Rig:
    def __init__(s,dump,springs=()):
        s.SC=gio.Scene(dump);S=s.SC;s.NM=[b[0] for b in S.m[0]['binds']];s.BM=np.array([S.rest[n]@B for n,B in S.m[0]['binds']]);s.NEW=[];s.springs=list(springs)
        s.GL=dict(S.rest)
        for nm_,par,pts in s.springs:                       # name, parent, points at rest in drawing units; the last one is the tip
            pr=par
            for i,p in enumerate(pts):
                n_=f'{nm_}_'+('tip' if i==len(pts)-1 else str(i));g=np.eye(4);R=S.rest[par][:3,:3];g[:3,:3]=R/np.linalg.norm(R,axis=0);g[:3,3]=np.asarray(p,float)*K;s.GL[n_]=g;fl=lambda m:[float(q) for q in np.r_[m[:3,:3].T.ravel(),m[:3,3]]];s.NEW.append(dict(name=n_,parent=pr,rest=fl(np.linalg.inv(s.GL[pr])@g),bind=fl(np.linalg.inv(g))));s.NM.append(n_);pr=n_
        if s.NEW:s.BM=np.concatenate([s.BM,np.tile(np.eye(4),(len(s.NEW),1,1))])
        s.pair={}
        s.I=s.NM.index
    def swap(s,b):
        if b in s.pair:return s.pair[b]
        for a,c in(('_l','_r'),('_r','_l')):
            if b.endswith(a):return b[:-2]+c
        for a,c in(('.L','.R'),('.R','.L')):
            if a in b:return b.replace(a,c)
        if b.startswith('Acc_') and '_1_' in b:return b.replace('_1_','_2_',1)
        if b.startswith('Acc_') and '_2_' in b:return b.replace('_2_','_1_',1)
        return b
def pack(R,parts,out,W_,place,join={},whole=(),mat='Outfit',O='pk',glow=True):
    I=R.I;NM=R.NM;MI=[I(R.swap(b)) if R.swap(b) in NM else I(b) for b in NM];shutil.rmtree(O,ignore_errors=True);os.makedirs(O);acc={};order=[]
    def add(name,mt,V,N,uv,F,w,S=None,uv2=None):
        w=np.where(w<.012,0,w);o=np.argsort(-w,1)[:,:4];a=np.take_along_axis(w,o,1);a/=a.sum(1,keepdims=True);o=np.where(a>0,o,0);A=np.linalg.inv(np.einsum('vk,vkij->vij',a,R.BM[o]));V=np.einsum('vij,vj->vi',A,np.c_[V*K,np.ones(len(V))])[:,:3];n=np.einsum('vij,vj->vi',A[:,:3,:3],N);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        if name not in acc:acc[name]=[mt,[],{},0];order.append(name)
        g=acc[name];off=g[3];g[1].append((V,n,uv,uv2,F+off,o,a));g[3]+=len(V)
        for k,d in (S or {}).items():g[2].setdefault(k,[]).append((off,np.einsum('vij,vj->vi',A[:,:3,:3],d*K)))
    uvp={id(p):(vm,ix,uv) for p,vm,ix,uv in out}
    for p in parts:
        V,N,F,C,Bt=p.done();raw=getattr(p,'uv',None) is not None
        if raw:vm=np.arange(len(V));ix=F;uv=p.uv
        else:vm,ix,uv=uvp[id(p)]
        S=getattr(p,'S',None);att=getattr(p,'att',None);w=np.zeros((len(V),len(NM)))
        if getattr(p,'W',None) is not None:w[:,I('head')]=p.W[1][:,0];w[:,I('neck_01')]=p.W[1][:,1]
        else:
            toks={}
            for i,t in enumerate(Bt):toks.setdefault(json.dumps(t),[]).append(i)
            for t,i in toks.items():
                q=np.zeros((len(i),len(NM)))
                def put(b,x):q[:,I(b)]+=x
                tk=json.loads(t);W_(tk,V[i]*((np.sign(V[i][:,:1].mean()+1e-9),1,1) if getattr(p,'absx',False) else 1),p.name,att[i] if att is not None else None,put);s_=q.sum(1,keepdims=True);assert (s_>.97).all(),(p.name,tk,s_.min());w[i]=q/s_
        V,N=place(p,V,N);nm0=p.name;suf=''
        if nm0[-2:] in('_L','_R'):suf=nm0[-2:];nm0=nm0[:-2]
        name=join.get(nm0,nm0)
        for sg in((1,-1) if p.mirror else (1,)):
            nm=name if name[:2] in whole else name+(suf or ('_L' if sg>0 else '_R') if (p.mirror or suf) else '');ww=w if sg>0 else w[:,MI];add(nm,getattr(p,'mat',None) or mat,(V*(sg,1,1))[vm],(N*(sg,1,1))[vm],uv,ix if sg>0 else ix[:,::-1],ww[vm],{a:d[vm] for a,d in S.items()} if S else None,p.uv2[vm] if raw and p.uv2 is not None else None)
    J=dict(parts=[],mats={},drop=[],set={},bones=R.NEW);tot=0;order.sort()
    for i,n in enumerate(order):
        mt,L,S,m=acc[n];f='p%02d'%i;P,N,uv,uv2,F,o,a=[(np.concatenate([q[j] for q in L]) if L[0][j] is not None else None) for j in range(7)];F=F.astype(np.int32);ar=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1);F=F[ar>1e-9];assert np.isfinite(P).all() and np.isfinite(N).all(),n
        for q,e,t in((P,'.v','f4'),(N,'.n','f4'),(uv,'.uv','f4'),(o,'.b','i4'),(a,'.w','f4'),(F[:,::-1],'.i','i4')):np.ascontiguousarray(q).astype(t).tofile(f'{O}/{f}{e}')
        if uv2 is not None:uv2.astype('f4').tofile(f'{O}/{f}.uv2')
        for j,(k,r) in enumerate(S.items()):
            d=np.zeros((m,3))
            for off,q in r:d[off:off+len(q)]=q
            d.astype('f4').tofile(f'{O}/{f}.s%02d'%j)
        J['parts'].append(dict(f=f,name=n,mat=mt,shapes=list(S)));tot+=len(F);print('%s %d'%(n,len(F)),end=' | ')
    for a,b in(('outfit.png',mat),('mat_face.png','mat_face'),('mat_eyes.png','mat_eyes')):
        if not os.path.exists(a):continue
        shutil.copy(a,O);J['mats'][b]=dict(tex=os.path.abspath(O+'/'+a),rough=1.)
    if glow:shutil.copy('glow.png',O);J['mats'][mat]['glow']=os.path.abspath(O+'/glow.png')
    json.dump(J,open(O+'/pack.json','w'));print('\ntriangles',tot,'parts',len(order))
def hairw(put,ch,t,m=.55):
    """share of a three-bone chain along a lock"""
    K_=[0,.16,.36,.62,.86,1.];h=np.interp(t,K_,[1,1,1-m,1-m,1-m,1-m]);put('head',h);r=1-h;a=np.interp(t,K_,[0,0,0,1,1,1]);b=np.interp(t,K_,[0,0,0,0,1,1]);put(ch+'0',r*(1-a));put(ch+'1',r*a*(1-b));put(ch+'2',r*a*b)
