# polygonal-anime-modeling / scripts/04_head_vroid/land.py
# Origin: cast 17 Dec (original file cast/land.py).
# What: Feature positions of each character read off a front render of the original model.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P land.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""where the features of the character's own face sit. Read off a front render of the original model: (view height m, view centre z), pupils x, eye line, nose tip, mouth, mouth width, chin, in px of 600; `Rr` = eye line to chin in the drawing (pupil distances)"""
V=dict(tripo_protag=(.32400,1.54480),tripo_cyberagent=(.30658,1.55337),tripo_silver=(.31355,1.54687),tripo_griffena=(.31355,1.52132),tripo_leon=(.37277,1.64336),cast_astral=(.33097,1.52252),convict_f=(.32748,1.45078),convict_m=(.36232,1.60388),npc_innkeeper=(.33097,1.45960),npc_tailor=(.32748,1.50378),crowd_office=(.31355,1.46387),crowd_waitress=(.31703,1.41261),crowd_teen=(.34142,1.26761),crowd_kid=(.29961,1.21988),grunt_f_spike=(.33794,1.54810),police_f_chief=(.36581,1.48884))
L=dict(tripo_protag=(170,247,332,364,74,440,1.21),tripo_cyberagent=(134,249,338,366,80,446,1.46),tripo_silver=(144,265,332,370,62,438,1.25),tripo_griffena=(150,265,345,380,80,445,1.23),tripo_leon=(139,270,355,383,86,460,1.45),cast_astral=(160,220,323,360,96,435,1.36),convict_f=(170,252,358,378,122,460,1.24),convict_m=(130,307,385,417,92,493,1.48),npc_innkeeper=(150,240,332,358,90,438,1.0),npc_tailor=(160,245,338,375,80,447,1.21),crowd_office=(157,248,322,362,68,435,1.27),crowd_waitress=(168,271,335,380,88,448,1.30),crowd_teen=(163,228,320,365,112,450,1.33),crowd_kid=(152,286,360,390,90,450,1.31),grunt_f_spike=(150,238,335,372,90,448,1.29),police_f_chief=(155,226,325,365,74,438,1.22))
V.update(tripo_solia=(.324,1.535),tripo_vicky=(.34142,1.48574)); L.update(tripo_solia=(153,239,325,366,68,423,1.25),tripo_vicky=(169,244,340,365,92,440,1.2))
V['npc_oracle'],L['npc_oracle']=V['cast_astral'],L['cast_astral']
def feat(n,to_s,X0):
    """all in the painting frame (metres): half pupil distance, eye line z, and nose, mouth, chin below it, mouth half width"""
    H,cz=V[n]; d,e,no,mo,mw,ch,Rr=L[n]; p=H/600; z=lambda y:cz+(300-y)*p; k=to_s((X0+1,0,0))[0]-to_s((X0,0,0))[0]; zs=lambda y:to_s((X0,0,z(y)))[2]
    Ro=(ch-e)/d; R=.5*Ro+.5*Rr; chz=zs(ch); ds=d*p*k; ez=chz+R*ds; f=R/Ro; from refs import X as RX; rf=RX.get(n,{}); nn_,mm_=(no-e)/d*f,(mo-e)/d*f; k2=R/max(rf.get('R',R),.1); nn_=.5*nn_+.5*rf.get('n',nn_)*k2; mm_=.5*mm_+.5*rf.get('m',mm_)*k2; ny,my=ez-nn_*ds,ez-mm_*ds
    if rf.get('sheet'): R=rf['R']; ez=chz+R*ds; ny,my=ez-rf['n']*ds,ez-rf['m']*ds; mw=rf['mw']*ds/(p*k)
    return dict(h=ds/2,ds=ds,eye=ez,nose=ny,mouth=my,chin=chz,mw=mw*p*k/2,R=R)
