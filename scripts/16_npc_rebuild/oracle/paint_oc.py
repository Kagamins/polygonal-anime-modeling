"""paint_oc.py: colours, constellations, metal light and the jewel of the oracle; the star veil and the lens of the monocle (mat_lens.png). Lines are typed in the pixels of the sheet and multiplied by Q"""
import math,numpy as np,cv2,os
import body_oc as bj
from body_oc import G0,T,Q,TE
from pal_oc import COL as C_
from tex import noise
COL={**C_,'nav':(27,34,60),'nv2':(16,17,38),'nvc':(31,34,50),'cha':(38,45,50),'ch2':(23,27,32),'tea':(48,84,108),'te2':(32,55,72),'teh':(84,140,158),'gold':(168,120,44),'gol2':(114,76,36),'goh':(232,198,92),'cya':(60,214,226),'gem':(40,96,214),'gem2':(110,206,240),'whi':(166,184,184),'wh2':(112,136,142),'red':(176,38,36),'rdd':(108,20,22),'hemc':(20,27,58),'ink':(14,14,24),'glw':(250,232,130)}
GLOW=('cya','goh','gem');GLOWK={'cya':.6,'goh':.30,'gem':.38};WEAR={}
NOAO=('10 Star veil','01 Monocle lens','25 Veil hem')
AOK=lambda n:.7 if n[:2] in('02','03','04','05','06') else .8
SCALE=lambda n:1.5 if n[:2] in('02','03','04','05','06') else 1.4 if n[:2] in('09','26','11','14') else 1.
def mix(col,m,c,k):k=np.asarray(k)[:,None];col[m]=col[m]*(1-k)+np.array(c,float)*k
def fx(name,P,N,K,col):
    x,y,z=P.T;k2=name[:2];arm=k2 in('15','17','27');up=N[:,1] if not arm else N[:,0];py=(G0-y)/Q;az=np.arctan2(N[:,0]*np.sign(x+1e-6),N[:,2]+1e-6);fl=np.sqrt(np.clip(1-up**2,0,1))
    for key,hi,lo,a,b_ in(('nav',(46,58,94),(17,18,40),.6,.30),('nv2',(28,32,70),(10,11,30),.5,.2),('nvc',(52,56,76),(20,24,54),.55,.2),('cha',(58,67,72),(21,25,30),.55,.3),('ch2',(38,44,50),(14,17,21),.5,.2),('tea',(98,156,174),(32,56,76),.7,.55),('te2',(60,94,112),(21,37,52),.5,.3),('gold',(232,192,96),(112,68,24),.72,.60),('gol2',(172,122,60),(76,48,20),.55,.3),('whi',(206,220,218),(110,138,146),.65,.3),('wh2',(140,162,166),(80,104,112),.5,.2),('red',(222,92,84),(110,16,20),.6,.4)):
        m=K==key
        if m.any():q=np.clip(up[m]*1.05+.04,-1,1);b=np.exp(-((np.abs(az[m])-.46)/.15)**2)*fl[m];mix(col,m,lo,np.clip(-q,0,1)*.72*a/.55+np.clip((np.abs(az[m])-1.25)/.9,0,1)*fl[m]*.30);mix(col,m,hi,np.maximum(np.clip(q,0,1)**1.4*a,b*b_*(0 if arm else 1)))
    if k2=='09':   # a small night sky in the jewel
        m=(K=='gem');p=P[m]/Q;n1=noise(P[m],14.,3)*.6+noise(P[m],6.,5)*.4;r=np.hypot(p[:,0],(G0-P[m][:,1])/Q-262);mix(col,m,(24,34,150),np.clip((n1-.42)/.2,0,1)*.8);mix(col,m,(48,140,232),np.clip((.50-n1)/.16,0,1)*.75);mix(col,m,(20,26,110),np.clip((r-13)/8,0,1)*.6)
        for cx,cy,rr,k in((-7.4,252.6,4.6,.95),(7.6,271.6,3.6,.8),(-1,266,7,.35)):d=np.hypot(p[:,0]-cx,(G0-P[m][:,1])/Q-cy);mix(col,m,(196,244,255),np.clip(1-d/rr,0,1)**.7*k)
        s=noise(P[m],1.5,9);mix(col,m,(210,240,255),np.clip((s-.80)/.06,0,1)*.7)
    if k2=='19':m=np.ones(len(x),bool);g=np.clip((py-196)/58,0,1);mix(col,m,(246,214,116),np.clip(1-g*2.4,0,1)*.55);mix(col,m,(126,74,26),np.clip((g-.55)/.4,0,1)*.65)
    if k2=='04':m=(K=='goh');g=np.clip((py[m]-92)/50,0,1);mix(col,m,(214,150,50),np.clip((g-.55)/.45,0,1)*.45);mix(col,m,(255,240,170),np.clip(1-abs(g-.32)/.2,0,1)*.5)
    if k2=='12':m=(K=='ch2');mix(col,m,(48,56,62),np.clip((262-py[m])/22,0,1)*.4)
    return col
def lines():
    L=[];ad=lambda n,v,k,p,w,c,*r:L.append((n,v,k,[(x*Q,y*Q) for x,y in p],w,c,*r))
    def both(n,v,k,p,w,c,*r):ad(n,v,k,p,w,c,*r);ad(n,v,k,[(-x,y) for x,y in p],w,c,*r)
    def st(n,v,x,y,r,f=ad):
        P=[]
        for i in range(8):g=i*math.pi/4;a=r if i%2==0 else r*.52;P.append((x+1.25*a*math.sin(g),y-1.25*a*math.cos(g)))
        f(n,v,'poly',P,0,'cya')
    W=2.5
    c='08 Plate'
    for p in([(44,226),(37.6,237)],[(23,237),(37.6,237),(48,253),(32,262),(48.4,290)]):both(c,'F','line',p,W,'cya')
    for x,y,r in((44,226,3.6),(23,237,3.2),(48,253,3.4),(32,262,3.2),(48.4,290,3.8)):st(c,'F',x,y,r,both)
    both(c,'F','line',[(56,214),(60.6,240),(61,266),(58,288),(46,306)],.8,'nv2');both(c,'B','line',[(24,214),(30,250),(28,300)],.8,'nv2');ad(c,'B','line',[(-34,294),(-14,298),(14,298),(34,294)],.8,'nv2')
    s='22 Shin'
    for p in([(87,556),(97,590),(107,625)],[(25,562),(66,586.6),(47,644)]):ad(s,'F','line',p,W,'cya')
    for x,y,r in((66,586.6,4.6),(47,644,4.2)):st(s,'F',x,y,r)
    ad(s,'S','line',[(-44,556),(5,571),(30,602),(-15,645)],W,'cya')
    for x,y,r in((5,571,4.6),(30,602,4.8),(-15,645,4.8)):st(s,'S',x,y,r)
    ad(s,'B','line',[(80,540),(86,600),(80,654)],.9,'nv2')
    b='23 Boot';ad(b,'F','line',[(116,656),(131,681),(143,704)],W,'cya');st(b,'F',131,681,4.2)
    ad(b,'S','line',[(29,696),(54,707.6),(67,686)],W,'cya')
    for x,y,r in((29,696,3.2),(54,707.6,4.2),(67,686,3.8)):st(b,'S',x,y,r)
    g='17 Bracer';e=lambda P:[(z,TE+t) for z,t in P]
    for p in([(-25,-3),(-15,38),(4,101)],[(-15,38),(-22,47),(-25,82)],[(-15,38),(-4,39.6),(17,64)]):ad(g,'S','line',e(p),W,'cya')
    for x,y,r in((-15,38,4.4),(4,101,4.6),(-25,82,3.8),(17,64,4.2)):st(g,'S',x,TE+y,r)
    t='07 Underlayer';ad(t,'F','line',[(0,300),(0,350)],.7,'ch2');k='20 Leg';ad(k,'F','line',[(24,424),(40,450),(46,496)],.8,'ch2');ad(k,'S','line',[(6,420),(4,460),(2,500)],.8,'ch2');ad('14 Hip suit','F','line',[(0,384),(0,414)],.8,'ch2')
    ad('02 Shell','S','line',[(-52,140),(-30,152),(-30,176),(-38,184)],.8,'ink');ad('02 Shell','I','line',[(-52,140),(-30,152),(-30,176),(-38,184)],.8,'ink')
    return L
def lens(out='mat_lens.png',S=1024):
    """left half: the veil, a clear night sky from dark navy at the belt to blue at the hem, full of stars; lower right: the lens of the monocle (BGRA)"""
    a=np.zeros((S,S,4),np.float32);h,w=S,S//2;v,u=np.mgrid[0:h,0:w].astype(np.float32);v/=h;u/=w;stops=np.array([0,.22,.5,.8,1.]);C=np.array([(18,24,62),(20,34,88),(26,62,140),(40,100,186),(70,132,204)],float)
    rgb=np.stack([np.interp(v,stops,C[:,k]) for k in range(3)],2);P=np.stack([u.ravel()*170,v.ravel()*300,np.zeros(h*w)],1);n=(noise(P,46.,1)*.55+noise(P,20.,2)*.3+noise(P,9.,3)*.15).reshape(h,w)
    neb=np.clip((n-.5)/.18,0,1)*np.exp(-((v-.50)/.24)**2);rgb=rgb*(1-neb[...,None]*.55)+np.array((60,150,226.))*neb[...,None]*.55;dk=np.clip((.44-n)/.14,0,1);rgb*=(1-.28*dk)[...,None];fold=.5+.5*np.sin(u*24+.6+v*1.2);rgb*=(.84+.24*fold)[...,None];al=np.interp(v,[0,.2,1],[238,222,196])-14*fold
    im=rgb.copy();rn=np.random.RandomState(7);st=np.zeros((h,w),np.float32)
    for _ in range(760):
        x,y=rn.rand()*w,h*(rn.beta(1.6,1.7));b=rn.rand()**2.2;cv2.circle(st,(int(x*8),int(y*8)),int((1.+2.2*b)*8*.62),float(.45+.55*b),-1,cv2.LINE_AA,3)
    for _ in range(26):
        x,y=int(rn.rand()*w),int(h*(.06+.9*rn.rand()));r=int(8+rn.rand()*12)
        for dx,dy in((1,0),(0,1)):
            for s in(1,-1):
                for k in range(r):cv2.circle(st,(x+dx*s*k,y+dy*s*k),0 if k>r*.45 else 1,float(max(0,1-k/r)),-1)
        cv2.circle(st,(x,y),3,1.,-1,cv2.LINE_AA)
    gl=cv2.GaussianBlur(st,(0,0),5.)*1.3;s_=np.clip(st+gl*.6,0,1)[...,None];im=im*(1-s_)+np.array((222,244,255.))*s_;e=np.clip((u-.955)/.02,0,1)+np.clip((.012-u)/.006,0,1)*(v>.3);im=im*(1-e[...,None]*.7)+np.array((86,132,196.))*e[...,None]*.7
    a[:,:w,:3]=im[...,::-1];a[:,:w,3]=np.clip(np.maximum(al,s_[...,0]*250),0,255);g=np.zeros((S,S-w,4),np.float32);g[...,:3]=(246,226,186);g[...,3]=84;y,x=np.mgrid[0:S,0:S-w];d=np.abs((x+ (y%(S//2)))*1.-430);g[...,3]+=np.where(d<34,110,np.where(np.abs(d-62)<9,90,0));g[...,:3]=np.where((d<34)[...,None],(255,250,238),g[...,:3]);a[:,w:]=g
    cv2.imwrite(out,np.clip(a,0,255).astype(np.uint8))
if __name__=='__main__':lens()
