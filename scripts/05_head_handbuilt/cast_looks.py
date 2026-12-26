# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_looks.py
# Origin: cast (original file hb/looks.py).
# What: Colours and small choices per character.
# Paths to set (relative to the folder you run from): work/hb/scalp.json
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_looks.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""colours and small choices per character (sRGB 0..1). line = where the scalp colour starts: angle round the head, mm above the eye line"""
import json,os,sys; from cast_specs import new,RX,r as _r; RXs=_r['skin']; from cast_neck_rings import SUIT,COL,BROW
LINE=[(3.1416,-50),(2.2,-50),(2.05,-20),(1.95,0),(1.85,18),(1.60,30),(1.40,42),(1.15,56),(.95,66)]
L=dict(
tripo_cyberagent=dict(line=[(3.1416,-50),(2.2,-50),(2.05,-20),(1.95,0),(1.85,18),(1.60,36),(1.40,60),(1.15,84),(.95,96)],iris=(.46,.54,.60),blush=.10,lipc=(.800,.500,.470)),tripo_silver=dict(iris=(.40,.48,.66),istyle='ring',blush=.16,lipc=(.885,.640,.620)),tripo_griffena=dict(iris=(.10,.86,.90),istyle='glow',wing=1.3),cast_astral=dict(iris=(.46,.60,.74),wing=.5,crease=0),convict_f=dict(iris=(.28,.26,.27),wing=1.5),convict_m=dict(iris=(.20,.20,.22),istyle='dot',wing=.6,corner=.4),
npc_innkeeper=dict(iris=(.31,.18,.13),blush=.22),npc_tailor=dict(iris=(.52,.34,.18),wing=1.2,blush=.12),crowd_office=dict(iris=(.27,.33,.43),blush=.15),crowd_waitress=dict(iris=(.31,.19,.13),blush=.22),crowd_teen=dict(iris=(.10,.34,.34)),crowd_kid=dict(iris=(.32,.41,.46)),grunt_f_spike=dict(iris=(.45,.62,.66),wing=.8),police_f_chief=dict(iris=(.28,.52,.80),blush=.10),
tripo_solia=dict(iris=(.34,.20,.15),wing=1.2,blush=.08),crowd_scientist=dict(iris=(.18,.48,.34),blush=.10),npc_warden=dict(iris=(.35,.50,.58),istyle='dot',wing=.5,corner=.3,crease=1.4,brow=(.25,.20,.14)),police_f_riot=dict(iris=(.36,.46,.55),brow=(.36,.24,.17)),police_m_chief=dict(iris=(.28,.50,.46),wing=.6,corner=.4,brow=(.20,.15,.12)),crowd_elder=dict(open=False,tuck=(90,140),browk=1.35,iris=(.18,.16,.17),istyle='dot',wing=.3,corner=.2,brow=(.42,.30,.24)),crowd_mechanic=dict(open=False,tuck=(40,64),browk=1.2,iris=(.30,.33,.35),istyle='dot',wing=.3,corner=.2,brow=(.28,.27,.26)),cast_monk=dict(tuck=(14,30),iris=(.24,.20,.18),istyle='dot',wing=.8,corner=.4,brow=(.12,.11,.13)),
police_m_cop=dict(iris=(.25,.45,.55),wing=.6,corner=.4),police_f_cop=dict(iris=(.25,.42,.62),brow=(.16,.36,.36),blush=.1),crowd_comms=dict(iris=(.20,.46,.44)),crowd_heavy=dict(iris=(.35,.30,.26),istyle='dot',wing=.5,corner=.3),police_m_riot=dict(iris=(.32,.38,.46),istyle='dot',wing=.5,corner=.3),crowd_tech=dict(iris=(.40,.46,.54),wing=.5,corner=.4),police_m_ranger=dict(iris=(.25,.42,.70)),tripo_vicky=dict(iris=[(.25,.68,.68),(.60,.18,.38)],wing=1.3))
L['npc_oracle']=L['cast_astral']; L['npc_sensei']=L['cast_monk']
def look(n):
    q=dict(L.get(n,{})); P=json.load(open('work/hb/scalp.json')) if os.path.exists('work/hb/scalp.json') else {}
    q.setdefault('iris',RX[n]['iris'][0] if not new else None); q.setdefault('scalp',P.get(n,(.15,.14,.16))); q.setdefault('line',LINE); q.setdefault('brow',BROW.get(n,(.16,.13,.12))); sk=RX[n]['skin'] if not new else (.9,.7,.6)
    if n in ('crowd_elder','crowd_tech','crowd_mechanic','npc_warden'): q['line']=[(3.1416,-50),(2.2,-50),(2.05,-20),(1.95,40),(1.85,130),(1.6,140),(1.4,140),(1.15,140),(.95,140)]; q['scalp']=tuple(RXs)
    if n in ('police_m_riot','police_m_cop','police_f_riot','crowd_heavy','police_f_cop','police_m_ranger','crowd_comms'): q['line']=[(3.1416,-50),(2.2,-50),(2.05,-20),(1.95,0),(1.85,14),(1.60,22),(1.40,30),(1.15,36),(.95,40)]
    if 'neck' not in q: c=COL.get(n,"'suit'"); q['neck']=sk if c.startswith("'skin'") else (RX.get(n,{}).get('neck') or SUIT.get(n,(.09,.09,.10)))
    return q
