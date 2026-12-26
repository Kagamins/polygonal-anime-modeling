"""tex.py: unwraps every part, then paints by place: each texel knows where on Jef it lies, and lines, lights and tones are typed in the pixels of the drawing. Left and right share the picture."""
import numpy as np,cv2,xatlas,json,sys,ctypes,math
from jk import *;import body_jef as bj,head_jef as hj;from look import ras
from scipy.ndimage import distance_transform_edt as edt
S_=2048
COL=dict(rust=(112,79,50),sand=(162,142,106),gr=(110,101,90),gd=(74,67,61),dk=(52,50,50),dk2=(68,66,66),br=(110,88,68),ol=(102,85,58),so=(88,74,60),sod=(56,47,39),fg=(98,94,93),glow=(255,216,96),gdk=(104,56,28),hair=(56,44,39),bd=(56,42,36),brd=(98,72,56),rim=(70,52,36))
def lines():
    """(parts, view, kind, points, width, what). what: a number = tone times, or a colour name. views F front, B back (both x from the middle, py), S his left side (side px, py), A along the arm (forward, along), O boot (along the foot, py)"""
    L=[];add=lambda *a:L.append(a);G='glow';ln=.40
    add('06 Chest','F','poly',[(0,250),(50,222),(66,226),(90,238),(96,265),(61,281),(46,304),(0,288)],0,1.07);add('06 Chest','F','poly',[(0,289),(48,306),(66,310),(96,288),(115,300),(66,326),(48,321),(0,302)],0,.74);add('06 Chest','F','line',[(5,288.5),(48,306),(66,310),(97,288)],.7,.62)
    add('06 Chest','F','line',[(95,265.5),(61,282.5),(50,313)],4.6,G)
    for x in(61,67.5,74):add('06 Chest','F','line',[(x-1,238.5),(x+1.2,244.5)],2.6,.36)
    add('06 Chest','F','line',[(12,253.5),(20,248.5)],3.4,.45)
    add('07 Back','F','line',[(79.5,315),(88.5,329)],3.2,G);add('07 Back','F','poly',[(62,334),(85,337),(112,333),(112,372),(60,372)],0,.78);add('07 Back','F','line',[(62,334),(85,337),(112,333)],.8,ln);add('07 Back','S','line',[(836,333),(812,341),(780,344),(740,341)],.8,ln);add('07 Back','S','poly',[(836,333),(812,341),(780,344),(700,341),(700,372),(840,372)],0,.78)
    add('07 Back','B','line',[(87,263.5),(51.5,281),(32.5,326)],4.6,G);add('07 Back','B','line',[(21.5,237),(22.5,270),(33,279),(44,291)],1.0,ln);add('07 Back','B','line',[(24,270),(29,266),(31,273)],1.0,ln);add('07 Back','B','line',[(95,299),(71,321),(98,345)],.9,ln);add('07 Back','B','line',[(71,321),(59,334)],.9,ln);add('07 Back','B','line',[(26.5,304),(29.5,310.5)],2.2,.45);add('07 Back','B','poly',[(0,236),(22,236),(23,270),(44,290),(30,316),(0,312)],0,1.05);add('07 Back','B','poly',[(95,340),(60,337),(30,326),(32,331),(86,368),(110,366),(110,334)],0,.78)
    add('07 Back pack','B','line',[(20.5,199.5),(20.5,208.5)],2.4,.42);add('06 Sternum','F','line',[(0,278),(12,278)],.8,ln)
    rp=[(97,227),(128,221.5),(137,203),(175,222),(171,226),(149,236.5),(97,257.5)]
    for v in 'FB':
        add('19 Shoulder',v,'poly',rp,0,'rust');add('19 Shoulder',v,'line',[(97,227),(128,221.5),(138,204)],.9,.35);add('19 Shoulder',v,'line',[(171,226),(149,236.5),(97,257.5)],.9,.35);add('19 Shoulder',v,'line',[(149,237),(146,266)],.8,ln);add('19 Shoulder',v,'line',[(128,223),(148,236)],4.2,G);add('19 Shoulder',v,'poly',[(97,258),(148,238),(144,270),(118,286),(97,272)],0,1.08)
        add('20 Upper arm',v,'line',[(113,299),(126,318),(122,332)],.8,ln);add('20 Upper arm',v,'line',[(163,293),(172,312)],.8,ln);add('20 Upper arm',v,'poly',[(100,300),(113,299),(126,318),(120,350),(145,360),(100,360)],0,.84);add('20 Upper arm',v,'poly',[(134,304),(147,296),(164,316),(152,322)],0,1.07)
        add('22 Gauntlet',v,'line',[(198.5,375.5),(216,399.5)],4.2,G);add('22 Gauntlet',v,'line',[(166,405),(176,391),(189,394)],.8,ln);add('22 Gauntlet',v,'poly',[(140,360),(165,362),(176,391),(165,408),(200,430),(140,430)],0,.80);add('22 Gauntlet',v,'line',[(191,336),(207,356),(206,364)],.7,.6)
        add('11 Leg suit',v,'poly',[(45,484),(55,482),(54,509),(45,513)],0,1.35);add('11 Leg suit',v,'poly',[(66,477),(77,474),(76,498),(68,502)],0,1.35)
        for k in range(12):add('11 Leg suit',v,'line',[(4,497+8.6*k),(24,494+8.6*k),(47,486+8.6*k)],.9,.55)
        for k in range(8):add('18 Arm suit',v,'line',[(98,262+6*k),(122,268+6*k)],.8,.6)
    add('19 Shoulder','S','poly',[(727,231),(737,207),(775,207),(784,231)],0,'rust');add('19 Shoulder','S','poly',[(738,205),(773,205),(765,220),(742,220)],0,'gr');add('19 Shoulder','S','line',[(739,206),(742,220),(765,220),(772,206)],.8,.4);add('19 Shoulder','S','line',[(725,231.5),(785,231.5)],.9,.35);add('19 Shoulder','S','line',[(790,232),(788,247)],2.6,G);add('19 Shoulder','S','line',[(722,232),(723,247)],2.6,G)
    add('19 Shoulder','S','poly',[(733,250),(777,250),(768,267),(741,267)],0,'gdk');add('19 Shoulder','S','poly',[(736,253),(774,253),(766,264.5),(743,264.5)],0,G);add('19 Shoulder','S','line',[(728,279),(740,290),(772,290),(784,278)],.7,.5)
    add('20 Upper arm','A','line',[(-22,52),(-22,96)],1.,ln);add('22 Gauntlet','A','line',[(-34,-6),(-32,3)],2.,.42);add('22 Gauntlet','A','line',[(-12,-10),(-10,-1)],2.,.42);add('22 Gauntlet','A','line',[(-4,14),(-3,22)],1.8,.45);add('22 Gauntlet','A','poly',[(-30,34),(-14,34),(-12,48),(-32,48)],0,.80);add('24 Hand plate','A','line',[(-40,146),(4,146)],.8,ln)
    add('09 Buckle','F','poly',[(0,430.5),(13.5,430.5),(9.5,440.5),(0,440.5)],0,G);add('09 Buckle','F','line',[(13.5,430.5),(9.5,440.8),(0,440.8)],.8,.45);add('09 Buckle','F','line',[(25,443),(25.5,448.5)],3.,.5);add('09 Belt','F','line',[(66,426),(65,456)],.9,ln);add('09 Belt','F','line',[(69,440),(69,446)],2.6,.5);add('09 Belt','B','line',[(42,419),(42,432)],4.,.62);add('09 Belt','B','line',[(20,438),(95,438)],.8,.5);add('09 Belt rear','B','line',[(20,409),(12,431.5),(0,431.5)],.8,ln);add('09 Belt rear','B','line',[(20,440),(18,447)],2.4,.45)
    add('09 Pouch','S','line',[(779,403),(779,470)],1.2,.35);add('09 Pouch','F','line',[(100,440),(99,468)],.8,.5)
    add('10 Hip shell','F','line',[(37,461),(34,479)],.9,ln);add('10 Hip shell','B','line',[(49,441),(57,485),(43,514)],.9,ln);add('10 Hip shell','B','line',[(57,485),(64,492)],.9,ln);add('10 Hip shell','B','line',[(47,453),(46.5,460)],3.4,.6);add('10 Hip shell','B','line',[(47,453),(46.5,460)],1.8,1.25);add('10 Hip shell','B','poly',[(0,500),(30,500.5),(44,503),(36,531),(0,532)],0,.72);add('10 Hip shell','B','poly',[(58,440),(100,440),(100,480),(64,492),(57,485)],0,.88)
    add('04 Suit','F','poly',[(100,374),(66,384),(59,398),(56,425),(100,425)],0,1.45);add('04 Suit','F','line',[(100,374),(66,384),(59,398),(56,425)],1.,.5);add('04 Suit','F','line',[(66,345),(80,352),(100,353)],.9,.5);add('04 Suit','S','poly',[(700,378),(812,379),(833,386),(845,402),(848,428),(700,428)],0,1.45);add('04 Suit','S','line',[(700,378),(812,379),(833,386),(845,402),(848,428)],1.,.5)
    add('04 Suit','B','line',[(86,378),(66,380),(50,397),(40,397)],1.1,.5);add('04 Suit','B','poly',[(100,379),(66,381),(50,398),(38,398),(36,425),(100,425)],0,1.4);add('04 Suit','B','line',[(76,350),(57,372),(40,373)],1.1,.5)
    for a in(((37,351),(30.5,379)),((34,386),(29,412))):add('05 Belly','F','line',list(a),.7,.5)
    add('05 Belly','F','line',[(51,352.5),(51,358)],2.6,.55);add('05 Belly','F','poly',[(0,425),(24,425),(18,442),(0,442)],0,.80);add('05 Belly','F','poly',[(37,350),(60,342),(60,378),(31,380)],0,.92);add('05 Belly','F','poly',[(34,386),(52,378),(52,410),(29,413)],0,.92)
    T_='12 Thigh plate';add(T_,'F','line',[(46.5,519),(46.5,559),(55,568),(63.5,599)],.8,ln);add(T_,'F','line',[(46.5,519),(82,501)],.7,.55);add(T_,'F','line',[(82,500),(92,548),(88,556),(93,595)],.8,ln);add(T_,'F','line',[(82.5,524),(84,532)],3.6,.42);add(T_,'F','line',[(82.5,525),(83.7,531)],1.8,.8);add(T_,'F','line',[(71.5,588.5),(84,587)],3.4,.42);add(T_,'F','line',[(73,588.3),(82.5,587.2)],1.7,.85)
    add(T_,'F','poly',[(47,519),(60,512),(67,560),(66,597),(63,597),(55,568),(47,559)],0,1.07);add(T_,'F','poly',[(82,500),(92,548),(88,556),(93,596),(98,612),(125,612),(125,470),(88,470)],0,.86);add(T_,'F','line',[(27,582),(40,617)],.7,.55);add(T_,'F','poly',[(16,575),(27,582),(41,622),(30,630),(10,600)],0,.86)
    add(T_,'B','line',[(72,523),(79,592)],.8,ln);add(T_,'B','line',[(34,536),(69,524)],.7,.55);add(T_,'B','line',[(91,490),(99,548)],.8,ln);add(T_,'B','poly',[(91,490),(99,548),(98,614),(125,614),(125,470),(95,470)],0,.88);add(T_,'B','poly',[(72,523),(86,512),(92,590),(79,592)],0,1.06);add(T_,'S','line',[(781,577),(778,613)],1.,ln);pass
    add('12 Thigh panel','S','line',[(763,478),(763,553),(774,566.5),(790,566.5),(802,552),(805,478)],.9,ln);add('12 Thigh panel','S','poly',[(763,553),(774,566.5),(790,566.5),(802,552),(812,560),(795,580),(770,580),(755,560)],0,.80)
    H='14 Shin';add(H,'F','line',[(30,682),(48,690),(69,711),(71.5,722)],.9,ln);add(H,'F','line',[(134,668),(129,690),(128,707)],.9,ln);add(H,'F','line',[(72,724),(80,753)],4.,G);add(H,'F','line',[(129.5,709),(135,740)],4.,G);add(H,'F','line',[(93.5,693.5),(106,691.8)],4.,.42);add(H,'F','line',[(95,693.3),(104.5,692)],2.2,.95)
    add(H,'F','poly',[(20,679),(30,682),(48,690),(69,711),(80,753),(62,790),(20,790)],0,.82);add(H,'F','poly',[(134,664),(129,690),(128,707),(136,745),(150,790),(180,790),(180,664)],0,.80);add(H,'F','poly',[(62,660),(70,672),(76,706),(70,709),(56,694)],0,1.10)
    add(H,'B','line',[(29,693),(36,698),(48,722),(50,764)],.9,ln);add(H,'B','line',[(129,673),(110,684),(95,718),(99,760)],.9,ln);add(H,'B','line',[(48,722),(60,719),(62,713),(81,711.5),(84,718),(95,718)],.9,ln);add(H,'B','line',[(58,682),(78,680.5)],5.2,'gd');add(H,'B','poly',[(110,684),(129,673),(180,680),(180,790),(110,790),(99,760),(95,718)],0,.82);add(H,'B','poly',[(20,690),(36,698),(48,722),(50,790),(20,790)],0,.84);add(H,'S','line',[(714,706),(742,680),(786,683),(806,703)],.9,ln);add(H,'S','poly',[(714,706),(742,680),(786,683),(806,703),(810,760),(790,790),(700,790)],0,1.06)
    for k in range(4):add('14 Shin vent','B','line',[(60,744.5+4.6*k),(92,744.5+4.6*k)],1.,.45)
    add('08 Collar','S','line',[(822,207),(825,219)],3.2,G)
    for s in(-60,-36,44,78):add('17 Sole','O','poly',[(s-4,870),(s-2.5,849),(s+3,849),(s+4,870)],0,.42)
    add('17 Sole','F','line',[(128,860),(133,847.5),(158,846.5),(164,858)],.9,ln);add('17 Sole','B','line',[(57,860),(61,847.5),(92,848),(96,860)],.9,ln);add('16 Boot','F','line',[(95,771),(112,795),(143,793.5),(136,769)],.8,ln);add('16 Boot','O','line',[(22,801),(38,811),(60,817)],.8,ln)
    add('24 Hand','F','line',[(238,452),(258,462)],.7,.6)
    return L
def toe(s,py):return s-np.interp(py,[780,786,793,800,815,836,860],[96,93,86,76,64,55,52])
def views(P,N,name):
    x,y,z=P.T;py=G0-y;o={'F':(np.abs(x),py,N[:,2]>.06),'B':(np.abs(x),py,N[:,2]<-.06),'S':(z+Z0,py,N[:,0]>.12)}
    if name[:2] in('20','22','24','18'):
        fr=bj.UA if name[:2]=='20' else bj.LA;q=P-fr[0];o['A']=(q@fr[3],q@fr[2],N@fr[1]>.15)
    if name[:2] in('16','17'):q=P-bj.AN;s=q@bj.FW;o['O']=(s,py,np.abs(N@bj.LT)>.25)
    return o
def sdist(kind,pts,a,b):
    p=np.array(pts,float);d=np.full(len(a),1e9);n=len(p);q=np.c_[a,b]
    for i in range(n if kind=='poly' else n-1):
        u,v=p[i],p[(i+1)%n];e=v-u;t=np.clip(((q-u)@e)/max(e@e,1e-9),0,1);d=np.minimum(d,np.linalg.norm(q-u-t[:,None]*e,axis=1))
    if kind=='poly':
        ins=np.zeros(len(a),bool)
        for i in range(n):
            u,v=p[i],p[(i+1)%n];c=((u[1]>b)!=(v[1]>b));ins^=c&(a<(v[0]-u[0])*(b-u[1])/(v[1]-u[1]+1e-12)+u[0])
        d=np.where(ins,-d,d)
    return d
def ao(P,N,parts,far=34.,rays=48):
    from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
    V=[]
    for p in parts:
        if p.name in('03 Glasses','03 Glasses rim'):continue
        v,_,f,_,_=p.done()
        for sg in((1,-1) if p.mirror else (1,)):V.append((v*(sg,1,1))[f])
    sc=rs.EmbreeScene();TriangleMesh(sc,np.concatenate(V).astype(np.float32));rn=np.random.RandomState(1);acc=np.zeros(len(P));t=np.cross(N,np.where(np.abs(N[:,1:2])<.9,(0,1.,0),(1.,0,0)));t/=np.linalg.norm(t,axis=1,keepdims=True);b=np.cross(N,t)
    for k in range(rays):
        r=math.sqrt((k+.5)/rays);ph=k*2.39996+rn.rand(len(P))*6.283;d=t*(r*np.cos(ph))[:,None]+b*(r*np.sin(ph))[:,None]+N*math.sqrt(1-r*r);h=sc.run((P+N*.5).astype(np.float32),d.astype(np.float32),query='DISTANCE');acc+=np.where(h<far,1-h/far,0)
    return acc/rays
def run():
    parts=hj.build(bj.build());body=[p for p in parts if getattr(p,'uv',None) is None];at=xatlas.Atlas();D_=[]
    for p in body:
        V,N,F,C,B=p.done();half=(p.name in SYM) ;D_.append([V,N,F,C,B,half])
        if half:                                            # parts across the middle that mirror: unwrap his left half only
            pass
        at.add_mesh((V*K*10).astype(np.float32),F.astype(np.uint32),N.astype(np.float32))
    co=xatlas.ChartOptions();co.max_cost=3.;co.normal_seam_weight=1.;co.straightness_weight=3.;po=xatlas.PackOptions();po.resolution=S_;po.padding=5;po.bilinear=True;po.rotate_charts=True;at.generate(co,po);print('atlas',at.width,at.height,'charts',at.chart_count,'use %.2f'%at.utilization,'pages',at.atlas_count);W,H=at.width,at.height
    im=np.zeros((S_,S_,3),np.float32);cov=np.zeros((S_,S_),bool);out=[];LN_=lines();al=[]
    for i,p in enumerate(body):
        vm,ix,uv=at[i];V,N,F,C,B,_=D_[i];q=uv.astype(np.float64);assert len(ix)==len(F);out.append((p,vm,ix.astype(int),q));xy=np.c_[q[:,0]*S_,q[:,1]*S_,np.zeros(len(q))]
        fl=ix.astype(np.int32);x0,y0=np.floor(xy[:,:2].min(0)).astype(int);id_,_,bc=ras(xy,fl,S_,S_);yy,xx=np.where((id_>=0)&~cov);t=id_[yy,xx];b=bc[yy,xx].astype(float);al.append((i,yy,xx,t,b));cov[yy,xx]=True
    P_=[];N_=[]
    for i,yy,xx,t,b in al:V,N,F=D_[i][:3];P_.append(np.einsum('nk,nkj->nj',b,V[F[t]]));n=np.einsum('nk,nkj->nj',b,N[F[t]]);N_.append(n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6))
    AA=np.concatenate(P_);NN=np.concatenate(N_);sub=np.arange(0,len(AA),5);print('texels',len(AA));o_=ao(AA[sub],NN[sub],parts);o=0;AO=np.zeros((S_,S_),np.float32);w=np.zeros((S_,S_),np.float32);Y=np.concatenate([a[1] for a in al]);X=np.concatenate([a[2] for a in al]);AO[Y[sub],X[sub]]=o_;w[Y[sub],X[sub]]=1;AO=cv2.GaussianBlur(AO,(0,0),2.6)/np.maximum(cv2.GaussianBlur(w,(0,0),2.6),1e-4)
    used=set();GL=np.zeros((S_,S_),np.uint8)
    for (i,yy,xx,t,b),P,N in zip(al,P_,N_):
        p=body[i];C=D_[i][3];keys=sorted(set(C));kc=np.array([keys.index(c) for c in C]);cc=np.array([np.array(COL[k.split('+')[0]] if k!='sod' else COL['sod'],float) for k in keys]);pl=np.array(['+' in k for k in keys]);col=cc[kc[t]];hi=pl[kc[t]];gl=np.array([k.startswith('glow') for k in keys])[kc[t]];y=G0-P[:,1]
        col=col*(1+.05*N[:,1:2]-.10*np.clip(-N[:,1:2]-.35,0,1));col=np.where(hi[:,None],col*1.17+6,col)
        if p.name[:2]=='16':
            s=(P-bj.AN)@bj.FW;f=toe(s,y);on=(f>0)&(P[:,1]>T_(836.5));col[on]=np.array(COL['rust'])*(1+.05*N[on,1:2]);k=np.clip(1.1-np.abs(f)/.9,0,1)[:,None]*(P[:,1:2]>T_(835));col=col*(1-k*.62);k=np.clip(1-np.abs(s+20)/.9,0,1)[:,None];col=col*(1-k*.6)
        if p.name[:7]=='02 Hair':
            a=np.arctan2(P[:,0],P[:,2]-8);r=np.sin(a*23+np.sin(P[:,1]*.13)*1.8)*.5+np.sin(a*51+P[:,1]*.21)*.5;top=ss(0,1,(P[:,1]-T_(98))/14);fl=P[:,0]*1.0+P[:,2]*.42;sw=np.sin(fl*.33+1.1)*.45+np.sin(fl*.83)*.30+np.sin(fl*1.9+2)*.25;str_=np.clip((sw-.48)/.18,0,1)*top*np.exp(-((y-76)/9.)**2)+np.clip((r-.62)/.2,0,1)*np.exp(-((y-93)/5.)**2)*.8*(np.abs(a)>1.);col=col*(1-.12*ss(84,110,y))[:,None];col=col*(1-str_[:,None]*.55)+np.array((128,104,84.))*str_[:,None]*.55;g=np.clip((np.sin(fl*.47+.6)*.6+np.sin(fl*1.27)*.4-.62)/.2,0,1)*top*.38;col*=1-g[:,None]
        if p.name[3:] in('Beard','Moustache','Soul patch'):an_=np.arctan2(P[:,0],P[:,2]-5);r=np.sin(an_*70+np.sin(P[:,1]*.5)*.8)*.5+.5;col=col*(.95+.13*ss(.55,1,r)[:,None])
        vw=views(P,N,p.name);halo=np.zeros(len(P))
        for nm,v,kind,pts,wd,what in LN_:
            if not p.name.startswith(nm) or v not in vw or (nm=='07 Back' and p.name!=nm):continue
            a,b_,ok=vw[v];q=np.array(pts,float);m=ok&(a>q[:,0].min()-9)&(a<q[:,0].max()+9)&(b_>q[:,1].min()-9)&(b_<q[:,1].max()+9)
            if p.name=='19 Shoulder' and v=='S':
                gd_=P[:,0]>146.5;low_=np.array(pts)[:,1].mean()>248;m&=(N[:,0]>.45)
            if p.name=='19 Shoulder' and v in 'FB':m&=N[:,0]<.80
            if not m.any():continue
            used.add((nm,v));d=sdist(kind,pts,a[m],b_[m]);d=d-wd/2 if kind=='line' else d;k=np.clip(.5-d/.36*.5,0,1)[:,None]
            if kind=='poly' and not isinstance(what,str):k=np.clip(.5-d/1.0*.5,0,1)[:,None]
            if isinstance(what,str):
                c=np.array(COL[what],float)*np.ones((m.sum(),1))
                if what=='glow':core=np.clip(-d/1.3,0,1)[:,None];c=np.array((250,186,60.))*(1-core)+np.array((255,232,126.))*core;h=np.exp(-np.clip(d,0,None)/2.6)*.62;halo[m]=np.maximum(halo[m],h);k_=np.clip(.5-(d-1.0)/.4*.5,0,1)[:,None];col[m]=col[m]*(1-k_*.45)
                col[m]=col[m]*(1-k)+c*k;gl[m]|=(k[:,0]>.5) if what=='glow' else False
            else:col[m]=col[m]*(1-k)+np.clip(col[m]*what,0,255)*k
        h=(halo*(~gl))[:,None];col=col*(1-h*.55)+np.minimum(col*.55+np.array((150,84,22.)),255)*h*.55
        a=AO[yy,xx]*(.45 if p.name[:2] in('18','19','20','22','23','24') else 1.);a=np.where(gl,0,a);GL[yy,xx]=gl;col=col*(1-np.clip(a*.62,0,.46))[:,None]*np.where(gl,1.,1.02)[:,None];im[yy,xx]=col
    for nm,v in {(l[0],l[1]) for l in LN_}-used:print('not used',nm,v)
    m=cov;i_=edt(~m,return_distances=False,return_indices=True);im=im[i_[0],i_[1]];im=np.clip(im,0,255).astype(np.uint8);cv2.imwrite('outfit.png',im[...,::-1]);gm=im*(cv2.dilate(GL,np.ones((3,3),np.uint8))>0)[...,None];cv2.imwrite('glow.png',cv2.resize(gm,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1]);return parts,out,D_
T_=lambda py:G0-py
SYM=()
def facetex(parts):
    """skin: one tone, stubble strokes along the edge of the beard, hair colour under hair and beard, dark collar on the throat"""
    k=next(p for p in parts if p.name=='01 Skull');V,N,F,C,B=k.done();n=1024;uv=k.uv;id_,_,bc=ras(np.c_[uv[:,0]*n,uv[:,1]*n,np.zeros(len(uv))],F,n,n)
    m=id_>=0;yy,xx=np.where(m);b=bc[yy,xx];P=np.einsum('nk,nkj->nj',b,V[F[id_[yy,xx]]]);old=cv2.imread(hj.R+'face.png')[...,::-1].astype(float);tone=np.median(old[300:500,350:650].reshape(-1,3),0);SK=np.array((208,161,128.));c=old[yy,xx]/tone*SK;x,y,z=np.abs(P[:,0]),G0-P[:,1],P[:,2]
    c*=1-.05*(ss(140,150,y)*(1-ss(150,160,y))*(x>12))[:,None]
    bu=np.array(hj.BUP);ed=np.interp(x,bu[:,0],bu[:,1]);q=x*1.25+y*.5;saw=lambda f,s:np.abs(((q*f+s*np.floor(q*f*.5))%1)*2-1);ln_=1.4+3.6*saw(.62,.3)**1.5+2.2*saw(1.37,.1)**2;g=y-(ed-ln_);on=(g>0)&(z>2)&(y>140)&(x<48);fade=np.clip(g/2.,0,1)*on;hc=np.array((84,58,46.));c=c*(1-fade[:,None])+hc*fade[:,None];deep=on&(y>ed+2.5);c[deep]=COL['bd']
    a=np.arctan2(P[:,0],z);lo=np.array([hj.low(t) for t in np.linspace(-np.pi,np.pi,721)]);l=np.interp(a,np.linspace(-np.pi,np.pi,721),lo);r=np.linalg.norm(P-np.array((0,T_(108),8)),axis=1);sc=(y<l-2.5)&(x<47.5);c[sc]=np.array(COL['hair'])*.95;dk=(y>187)&(z<36);c[dk]=COL['dk']
    im=np.zeros((n,n,3));im[yy,xx]=c;i_=edt(~m,return_distances=False,return_indices=True);im=im[i_[0],i_[1]];cv2.imwrite('mat_face.png',np.clip(im,0,255).astype(np.uint8)[...,::-1])
    e=cv2.imread(hj.R+'eyes.png');g=next(p for p in parts if p.name=='01 Gaze');u=g.uv;h,w=e.shape[:2];x0,x1=int(u[:,0].min()*w)-3,int(u[:,0].max()*w)+4;y0,y1=int(u[:,1].min()*h)-3,int(u[:,1].max()*h)+4;q=e[y0:y1,x0:x1].astype(float);lum=q.mean(2,keepdims=True);sat=(q.max(2)-q.min(2))[...,None];wh=np.clip((lum-215)/25,0,1);bz=lum/255.;br=np.clip(np.concatenate([bz*70+10*bz**.5,bz*150,bz**.85*214],2),0,255);e[y0:y1,x0:x1]=np.where(wh>.5,q,br).astype(np.uint8);cv2.imwrite('mat_eyes.png',e)
    s=256;v_,u_=np.mgrid[0:s,0:s*2]/np.array(s-1.);u_=u_/2.;L_=np.zeros((s,s*2,3));L_[:]=(214,150,66);t=np.clip(v_,0,1)[...,None];L_=L_*(1-.35*t)+np.array((232,178,92.))*.35*t
    for a_,w_,k_ in((.30,.050,.75),(.385,.016,.6),(.70,.03,.35)):d=np.abs(u_-a_-.05*(v_-.5));L_=L_*(1-(d<w_)[...,None]*k_)+255*(d<w_)[...,None]*k_
    cv2.imwrite('mat_lens.png',L_.clip(0,255).astype(np.uint8)[...,::-1])
if __name__=='__main__':
    parts,out,D_=run();facetex(parts);import pickle
    pickle.dump(dict(body=[(p.name,p.mirror,D_[i][4],vm,ix,uv) for i,(p,vm,ix,uv) in enumerate(out)]),open('uv.pkl','wb'))
