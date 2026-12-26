# polygonal-anime-modeling / scripts/04_head_vroid/refs.py
# Origin: cast 17 Dec (original file cast/refs.py).
# What: What each reference drawing asks for, in pupil distances (chin, mouth, nose, eye size, slant); softlight option.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P refs.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""what each reference drawing asks for. Distances in pupil distances (d) from the eye line: R chin, m mouth, n nose tip; mw mouth width; ex,ez eye size; tilt outer corner up (deg); mc mouth corners (mm, + up); jw,cw jaw and chin width factors
brow: (dz mm, tilt deg + = angry, length, thickness); iris: colour, size, style; pose: expression shapes baked into the rest face"""
X={
'tripo_protag':dict(S=0.93,eye=1.561,R=1.21,m=.78,n=.54,mw=.40,ex=1.08,ez=1.18,tilt=2,mc=-.2,jw=1.0,cw=1.0,brow=(-7.0,17,1.1,1.1),iris=((.22,.60,.88),1.0,'tall'),skin=(.965,.800,.705)),
'tripo_leon':dict(softlight=1,S=1.07,eye=1.662,sheet='turn_leon.npz',R=1.382,m=.875,n=.50,mw=.53,ex=1.02,ez=.86,fw=.93,tilt=6,mc=-.5,jw=1.0,cw=1.35,brow=(-12.0,20,1.22,2.0),iris=((.36,.70,.88),.80,'ring'),skin=(.960,.780,.665),neck=(.215,.235,.255),pose={'Fcl_EYE_Angry':.7}),
'tripo_cyberagent':dict(S=0.88,R=1.42,m=.85,n=.55,mw=.54,ex=1.02,ez=.98,tilt=2,mc=-1,jw=1.08,cw=1.25,brow=(-5.5,10,1.0,1.4),iris=((.46,.54,.60),.90,'ring'),skin=(.950,.765,.690),lips=1.6),
'tripo_silver':dict(S=0.9,R=1.25,m=.79,n=.50,mw=.38,ex=1.06,ez=1.08,tilt=-1,mc=-.2,jw=1.04,cw=1.15,brow=(-1.0,-2,1.0,.7),iris=((.42,.52,.64),1.0,'tall'),skin=(.955,.830,.780),lips=1.5),
'tripo_griffena':dict(S=0.9,eye=1.537,R=1.23,m=.78,n=.60,mw=.58,ex=1.10,ez=1.18,tilt=5,mc=2.8,jw=1.0,cw=1.05,brow=(-2.5,12,1.0,1.1),iris=((.10,.86,.90),1.0,'glow'),skin=(.965,.815,.735),shadow=(.80,.50,.52)),
'cast_astral':dict(S=0.95,R=1.36,m=.87,n=.62,mw=.64,ex=1.20,ez=1.32,tilt=4,mc=-.3,jw=.98,cw=1.12,brow=(-3.0,17,1.0,1.6),iris=((.46,.60,.74),.72,'ring'),skin=(.965,.775,.655)),
'convict_f':dict(S=0.94,R=1.23,m=.76,n=.53,mw=.70,ex=1.08,ez=1.05,tilt=7,mc=1.6,jw=1.02,cw=1.05,brow=(-10.5,24,1.2,1.4),iris=((.38,.36,.37),.82,'ring'),skin=(.950,.765,.660),neck=(.205,.195,.200),pose={'Fcl_EYE_Angry':.6},smirk=3.6,noline=1),
'convict_m':dict(S=1.04,eye=1.622,R=1.46,m=.92,n=.64,mw=.72,ex=1.05,ez=1.0,tilt=6,mc=-3.4,fw=.96,jw=1.08,cw=1.5,brow=(-11.0,21,1.25,2.5),iris=((.20,.20,.22),.58,'dot'),skin=(.905,.690,.550),neck=(.200,.200,.205),pose={'Fcl_EYE_Angry':.8}),
'npc_innkeeper':dict(S=0.95,R=1.08,m=.72,n=.48,mw=.58,ex=1.05,ez=1.42,tilt=-7,mc=3.8,jw=1.04,cw=1.1,brow=(2.5,-5,1.1,.8),iris=((.34,.21,.155),1.05,'ring'),skin=(.970,.800,.700)),
'npc_tailor':dict(S=0.94,R=1.20,m=.74,n=.50,mw=.50,ex=1.14,ez=1.28,tilt=0,mc=1,jw=1.0,cw=1.05,brow=(-2.5,8,1.15,1.0),iris=((.56,.39,.24),.88,'ring'),skin=(.960,.790,.700),lips=1.4),
'crowd_office':dict(S=0.9,R=1.24,m=.79,n=.54,mw=.46,ex=1.05,ez=1.40,tilt=-5,mc=-.2,jw=1.02,cw=1.05,brow=(1.5,-2,1.1,.7),iris=((.34,.41,.52),1.05,'ring'),skin=(.965,.800,.700)),
'crowd_waitress':dict(S=0.91,R=1.30,m=.83,n=.56,mw=.56,ex=1.05,ez=1.42,tilt=-6,mc=3.4,jw=1.0,cw=1.05,brow=(2.5,-5,1.1,.7),iris=((.33,.205,.15),1.05,'ring'),skin=(.965,.790,.680)),
'crowd_teen':dict(S=0.98,sheet='turn_teen.npz',nose_own=1.,R=1.35,m=.835,n=.575,mw=.725,ex=1.06,ez=1.58,fw=1,tilt=0,mc=1.0,jw=1.0,cw=1.0,brow=(-7,19,1.15,1.7),iris=((.13,.40,.39),.84,'ring'),skin=(.968,.780,.662),neck=(.215,.220,.240)),
'crowd_kid':dict(S=0.86,R=1.29,m=.82,n=.57,mw=.60,ex=1.04,ez=1.26,tilt=-2,mc=1.8,jw=1.0,cw=1.05,brow=(-5,15,1.1,1.2),iris=((.42,.52,.56),.95,'ring'),skin=(.960,.770,.650)),
'grunt_f_spike':dict(S=0.97,R=1.28,m=.80,n=.53,mw=.58,ex=1.04,ez=1.20,tilt=8,mc=-2.2,jw=1.0,cw=1.1,brow=(-6.0,20,1.0,1.5),iris=((.45,.66,.70),.74,'ring'),skin=(.960,.800,.700),noline=1,pose={'Fcl_EYE_Angry':.7}),
'police_f_chief':dict(S=1.05,R=1.21,m=.79,n=.56,mw=.48,ex=1.10,ez=1.42,tilt=-4,mc=0,jw=1.0,cw=1.05,brow=(.5,3,1.0,.6),iris=((.30,.55,.80),.86,'ring'),skin=(.965,.790,.680)),
'tripo_solia':dict(R=1.25,m=.79,n=.55,mw=.44,ex=1.05,ez=1.14,tilt=2,mc=-.4,jw=1.0,cw=1.0,brow=(0,0,1,1),iris=((.42,.28,.22),1.0,'ring'),skin=(.965,.790,.690)),
'tripo_vicky':dict(R=1.2,m=.75,n=.55,mw=.63,ex=1.08,ez=1.02,tilt=5,mc=2.4,smirk=1.4,noline=1,jw=1.0,cw=1.0,brow=(0,0,1,1),iris=((.25,.66,.66),.95,'ring'),iris2=[(.56,.17,.35),(.25,.68,.68)],skin=(.960,.800,.715),pose={'Fcl_EYE_Angry':.5}),
}
X['npc_oracle']=dict(X['cast_astral'])
