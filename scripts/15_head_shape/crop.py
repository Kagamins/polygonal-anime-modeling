import cv2,sys
d=cv2.imread('work/jef/d.jpg')
def g(n,x0,y0,x1,y1,s,step=20):
    c=cv2.resize(d[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    for x in range((x0//step+1)*step,x1,step):
        cv2.line(c,((x-x0)*s,0),((x-x0)*s,c.shape[0]),(200,120,0) if x%100 else (0,0,255),1);cv2.putText(c,str(x),((x-x0)*s+2,12),0,.42,(200,0,0),1)
    for y in range((y0//step+1)*step,y1,step):
        cv2.line(c,(0,(y-y0)*s),(c.shape[1],(y-y0)*s),(200,120,0) if y%100 else (0,0,255),1);cv2.putText(c,str(y),(2,(y-y0)*s-2),0,.42,(200,0,0),1)
    cv2.imwrite(n,c)
if __name__=='__main__':
    g('c_arm.jpg',430,195,640,505,5);g('c_leg.jpg',345,460,515,865,4);g('c_legs.jpg',695,500,915,860,4);g('c_back.jpg',1090,160,1440,540,4);g('c_legb.jpg',1280,460,1450,865,4);g('c_headb.jpg',1200,50,1330,215,7,10)
