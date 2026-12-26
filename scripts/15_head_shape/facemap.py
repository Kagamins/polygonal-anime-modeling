"""facemap.py: the face shadow map after 2AM ("How to Get Perfect 3D Shadows"): eight drawn frames, blended into one picture.
Canvas: u across (0 = middle of the face, +-1 = back of the head), v up. Landmarks lie at fixed places (U, V below), every face is laid on them.
Light comes from +u. Frames a-h: a light almost behind ... d exactly from the side ... h from the front.
Areas: main shade line, light triangle under the far eye, nose shade on the far side, nose light on the near side.
Picture: R = light needed (0-1) when the light is on +u, G = the same mirrored. Pixel is lit when (cos(angle from the front)+1)/2 >= value."""
import numpy as np,cv2
S=1024;U=dict(pupil=.30,corner=.42,side=.74);V=dict(chin=.10,mouth=.25,nose=.385,eye=.53,brow=.63,crown=.95)
px=lambda u,v:(int(round((u*.5+.5)*(S-1)*16)),int(round((1-v)*(S-1)*16)))
def poly(im,P,c):cv2.fillPoly(im,[np.array([px(*p) for p in P],np.int32)],c,lineType=cv2.LINE_8,shift=4)
def smooth(P,n=40):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];c=CubicSpline(t,P);return c(np.linspace(0,t[-1],n)).tolist()
def lit(line):
    """everything on the light's side of a line that runs from the bottom to the top"""
    im=np.zeros((S,S),np.uint8);poly(im,[(1.2,-.1)]+[(line[0][0],-.1)]+line+[(line[-1][0],1.1),(1.2,1.1)],255);return im
NC=(-.052,V['nose']+.012)                                                   # middle of the nose shade, far side
def nose(k,side=-1):
    x,y=NC;w,h=.034*k,.062*k;s=1 if side<0 else -1
    return [(s*(x+.004),y+h),(s*(x-w*.95),y-.1*h),(s*(x-.25*w),y-h),(s*(x+w*.75),y-.25*h)]
TRI=[(-.325,.468),(-.26,.482),(-.17,.497),(-.105,.512),(-.135,.462),(-.195,.402),(-.225,.392),(-.27,.42)]    # Rembrandt triangle: outer tip, along under the eye, inner tip, down, lowest point
def frames():
    F=[];B=V['chin']-.03
    side=lambda u,b=0.,top=None:smooth([(u*.92,B),(u*1.0,V['mouth']),(u*1.02,V['nose']),(u*(1+b),V['eye']),(u*1.0,V['brow']),((top or u*.93),V['crown'])])
    a=lit(side(.70));b=lit(side(.47));c=lit(side(.24))
    for im,k in((a,.55),(b,.8),(c,1.)):poly(im,nose(k,1),255)
    d=lit([(0,B),(0,1.)]);poly(d,TRI,255)
    # e: the light runs from the bridge over the side of the nose into the triangle
    e=lit([(-.012,B)]+smooth([(-.012,V['mouth']-.05),(-.016,V['mouth']+.03),(-.018,NC[1]-.055),(-.020,NC[1]+.0)],12)+smooth([(-.030,NC[1]+.055),(-.075,.476),(-.125,.455),(-.200,.398),(-.232,.388),(-.285,.420),(-.345,.470)],40)+smooth([(-.345,.470),(-.27,.487),(-.17,.505),(-.085,.545),(-.055,.60),(-.075,.72),(-.085,V['crown'])],40))
    poly(e,nose(1.25),0)
    # two more in-betweens (his own advice): without them the blend bulges between e and f, and between c and d
    c2=lit(side(.125));poly(c2,nose(1.05,1),255)
    e1=lit(smooth([(-.095,B),(-.115,.18),(-.125,V['mouth']),(-.128,.335),(-.17,.378),(-.27,.385),(-.355,.435),(-.372,.485),(-.32,.545),(-.235,.61),(-.20,.74),(-.20,V['crown'])],120));poly(e1,nose(1.25),0)
    e2=lit(smooth([(-.24,B),(-.27,V['mouth']),(-.315,.36),(-.385,.45),(-.40,.53),(-.37,.63),(-.345,.76),(-.34,V['crown'])],120));poly(e2,nose(1.2),0)
    f=lit(side(-.48,.02));poly(f,nose(1.1),0);g=lit(side(-.72));poly(g,nose(.85),0);h=np.full((S,S),255,np.uint8);poly(h,nose(.6),0)
    F=[a,b,c,c2,d,e,e1,e2,f,g,h]
    for i in range(1,11):
        # where light has come it stays; only the small nose light of a-c is allowed to be inside anyway
        lost=(F[i-1]>0)&(F[i]==0);F[i]=np.maximum(F[i],F[i-1]);assert lost.mean()<.02,(i,lost.mean())
    return F
ANGLE=[150,125,104,91,80,66,56,48,38,23,9]     # degrees between the face's front and the light at which each frame is reached
def build(soft=2.):
    F=frames();c=(np.cos(np.radians([172]+ANGLE+[0]))+1)/2;F=[np.zeros((S,S),np.uint8)]+F+[np.full((S,S),255,np.uint8)];out=np.ones((S,S),np.float32)
    for i in range(1,len(F)):
        new=(F[i]>0)&(F[i-1]==0)
        din=cv2.distanceTransform((F[i-1]==0).astype(np.uint8),cv2.DIST_L2,5) if F[i-1].any() else np.full((S,S),1e3,np.float32)     # to the light already there
        dout=cv2.distanceTransform((F[i]>0).astype(np.uint8),cv2.DIST_L2,5) if (F[i]==0).any() else np.full((S,S),1e3,np.float32)    # to the shade that stays
        if not F[i-1].any():din=np.maximum(60-dout,1)
        if not (F[i]==0).any():dout=np.maximum(60-din,1)
        t=din/(din+dout);out[new]=(c[i-1]+(c[i]-c[i-1])*t)[new]
    out=cv2.GaussianBlur(out,(0,0),soft);out[int((1-.045)*S):]=1.;return out
if __name__=='__main__':
    m=build();sm=cv2.resize(m,(512,512),interpolation=cv2.INTER_AREA);im=np.dstack([np.zeros_like(sm),sm[:,::-1],sm]);cv2.imwrite('face_shade.png',(im*255+.5).astype(np.uint8))
    F=frames();N=['a','b','c','c2','d','e','e1','e2','f','g','h'];vis=[(q,n) for q,n in zip(F,N)]+[(((m<=(np.cos(np.radians(t))+1)/2)*255).astype(np.uint8),'%d deg'%t) for t in(97,85,73,61,52,43,30)]
    T=[]
    for q,n in vis:t=cv2.cvtColor(cv2.resize(q[:,S//8:-S//8],(240,320)),cv2.COLOR_GRAY2BGR);cv2.putText(t,n,(6,24),0,.8,(0,140,255),2);cv2.rectangle(t,(0,0),(239,319),(90,90,90),1);T.append(t)
    cv2.imwrite('frames.png',np.vstack([np.hstack(T[i:i+6]) for i in(0,6,12)]))
