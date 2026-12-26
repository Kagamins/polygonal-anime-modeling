# polygonal-anime-modeling / scripts/10_full_character_leon/tones.py
# Origin: Leon C-E, 22-23 Dec 2026. Reads base, shade, shine and thin lines out of the front, side and back drawing (rf.png, rs.png, rb.png) as smooth masks, looked up by place. Needs those three crops of the turnaround beside it.
# Paths under work/leon are from the build machine: change them.
"""read the three tones and the thin lines of the hair out of the three drawings, as smooth masks that can be looked up by place"""
import cv2,numpy as np
from scipy import ndimage as nd
def load(n,cut=()):
    im=cv2.imread(n+'.png');b=cv2.bilateralFilter(im,7,28,5);h=cv2.cvtColor(b,cv2.COLOR_BGR2HSV).astype(int);H,S,V=h[...,0],h[...,1],h[...,2]
    hair=(H>98)&(H<117)&(S>120)&(V>118)
    for x0,y0,x1,y1 in cut:hair[y0:y1,x0:x1]=False
    lab,k=nd.label(hair);sz=np.bincount(lab.ravel());hair&=sz[lab]>60
    ink=(V<112)&~hair;body=~hair&~ink
    near=cv2.dilate(body.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))>0
    line=ink&~near&(cv2.boxFilter(hair.astype(np.float32),-1,(31,31))>.35)
    l3,_=nd.label(line);sz=np.bincount(l3.ravel());line&=sz[l3]>260
    idx=nd.distance_transform_edt(~hair,return_distances=False,return_indices=True)
    lig=(V>=207)&hair;dk=(V<178)&hair
    l2,_=nd.label(lig);sz=np.bincount(l2.ravel());lig&=sz[l2]>40
    lig=lig[idx[0],idx[1]];dk=dk[idx[0],idx[1]]
    f=lambda m,s:cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
    return f(lig,1.6),f(dk,2.6),f(line,1.1)
def look(M,u,v):
    return [cv2.remap(m,u.astype(np.float32).reshape(-1,1)[:30000*((len(u)+29999)//30000)],v.astype(np.float32).reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).ravel() if len(u)<30000 else np.concatenate([cv2.remap(m,u[i:i+30000].astype(np.float32).reshape(-1,1),v[i:i+30000].astype(np.float32).reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).ravel() for i in range(0,len(u),30000)]) for m in M]
FR=load('rf',[(645,420,760,480),(815,420,932,480),(0,695,1568,1720)]);BK=load('rb');SD=load('rs',[(190,440,305,540)]);SD[2][1150:]=0
def tone(P,N,front):
    """(light, dark, line) at places P with normals N; front: parts of the front sheet"""
    x,y,z=P.T;ax=np.abs(x)
    us=500+y/.00048
    if front:q=np.clip((1.735-z)/.045,0,1);us=us*(1-q)+(320+np.clip((us-242)/154,0,1)*78)*q      # the side lock is wider here than drawn: read it across its drawn width
    s=look(SD,us,(1.914-z)/.00048)
    a=look(FR,2*(x/.0010307+392),2*(1846-z/.0010307)) if front else look(BK,(972-x/.000499)*1.0394,(1.914-z)/.000499*1.0394)
    c=(-N[:,1] if front else N[:,1]);w=np.clip((c-.62*np.abs(N[:,0]))/.30+.5,0,1)
    o=[p*w+q*(1-w) for p,q in zip(a,s)];o[1]=o[1]*(1-np.clip((N[:,2]-.72)/.18,0,1)*(z>1.82));return o     # nobody drew the top of the head: keep it plain
if __name__=='__main__':
    for n,M in(('f',FR),('b',BK),('s',SD)):
        o=np.zeros(M[0].shape+(3,),np.float32)+(196,141,73);o[M[1]>.5]=(158,92,46);o[M[0]>.5]=(235,190,130);o[M[2]>.4]=(60,30,15);cv2.imwrite('tn_%s.png'%n,o)
