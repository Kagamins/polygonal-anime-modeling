# From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). Coloured hand pictures from the back, palm, side and front, at rest and in clips. python3 sheet.py out.png d ids...
# Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
import sys,subprocess,cv2;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from hl import *
def draw(T,W,H,ss=2):
    T=T.astype('f4').copy();T[:,:9]*=ss;f=f'/tmp/w{os.getpid()}';open(f+'.bin','wb').write(np.array((W*ss,H*ss,len(T)),'i4').tobytes()+T.tobytes());subprocess.check_call(['work/ins/wires',f+'.bin',f+'.rgb','-9']);im=np.fromfile(f+'.rgb','u1').reshape(H*ss,W*ss,3);return cv2.resize(im[...,::-1],(W,H),interpolation=cv2.INTER_AREA)
def view(tris,cols,c,r,u,d,span,W,H):
    k=W/span;q=tris-c;s=np.stack([W/2+q@r*k,H/2-q@u*k,q@d*k],2);n=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;L=nz(.35*r+.6*u+.7*d);sh=.42+.58*np.abs(n@L);return draw(np.c_[s.reshape(-1,9),cols*sh[:,None]],W,H)
CC=[(250,150,140),(245,215,130),(150,220,160),(140,190,250)];TC=(215,165,240)
def frame(b,s):
    h=b.hands[s];w=b.R[h['h']][:3,3];f=nz(w-b.R[h['e']][:3,3]);F=h['F']
    if len(F)>1:l=b.R[F[0][0]][:3,3]-b.R[F[-1][0]][:3,3]
    elif h['T']:l=b.R[h['T'][1]][:3,3]-w
    else:l=np.array((0,0,1.))
    l=nz(l-f*(l@f));u=np.cross(f,l);u=u if s=='l' else -u   # back of the hand: decided below
    return w,f,l,u
def back(b,s):   # which side is the back: fingers curl to the palm
    h=b.hands[s];w,f,l,u=frame(b,s)
    if not h['F']:return u if u[1]>0 else -u
    for c in('punch_cross_fit@1','sword_heavy_combo_fit@1','attack@1'):
        if c in b.poses:
            P=b.poses[c];H=np.linalg.inv(P[h['h']]);t=0
            for q in h['F']:
                a=b.R[h['h']]@H@P[q[2]];t+=(a[:3,3]-b.R[q[2]][:3,3])@u
            return u if t<0 else -u
    return u if u[1]>0 else -u
def hand(b,s,F,W=230,H=170,mode='top',span=.4):
    hd=b.hands[s];h=hd['h'];w0,f0,l0,_=frame(b,s);u0=back(b,s);M=F[h][:3,:3]@np.linalg.inv(b.R[h][:3,:3]);w=F[h][:3,3];f,l,u=[nz(M@x) for x in(f0,l0,u0)];T=[];C=[]
    for m in b.m:
        p=b.skin(m,F);col=np.full((len(p),3),205.)
        for k,q in enumerate(hd['F']):col=np.where((b.dom(m,q)>.5)[:,None],CC[k],col)
        if hd['T']:col=np.where((b.dom(m,hd['T'])>.5)[:,None],TC,col)
        T.append(p[m['i']]);C.append(col[m['i']].mean(1))
    T=np.concatenate(T);C=np.concatenate(C);c=w+f*span*.27;k=np.linalg.norm(T.mean(1)-c,axis=1)<span*.75;T=T[k];C=C[k]
    d,uu={'top':(u,l),'side':(l,u),'palm':(-u,l),'tip':(f,u)}[mode];r=np.cross(uu,d);return view(T,C,c,r,uu,d,span,W,H)
def spanof(b,s='l'):
    hd=b.hands[s];w=b.R[hd['h']][:3,3]
    if hd['F']:return max(.24,np.linalg.norm(b.R[hd['F'][min(1,len(hd['F'])-1)][0]][:3,3]-w)*3.1)
    return .4
def row(id,d='d',W=210,H=160,s='l',sp=None,b=None):
    b=b or Body(id,d);sp=sp or spanof(b,s);P=b.poses;A=lambda *L:next((c for c in L if c in P),None);p1=A('punch_cross_fit@1','attack@1');p2=A('sword_heavy_combo_fit@1','hurt@1')
    ims=[hand(b,s,b.R,W,H,'top',sp),hand(b,s,b.R,W,H,'side',sp)]+[hand(b,s,P[c],W,H,m,sp) for c,m in((p1,'top'),(p1,'side'),(p2,'palm')) if c]
    while len(ims)<5:ims.append(np.full_like(ims[0],246))
    im=np.hstack(ims);cv2.putText(im,f'{id} {d} {sp*1000:.0f}',(6,16),0,.48,(20,20,20),1,cv2.LINE_AA);im[-1]=180;im[:,-2:]=120;return im
def sheet(o,R,n=2):R=R+[np.full_like(R[0],246)]*(-len(R)%n);cv2.imwrite(o,np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]))
if __name__=='__main__':
    o,d=sys.argv[1:3];sheet(o,[row(i,d) for i in sys.argv[3:]])
