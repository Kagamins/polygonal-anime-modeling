"""paint_ik.py: colours, hair shine, seams, folds and metal light of the innkeeper; the glowing name card (mat_lens.png)"""
import math,numpy as np,cv2,os
import body_ik as bj
from body_ik import G0,T
from pal_ik import COL as C_
from tex import noise
def skin_():
    a=cv2.imread('mat_face.png') if os.path.exists('mat_face.png') else None
    return tuple(int(v) for v in np.median(a[450:560,440:580].reshape(-1,3),axis=0)[::-1]) if a is not None else (226,184,160)
SK_=skin_()
COL={**C_,'blu':(35,48,94),'bl2':(21,26,62),'bl3':(58,100,176),'sk':(30,37,62),'sk2':(18,20,40),'whi':(176,184,200),'wh2':(128,138,172),'gold':(214,160,60),'gol2':(150,104,46),'red':(150,36,56),'re2':(94,16,38),'gun':(60,70,82),'gu2':(38,45,56),'leg':(128,144,158),'le2':(82,96,112),'cya':(86,214,220),'tea':(44,150,156),'cup':(116,152,166),'hair':(80,51,41),'hrd':(50,31,28),'hsh':(150,96,62),'hln':(48,26,22),'ink':(16,16,28),'shw':(140,148,184),'skn':SK_,'skd':tuple(int(v*k) for v,k in zip(SK_,(.86,.74,.72)))}
GLOW=('cya',);GLOWK={'cya':.55};WEAR={};HAIR=dict(key='hair',shine=(138,86,56),whorl=0.,whorlz=-20.,band=(116,130))
NOAO=('16 Credential',)
HD=('02','03','04','05','06','07','08')
AOK=lambda n:.7 if n[:2] in HD else .42 if n[:2] in('10','20') else .85
SCALE=lambda n:1.6 if n[:2] in HD else 1.35 if n[:2] in('09','10','11','12','13','14','15','21') else 1.
def mix(col,m,c,k):k=np.asarray(k)[:,None];col[m]=col[m]*(1-k)+np.array(c,float)*k
def fx(name,P,N,K,col):
    x,y,z=P.T;k2=name[:2];arm=k2 in('20','22','23','24');up=N[:,1] if not arm else N[:,0];py=G0-y;az=np.arctan2(N[:,0]*np.sign(x+1e-6),N[:,2]+1e-6);fl=np.sqrt(np.clip(1-up**2,0,1))
    for key,hi,lo,a,b_ in(('blu',(52,74,130),(20,26,60),.6,.30),('bl2',(38,50,112),(12,16,48),.5,.2),('sk',(44,54,86),(18,20,42),.5,.22),('sk2',(26,32,68),(10,12,32),.5,.2),('whi',(200,206,216),(130,140,176),.6,.25),('gold',(246,206,110),(146,98,40),.62,.5),('gol2',(184,136,64),(98,62,28),.5,.3),('red',(186,58,76),(92,16,38),.6,.35),('re2',(118,26,48),(66,10,28),.5,.2),('gun',(92,104,118),(36,42,54),.55,.4),('gu2',(60,70,84),(24,28,38),.5,.25),('leg',(182,198,208),(78,92,112),.65,.55),('le2',(122,138,154),(50,60,76),.55,.4),('cup',(164,200,210),(70,96,114),.6,.45),('tea',(80,196,198),(24,98,106),.5,.3)):
        m=K==key
        if m.any():q=np.clip(up[m]*1.05+.04,-1,1);b=np.exp(-((np.abs(az[m])-.46)/.15)**2)*fl[m];mix(col,m,lo,np.clip(-q,0,1)*.72*a/.55+np.clip((np.abs(az[m])-1.25)/.9,0,1)*fl[m]*.30);mix(col,m,hi,np.maximum(np.clip(q,0,1)**1.4*a,b*b_*(0 if arm else 1)))
    if k2=='10':   # the hard shade under the bust, as drawn
        m=(K=='whi')
        if m.any():e=322+4*np.cos(x[m]/16);g=np.clip((py[m]-e)/2.2,0,1)*np.clip((358+5*np.cos(x[m]/30.)-py[m])/2.2,0,1);mix(col,m,(134,146,182),g*.62)
        m=(K=='blu');g=np.clip((py[m]-326)/12,0,1)*np.clip((372-py[m])/14,0,1);mix(col,m,(22,30,82),g*.35)
    if k2=='18':
        m=(K=='sk');g=np.clip((py[m]-440)/150,0,1);mix(col,m,(18,20,42),np.clip(1-g*3,0,1)*.55);mix(col,m,(40,50,80),np.clip((g-.6)/.4,0,1)*.35);m=(K=='gold');g=np.clip((py[m]-480)/60,0,1);mix(col,m,(140,88,34),(1-g)*.7)
    if k2=='31':   # light down the shin
        m=(K=='blu')&(N[:,2]>.35);ax=np.abs(x[m]);c=46.;h=np.clip((py[m]-842)/52,0,1);g=np.clip(1-np.abs(ax-c)/(1.+7.*h),0,1)**.5*(py[m]>842);mix(col,m,(66,112,190),g*.85)
    if k2=='27':m=(K=='leg');mix(col,m,(80,94,114),np.clip((592+6*np.cos((np.abs(x[m])-46)/16)-py[m])/3,0,1)*.55)
    if k2 in('26','27'):
        m=(K=='leg');e=np.abs(az[m]);mix(col,m,(78,92,112),np.clip((e-.80)/.22,0,1)*np.clip((1.75-e)/.2,0,1)*.6);mix(col,m,(204,216,224),np.exp(-((az[m]-.30)/.07)**2)*fl[m]*.55)
    m=(K=='hair')
    if m.any():mix(col,m,(56,30,26),np.clip((py[m]-150)/50,0,1)*.45+np.clip(-N[m,1],0,1)*.3);mix(col,m,(104,64,46),np.clip((112-py[m])/20,0,1)*.25)
    return col
def lines():
    L=[];add=lambda *a:L.append(a)
    def both(n,v,k,p,w,c,*r):add(n,v,k,p,w,c,*r);add(n,v,k,[(-x,y) for x,y in p],w,c,*r)
    h='05 Parting'
    # shine: two broken bands, and the strands
    for p in([(8,116),(13,121),(20,126),(27,126),(33,121),(38,128),(33,131),(27,129),(24,133),(16,131),(10,125)],[(36,117),(42,120),(48,119),(50,124),(54,129),(51,136),(48,131),(44,133),(42,126)],[(-12,118),(-6,125),(-1,133),(-5,131),(-9,126)],[(-52,117),(-47,122),(-41,121),(-37,117),(-42,127),(-47,133),(-49,128),(-53,125)],[(-55,130),(-52,133),(-53,142),(-56,138)]):add(h,'F','poly',p,0,'hsh')
    for p in([(10,102),(24,112),(36,126),(45,142)],[(30,100),(42,112),(50,128),(53,144)],[(-2,108),(8,122),(24,134),(42,141)],[(-22,106),(-16,118),(-6,130),(4,140)],[(-38,100),(-46,114),(-49,132),(-47,150)],[(-46,98),(-56,114),(-58,134)]):add(h,'F','line',p,.7,'hln')
    n='02 Hair mass'
    for x in(-44,-30,-16,-3,11,25,39):add(n,'B','line',[(x*1.06,102),(x*1.16,130),(x*1.04,160),(x*.74,190)],.8,'hln')
    for x0 in(-44,-22,0):add(n,'B','poly',[(x0-6,120),(x0+2,124),(x0+8,121),(x0+16,125),(x0+22,122),(x0+16,131),(x0+8,128),(x0+2,133),(x0-3,128)],0,'hsh')
    n='03 Nape'
    for g in(1,-1):
        add(n,'B','line',[(g*48,192),(g*30,199),(g*8,202),(-g*14,203)],.8,'hln');add(n,'B','line',[(g*46,204),(g*28,212),(g*8,214)],.8,'hln');add(n,'F','line',[(g*50,190),(g*46,200),(g*40,210)],.7,'hln');add(n,'F','poly',[(g*52,190),(g*49,196),(g*51,203),(g*46,199)],0,'hsh')
    j='10 Tailored jacket'
    add(j,'F','line',[(-22,350),(-8,346),(6,347),(24,351)],.7,'ink');both(j,'F','line',[(66,300),(62,322),(50,340),(38,350)],.9,'bl2');both(j,'F','line',[(20,412),(28,416)],.6,'shw');add(j,'F','line',[(28.6,416),(1,453),(-22,480)],.8,'ink')
    both(j,'B','line',[(24,256),(34,300),(28,350),(26,388),(34,438)],.9,'ink');add(j,'B','line',[(0,398),(0,440)],1.2,'ink');both(j,'B','line',[(24,252),(60,262)],.8,'ink')
    c='13 Cravat';both(c,'F','line',[(9,262),(11,276),(8,292)],.7,'re2');s='14 Shirt collar'
    k='18 Box pleats';add(k,'F','line',[(-38,493),(-22,501),(-8,503),(6,500),(20,493)],1.1,'sk2');add(k,'F','line',[(38,482),(28,506),(8,528),(-20,545)],1.3,'sk2')
    t='27 Thigh';add(t,'F','line',[(73.6,560),(72.6,611)],.8,'gu2');add(t,'F','line',[(23.6,556),(23.6,604),(18,618),(11,625)],.8,'gu2');add(t,'B','line',[(46,540),(46,676)],.9,'gu2');add(t,'S','line',[(-18,560),(-16,640),(-20,676)],.8,'gu2');add(t,'F','fade',[(57,566),(62,566),(60,610),(63,628),(56,590)],3,'whi')
    f='26 Calf';add(f,'B','line',[(48,716),(48,806)],.9,'gu2');add(f,'S','line',[(-14,716),(-20,760),(-14,806)],.8,'gu2')
    g='31 Greave';add(g,'B','line',[(50,830),(50,950)],1.,'ink');add(g,'S','line',[(-14,830),(-16,888)],.9,'ink')
    add('29 Knee plate','F','fade',[(37,676),(42,674),(43,692),(39,696)],2,'whi')
    b='33 Boot leather';add(b,'S','line',[(-30,972),(-8,960),(14,948)],.8,'shw');add('34 Toe shield','F','fade',[(38,957),(43,955),(46,959),(43,964),(38,963)],1.5,'bl3')
    a='20 Jacket sleeve';add(a,'F','line',[(-20,14),(-6,4),(14,-4)],.9,'bl2');add(a,'F','line',[(-26,2),(-8,-10),(8,-22)],.9,'bl2');add(a,'F','line',[(-18,40),(0,30)],.8,'bl2')
    add('06 Flight cap','F','line',[(-32,68),(-12,72.4),(8,72.6),(30,68)],.7,'ink')
    return L
def card(out='mat_lens.png'):
    """the glowing name card on her chest: clear mint glass with frame, portrait and lines of writing (BGRA)"""
    W,H=512,224;a=np.zeros((H,W,4),np.uint8);a[:]=(150,142,40,150);cy=(244,250,190,255);md=(222,226,110,235)
    cv2.rectangle(a,(7,7),(W-8,H-8),md,12);cv2.rectangle(a,(12,12),(W-13,H-13),cy,4);cv2.circle(a,(96,82),25,cy,-1);cv2.ellipse(a,(96,168),(52,46),0,180,360,cy,-1);cv2.rectangle(a,(186,54),(472,90),cy,-1)
    for x0,x1,y in((250,360,136),(250,330,162),(346,376,162),(430,470,166),(186,232,136)):cv2.line(a,(x0,y),(x1,y),md,8)
    cv2.imwrite(out,a)
if __name__=='__main__':card()
