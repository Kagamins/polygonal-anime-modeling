import json,numpy as np,cv2,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
R='work/redo/n_jef/'
def load():
    J=json.load(open(R+'pack.json'));O={}
    for p in J['parts'][:7]:
        r=lambda e,t,c:np.fromfile(R+p['f']+e,t).reshape(-1,c)
        O[p['name']]=dict(v=r('.v','f4',3).astype(float),n=r('.n','f4',3).astype(float),uv=r('.uv','f4',2),uv2=r('.uv2','f4',2) if p['name']=='01 Skull' else None,f=r('.i','i4',3)[:,::-1],b=r('.b','i4',4),w=r('.w','f4',4).astype(float),s={a:r('.s%02d'%i,'f4',3).astype(float) for i,a in enumerate(p['shapes'])},mat=p['mat'])
    return O
if __name__=='__main__':
    import os;os.chdir('work/redo')
    from build import *
    l=L('jef');print('x0 chin e iris z',l.x0,l.chin,l.e,l.gr[:,2].mean());import build as B_;B_.prepare('jef')
    json.dump(dict(x0=l.x0,chin=l.chin,e=l.e,z=float(l.gr[:,2].mean()-B_.prepare('jef')*l.e)),open('work/jef/place.json','w'))
