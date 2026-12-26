"""rig_jef.py: Jef's own skeleton (same bones and same bone turns as the Male Frame, his own lengths), weights, pack folder pk/"""
import numpy as np,json,pickle,os,shutil,sys,cv2;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from jk import *;import body_jef as bj;from body_jef import T
from body import B as Body
BO=Body('male').J['bones'];NM=[b[0] for b in BO];PAR={b[0]:(NM[b[1]] if b[1]>=0 else None) for b in BO}
def M4(x):x=np.array(x);m=np.eye(4);m[:3,:3]=x[:9].reshape(3,3).T;m[:3,3]=x[9:];return m
RO={b[0]:M4(b[2]) for b in BO};px=lambda x,py,z:np.array((x,T(py),z),float)
D_={'pelvis':px(0,492,0),'spine_01':px(0,392,0),'spine_02':px(0,340,0),'spine_03':px(0,288,0),'neck_01':px(0,194,-4),'head':px(0,163,-4),'clavicle_l':px(9,200,-8),'upperarm_l':bj.SHO,'lowerarm_l':bj.ELB,'hand_l':bj.WRI,'thigh_l':px(59,494,6),'calf_l':px(80,637,2),'foot_l':bj.AN+[0,T(786),0]}
D_['ball_l']=D_['foot_l']*[1,0,1]+bj.FW*70+[0,T(843),0]
for f,q in bj.JT.items():
    for i in range(3):D_[f'{f}_0{i+1}_l']=q[i]
for k in list(D_):
    if k.endswith('_l'):D_[k[:-2]+'_r']=D_[k]*[-1,1,1]
D_['root']=np.zeros(3);D_={k:v*K for k,v in D_.items()};o0=lambda b:RO[b][:3,3]
def rmin(a,b):
    a,b=nz(a),nz(b);v=np.cross(a,b);c=a@b;x=np.array([(0,-v[2],v[1]),(v[2],0,-v[0]),(-v[1],v[0],0)]);return np.eye(3)+x+x@x/(1+c)
def two(a,b,c,d):
    f=lambda u,v:(lambda x,y:np.stack([x,y,np.cross(x,y)],1))(nz(u),nz(v-nz(u)*(v@nz(u))));return f(c,d)@f(a,b).T
SW={b:np.eye(3) for b in NM};HAND_={'l':(bj.HX,bj.HF),'r':(bj.HX*[-1,1,1],bj.HF)}
for s in 'lr':
    g=np.array((1. if s=='l' else -1.,1,1));u,l,h=f'upperarm_{s}',f'lowerarm_{s}',f'hand_{s}'
    SW[u]=rmin(o0(l)-o0(u),D_[l]-D_[u]);SW[l]=rmin(SW[u]@(o0(h)-o0(l)),D_[h]-D_[l])@SW[u];SW[h]=two(o0(f'middle_01_{s}')-o0(h),o0(f'index_01_{s}')-o0(f'pinky_01_{s}'),*HAND_[s])
    for f in bj.JT:
        p=SW[h]
        for i in range(1,4):
            b=f'{f}_0{i}_{s}';tip=bj.JT[f][i]*K*g;d0=(o0(f'{f}_0{i+1}_{s}')-o0(b)) if i<3 else (o0(b)-o0(f'{f}_02_{s}'));SW[b]=rmin(p@d0,tip-D_[b])@p;p=SW[b]
    t,c,f,a=f'thigh_{s}',f'calf_{s}',f'foot_{s}',f'ball_{s}';SW[t]=rmin(o0(c)-o0(t),D_[c]-D_[t]);SW[c]=rmin(SW[t]@(o0(f)-o0(c)),D_[f]-D_[c])@SW[t];flat=lambda v:v*[1,0,1];SW[f]=SW[a]=two(flat(o0(a)-o0(f)),np.array((0,1.,0)),bj.FW*g,np.array((0,1.,0)))
RP={'root':np.zeros(3)}
for b in NM[1:]:
    p=PAR[b];RP[b]=RP[p]+(SW[p].T@(D_[b]-D_[p]) if p!='root' else D_[b])
dy=D_['foot_l'][1]-RP['foot_l'][1];print('leg stands %.1f mm lower at rest'%(dy*1000));
for b in NM[1:]:RP[b]=RP[b]+[0,dy,0]
RN={b:np.block([[RO[b][:3,:3],RP[b][:,None]],[np.zeros((1,3)),np.ones((1,1))]]) for b in NM};MD={}
for b in NM:                                                # drawing pose of every bone times inverse rest
    r=RN[b];m=np.eye(4);m[:3,:3]=SW[b];m[:3,3]=D_[b]-SW[b]@RP[b]+([0,0,0] if b!='root' else [0,0,0]);MD[b]=m
MD['root']=np.eye(4)
def W_(tok,V,name):
    """rows of weights over NM"""
    n=len(V);w=np.zeros((n,len(NM)));I=NM.index;x,y,z=V.T;py=G0-y
    def put(b,q):w[:,I(b)]+=q
    if isinstance(tok,dict):
        for b,q in tok.items():put(b,q)
    elif tok=='torso':
        a=ss(462,420,py);b=ss(388,346,py);c=ss(340,304,py);put('pelvis',1-a);put('spine_01',a-a*b);put('spine_02',a*b*(1-c));put('spine_03',a*b*c)
    elif tok=='leg':
        inn=ss(60,10,x);a=ss(474+18*inn,512+38*inn,py);b=ss(616,658,py+np.clip(-z,-30,40)*.12);put('pelvis',1-a);put('thigh_l',a*(1-b));put('calf_l',a*b)
    elif tok=='foot':
        s=(V-bj.AN)@bj.FW;b=ss(50,86,s+(py-800)*.25);c=ss(786,766,py)*(s<45) if len(V)<80 else 0*s;put('foot_l',(1-b)*(1-c));put('ball_l',b*(1-c));put('calf_l',c)
    elif tok=='arm':
        t=(V-bj.SHO)@bj.UA[2];q=(V-bj.ELB)@bj.LA[2]
        a=ss(-10,16,t);b=ss(-20,20,q);put('clavicle_l',(1-a)*(1-b));put('upperarm_l',a*(1-b));put('lowerarm_l',b)
    elif tok=='neck':a=ss(222,200,py);put('spine_03',1-a);put('neck_01',a)
    else:put(tok,1.)
    s_=w.sum(1,keepdims=True);assert (s_>.98).all(),(name,tok,s_.min());return w/s_
MI=[NM.index(b[:-2]+'_r') if b.endswith('_l') else NM.index(b[:-2]+'_l') if b.endswith('_r') else i for i,b in enumerate(NM)]
WHOLE={'02','03','04','05','06','07','08','09','10','01'};JOIN={'01 Soul patch':'01 Moustache','02 Hair ends':'02 Hair','03 Ear light':'03 Ear pieces','03 Ear piece':'03 Ear pieces','03 Band light':'03 Head band','03 Glasses rim':'03 Glasses frame','06 Collar bone':'06 Sternum','07 Back pack':'07 Back','07 Back bolt':'07 Back','08 Strap light':'08 Strap','08 Neck ribs':'04 Suit','05 Hose':'04 Suit','05 Back plates':'05 Belly plates','05 Belly':'05 Belly plates','09 Belt gear':'09 Belt','09 Buckle':'09 Belt','09 Belt rear':'09 Belt','13 Knee light':'14 Shin','14 Shin vent':'14 Shin','12 Thigh panel':'12 Thigh plate','17 Sole hinge':'17 Sole','19 Bolt':'19 Shoulder','21 Elbow':'18 Arm suit','24 Hand plate':'24 Hand','25 Fingers':'24 Hand'}
def main():
    import tex,head_jef as hj;parts,out,_=tex.run();tex.facetex(parts);O='pk';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);acc={};order=[]
    def add(name,mat,V,N,uv,F,w,S=None,uv2=None):
        """V in drawing pixels, any side"""
        w=np.where(w<.012,0,w);o=np.argsort(-w,1)[:,:4];a=np.take_along_axis(w,o,1);a/=a.sum(1,keepdims=True);A=np.einsum('vk,vkij->vij',a,np.stack([MD[b] for b in NM])[o]);I=np.linalg.inv(A);P=np.einsum('vij,vj->vi',I,np.c_[V*K,np.ones(len(V))])[:,:3];n=np.einsum('vij,vj->vi',I[:,:3,:3],N);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);o=np.where(a>0,o,0)
        if name not in acc:acc[name]=[mat,[],{},0];order.append(name)
        g=acc[name];off=g[3];g[1].append((P,n,uv,uv2,F+off,o,a));g[3]+=len(V)
        for k,d in (S or {}).items():g[2].setdefault(k,[]).append((off,np.einsum('vij,vj->vi',I[:,:3,:3],d*K)))
    uvp={id(p):(vm,ix,uv) for p,vm,ix,uv in out};skb=None
    for p in parts:
        V,N,F,C,Bt=p.done();raw=getattr(p,'uv',None) is not None
        if raw:vm=np.arange(len(V));ix=F;uv=p.uv
        else:vm,ix,uv=uvp[id(p)]
        name=JOIN.get(p.name,p.name);S=getattr(p,'S',None)
        if getattr(p,'W',None) is not None:w=np.zeros((len(V),len(NM)));w[:,NM.index('head')]=p.W[1][:,0];w[:,NM.index('neck_01')]=p.W[1][:,1]
        else:
            w=np.zeros((len(V),len(NM)));toks={}
            for i,t in enumerate(Bt):toks.setdefault(json.dumps(t),[]).append(i)
            for t,i in toks.items():w[i]=W_(json.loads(t),V[i],p.name)
        for sg in((1,-1) if p.mirror else (1,)):
            nm=name if (name[:2] in WHOLE) else name+('_L' if sg>0 else '_R');ww=w if sg>0 else w[:,MI];add(nm,getattr(p,'mat',None) or 'Jef outfit',(V*(sg,1,1))[vm],(N*(sg,1,1))[vm],uv,ix if sg>0 else ix[:,::-1],ww[vm],{a:d[vm] for a,d in S.items()} if S else None,p.uv2[vm] if raw and p.uv2 is not None else None)
    J=dict(parts=[],mats={},bones=[dict(name=b,rest=[float(q) for q in np.r_[(np.linalg.inv(RN[PAR[b]]) @RN[b] if PAR[b] else RN[b])[:3,:3].T.ravel(),(np.linalg.inv(RN[PAR[b]])@RN[b] if PAR[b] else RN[b])[:3,3]]],bind=[float(q) for q in np.r_[np.linalg.inv(RN[b])[:3,:3].T.ravel(),np.linalg.inv(RN[b])[:3,3]]]) for b in NM],ident='jef')
    an=(RO['foot_l'][1,3],D_['foot_l'][1]);J['hips']=dict(ankle0=float(an[0]),ankle1=float(an[1]),k=float((RP['pelvis'][1]-an[1])/(RO['pelvis'][1,3]-an[0])),pelvis=float(RP['pelvis'][1]),scale=.7975);print('hips',J['hips'],{b:RP[b].round(3).tolist() for b in('pelvis','upperarm_l','hand_l','head','foot_l')})
    G_={b:MD[b]@RN[b] for b in NM};json.dump({b:[float(q) for q in (lambda m:np.r_[m[:3,:3].T.ravel(),m[:3,3]])(np.linalg.inv(G_[PAR[b]])@G_[b] if PAR[b] else G_[b])] for b in NM},open('work/redo/gd/pose_jefnew.json','w'))
    tot=0;order.sort()
    for i,n in enumerate(order):
        mat,L,S,m=acc[n];f='p%02d'%i;P,N,uv,uv2,F,o,a=[(np.concatenate([q[j] for q in L]) if L[0][j] is not None else None) for j in range(7)];F=F.astype(np.int32);ar=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1);F=F[ar>1e-9];x=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);assert np.isfinite(P).all() and np.isfinite(N).all(),n
        for q,e,t in((P,'.v','f4'),(N,'.n','f4'),(uv,'.uv','f4'),(o,'.b','i4'),(a,'.w','f4'),(F[:,::-1],'.i','i4')):np.ascontiguousarray(q).astype(t).tofile(f'{O}/{f}{e}')
        if uv2 is not None:uv2.astype('f4').tofile(f'{O}/{f}.uv2')
        for j,(k,r) in enumerate(S.items()):
            d=np.zeros((m,3))
            for off,q in r:d[off:off+len(q)]=q
            d.astype('f4').tofile(f'{O}/{f}.s%02d'%j)
        J['parts'].append(dict(f=f,name=n,mat=mat,shapes=list(S)));tot+=len(F);print('  %-20s %6d'%(n,len(F)))
    for a,b in(('outfit.png','Jef outfit'),('mat_face.png','mat_face'),('mat_eyes.png','mat_eyes'),('mat_lens.png','mat_lens')):shutil.copy(a,O);J['mats'][b]=dict(tex=os.path.abspath(O+'/'+a),rough=1.)
    J['mats']['mat_lens'].update(lens=.30);shutil.copy('glow.png',O);J['mats']['Jef outfit']['glow']=os.path.abspath(O+'/glow.png');json.dump(J,open(O+'/pack.json','w'));print('triangles',tot,'parts',len(order))
if __name__=='__main__':main()
