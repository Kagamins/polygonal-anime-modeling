# From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). Puts a hand mesh back on its bones when it was built beside them.
# Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
# seat.py : Revenant and Harlequin, whose gloves sat 50 mm beside their hand bones
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from sheet import *
REF=Body('x_jokerina_wings')
def cen(b,q):V=np.concatenate([b.rest(m)[b.dom(m,[q])>.9] for m in b.m]);return (V.min(0)+V.max(0))/2
for id in('roamer_revenant','roamer_harlequin'):
    b=Body(id);out=f'{D}p/{id}/';os.makedirs(out,exist_ok=True);J={'rename':{},'rest':{},'bind':{},'surf':[]};mv={id_:None for id_ in()}
    acc=[(m,b.rest(m),b.rest(m)) for m in b.m]
    for s in'lr':
        h=b.hands[s]['h'];w=b.R[h][:3,3];Q=[x for q in b.hands[s]['F']+[b.hands[s]['T']] for x in q[:3]];Q2=[x for q in REF.hands[s]['F']+[REF.hands[s]['T']] for x in q[:3]]
        A=np.array([cen(b,x) for x in Q]);Br=np.array([np.linalg.inv(REF.R[y])@np.r_[cen(REF,y),1] for y in Q2])[:,:3];k=np.mean([np.linalg.norm(b.R[Q[i+1]][:3,3]-b.R[Q[i]][:3,3])/np.linalg.norm(REF.R[Q2[i+1]][:3,3]-REF.R[Q2[i]][:3,3]) for i in range(0,15,3)])
        T=np.array([(b.R[x]@np.r_[v*k,1])[:3] for x,v in zip(Q,Br)])
        a,t=A.mean(0),T.mean(0);U,S,Vt=np.linalg.svd((T-t).T@(A-a));R_=U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt;sc=(S*[1,1,np.sign(np.linalg.det(U@Vt))]).sum()/((A-a)**2).sum()
        f=lambda p:t+sc*(p-a)@R_.T;print(id,s,'k %.3f scale %.3f turn %.1f move %s left over %.1f mm'%(k,sc,np.degrees(np.arccos(np.clip((np.trace(R_)-1)/2,-1,1))),np.round((f(w[None])[0]-w)*1000),1000*np.linalg.norm(f(A)-T,axis=1).mean()))
        for n,(m,v0,v1) in enumerate(acc):
            wt=b.dom(m,[h]+[x for q in b.hands[s]['F']+[b.hands[s]['T']] for x in q]);side=(v0-0)[:,0]*np.sign(w[0])>0;whole=(wt[side].mean() if side.any() else 0)>.5;g=np.where(side,1. if whole else wt,0.)[:,None];print('   ',m['name'],'whole' if whole else 'part %.2f'%wt.mean());acc[n]=(m,v0,v1+(f(v0)-v0)*g)
    for m,v0,v1 in acc:
        X_=np.linalg.inv(b.R[b.hands['l']['h']]@m['B'][m['bn'].index(b.hands['l']['h'])]);assert np.abs(X_-np.eye(4)).max()<2e-2,X_
        X_=np.linalg.inv(X_);Xi=np.linalg.inv(X_);v=v1@Xi[:3,:3].T+Xi[:3,3];n0=np.fromfile(f'{D}d/{id}/{m["f"]}.n','f4');v.astype('f4').tofile(out+m['f']+'.v');n0.tofile(out+m['f']+'.n');m['b'].astype('i4').tofile(out+m['f']+'.b');J['surf'].append({'name':m['name'],'surf':m['surf'],'f':m['f'],'nv':len(v),'bones':False})
    json.dump(J,open(out+'patch.json','w'))
