# whole order for Silver and Cyber Agent: python build3.py 1 silver cyber
import sys,types;exec(open('jaw_check.py').read().split("if __name__")[0]);import cv2;from jawface import *
V=sys.argv[1];src=open(f'fn_tmp{V}.py').read();exec(src.split("if __name__=='__main__':")[0])
body=src.split("if __name__=='__main__':")[1];body='\n'.join(l[4:] for l in body.split('\n')[1:])
body=body.replace("for k in('silver','cyber'):","for k in KS:").replace("fr=fc.frame(v,f,E);e=fr['e'];X=","fr=fc.frame(v,f,E);v,f,ji=jawface(k,v,f,fr);print('   cheek moved up to %.1f mm, mouth nose eyes %.2f mm'%(ji['moved'],ji['held']));e=fr['e'];X=").replace("_head2_c'+V+'.npz",f"_head4_{V}.npz").replace("t2_c'+V+'.jpg","t3.jpg")
body=body.replace('(back_<lim)','((back_<lim)|(h<1.0))').replace('hair=hv[np.unique(hf)])','hair=hv[np.unique(hf)],clean=True)');i0_=body.index('cs=[];');i1_=body.index('a,b=cs;');body=body[:i0_]+"cs=[int(np.where(L==ji['edge'][q])[0][0]) for q in(0,-1)];"+body[i1_:];import re;body=re.sub(r"'_head2[^']*'","'_head4_'+V+'.npz'",body);body=re.sub(r"'t2[^']*'","'t3.jpg'",body)
body=body.replace("np.savez(k+","v3=tuck(k,v3,fr,np.arange(m0,len(v3)));v3=tuck(k,v3,fr,np.arange(m0),0.);np.savez(k+",1)
KS=tuple(sys.argv[2:]);exec(body)
