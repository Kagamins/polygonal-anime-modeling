# From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). Prints knuckle places, bone lengths and thickness as parts of the hand length.
# Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from sheet import *
def info(b,s='l'):
    h=b.hands[s];w,f,l,_=frame(b,s);u=back(b,s);o=[];tips=[]
    for q in h['F']+([h['T']] if h['T'] else []):
        p=[b.R[x][:3,3]-w for x in q[:3]];d=nz(p[2]-p[1]);t=0;g=[]
        for m in b.m:
            v=b.rest(m)-w
            for k in range(3):
                a=b.dom(m,[q[k]])>.6
                if a.any():
                    e=(p[k+1]-p[k]) if k<2 else (p[2]-p[1]);e=nz(e);r=v[a]-p[k];r=r-np.outer(r@e,e);g.append((k,np.percentile(np.linalg.norm(r,axis=1),80)))
                if k==2 and a.any():t=max(t,((v[a]-p[2])@d).max())
        G=[max([x for kk,x in g if kk==k] or [0]) for k in range(3)]
        o.append((np.array([p[0]@f,p[0]@l,p[0]@u]),np.linalg.norm(p[1]-p[0]),np.linalg.norm(p[2]-p[1]),t,G,p[2]@f+t*(d@f)))
    return o
if __name__=='__main__':
    for id in sys.argv[1:]:
        b=Body(id);I=info(b);L=I[min(1,len(I)-2)][5];print(id,'L %.0f'%(L*1000))
        for k,(p,a,c,t,G,_) in enumerate(I):print('   ','IMRP'[k] if k<len(I)-1 else 'T','root f %.3f l %.3f u %.3f | %.3f %.3f %.3f | girth %.3f %.3f %.3f | tip %.3f'%(*(p/L),a/L,c/L,t/L,*(np.array(G)/L),_/L))
