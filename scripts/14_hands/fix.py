# From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). Corrects a hand: straight palm, natural bone lengths, own little finger, closed fingers side by side. Edit the tables at the top for other rigs.
# Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
# fix.py ids... : new finger bones (rest), binds, and the same mesh carried onto them. Writes p/<id>/patch.json + raw arrays; apply.gd puts them into the scene.
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from meas import *
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
STD=Body('base_male');NM=('index','middle','ring','pinky')
KIT=dict(f=(.462,.470,.452,.418),len=((.213,.135,.125),(.233,.155,.140),(.213,.145,.135),(.168,.115,.112)),T=(.235,.160,.135))
LAT=(.147,.031,-.095,-.195)
SC=dict(f=(.468,.478,.453,.415),lat=(.158,.052,-.055,-.152),len=((.230,.130,.118),(.250,.147,.123),(.226,.150,.121),(.188,.116,.109)),T=(.246,.169,.147))
SHARED='crowd_kid crowd_mechanic crowd_medic crowd_office crowd_scientist crowd_tech crowd_teen crowd_waitress crowd_welder npc_scout police_m_cop roamer_shark roamer_wolf'.split()
CLAW='tripo_golden tripo_phoenix roamer_shark roamer_wolf'.split()
def rot(a,b):
    a,b=nz(a),nz(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def segd(p,a,b):
    d=b-a;t=np.clip((p-a)@d/(d@d),0,1);return np.linalg.norm(p-a-t[:,None]*d,axis=1)
JK=('tripo_joker_v2','tripo_corvus')
def fr3(d,a):d=nz(d);a=nz(a-d*(a@d));return np.stack([d,a,np.cross(d,a)],1)
KEEP='scarlet tripo_protag tripo_jokerina tripo_vicky tripo_leon'.split()
SLANT=dict(index=0,middle=2,ring=5,pinky=9)   # degrees each closed finger may lean toward the thumb
class Fix:
    def __init__(s,id):
        s.id=id;b=s.b=Body(id);s.ren={};s.new={};s.maps={};s.notes=[];s.V=[]
        for m in b.m:
            m['b']=m['b'].copy();m['w']=m['w'].copy()
        if id in JK:
            m0=b.m[0]
            for side in 'lr':   # modelled as a closed fist: start from that pose
                h='hand_'+side;Y=b.R[h]@m0['B'][m0['bn'].index(h)]
                for i,n in enumerate(m0['bn']):
                    if n in b.R and h in iter_par(b,n):b.R[n]=Y@np.linalg.inv(m0['B'][i])
        s.v0={__import__('builtins').id(m):b.rest(m) for m in b.m}
        for side in('l','r'):s.side(side)
    def little(s,side):
        b=s.b;S='.L' if side=='l' else '.R';pre=next(p for p in('pinky','small','Small') if p+'0'+S in b.R);chain=[f'{pre}{k}{S}' for k in range(3)];ring=[f'ring_0{k}_{side}' for k in(1,2,3)];cnt=0
        h='hand_'+side;Rh=b.R[h];Sh=np.linalg.inv(STD.R[h]);k0=np.linalg.norm(b.R[ring[0]][:3,3]-Rh[:3,3])/np.linalg.norm(STD.R[ring[0]][:3,3]-STD.R[h][:3,3])
        s.xo={}   # the little finger was drawn at the standard place; its spare bones were not
        for k,c in enumerate(chain):
            s.xo[c]=b.R[c].copy();M=Rh@(Sh@STD.R[f'pinky_0{k+1}_{side}']);M[:3,3]=Rh[:3,3]+Rh[:3,:3]@((Sh@STD.R[f'pinky_0{k+1}_{side}'])[:3,3]*k0);s.pend=getattr(s,'pend',{});s.pend[c]=M
        w0,f,l,_=frame(b,side);mid=((b.R[ring[0]][:3,3]+s.pend[chain[0]][:3,3])/2-w0)@l
        for m in b.m:
            v=b.rest(m);ring_ix=[m['bn'].index(x) for x in ring];pin_ix=[m['bn'].index(x) for x in chain];rw=b.dom(m,ring)
            if not(rw>.02).any():continue
            w=np.unique(np.round(m['v'],5),axis=0,return_inverse=True)[1].ravel();n=w.max()+1;I=w[m['i']];on=np.zeros(n,bool);on[w[rw>.5]]=True
            E=np.r_[I[:,[0,1]],I[:,[1,2]]];E=E[on[E].all(1)];_,lab=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)),False);lab=lab[w]
            lt=(v-w0)@l
            for c in np.unique(lab[rw>.02]):
                q=(lab==c)&(rw>.02);share=float(lt[q].mean()<mid)
                if share>.5:
                    for a,p in zip(ring_ix,pin_ix):m['b'][q[:,None]&(m['b']==a)]=p
                    cnt+=q.sum()
        s.keepX={c:b.R[c] for c in chain};b.R.update({c:s.pend[c] for c in chain})
        s.notes.append(f'{side} little finger points {cnt}');return chain
    def side(s,side):
        b=s.b;id=s.id;h=b.hands[side]['h'];F=[list(q[:3]) for q in b.hands[side]['F']];T=list(b.hands[side]['T'][:3])
        if id in SHARED:F.append(s.little(side))
        assert len(F)==4,id
        w,f,l,_=frame(b,side)
        if id in JK:   # the old knuckle row was turned: take the row the clips expect
            l2=b.R[h][:3,:3]@STD.R['hand_'+side][:3,:3].T@frame(STD,side)[2];l2=nz(l2-f*(l2@f));s.notes.append('row turned %.0f'%np.degrees(np.arccos(np.clip(l@l2,-1,1))));l=l2
        u=np.cross(f,l);u=u if side=='l' else -u
        UP=-1.
        W=np.stack([f,l,u]);O=lambda n:b.R[n][:3,3];old=np.array([W@(O(q[0])-w) for q in F])
        # length of the whole hand: middle fingertip along the forearm line
        tipof=lambda q:max([((s.v0[__import__('builtins').id(m)][b.dom(m,[q[2]])>.6]-O(q[2]))@nz(O(q[2])-O(q[1]))).max() for m in b.m if (b.dom(m,[q[2]])>.6).any()] or [np.linalg.norm(O(q[2])-O(q[1]))])
        tips=[tipof(q) for q in F];tT=tipof(T);L=(O(F[1][2])-w)@f+tips[1]*(nz(O(F[1][2])-O(F[1][1]))@f)
        keep=False;P=KIT;lat=old[:,1]/L;up=old[:,2]/L;g=(.95,.92,.90,.84)
        if id=='tripo_silver':P=SC;L=1.698*.1315;lat=np.array(SC['lat']);up=np.array((.004,-.014,-.010,.004));g=(1.,.97,.95,.92)
        if id in JK:L=.285;lat=np.array(LAT);up=np.array((-.004,-.014,-.008,-.002));g=(1.,.97,.94,.90)
        if id in('tripo_cyberagent',):g=(1.,1.,1.,1.)
        if id in('tripo_solia','new_purple_hunter'):g=(.97,.95,.92,.88)
        if id in KEEP:g=(1.,1.,1.,1.)
        s.L=L;newr=np.c_[np.array(P['f']),lat,up]*L
        if id in KEEP:newr=old.copy()
        wp=lambda c:w+W.T@c
        # palm map
        def fr(K):a=nz(K.mean(0));y=K[0]-K[-1];y=nz(y-a*(y@a));return np.stack([a,y,np.cross(a,y)])
        Ao,An=fr(old),fr(newr);ko=old@Ao.T;kn=newr@An.T;ys=ko[::-1,1];ip=lambda y,q:np.interp(y,ys,q[::-1])
        def palm(p):
            c=(p-w)@W.T;q=c@Ao.T;y=q[:,1];xk=ip(y,ko[:,0]);t=q[:,0]/xk;xn=ip(y,kn[:,0]);x2=np.where(t<1,np.where(t<0,q[:,0],t*xn),xn+q[:,0]-xk)
            sy=(kn[0,1]-kn[-1,1])/(ko[0,1]-ko[-1,1]);y2=ip(y,kn[:,1])+np.where(y>ys[-1],(y-ys[-1])*sy,0)+np.where(y<ys[0],(y-ys[0])*sy,0)
            tt=np.clip(t,0,1);z2=q[:,2]+(ip(y,kn[:,2])-ip(y,ko[:,2]))*tt;c2=np.c_[x2,y2,z2]@An;k=np.clip((t+.10)/.55,0,1);k=(k*k*(3-2*k))[:,None];k=np.ones_like(k) if id in JK else k;return w+(c+(c2-c)*k)@W
        s.maps[h]=palm;s.dbg=(ko,kn)
        for o in b.hands[side]['other']:
            if o in(F[-1][0],):continue
            sh=palm(O(o)[None])[0]-O(o)
            for n in b.names:
                if n==o or o in iter_par(b,n):s.maps[n]=(lambda p,sh=sh:p+sh);M=b.R[n].copy();M[:3,3]+=sh;s.new[n]=M
        cl=id in CLAW
        def chain(q,root,lens,tip,ref):
            Rn=[];RP=STD.R[h if h in STD.R else 'hand_'+side][:3,:3];Rh=b.R[h][:3,:3];no=[root]
            std=[f'{ref}_0{k}_{side}' for k in(1,2,3)]
            for k in range(3):
                Rn.append(Rh@RP.T@STD.R[std[k]][:3,:3] if resetrot else b.R[q[k]][:3,:3])
            SD=[STD.R[std[k]][:3,:3].T@nz(STD.R[std[k+1]][:3,3]-STD.R[std[k]][:3,3]) for k in(0,1)];SD.append(SD[1])
            od=[nz(O(q[1])-O(q[0])),nz(O(q[2])-O(q[1]))];od.append(nz(b.R[q[2]][:3,:3]@SD[2]) if not renamed else od[1])
            nd=[Rn[k]@SD[k] if resetrot else od[k] for k in range(3)]
            if id=='tripo_silver':
                P_=np.concatenate([s.v0[__import__('builtins').id(m)][b.dom(m,[q[2]])>.9] for m in b.m]);od[2]=nz(P_.mean(0)-O(q[2]))
            if id in JK:
                P0=STD.poses['idle_loop_fit@0'];pd=[P0[std[k]][:3,:3]@SD[k] for k in range(3)];ax=nz(np.cross(pd[0],pd[1]));axn=[Rn[k]@P0[std[k]][:3,:3].T@ax for k in range(3)]
                # joints read from the segments themselves; the old bone origins lie beside them
                C=[];A=[];H=[]
                for k in range(3):
                    P_=np.concatenate([s.v0[__import__('builtins').id(m)][b.dom(m,[q[k]])>.9] for m in b.m]);lo,hi=None,None;c=P_.mean(0)
                    for _ in range(3):
                        a_=np.linalg.svd(P_-c,full_matrices=False)[2][0];x=(P_-c)@a_;c=c+a_*(x.max()+x.min())/2;r=(P_-c)-np.outer((P_-c)@a_,a_);c=c+(r.max(0)+r.min(0))/2*0
                    C.append(c);A.append(a_);H.append(np.ptp((P_-c)@a_)/2)
                A[0]*=np.sign(A[0]@(C[1]-C[0]));A[1]*=np.sign(A[1]@(C[2]-C[1]) if abs(A[1]@(C[2]-C[1]))>.2*np.linalg.norm(C[2]-C[1]) else A[1]@(C[2]-C[0]))
                def meet(c1,a1,c2,a2):
                    M_=np.array([[1,-a1@a2],[a1@a2,-1]]);t=np.linalg.lstsq(M_,np.array([(c2-c1)@a1,(c2-c1)@a2]),rcond=None)[0];return (c1+a1*t[0]+c2+a2*t[1])/2
                j1=C[1]-A[1]*H[1]*.8;j2=C[1]+A[1]*H[1]*.8;j0=C[0]-A[0]*H[0]*.8
                if ref=='thumb':
                    P_=np.concatenate([s.v0[__import__('builtins').id(m)][b.dom(m,[q[0]])>.9] for m in b.m]);x=(P_-C[0])@nz(j1-j0);j0=P_[x<np.percentile(x,22)].mean(0)
                jo=[j0,j1,j2];od=[nz(j1-j0),nz(j2-j1),nz(C[2]-j2)];axo=nz(np.cross(od[0],od[1]));s.notes.append('gap %.0f'%(1000*np.linalg.norm(C[0]+A[0]*H[0]*.8-j1)))
                for k in range(3):b.R[q[k]][:3,3]=jo[k]
                tip=max(((s.v0[__import__('builtins').id(m)][b.dom(m,[q[2]])>.9]-O(q[2]))@od[2]).max() for m in b.m if (b.dom(m,[q[2]])>.9).any());s.notes.append('%.0f %.0f'%(np.degrees(np.arccos(od[0]@od[1])),np.degrees(np.arccos(od[1]@od[2]))))
            ol=[np.linalg.norm(O(q[1])-O(q[0])),np.linalg.norm(O(q[2])-O(q[1])),tip];nl=[*lens[:2],tip if cl else lens[2]]
            if id in KEEP:nl=list(ol)
            # lay the closed finger straight: the clips lean ring and little finger over their neighbours
            if ref!='thumb':
                own='idle_loop_fit@0' in b.poses and not renamed and id not in JK;PB=(b if own else STD).poses['idle_loop_fit@0'];nm=q if own else std;hh=h if own else 'hand_'+side
                G=[Rh@np.linalg.inv(PB[hh][:3,:3])@PB[x][:3,:3] for x in nm];d0=G[0]@(Rn[0].T@nd[0]);lean=np.degrees(np.arctan2(d0@l,-(d0@u)*UP));a_=np.radians(lean-SLANT[ref])
                K=np.array([[0,-f[2],f[1]],[f[2],0,-f[0]],[-f[1],f[0],0]]);qs=[np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K for t in(a_,-a_)];go=[abs(np.degrees(np.arctan2((x@d0)@l,-((x@d0)@u)*UP))-SLANT[ref]) for x in qs];Q=qs[int(np.argmin(go))]
                s.lean=getattr(s,'lean',[])+[round(float(lean))];Rn=[Rn[k]@(G[k].T@Q@G[k]).T for k in range(3)]
            for k in(0,1):no.append(no[-1]+nd[k]*nl[k])
            for k in range(3):
                # turn the mesh with the frame; if the bone keeps its rotation nothing turns
                o0=O(q[k]);d0=od[k];Rm=(fr3(nd[k],axn[k])@fr3(od[k],axo).T) if id in JK else rot(od[k],nd[k])
                def mp(p,o0=o0,d0=d0,Rm=Rm,n0=no[k],r=nl[k]/ol[k],g0=g[k],g1=g[k+1] if not(cl and k==2) else g[k],le=ol[k]):
                    e=p-o0;x=e@d0;gg=g0+(g1-g0)*np.clip(x/le,0,1);return n0+((np.outer(x*r,d0))+(e-np.outer(x,d0))*gg[:,None])@Rm.T
                s.maps[q[k]]=mp;M=np.eye(4);M[:3,:3]=Rn[k];M[:3,3]=no[k];s.new[q[k]]=M
        for i,q in enumerate(F):
            renamed=not q[0].startswith(NM[i]+'_0');resetrot=(renamed and id not in SHARED) or id in JK
            chain(q,wp(newr[i]),np.array(P['len'][i])*L,tips[i],NM[i])
            if renamed:
                for k in range(3):s.ren[q[k]]=f'{NM[i]}_0{k+1}_{side}'
        renamed=False;resetrot=id in JK;r=palm(O(T[0])[None])[0]
        if resetrot:r=wp(np.array((.150,.122,.037))*L)
        if id=='tripo_silver':r=wp(np.array((.130,.108,.045))*L)
        chain(T,r,np.array(P['T'])*L,tT,'thumb')
        # bones further out (tip bones) go along
        for q in F+[T]:
            for n in b.names:
                if n not in s.new and q[2] in iter_par(b,n):M=b.R[n].copy();M[:3,3]=s.maps[q[2]](O(n)[None])[0];s.new[n]=M;s.maps[n]=s.maps[q[2]]
    def run(s):
        b=s.b;out=f'{D}p/{s.id}/';os.makedirs(out,exist_ok=True);J={'rename':s.ren,'rest':{n:[*M[:3,0],*M[:3,1],*M[:3,2],*M[:3,3]] for n,M in s.new.items()},'surf':[],'bind':{}}
        for m in b.m:
            v0=s.v0[__import__('builtins').id(m)];Xo=np.array([b.R[n]@m['B'][i] for i,n in enumerate(m['bn'])]);Xn=Xo.copy()
            for i,n in enumerate(m['bn']):
                if n in getattr(s,'pend',{}):Xo[i]=Xo[m['bn'].index('ring_01_'+('l' if n[-1]=='L' else 'r'))]
            for i,n in enumerate(m['bn']):
                h='hand_'+('l' if n[-2:] in('_l','.L') else 'r')
                if n in s.new:Xn[i]=b.R[h]@m['B'][m['bn'].index(h)];J['bind'][n]=(np.linalg.inv(s.new[n])@Xn[i])
            used=[i for i,n in enumerate(m['bn']) if n in s.maps and (m['w'][m['b']==i]>0).any()]
            if not used:continue
            def T(p):
                o=np.zeros_like(p);tot=np.zeros(len(p))
                for i in used:
                    wt=(m['w']*(m['b']==i)).sum(1);q=wt>0
                    if q.any():o[q]+=wt[q,None]*s.maps[m['bn'][i]](p[q]);tot+=wt
                full=m['w'].sum(1);o+=(full-tot)[:,None]*p;return o/np.maximum(full,1e-9)[:,None]
            v1=T(v0);mv=np.linalg.norm(v1-v0,axis=1)
            if mv.max()<1e-6 and s.id not in SHARED:continue
            n0=np.fromfile(f'{D}{b.d}/{s.id}/{m["f"]}.n','f4').reshape(-1,3).astype(float);Bo=np.einsum('vk,vkij->vij',m['w'],Xo[m['b']]);Bn=np.einsum('vk,vkij->vij',m['w'],Xn[m['b']]);ns=np.einsum('vij,vj->vi',Bo[:,:3,:3],n0);ns/=np.linalg.norm(ns,axis=1,keepdims=True)+1e-12;e=2e-4
            J3=np.stack([(T(v0+e*np.eye(3)[k])-T(v0-e*np.eye(3)[k]))/(2*e) for k in range(3)],2);dt=np.linalg.det(J3);bad=(dt<.05)
            C=np.stack([np.cross(J3[:,:,1],J3[:,:,2]),np.cross(J3[:,:,2],J3[:,:,0]),np.cross(J3[:,:,0],J3[:,:,1])],2);n1=np.einsum('nij,nj->ni',C,ns);n1/=np.linalg.norm(n1,axis=1,keepdims=True)+1e-12;n1=np.where((mv<1e-7)[:,None]|bad[:,None],ns,n1)
            Xi=np.linalg.inv(Bn);vm=np.einsum('vij,vj->vi',Xi,np.c_[v1,np.ones(len(v1))])[:,:3];nm=np.einsum('vij,vj->vi',Xi[:,:3,:3],n1);nm/=np.linalg.norm(nm,axis=1,keepdims=True)+1e-12
            base=out+m['f'];vm.astype('f4').tofile(base+'.v');nm.astype('f4').tofile(base+'.n');m['b'].astype('i4').tofile(base+'.b');J['surf'].append({'name':m['name'],'surf':m['surf'],'f':m['f'],'nv':len(vm),'bones':s.id in SHARED,'bad':int(bad.sum())})
        J['bind']={n:[*M[:3,0],*M[:3,1],*M[:3,2],*M[:3,3]] for n,M in J['bind'].items()};json.dump(J,open(out+'patch.json','w'));print(s.id,'L %.0f'%(s.L*1000),'surfaces',len(J['surf']),'folded',sum(x['bad'] for x in J['surf']),s.ren and len(s.ren),getattr(s,'lean',''),s.notes[:4])
if __name__=='__main__':
    for id in sys.argv[1:]:Fix(id).run()
