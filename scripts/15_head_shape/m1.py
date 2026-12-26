# the heads used in the test: file and name of the iris mesh. Change U and H
import numpy as np,sys;sys.path.insert(0,'.');from headlib import *
U='project/models/'
H=dict(scarlet=('scarlet/scarlet.glb','01 Gaze'),silver=('silver_full_rebuild/Silver_full_rebuild.glb','01 Gaze'),cyber=('cyberagent_full_rebuild/Cyber_Agent_full_rebuild.glb','01 Gaze'),solia=('cast_2am_test/Solia_2am.glb','01 Amber gaze'),mike=('cast_2am_test/Mike_2am.glb','01 Azure gaze'))
for k,(p,g) in H.items():
    G=Glb(U+p);S,F=G.part('01 Skull');E,_=G.part(g);b,_=G.part('01 Brows')
    print(k,'skull',S.min(0).round(3),S.max(0).round(3),'iris',E.min(0).round(3),E.max(0).round(3),'brow',b.min(0).round(3),b.max(0).round(3))
