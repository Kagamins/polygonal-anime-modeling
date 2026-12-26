# now and test side by side
import sys;exec(open('jaw_check.py').read().split("if __name__")[0]);import cv2;exec(open('m2.py').read().split('R={}')[0]);from jawface import TARGET;rows=[]
for a in sys.argv[2:]:
    k,q=a.split(':');G=Glb(U+H[k][0]);S,F=G.part('01 Skull');E,_=G.part(H[k][1]);s0,s1,_=R_.weld(S,F);fr=fc.frame(s0,s1,E);z=np.load(q);v,f=z['v'],z['f'];w,_,_=rep(k+' '+q,v,f,E,fr);T=PchipInterpolator(*TARGET[k]) if 0 else None
    c=np.array([fr['x0'],fr['chin']+.62*fr['e'],.01]);rows.append(np.hstack([shade(p,t,y,c=c,half=.095,mm=.00045)[0] for p,t in((s0,s1),(v,f)) for y in(0,-40,-90)]))
cv2.imwrite(sys.argv[1],np.vstack(rows))
