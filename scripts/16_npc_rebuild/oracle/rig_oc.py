"""rig_oc.py: weights for the oracle, on his own skeleton: veil on the two Train chains, rings on the three Orbit bones, crescents and shoulders shared by arm and collar bone; veil and monocle lens as mat_lens"""
import sys,json,os,shutil;sys.path[:0]=[__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..'),__import__('os').path.dirname(__import__('os').path.abspath(__file__))];os.chdir(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np,cv2,rig;from rig import *;import jk,body_oc as bj,head_oc as hj,paint_oc as M,tex
hj.skin(None);hj.eyes();G0=bj.G0;Q=bj.Q;R=Rig('old');A=bj.A;LU=A.LU
def W_(tok,V,name,att,put):
    x,y,z=(V/Q).T;py=(G0-V[:,1])/Q
    if tok=='torso':
        a=ss(352,318,py);b=ss(312,290,py);c=ss(276,240,py);put('pelvis',1-a);put('spine_01',a*(1-b));put('spine_02',a*b*(1-c));put('spine_03',a*b*c)
    elif tok=='neck':a=ss(214,204,py);h=.7*ss(202,192,py);put('spine_03',1-a);put('neck_01',a*(1-h));put('head',a*h)
    elif tok=='train':
        if name[:2]=='25':H_,At=HEM;d=((V[:,None]-H_[None])**2).sum(2).argmin(1);v=At[d,0]
        else:v=att[:,0]
        t0=1-ss(.0,.10,v);b=ss(.18,.42,v);c=ss(.48,.74,v);put('pelvis',t0);put('Train.L0',(1-t0)*(1-b));put('Train.L1',(1-t0)*b*(1-c));put('Train.L2',(1-t0)*b*c)
    elif tok=='leg':inn=ss(40,8,x);a=ss(384+8*inn,424+22*inn,py);b=ss(488,514,py);put('pelvis',1-a);put('thigh_l',a*(1-b));put('calf_l',a*b)
    elif tok=='knee':put('thigh_l',.45);put('calf_l',.55)
    elif tok=='calf_l':b=ss(672,704,py)*.5;put('calf_l',1-b);put('foot_l',b)
    elif tok=='foot':b=ss(56,86,(V-bj.OF)@bj.FW/Q);c=ss(686,664,py)*.5*(1-b);put('foot_l',(1-b)*(1-c));put('calf_l',c*(1-b));put('ball_l',b)
    elif tok=='arm':t=py*Q;a=ss(-4*Q,22*Q,t);b=ss(LU-14*Q,LU+4*Q,t);put('clavicle_l',1-a);put('upperarm_l',a*(1-b));put('lowerarm_l',a*b)
    else:put(tok,1.)
def place(p,V,N):return A.rest(p,V,N)
bj.build();HEM=[p.hem for p in jk.PARTS if p.name=='25 Veil hem'][0];P=hj.build()
r=tex.run(P,M,bj);J={}
for p in P:
    n=p.name
    if n[:2]=='01' or n=='10 Star veil':continue
    k=n[:2];b=n[:-2] if n[-2:] in('_L','_R') else n
    if k=='13':J[b]=b;continue
    J.setdefault(k,b);J[b]=J[k]
J['10 Star veil']='10 Star veil';WH={p.name[:2] for p in P if not p.mirror and p.name[-2:] not in('_L','_R')}
pack(R,r[0],r[1],W_,place,{b:v for b,v in J.items() if len(b)>2},WH,'Oracle outfit')
M.lens();K_=json.load(open('pk/pack.json'));shutil.copy('mat_lens.png','pk/');K_['mats']['mat_lens']=dict(tex=os.path.abspath('pk/mat_lens.png'),rough=1.,lens=1.,alpha=True);json.dump(K_,open('pk/pack.json','w'))
