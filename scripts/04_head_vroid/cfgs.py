# polygonal-anime-modeling / scripts/04_head_vroid/cfgs.py
# Origin: cast 17 Dec (original file cast/cfgs.py).
# What: One settings block per character (CH=<name>).
# Local imports: refs (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/cast/, work/cast/crowd_teen_src.blend, work/ig/ig.blend, work/vk/vk.blend
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cfgs.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""one settings block per character; pick with CH=<name>. Lengths in metres, character's own frame (Z up, facing -Y)"""
import os,colorsys,numpy as np
R=lambda a,b:list(range(a,b+1))
C_={
'tripo_protag':dict(shz=1.556,S=1.0,CHIN=1.470,Y0=.0082,face=[18],fid=18,hair=[25],clean=[25],ears=True,neck=(.0405,.042,.044,1.412),cols=['suit']*6,suit=(.085,.085,.100),male=True,iris='blue',brow=(.115,.215,.400),bt=1.15),
'tripo_cyberagent':dict(cleanz=(0,1.618),cleanx=.080,S=.93,CHIN=1.483,Y0=-.0541,face=[14,15,16,26],fid=16,hair=[19,20,11],fitneck=True,clean=[19,20],warm=1.07,dirt=.045,ears=False,neck=(.030,-.026,.031,1.437),cols=['skin']*6,suit=(.1,.1,.1),male=False,iris='violet',brow=(.255,.200,.290),bt=.80),
'tripo_silver':dict(S=.95,CHIN=1.475,Y0=-.0433,face=[11]+R(18,44)+[69,70,71],fid=22,hair=[49,53,54,55,56,63,64,15,72],ears=False,neck=(.0345,-.016,.038,1.438),cols=['skin','skin','rim','suit','suit','suit'],suit=(.560,.560,.590),tone=(.800,.690,.655),male=False,iris='red',brow=(.300,.295,.320),bt=1.0),
'tripo_griffena':dict(S=.95,CHIN=1.448,Y0=-.1401,face=[10,11,14,15]+R(18,26),fid=10,hair=[40,16,17],ears=False,neck=(.048,-.106,.046,1.385),cols=['suit']*6,suit=(.095,.095,.110),male=False,iris='gold',slit=True,brow=(.430,.310,.130),bt=.95),
'tripo_leon':dict(also=.11,S=1.15,CHIN=1.55,Y0=-.0731,face=[11]+R(17,27)+[46,47],fid=19,hair=[42],clean=[42],skinclean=True,ears=True,earbase=.0735,earflat=.16,neck=(.066,-.014,.064,1.500),cols=['suit']*6,suit=(.070,.072,.105),male=True,iris='blue',brow=(.110,.220,.420),bt=1.15),
'convict_f':dict(S=1.0,CHIN=1.375,Y0=-.0020,face=[5],fid=5,hair=[1,22,26],clean=[1],any=.16,ears=False,neck=(.040,.046,.042,1.328),cols=['suit']*6,suit=(.310,.290,.280),male=False,iris='brown',brow=(.300,.060,.080),bt=1.0),
'npc_innkeeper':dict(skinclean=True,earflat=.45,S=1.0,CHIN=1.384,Y0=.0110,face=[48],fid=48,hair=[1,6],clean=[1],ears=True,neck=(.034,.054,.042,1.364),cols=['suit']*6,suit=(.400,.405,.440),male=False,iris='brown',brow=(.270,.130,.090),bt=.85),
'crowd_waitress':dict(clean=[[7],[12],[13]],skinclean=True,S=.96,CHIN=1.340,Y0=-.0800,keep=1.322,face=[1,9,11,15,21,22],fid=1,hair=[7,8,12,14,16],ears=True,earflat=.6,neck=(.0310,-.038,.0360,1.310),cols=['suit']*6,suit=(.300,.300,.320),male=False,iris='grey',brow=(.250,.140,.100),bt=.85),
'crowd_teen':dict(S=1.06,CHIN=1.187,Y0=-.0388,face=[15],fid=15,src='work/cast/crowd_teen_src.blend',hair=[18,13,14,6,7],ears=False,neck=(.036,.008,.036,1.165),cols=['suit']*6,suit=(.110,.120,.130),male=True,iris='grey',brow=(.200,.200,.205),bt=1.15),
'npc_tailor':dict(S=1.0,CHIN=1.428,Y0=-.0634,face=[],split=[15],fid=15,hair=[15,4,5,7,8],clean=[15],skinclean=True,ears=False,neck=(.032,-.020,.034,1.400),cols=['suit']*6,suit=(.075,.070,.090),male=False,iris='brown',brow=(.190,.130,.240),bt=.85),
'crowd_office':dict(clean=[([13,34],1.425,9),([13],0,1.425,0,.056,.075),([13],0,1.425,.056,9,9)],warm=1.12,dirt=.065,S=.95,CHIN=1.392,Y0=-.0113,face=[],split=[13],fid=13,hair=[13,34,10,24,22],ears=False,neck=(.030,.030,.032,1.362),cols=['suit']*6,suit=(.300,.310,.350),male=False,iris='blue',brow=(.260,.170,.130),bt=.80),
'crowd_kid':dict(shz=1.556,S=.91,CHIN=1.151,Y0=.0123,face=[],split=[1],fid=1,hair=[1,5,6,11,12],clean=[1],skinclean=True,ears=False,neck=(.030,.040,.032,1.128),cols=['suit']*6,suit=(.130,.130,.150),male=True,iris='grey',brow=(.290,.180,.110),bt=1.0),
'convict_m':dict(temple=([(-.014,-.016),(.006,-.027),(.026,-.037),(.042,-.052),(.060,-.095)],(.222,.232,.220)),S=1.13,CHIN=1.503,Y0=-.0260,face=[],split=[2],fid=2,hair=[2],clean=[2],skinclean=True,ears=False,neck=(.048,.010,.050,1.470),cols=['suit']*6,suit=(.290,.285,.290),male=True,iris='brown',brow=(.130,.125,.130),bt=1.25),
'npc_oracle':dict(nape=1,S=1.01,CHIN=1.446,Y0=-.1345,face=[],split=[1],fid=1,hair=[1,19,43],clean=[1],skinclean=True,pale=True,ears=False,neck=(.034,-.088,.036,1.430),cols=['suit']*6,suit=(.080,.085,.120),male=True,iris='blue',brow=(.120,.120,.160),bt=1.0),
'cast_astral':dict(nape=1,clean=[0],skinclean=True,cleany=.012,dangle=False,S=1.01,CHIN=1.446,Y0=-.1345,face=[],split=[0],fid=0,hair=[0],odd=False,ears=False,neck=(.034,-.088,.036,1.430),cols=['suit']*6,suit=(.080,.085,.120),male=True,iris='blue',brow=(.120,.120,.160),bt=1.0),
'grunt_f_spike':dict(maskx=.088,S=1.02,CHIN=1.471,Y0=-.0101,face=[],split=[1],fid=1,hair=[1],clean=[1],skinclean=True,ears=False,neck=(.035,.046,.036,1.445),cols=['suit']*6,suit=(.160,.155,.185),male=False,iris='blue',brow=(.170,.150,.210),bt=1.0),
'police_f_chief':dict(tuckz=1.645,S=1.13,CHIN=1.403,Y0=-.1520,face=[2],fid=2,hair=[14,8],clean=[14],skinclean=True,ears=False,neck=(.046,-.083,.052,1.378),cols=['suit']*6,suit=(.110,.130,.260),male=False,iris='blue',brow=(.160,.190,.330),bt=1.0),
'tripo_solia':dict(S=.93,CHIN=1.4655,Y0=-.0100,X0=0.0,face=[10],fid=10,hair=[9],ears=True,earflat=.8,neck=(.0385,.0395,.0365,1.430),cols=['suit']*6,suit=(.095,.095,.110),male=False,iris='brown',brow=(.300,.085,.095),bt=1.0,old=('work/ig/ig.blend',[10])),
'tripo_vicky':dict(nape=1,temple=([(-.004,.000),(.010,-.010),(.026,-.030),(.044,-.056),(.062,-.095)],(.870,.840,.785)),S=.98,CHIN=1.4125,Y0=-.1475,X0=.0036,face=[24],fid=24,hair=[5,35,39,40],ears=False,neck=(.0440,-.0800,.0470,1.3780),cols=['suit']*6,suit=(.095,.095,.110),male=False,iris='blue',brow=(.420,.360,.310),bt=1.0,old=('work/vk/vk.blend',[24,25,26,27,28])),
}
n=os.environ['CH']; c=C_[n]; D=f'work/cast/{n}_'; SRC=c.get('src',f'work/cast/{n}.blend')
from refs import X as RX_
if n in RX_:
    for a_,b_ in (('neck','suit'),('skin','tone')):
        if a_ in RX_[n]: c[b_]=RX_[n][a_]
S,CHIN,Y0=c['S'],c['CHIN'],c['Y0']; X0=c.get('X0',.0037); K=S/.93; A=np.array((0,-.010,1.4655)); B=np.array((X0,Y0,CHIN))
to_v=lambda p:(np.asarray(p,float)-A)*K+B
to_s=lambda p:(np.asarray(p,float)-B)/K+A
BLUE=((.020,.110,.270),(.045,.270,.530),(.090,.430,.740),(.170,.610,.900),(.270,.720,.960),(.520,.880,1),(.030,.250,.510),(.010,.045,.110),(.030,.130,.270),(.740,.950,1),(.020,.050,.120))
def PX(im):
    '''image pixels without the huge Python list'''
    a=np.empty(len(im.pixels),np.float32); im.pixels.foreach_get(a); return a
def pal(k):
    if not isinstance(k,str):
        h,s,v=colorsys.rgb_to_hsv(*k); o=[]
        for q in BLUE: a,b,e=colorsys.rgb_to_hsv(*q); f=min(1,b/.80); o.append(colorsys.hsv_to_rgb(h,min(1,s*f),min(1,(e/.80)**.85*v) if e<.85 else 1-(1-e)*.6-(1-v)*.25))
        return tuple(o)
    if k=='blue': return BLUE
    h0,h1,sm,vm={'violet':(.745,.775,.80,.97),'red':(.985,1.015,1.0,.97),'gold':(.065,.130,1.02,1.0),'brown':(.020,.070,.82,.56),'green':(.36,.42,.8,.85),'grey':(.60,.62,.22,.86),'teal':(.48,.50,.95,.95)}[k]; o=[]
    for q in BLUE: h,s,v=colorsys.rgb_to_hsv(*q); o.append(colorsys.hsv_to_rgb((h0+(h1-h0)*v)%1,min(1,s*sm),v**.92*vm))
    return tuple(o)

def facemask(me,pid):
    """which faces of the old model go: the face's part ids, above `keep` for the part that also holds the chest, or the split mask"""
    import os
    m=np.isin(pid,c['face'])
    if 'keep' in c: z=np.array([p.center.z for p in me.polygons]); m&=~((pid==c['fid'])&(z<c['keep']))
    if 'split' in c: m|=np.load(D+'mask.npy')
    return m
