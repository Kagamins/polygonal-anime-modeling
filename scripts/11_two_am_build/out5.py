"""python out5.py in.glb out.glb : Silver's new body, armour and boots into her file. Skeleton, binds, clips, head, hair and hands stay as they are"""
import sys,cv2;sys.path.insert(1,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from silver5 import *
import silver5
from glb import G,GL,B2
SHIFT=.0033
COL=dict(wh=(243,241,250),ws=(206,200,224),r1=(208,24,40),bk=(58,57,67),sk=(246,212,190),m0=(214,215,224),m1=(172,173,185),m2=(126,126,140),md=(84,84,96),g0=(150,8,24),g1=(214,20,36),g2=(120,6,20),gl=(255,240,240),ln=(128,120,148),nk=(28,27,36),sd=(222,166,146))
K=list(COL);PX=32;NX=5
def palette():
    im=np.zeros((PX*NX,PX*NX,3),np.uint8)
    for i,k in enumerate(K):y,x=divmod(i,NX);im[y*PX:(y+1)*PX,x*PX:(x+1)*PX]=COL[k][::-1]
    return cv2.imencode('.png',im)[1].tobytes()
uv={k:((i%NX+.5)/NX,(i//NX+.5)/NX) for i,k in enumerate(K)}
JB=['Acc_Bust_1','Acc_Bust_2','Acc_Seat_1','Acc_Seat_2','Acc_Hip_1','Acc_Hip_2']
def jig(P):
    """share of each point on each jiggle bone"""
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];u=np.hypot((x-.068)/np.where(x>.068,.076,.068),(z-1.326)/np.where(z>1.326,.088,.070));b=.92*(1-ss(.42,1.,u))*ss(-.105,-.150,y)
    u=np.hypot((x-.088)/.074,(z-1.000)/np.where(z>1.0,.080,.088));s=.80*(1-ss(.30,1.,u))*ss(-.030,.035,y)
    u=np.hypot((y+.045)/.075,(z-.985)/.085);h=.55*(1-ss(.25,1.,u))*ss(.095,.165,x);h=h*(1-s)
    o=np.zeros((len(P),6));L=P[:,0]>0
    for i,q in((0,b),(2,s),(4,h)):o[L,i]=q[L];o[~L,i+1]=q[~L]
    return o
def body():
    x=np.abs(S[:,0]);y,z=S[:,1],S[:,2];M=np.c_[x,y,z];Q,ac,wr_=build.HIPLOOP
    from scipy.spatial import cKDTree
    def hip(P):M=np.c_[np.abs(P[:,0]),P[:,1:]];i=cKDTree(Q).query(M)[1];return ((M-Q[i])*ac[i]).sum(1)-wr_[i]*.5
    def ang(P):x=np.abs(P[:,0]);c=np.array([sm.body(min(max(v,.1),.925)) for v in P[:,2]]);return np.degrees(np.arctan2(x-(c[:,0]+c[:,1])/2,-(P[:,1]-(c[:,2]+c[:,3])/2)))
    thigh=lambda P:np.where(P[:,2]<1.02,np.array([v-(UP(a)+RD(a))/2 for v,a in zip(P[:,2],ang(P))]),.05)
    from scipy.spatial import cKDTree as KT
    Qs,Ns,Ss=silver5.STRAP;kt=KT(Qs)
    def side(P):M=np.c_[np.abs(P[:,0]),P[:,1:]];i=kt.query(M)[1];return ((M-Qs[i])*Ss[i]).sum(1)
    def chest(P):x=np.abs(P[:,0]);b=P[:,2]-np.array([zband(v) for v in x])+.013;return np.minimum.reduce([-side(P),1.429-P[:,2],b,-.045-P[:,1]])
    V,A,F=silver5.SK.V,WB,H
    for f in(hip,thigh,chest):V,A,F,sd,_=cut(V,F,A,f(V))
    c=np.array([V[f].mean(0) for f in F]);hp,tg,ch=hip(c),thigh(c),chest(c);skin=((hp<0)&(tg>0)&(c[:,2]<1.2))|(ch>0)
    # what lies under armour goes
    ax,yy,zz=np.abs(V[:,0]),V[:,1],V[:,2];tor=np.array([np.degrees(math.atan2(q[0],-(q[1]+.07))) for q in np.c_[ax,yy]]);lo=np.array([silver5.LOWf(a) for a in tor]);hi=np.array([silver5.HIf(a) for a in tor]);tr=(ax<.128)
    un=(zz>.228)&(zz<.545)|(ax>.396)|(zz>1.462)|(tr&(zz>lo+.010)&(zz<hi-np.where((tor>108)&(tor<150),.034,.012)))|((ax<.120)&(yy<-.10)&(zz>1.30)&(zz<np.array([zband(v) for v in ax])-.060))|((ax<.0145)&(yy<-.10)&(zz>1.28)&(zz<1.306))
    keep=[i for i,f in enumerate(F) if not un[f].all()];F=[F[i] for i in keep];skin=skin[keep]
    u=sorted({i for f in F for i in f});m={a:b for b,a in enumerate(u)}
    p=Part('10 • Suit and split saddle',False,jig=True);p.V=[V[i] for i in u];p.W=[A[i] for i in u];p.K=[1.]*len(u);p.B=[0.]*len(u);p.F=[[m[i] for i in f] for f in F];p.C=['sk' if s else 'bk' for s in skin];return p
def finish(p):
    V=np.array(p.V);W=np.array(p.W);F=p.F;C=p.C
    if hasattr(p,'cutline'):
        V,A,F,sd,src=cut(V,F,np.c_[W,p.K,p.B],p.cutline(V));C=[C[i] for i in src];C=['bk' if (not s and c=='wh') else c for s,c in zip(sd,C)];W=A[:,:NB];p.K=list(A[:,NB]);p.B=list(A[:,NB+1])
    J=jig(V) if p.jig else np.zeros((len(V),6));W=W/W.sum(1,keepdims=True);W=np.c_[W*(1-J.sum(1))[:,None],J];return V,W,F,C
def mk(g,V,W,F,C,K_,B_,jn,mats,mirror):
    """split by swatch, one shared normal per point"""
    out=[]
    for sg in((1,-1) if mirror else (1,)):
        v=V*(sg,1,1);f=F if sg>0 else [q[::-1] for q in F];n=vnorm(v,f);w=W
        if sg<0:
            sw=lambda b:b[:-2]+('_r' if b.endswith('_l') else '_l') if b.endswith(('_l','_r')) else b.replace('Left','Right') if 'Left' in b else b.replace('Right','Left') if 'Right' in b else b
            nm=BN+JB;o=[nm.index(sw(b)) if b in BN else nm.index({'1':b[:-1]+'2','2':b[:-1]+'1'}[b[-1]]) for b in nm];w=W[:,o]
        ix={};P=[];N=[];U=[];WW=[];T1=[];T=[]
        for q,c in zip(f,C):
            r=[]
            for i in q:
                if (i,c) not in ix:ix[i,c]=len(P);P.append(v[i]+(SHIFT,0,0));N.append(n[i]);U.append(uv[c]);WW.append(w[i]);T1.append((K_[i]*np.clip(1-.32*n[i][2],.68,1.32),B_[i]))
                r.append(ix[i,c])
            pq=v[q];best=0
            if len(q)==4:                                # the shorter diagonal
                best=0 if np.linalg.norm(pq[0]-pq[2])<=np.linalg.norm(pq[1]-pq[3]) else 1
            pq=np.roll(pq,-best,0);r=r[best:]+r[:best];T+=[(r[0],r[i],r[i+1]) for i in range(1,len(r)-1) if np.linalg.norm(np.cross(pq[i]-pq[0],pq[i+1]-pq[0]))>2e-9]
        out.append((sg,np.array(P),np.array(N),np.array(U),np.array(WW),np.array(T1),np.array(T)))
    return out
def main(a,b):
    g=G(a);J=g.j;N_=J['nodes'];jn=[N_[i]['name'] for i in J['skins'][0]['joints']];jx={k:i for i,k in enumerate(jn)};full={k:[q for q in jn if q.startswith(k+'_') and q.endswith('_0')][0] for k in JB};cols=[jx[q] for q in BN]+[jx[full[k]] for k in JB]
    rm=[i for i,x in enumerate(N_) if 'mesh' in x and (x['name'][:2].isdigit() and 10<=int(x['name'][:2])<=35 and ' • ' in x['name'])]
    for i in rm:N_[i].pop('mesh');N_[i].pop('skin',None);N_[i].pop('weights',None);N_[i]['name']+=' (removed)'
    dead=set(rm);nch=0
    for q in J['animations']:
        ch=[c for c in q['channels'] if c['target'].get('node') not in dead];nch+=len(q['channels'])-len(ch);us=sorted({c['sampler'] for c in ch});mp={x:i for i,x in enumerate(us)};q['samplers']=[q['samplers'][i] for i in us]
        for c in ch:c['sampler']=mp[c['sampler']]
        q['channels']=ch
    png=palette();v=g.add(np.frombuffer(png,np.uint8).reshape(-1,1),'SCALAR');bv=J['accessors'].pop()['bufferView'];J['images'].append(dict(name='silver_palette',mimeType='image/png',bufferView=bv));J['textures'].append(dict(source=len(J['images'])-1));tx=len(J['textures'])-1
    M=J['materials'];mi={}
    for nm in('Silver armour and suit','Silver metal','Silver foldline'):M.append(dict(name=nm,pbrMetallicRoughness=dict(baseColorTexture=dict(index=tx),metallicFactor=0.,roughnessFactor=1.)));mi[nm]=len(M)-1
    build();silver5.PARTS.insert(0,body()) if silver5.PARTS[-1].name!='10 • Suit and split saddle' else None
    par=[i for i,x in enumerate(N_) if any(N_[c].get('skin')==0 for c in x.get('children',()))];rep={};seen=set()
    for p in silver5.PARTS:
        if id(p) in seen:continue
        seen.add(id(p));V,W,F,C=finish(p);line=p.name.startswith('Panel lines');sets=[('Silver foldline',list(range(len(F))))] if line else [('Silver armour and suit',[i for i,c in enumerate(C) if c not in('m0','m1','m2')]),('Silver metal',[i for i,c in enumerate(C) if c in('m0','m1','m2')])]
        # one normal per point over all colours: made in mk from the whole part, so split by set afterwards
        res=mk(g,V,W,F,C,p.K,p.B,jn,mi,p.mirror)
        for sg,P,N,U,WW,T1,T in res:
            pr=[];nm=p.name+(('_l' if sg>0 else '_r') if p.mirror else '')
            met=np.array([np.allclose(U[t[0]],uv['m0']) or np.allclose(U[t[0]],uv['m1']) or np.allclose(U[t[0]],uv['m2']) for t in T]) if not line else np.zeros(len(T),bool)
            for mname,sel in(((('Silver foldline',~met),) if line else (('Silver armour and suit',~met),('Silver metal',met)))):
                if not sel.any():continue
                t=T[sel];us=np.unique(t);mp=np.full(len(P),-1);mp[us]=np.arange(len(us));o=np.argsort(-WW[us],1)[:,:4];w4=np.take_along_axis(WW[us],o,1);w4=np.where(w4<1e-3,0,w4);w4/=w4.sum(1,keepdims=True);j4=np.array(cols)[o];j4[w4==0]=0
                pr.append(dict(attributes=dict(POSITION=g.add(GL(P[us]).astype(np.float32),'VEC3',34962,mm=True),NORMAL=g.add(GL(N[us]).astype(np.float32),'VEC3',34962),TEXCOORD_0=g.add(U[us].astype(np.float32),'VEC2',34962),TEXCOORD_1=g.add(T1[us].astype(np.float32),'VEC2',34962),JOINTS_0=g.add(j4.astype(np.uint16),'VEC4',34962),WEIGHTS_0=g.add(w4.astype(np.float32),'VEC4',34962)),indices=g.add(mp[t].astype(np.uint32).reshape(-1,1),'SCALAR',34963),material=mi[mname]))
            J['meshes'].append(dict(name=nm,primitives=pr));N_.append(dict(name=nm,mesh=len(J['meshes'])-1,skin=0));(N_[par[0]]['children'] if par else J['scenes'][0]['nodes']).append(len(N_)-1);rep[nm]=len(T)
    g.save(b);print('removed',len(rm),'old parts,',nch,'shape tracks; new parts',len(rep),'tris',sum(rep.values()),'body',rep['10 • Suit and split saddle'])
    q=G(b);print('file tris',sum(q.j['accessors'][p['indices']]['count']//3 for m in q.j['meshes'] for p in m['primitives']))
if __name__=='__main__':main(*sys.argv[1:3])
