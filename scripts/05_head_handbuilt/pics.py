# polygonal-anime-modeling / scripts/05_head_handbuilt/pics.py
# Origin: Leon (original file lk/pics.py).
# What: Comparison pictures.
# Local imports: cage (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): project/game/assets/characters/tripo_leon.glb, /tmp/cmp.jpg
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P pics.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

import numpy as np,cv2,json,struct
from PIL import Image,ImageDraw,ImageFont
from single_cage import *; from view import draw
F=lambda s,b=True:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
def sheet(tiles,w,h,cols,out,fs=34):
    n=len(tiles); rows=(n+cols-1)//cols; o=Image.new('RGB',(cols*(w+12)-12,rows*(h+62)),'white'); d=ImageDraw.Draw(o)
    for i,(im,t) in enumerate(tiles): x,y=(i%cols)*(w+12),(i//cols)*(h+62); o.paste(im.convert('RGB').resize((w,h),Image.LANCZOS),(x,y+56)); d.text((x+w/2,y+28),t,font=F(fs),fill='black',anchor='mm')
    o.save(out)
c=Image.open('/tmp/cmp.jpg'); cut=lambda i,j:c.crop((i*900,j*900,i*900+900,j*900+900))
sheet([(cut(0,0),'Sheet with ears, front'),(cut(1,0),'New head, front'),(cut(2,0),'Laid over each other'),(cut(0,1),'Sheet with ears, side'),(cut(1,1),'New head, side'),(cut(2,1),'Laid over each other')],800,800,3,'1_bald_head_vs_sheet.png')
g=lambda v,e:Image.open(f'g_{v}_{e}.png')
sheet([(g(v,e),t+', '+n) for e,n in (('rest','front'),('q34','3/4'),('ear','side')) for v,t in (('old','In the game now'),('now','VRoid-based'),('poly','Hand-built'))],600,600,3,'2_comparison_godot.png',30)
sheet([(g('poly',e),t) for e,t in (('rest','Rest'),('angry','Angry'),('sorrow','Sad'),('joy','Joy'),('blink','Blink'),('talk','Talk'))],600,600,3,'3_expressions_godot.png')
P,FF,GG,tw=mirror(); im=lambda az:Image.fromarray(cv2.cvtColor(draw(P,FF,GG,az,Z=900,s=3300,c=(0,-.05,1.645)),cv2.COLOR_BGR2RGB)); sheet([(im(0),'Front'),(im(32),'3/4'),(im(90),'Side')],900,900,3,'4_edge_flow.png')
# numbers
Z=np.load('mesh.npz'); K=Z['K'][0]; ok=np.zeros(len(K),bool)
for f,gr in zip(Z['F'],Z['G']):
    if gr not in ('ear','neck','under'): ok[f]=True
S=.638e-3; T=np.load('../cast/turn_leon.npz'); ed=[]
E=[(a,b) for f,gr in zip(Z['F'],Z['G']) if gr not in ('ear','neck','under') for a,b in zip(f,np.roll(f,-1))]; E=np.array(E)
def wid(z): p,q=K[E[:,0]],K[E[:,1]]; m=(p[:,2]-z)*(q[:,2]-z)<0; t=(z-p[m,2])/(q[m,2]-p[m,2]); return np.abs(p[m,0]+t*(q[m,0]-p[m,0])).max()
for z,w in zip(T['z'],T['w']):
    if -.6<z<1.3: ed.append((z,(wid(ZE-z*136*S)-(w*136-1.5)*S)*1e3))
ed=np.array(ed); print('front outline off the sheet, mm: mean',np.abs(ed[:,1]).mean().round(2),'worst',np.abs(ed[:,1]).max().round(2))
def L(p): b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n])
a=L('project/game/assets/characters/tripo_leon.glb'); b=L('tripo_leon_poly.glb'); f=lambda g:{n['name']:(n.get('translation',[0,0,0]),n.get('rotation',[0,0,0,1]),n.get('scale',[1,1,1])) for n in g['nodes']}; A,B=f(a),f(b); J=lambda g:[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
print('bones same',set(J(a))==set(J(b)),len(J(b)),'rest diff',max(np.abs(np.concatenate([np.array(x)-np.array(y) for x,y in zip(A[n],B[n])])).max() for n in J(b)),'clips same',sorted(x['name'] for x in a['animations'])==sorted(x['name'] for x in b['animations']),[(m['name'],len(m['primitives'][0].get('targets',[]))) for m in b['meshes']])
