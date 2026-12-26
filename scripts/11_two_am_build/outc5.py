"""python outc5.py in.glb out.glb : Cyber Agent's new body, coat, armour and boots into her file; head, hair and hands stay; six soft bones added"""
import sys,cv2;sys.path.insert(1,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from coat5 import *
import coat5
from glb import G,GL
COL=dict(vi=(112,42,186),vs=(88,30,150),vd=(66,20,118),mg=(204,50,196),wh=(238,236,246),ws=(196,190,214),nk=(38,36,58),st=(44,46,66),ye=(250,222,40),pk=(240,50,120),sk=(246,212,194),sd=(222,166,150),ln=(60,30,86))
K=list(COL);PX=32;NX=4
uv={k:((i%NX+.5)/NX,(i//NX+.5)/NX) for i,k in enumerate(K)}
def palette():
    im=np.zeros((PX*NX,PX*NX,3),np.uint8)
    for i,k in enumerate(K):y,x=divmod(i,NX);im[y*PX:(y+1)*PX,x*PX:(x+1)*PX]=COL[k][::-1]
    cv2.imwrite('palette.png',im);return cv2.imencode('.png',im)[1].tobytes()
SOFT=[('Acc_Bust_%d_k100d50g0',(.066,-.055,1.384),(0,-.17,-.006),'spine_03'),('Acc_Seat_%d_k140d55g0',(.086,.035,1.040),(0,.15,-.006),'pelvis'),('Acc_Hip_%d_k112d74g0',(.075,.010,1.030),(.15,0,0),'pelvis')]
JB=[(n%s,(p[0]*(1 if s==1 else -1),)+p[1:],(d[0]*(1 if s==1 else -1),)+d[1:],b) for n,p,d,b in SOFT for s in(1,2)]
def jig(P):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];u=np.hypot((x-.066)/np.where(x>.066,.074,.066),(z-1.382)/np.where(z>1.382,.082,.066));b=.92*(1-ss(.42,1.,u))*ss(-.045,-.090,y)
    u=np.hypot((x-.086)/.072,(z-1.040)/np.where(z>1.04,.078,.088));s=.80*(1-ss(.30,1.,u))*ss(.018,.080,y);u=np.hypot(y/.075,(z-1.020)/.085);h=.55*(1-ss(.25,1.,u))*ss(.095,.150,x);h=h*(1-s)
    o=np.zeros((len(P),6));L=P[:,0]>0
    for i,q in((0,b),(2,s),(4,h)):o[L,i]=q[L];o[~L,i+1]=q[~L]
    return o
SWN=lambda b:b[:-2]+('_r' if b.endswith('_l') else '_l') if b.endswith(('_l','_r')) else b
def finish(p):
    V=np.array(p.V);W=np.array([w if len(w)==NT else np.r_[w,np.zeros(18)] for w in p.W]);F=p.F;C=p.C;N=getattr(p,'N0',None)
    if hasattr(p,'cutline'):
        V,A,F,sd,src=cut(V,F,np.c_[W,p.K,p.B],p.cutline(V));C=[C[i] for i in src];a,b=p.cutcol;C=[(a if s else b) if c==a else c for s,c in zip(sd,C)];W=A[:,:NT];p.K=list(A[:,NT]);p.B=list(A[:,NT+1])
    J=jig(V) if p.jig else np.zeros((len(V),6));W=W/W.sum(1,keepdims=True);return V,np.c_[W*(1-J.sum(1))[:,None],J],F,C,N
def mk(V,W,F,C,N,K_,B_,mirror):
    out=[];nm=BN+TR_+[j[0] for j in JB]
    for sg in((1,-1) if mirror else (1,)):
        v=V*(sg,1,1);f=F if sg>0 else [q[::-1] for q in F];n=vnorm(v,f) if N is None else N*(sg,1,1);w=W
        if sg<0:
            sw=lambda i,b:(nm.index(SWN(b)) if i<NB else NB+(i-NB+9)%18 if i<NT else NT+((i-NT)^1));w=W[:,[sw(i,b) for i,b in enumerate(nm)]]
        ix={};P=[];No=[];U=[];WW=[];T1=[];T=[]
        for q,c in zip(f,C):
            r=[]
            for i in q:
                if (i,c) not in ix:ix[i,c]=len(P);P.append(v[i]);No.append(n[i]);U.append(uv[c]);WW.append(w[i]);T1.append((K_[i]*np.clip(1-.32*n[i][2],.68,1.32),B_[i]))
                r.append(ix[i,c])
            pq=v[q]
            if len(q)==4 and np.linalg.norm(pq[0]-pq[2])>np.linalg.norm(pq[1]-pq[3]):pq=np.roll(pq,-1,0);r=r[1:]+r[:1]
            T+=[(r[0],r[i],r[i+1]) for i in range(1,len(r)-1) if np.linalg.norm(np.cross(pq[i]-pq[0],pq[i+1]-pq[0]))>2e-9]
        out.append((sg,np.array(P),np.array(No),np.array(U),np.array(WW),np.array(T1),np.array(T)))
    return out
def main(a,b):
    g=G(a);J=g.j;N_=J['nodes'];sk=J['skins'][0];I_=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);jn=[N_[i]['name'] for i in sk['joints']]
    rm=[i for i,x in enumerate(N_) if 'mesh' in x and ' | ' in x['name'] and x['name'].strip()[:2].isdigit() and int(x['name'].strip()[:2])>=5 or 'mesh' in x and x['name'].startswith('Shadow')]
    for i in rm:N_[i].pop('mesh');N_[i].pop('skin',None);N_[i].pop('weights',None);N_[i]['name']+=' (removed)'
    dead=set(rm)
    for q in J['animations']:
        ch=[c for c in q['channels'] if c['target'].get('node') not in dead];us=sorted({c['sampler'] for c in ch});mp={x:i for i,x in enumerate(us)};q['samplers']=[q['samplers'][i] for i in us]
        for c in ch:c['sampler']=mp[c['sampler']]
        q['channels']=ch
    # the soft bones: placed in the bind pose, hung on their parents
    inv=[m for m in I_]
    for n,p,d_,par in JB:
        M=np.linalg.inv(I_[jn.index(par)]);s=np.linalg.norm(M[:3,0]);h=GL(np.array(p));dr=GL(np.array(d_));y_=nz(dr);x_,z_,_=frame(y_);R=np.eye(4);R[:3,:3]=np.stack([np.cross(y_,z_),y_,z_],1)*s
        if np.linalg.det(R[:3,:3])<0:R[:3,0]*=-1
        R[:3,3]=h;L=np.linalg.inv(M)@R;q=RQ(L[:3,:3]/np.cbrt(np.linalg.det(L[:3,:3])));i0=len(N_);N_.append(dict(name=n+'_0',translation=L[:3,3].tolist(),rotation=q,children=[i0+1]));N_.append(dict(name=n+'_tip',translation=[0,float(np.linalg.norm(dr)/s),0]));N_[sk['joints'][jn.index(par)]].setdefault('children',[]).append(i0)
        T_=R.copy();T_[:3,3]=h+dr;sk['joints']+=[i0,i0+1];inv+=[np.linalg.inv(R),np.linalg.inv(T_)]
    sk['inverseBindMatrices']=g.add(np.array(inv).transpose(0,2,1).reshape(-1,16).astype(np.float32),'MAT4');jn=[N_[i]['name'] for i in sk['joints']]
    miss=[k for k in BN if k not in jn];print('body bones she lacks',miss);par_=dict((m,m.replace('_twist','')) for m in miss);cols=[jn.index(k) if k in jn else 0 for k in BN]+[jn.index(k) for k in TR_]+[jn.index(j[0]+'_0') for j in JB]
    png=palette();v=g.add(np.frombuffer(png,np.uint8).reshape(-1,1),'SCALAR');bv=J['accessors'].pop()['bufferView'];J['images'].append(dict(name='cyber_palette',mimeType='image/png',bufferView=bv));J['textures'].append(dict(source=len(J['images'])-1));tx=len(J['textures'])-1
    M=J['materials'];mi={}
    for nm in('Cyber suit and coat','Cyber foldline'):M.append(dict(name=nm,pbrMetallicRoughness=dict(baseColorTexture=dict(index=tx),metallicFactor=0.,roughnessFactor=1.)));mi[nm]=len(M)-1
    coat5.build();par=[i for i,x in enumerate(N_) if any(N_[c].get('skin')==0 for c in x.get('children',()))];tot=0;fc=0
    for p in PARTS:
        V,W,F,C,N=finish(p)
        used=[(BN[i],W[:,i].max()) for i in range(NB) if BN[i] in miss and W[:,i].max()>.01]
        if used:print(p.name,'uses missing',used)
        for sg,P,No,U,WW,T1,T in mk(V,W,F,C,N,p.K,p.B,p.mirror):
            nm=p.name+(('_L' if sg>0 else '_R') if p.mirror else '');o=np.argsort(-WW,1)[:,:4];w4=np.take_along_axis(WW,o,1);w4=np.where(w4<1e-3,0,w4);w4/=w4.sum(1,keepdims=True);j4=np.array(cols)[o];j4[w4==0]=0
            J['meshes'].append(dict(name=nm,primitives=[dict(attributes=dict(POSITION=g.add(GL(P).astype(np.float32),'VEC3',34962,mm=True),NORMAL=g.add(GL(No).astype(np.float32),'VEC3',34962),TEXCOORD_0=g.add(U.astype(np.float32),'VEC2',34962),TEXCOORD_1=g.add(T1.astype(np.float32),'VEC2',34962),JOINTS_0=g.add(j4.astype(np.uint16),'VEC4',34962),WEIGHTS_0=g.add(w4.astype(np.float32),'VEC4',34962)),indices=g.add(T.astype(np.uint32).reshape(-1,1),'SCALAR',34963),material=mi['Cyber foldline' if 'line' in p.name and p.name!='11 Hip trim' else 'Cyber suit and coat'])]));N_.append(dict(name=nm,mesh=len(J['meshes'])-1,skin=0));(N_[par[0]]['children'] if par else J['scenes'][0]['nodes']).append(len(N_)-1);tot+=len(T);fc+=len(F)
    g.save(b);q=G(b);print('new parts tris',tot,'faces',fc,'file tris',sum(q.j['accessors'][p['indices']]['count']//3 for m in q.j['meshes'] for p in m['primitives']),'bones',len(jn))
def RQ(m):
    from scipy.spatial.transform import Rotation;return Rotation.from_matrix(m).as_quat().tolist()
if __name__=='__main__':main(*sys.argv[1:3])
