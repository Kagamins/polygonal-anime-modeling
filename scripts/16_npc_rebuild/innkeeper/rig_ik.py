"""rig_ik.py: weights for the innkeeper, on her own skeleton: skirt on the fourteen Drape bones, epaulettes on Board, bust and seat bones kept; the name card as mat_lens"""
import sys,json,os,shutil;sys.path[:0]=[__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..'),__import__('os').path.dirname(__import__('os').path.abspath(__file__))];os.chdir(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np,cv2,rig;from rig import *;import jk,body_ik as bj,head_ik as hj
hj.skin(None);hj.eyes()
import paint_ik as M,tex
G0=bj.G0;R=Rig('old');A=bj.A;LU=A.LU
def W_(tok,V,name,att,put):
    x,y,z=V.T;py=G0-y
    def torso(k=1.):
        a=ss(470,398,py);b=ss(392,352,py);c=ss(348,304,py);f=k*np.ones(len(V))
        g=np.exp(-((py-308)/20.)**2)*ss(16,36,z);l=g*np.exp(-((x-33)/22.)**2)*.45;r=g*np.exp(-((x+33)/22.)**2)*.45;put('Acc_Bust_1_0',l*f);put('Acc_Bust_2_0',r*f);f=f*(1-l-r)
        put('pelvis',(1-a)*f);put('spine_01',a*(1-b)*f);put('spine_02',a*b*(1-c)*f);put('spine_03',a*b*c*f)
    if tok=='torso':torso()
    elif tok=='neck':a=ss(238,220,py);h=.7*ss(218,204,py);put('spine_03',1-a);put('neck_01',a*(1-h));put('head',a*h)
    elif tok=='skirt':
        g=ss(444,496,py);an=np.arctan2(x/82.,z/47.)%(2*np.pi);k=an/(2*np.pi/14);put('pelvis',1-g);th=g*(.34+.56*ss(-10,44,z));l=ss(-66,66,x);put('thigh_l',th*l);put('thigh_r',th*(1-l));g=g-th
        for i in range(14):d=np.abs((k-i+7)%14-7);put('Drape%02d'%i,np.clip(1-d,0,1)*g)
    elif tok=='thigh':a=ss(488,540,py);put('pelvis',1-a);put('thigh_l',a)
    elif tok=='kjoint':b=ss(684,710,py);put('thigh_l',1-b);put('calf_l',b)
    elif tok=='knee':put('thigh_l',.5);put('calf_l',.5)
    elif tok=='foot':b=ss(38,68,(V-bj.OF)@bj.FW);put('foot_l',1-b);put('ball_l',b)
    elif tok=='arm':a=ss(-18,12,py);b=ss(LU-14,LU+6,py);put('clavicle_l',(1-a)*.6);put('spine_03',(1-a)*.4);put('upperarm_l',a*(1-b));put('lowerarm_l',a*b)
    elif tok=='elbow':b=ss(LU-10,LU+10,py);put('upperarm_l',1-b);put('lowerarm_l',b)
    else:put(tok,1.)
def place(p,V,N):
    if p.name[:2] not in A.HANG:return V,N
    return A.place(np.asarray(V),np.asarray(N))
bj.build();P=hj.build()
r=tex.run(P,M,bj);J={}
for p in P:
    n=p.name
    if n[:2]=='01' or n=='16 Credential':continue
    k=n[:2];b=n[:-2] if n[-2:] in('_L','_R') else n;J.setdefault(k,b);J[b]=J[k]
J['16 Credential']='16 Credential';WH={p.name[:2] for p in P if not p.mirror and p.name[-2:] not in('_L','_R')}
pack(R,r[0],r[1],W_,place,{b:v for b,v in J.items() if len(b)>2},WH,'Innkeeper outfit')
M.card();K_=json.load(open('pk/pack.json'));shutil.copy('mat_lens.png','pk/');K_['mats']['mat_lens']=dict(tex=os.path.abspath('pk/mat_lens.png'),rough=1.,lens=1.,alpha=True);json.dump(K_,open('pk/pack.json','w'))
