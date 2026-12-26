"""100STYLE: write one closed stride cycle as JSON for fem_bake.gd"""
import sys;sys.path.insert(0,'.')
from ex import *
from scipy.spatial.transform import Slerp
MAP={'Hips':'pelvis','Chest':'spine_01','Chest3':'spine_02','Chest4':'spine_03','Neck':'neck_01','Head':'head'}
for q,s in(('Left','_l'),('Right','_r')):
    for a,b in(('Collar','clavicle'),('Shoulder','upperarm'),('Elbow','lowerarm'),('Wrist','hand'),('WristEnd','middle_01'),('Hip','thigh'),('Knee','calf'),('Ankle','foot'),('Toe','ball')): MAP[q+a]=b+s
def dump(style,a,b,fps=30):
    n,P,Q,RP=load(style+'.bvh');ix={x:i for i,x in enumerate(n)};sp,hd=head(P,ix);X=derot(P,ix,0,len(P),hd)
    # heading within the cycle: straight
    yaw=lambda t:R.from_rotvec(np.outer(-hd[t],[0,1,0]))
    N=int(round((b-a)/60*fps));T=np.linspace(a,b,N+1);k=(T-a)/(b-a);d={'len':(b-a)/60,'n':N,'speed':float(sp[a:b].mean()),'rest':{},'q':{},'p':{}}
    yr=np.arange(a-1,b+2);st=np.percentile(np.r_[X[a:b,ix['LeftAnkle'],1],X[a:b,ix['RightAnkle'],1]],3);lift=st-RP[ix['LeftAnkle'],1]
    for s,g in MAP.items():
        j=ix[s];d['rest'][g]=((RP[j]+[0,lift,0])/100).tolist()
        p=np.stack([np.interp(T,yr,X[yr,j,c]) for c in range(3)],1);p-=np.outer(k-.5,p[-1]-p[0]);d['p'][g]=(p[:-1]/100).round(5).tolist()
        if Q[j] is None or s.endswith('End'): continue
        rq=yaw(yr)*Q[j][yr];r=Slerp(yr,rq)(T);e=(r[0].inv()*r[-1]).as_rotvec();r=r*R.from_rotvec(-np.outer(k-.5,e));d['q'][g]=r[:-1].as_quat().round(6).tolist()
    d['q']['middle_01_l']=d['q']['hand_l'];d['q']['middle_01_r']=d['q']['hand_r']
    json.dump(d,open('work/gt/sty_%s.json'%style,'w'));print(style,N,d['len'],round(d['speed'],2),'loop fix deg',round(np.degrees(np.linalg.norm(e)),1))
for s,a,b in [('WiggleHips_FW',6204,6313),('Proud_FW',658,733),('GracefulArms_FW',1997,2073),('Strutting_FW',7409,7482),('WiggleHips_FR',665,720),('Strutting_FR',534,588),('Proud_FR',607,658)]: dump(s,a,b)
