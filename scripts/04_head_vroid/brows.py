# polygonal-anime-modeling / scripts/04_head_vroid/brows.py
# Origin: cast (original file cast/brows.py).
# What: Eyebrows as drawn: centre line and thickness.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P brows.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""eyebrows as drawn: centre line of the brow on the left of the picture, outer end -> nose, and its thickness there; px of the reference crop (pupils at 225 and 375, eye line 270)"""
B=dict(
tripo_leon=([(169, 226), (208, 229), (246, 240), (272, 252)],[2,8,12,10]),convict_m=([(163,219),(194,216),(232,238),(277,267)],[3,14,17,13]),convict_f=([(163,205),(205,228),(240,248),(271,264)],[1.5,6,8,5]),
tripo_protag=([(184,222),(212,224),(238,236),(262,249)],[2,6.5,7,6]),tripo_cyberagent=([(180,234),(212,222),(242,228),(268,236)],[2.5,7,8.5,8]),tripo_silver=([(182,230),(214,221),(236,223),(254,228)],[1.5,4,4,3]),tripo_griffena=([(170,226),(200,216),(228,226),(252,240)],[1.5,4,5,4]),
cast_astral=([(170,214),(205,220),(240,240),(270,260)],[2,9,10,8]),npc_innkeeper=([(178,216),(206,199),(234,198),(260,206)],[1.5,4,5,4]),npc_tailor=([(180,217),(208,214),(238,224),(264,237)],[1.5,5,6,5]),crowd_office=([(176,224),(204,208),(230,208),(252,215)],[1.5,4,4,3]),crowd_waitress=([(176,216),(204,200),(230,202),(252,212)],[1.5,4,4,3]),
crowd_teen=([(164,199),(200,213),(233,231),(261,253)],[3,10,13,9]),crowd_kid=([(180,218),(206,220),(232,232),(258,248)],[1.5,6,7,5]),grunt_f_spike=([(172,218),(204,224),(236,242),(266,260)],[2,8,9,7]),police_f_chief=([(180,210),(206,200),(232,202),(254,210)],[1.5,4,4,3]),
tripo_solia=([(182,222),(208,226),(234,238),(258,250)],[1.5,6,7,5]),tripo_vicky=([(172,217),(204,232),(236,248),(264,262)],[1.5,5,6,5]))
B['npc_oracle']=B['cast_astral']
