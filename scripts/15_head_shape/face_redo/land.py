"""landmarks: what the drawing says (sheet pixels -> E: x from the middle, y up from the chin; right-hand eye) and what the live meshes have"""
import numpy as np
from body import B
import rim as R_
from head_shape import boundary
NM=dict(leon=('01 Face','01 Irises'),silver=('01 Skull','01 Gaze'),protag=('01 Skull','01 Azure gaze'))
SH=dict(leon=(427.5,855,560),silver=(269.5,428,285),protag=(217.5,407,236))   # middle, chin, iris height in sheet pixels
D=dict(
 leon=dict(top=[(484,571),(495,556),(508,549),(530,545),(560,545),(585,549)],bot=[(484,571),(492,579),(505,585),(535,588),(558,585),(571,575),(585,549)],iris=(532,559,24,25),
   lash=dict(up=[(479,572),(482,558),(498,546),(520,539),(550,537),(580,539),(600,543)],tail=[(600,543),(591,557),(570,578)]),
   crease=[(476,556),(484,544),(500,537),(520,533),(553,530)],brow=dict(up=[(459,545),(470,531),(480,525),(520,513),(560,503),(580,501),(613,505)],lo=[(459,545),(490,537),(522,526),(562,508),(582,504),(613,505)]),
   low=[(499,585),(520,588),(545,588),(562,584)],mouth=(372,482,747),nose=(421,690),lip=[(408,772),(420,771),(434,771),(446,772),(440,777),(427,780),(414,777)],
   sock=[(453,559),(462,547),(478,541),(500,534),(519,526),(540,520),(528,531),(505,534.5),(487,541),(476,554),(470,562)],
   out=[(429,855),(457,847),(480,832),(500,810),(527,787),(573,743),(590,710),(596,690),(601,670),(607,650),(620,610),(622,570),(632,530),(643,490)]),
 silver=dict(top=[(307,289),(313,278),(322,273.5),(335,271.5),(347,274),(354,280)],bot=[(307,289),(309,294),(315,298.5),(327,301),(338,299),(346,293),(354,280)],iris=(326,284.5,13,15.5),
   lash=dict(up=[(303.5,289),(309,277),(320,271),(334,268.5),(347,271),(362,276)],tail=[(362,276),(356,283),(351,290)]),
   crease=[(311,270),(320,266),(334,264.5),(346,267)],brow=dict(up=[(295,270),(306,260),(328,250.5),(350,249)],lo=[(295,270),(311,263.5),(330,253.5),(350,249)]),
   low=[(318,300),(327,302),(337,300)],mouth=(249,291,375),nose=(269,345),lip=[(263,386),(270,386.5),(277,386),(273,389),(267,389)],sock=None,out=None),
 protag=dict(top=[(263,239),(269,224),(284,216),(304,213),(321,216),(334,223)],bot=[(263,239),(265,248),(271,256),(286,261),(305,259),(319,250),(334,223)],iris=(286.5,236,19.5,24),
   lash=dict(up=[(257.5,242),(261,227),(275,214),(295,207.5),(316,209),(343,218)],tail=[(343,218),(337,232),(329,243)]),
   crease=[(264,214),(275,207),(294,202),(312,202)],brow=dict(up=[(238,229),(250,214),(262,203),(292,190),(328,179)],lo=[(238,229),(264,213),(296,199),(328,179)]),
   low=[(272,259),(286,263),(303,261)],mouth=(190,247,347),nose=(217,305),lip=[(207,366),(217,367),(227,366),(222,371),(212,371)],
   sock=[(240,240),(246,228),(262,216),(290,203),(276,209),(263,219),(256,236),(249,244)],
   out=[(218,407),(237.5,400),(259,388),(285,370),(306.5,345),(321,325),(324.5,310),(333,280),(341,250),(347.5,202)]))
def E(k,p):
    x0,c,i=SH[k];e=c-i;p=np.atleast_2d(np.array(p,float));return np.c_[(p[:,0]-x0)/e,(c-p[:,1])/e]
class L:
    """live landmarks of one body, metres"""
    def __init__(s,k):
        s.k=k;s.b=B(k);sk,ga=NM[k];s.sk=s.b[sk];g=s.b[ga]['v'];s.x0=(g[:,0].min()+g[:,0].max())/2;r=g[:,0]>s.x0;s.gr=g[r];c=(s.gr.min(0)+s.gr.max(0))/2;s.pup=c[0]-s.x0;s.eye=c[1]
        v,f,inv=R_.weld(s.sk['v'],s.sk['f']);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];s.v,s.f,s.inv=v,f,inv;m=s.b['01 Mouth line']['v'];s.mouth=(m[:,0].min()-s.x0,m[:,0].max()-s.x0,np.median(m[:,1]))
        mid=(np.abs(v[:,0]-s.x0)<.006)&(v[:,2]>g[:,2].min()-.03);nz=mid&(v[:,1]>s.mouth[2]+.006)&(v[:,1]<s.eye);s.nose=v[nz][np.argmax(v[nz][:,2])];s.chin=v[mid&(v[:,1]<s.mouth[2])][:,1]
        z=v[mid&(v[:,1]<s.mouth[2])];s.chin=z[z[:,2]>z[:,2].max()-.022][:,1].min();s.e=s.eye-s.chin
        s.loops=[np.array(l) for l in boundary(f) if 12<len(l)<60]
if __name__=='__main__':
    for k in NM:
        l=L(k);print(k,'E %.1f mm chin %.4f eye %.4f x0 %.4f pupil %.3f | drawn %.3f'%(l.e*1000,l.chin,l.eye,l.x0,l.pup/l.e,E(k,D[k]['iris'][:2])[0,0]),'iris half',((l.gr.max(0)-l.gr.min(0))[:2]/2/l.e).round(3),'drawn',np.array(D[k]['iris'][2:])/(SH[k][1]-SH[k][2]))
        print('  mouth',[round(q/l.e,3) for q in l.mouth[:2]],round((l.mouth[2]-l.chin)/l.e,3),'drawn',E(k,[(D[k]['mouth'][1],D[k]['mouth'][2])]).round(3),'nose',round((l.nose[1]-l.chin)/l.e,3),E(k,[D[k]['nose']])[0,1].round(3))
        for q in l.loops:p=l.v[q];print('  loop',len(q),((p.min(0)-[l.x0,l.chin,0])/l.e).round(3),((p.max(0)-[l.x0,l.chin,0])/l.e).round(3))
        print('  drawn eye x',E(k,D[k]['top'])[[0,-1],0].round(3),'y',E(k,D[k]['bot'])[:,1].min().round(3),E(k,D[k]['top'])[:,1].max().round(3))
        B_=l.b['01 Brows']['v'];r=B_[:,0]>l.x0;print('  brow',((B_[r].min(0)-[l.x0,l.chin,0])/l.e).round(3),((B_[r].max(0)-[l.x0,l.chin,0])/l.e).round(3),'drawn',E(k,D[k]['brow']['up']).min(0).round(3),E(k,D[k]['brow']['up']).max(0).round(3));c=R_.comps(len(l.v),l.f);print('  pieces',np.unique(c[l.f[:,0]],return_counts=True)[1])
        for h in(.2,.4,.6,.8,1.):
            y=l.chin+h*l.e;m=(np.abs(l.v[:,1]-y)<.004)&(l.v[:,2]>.0);print('   w@%.1f %.3f'%(h,np.abs(l.v[m][:,0]-l.x0).max()/l.e),end='')
        print()
