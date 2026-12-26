# From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). Reads one dumped body (dump.gd + poses.gd) and maps every rig (UE, mixamo-like, palm.L) to the same fingers. Library for the rest.
# Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
import json,numpy as np,os
D='work/hf/';FI=('index','middle','ring','pinky');nz=lambda v:v/(np.linalg.norm(v)+1e-12)
def X(a):
    m=np.eye(4);a=np.array(a);m[:3,0]=a[:3];m[:3,1]=a[3:6];m[:3,2]=a[6:9];m[:3,3]=a[9:];return m
class Body:
    def __init__(s,id,d='d'):
        s.id=id;p=f'{D}{d}/{id}/';J=json.load(open(p+'meta.json'));s.names=[b[0] for b in J['bones']];s.par={b[0]:(J['bones'][b[1]][0] if b[1]>=0 else None) for b in J['bones']};s.R={b[0]:X(b[2]) for b in J['bones']};s.poses={c:{n:X(q) for n,q in zip(s.names,P)} for c,P in J['poses']};s.m=[]
        for m in J['meshes']:
            if not m['hit']:continue
            r=lambda e,t,n:np.fromfile(p+m['f']+'.'+e,t).reshape(-1,n)
            m['v']=r('v','f4',3).astype(float);m['b']=r('b','i4',m['stride']);m['w']=r('w','f4',m['stride']).astype(float);m['i']=r('i','i4',3);m['bn']=[b[0] for b in m['binds']];m['B']=np.array([X(b[1]) for b in m['binds']]);s.m.append(m)
        s.H=max(v[:3,3][1] for v in s.R.values())
    def skin(s,m,F):
        A=np.array([F.get(n,np.eye(4)) for n in m['bn']])@m['B'];return np.einsum('vk,vkij,vj->vi',m['w'],A[m['b']],np.c_[m['v'],np.ones(len(m['v']))])[:,:3]
    def rest(s,m):return s.skin(m,s.R)
    def dom(s,m,names):
        t=np.zeros(len(m['v']));ix=[i for i,n in enumerate(m['bn']) if n in names]
        for i in ix:t+=(m['w']*(m['b']==i)).sum(1)
        return t
import re
def _hands(b):
    b.hands={}
    P=json.load(open(f'{D}{b.d}/{b.id}/poses.json')) if os.path.exists(f'{D}{b.d}/{b.id}/poses.json') else []
    b.lab=P
    if P:
        n=len(b.names);a=np.fromfile(f'{D}{b.d}/{b.id}/poses.f','f4').reshape(len(P),n,12).astype(float);b.poses={}
        for l,q in zip(P,a):
            G=np.zeros((n,4,4));G[:,3,3]=1;G[:,:3,0]=q[:,:3];G[:,:3,1]=q[:,3:6];G[:,:3,2]=q[:,6:9];G[:,:3,3]=q[:,9:];b.poses[l]=dict(zip(b.names,G))
    ws={}
    for m in b.m:
        for i,n in enumerate(m['bn']):ws[n]=ws.get(n,0)+float((m['w']*(m['b']==i)).sum())
    b.ws=ws
    for s,S in(('l','.L'),('r','.R')):
        h=next((x for x in('hand_'+s,'palm'+S) if x in b.R),None);e=next((x for x in('lowerarm_'+s,'elbow'+S) if x in b.R),None)
        if not h:continue
        ch={};
        for n in b.names:
            q=n;c=[n]
            while b.par[q] and b.par[q]!=h:q=b.par[q];c.append(q)
            if b.par[q]==h:ch.setdefault(q,[]).append(n)
        F=[];T=None;ot=[]
        for r,v in ch.items():
            v=sorted(v,key=lambda n:sum(1 for _ in iter_par(b,n)));std=re.match(r'^(index|middle|ring|pinky|thumb)_0\d_'+s+'$',r) or re.match(r'^(index|middle|ring|little|pinky|small|thumb|first|second|third|fourth|iv|iii|ii|i)0?\.'+S[1]+'$',re.sub(r'0\.','0.',r),re.I)
            if std:
                if std.group(1).lower()=='thumb':T=v[:4]
                elif sum(ws.get(x,0) for x in v)>1 or r.startswith(('index_','middle_','ring_','pinky_')):F.append(v[:4])
                else:ot.append(r)
            else:ot.append(r)
        if T:
            t=b.R[T[0]][:3,3];F.sort(key=lambda v:np.linalg.norm((b.R[v[0]][:3,3]+b.R[v[1]][:3,3])/2-(b.R[T[0]][:3,3]*.3+b.R[T[1]][:3,3]*.7)) if len(v)>1 else 9)
        b.hands[s]=dict(h=h,e=e,F=F,T=T,other=ot)
def iter_par(b,n):
    while b.par[n]:n=b.par[n];yield n
_i=Body.__init__
def _init(s,id,d='d'):_i(s,id,d);s.d=d;_hands(s)
Body.__init__=_init
