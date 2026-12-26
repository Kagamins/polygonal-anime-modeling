# From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). Before and after pictures of the same body.
# Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
# ba.py out ids : before | after, open and in the game's fist
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from sheet import *
def five(id,d,sp,W=200,H=165):
    b=Body(id,d);P=b.poses;p1='punch_cross_fit@1' if 'punch_cross_fit@1' in P else 'attack@1'
    im=np.hstack([hand(b,'l',b.R,W,H,'top',sp),hand(b,'l',b.R,W,H,'side',sp)]+[hand(b,'l',P[p1],W,H,m,sp) for m in('top','side','palm')]);cv2.putText(im,f'{id} {"before" if d=="d" else "after"}',(6,14),0,.45,(20,20,20),1,cv2.LINE_AA);im[-1]=200;im[:,-2:]=110;return im
if __name__=='__main__':
    R=[]
    for i in sys.argv[2:]:sp=spanof(Body(i));R.append(np.hstack([five(i,'d',sp),five(i,'e',sp)]))
    cv2.imwrite(sys.argv[1],np.vstack(R))
