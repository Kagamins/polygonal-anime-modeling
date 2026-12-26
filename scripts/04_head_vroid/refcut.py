# polygonal-anime-modeling / scripts/04_head_vroid/refcut.py
# Origin: cast (original file cast/refcut.py).
# What: Crops a reference aligned on the pupils (150 px apart, eye line 330 of 600).
# Paths to set (relative to the folder you run from): /tmp/claude-tool-results/6aa690c6-7d6e-59f6-bc7e-ddaeddf1a8d1/mcp-claude-in-chrome-blob-, /tmp/r.png
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P refcut.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

from PIL import Image
D='/tmp/claude-tool-results/6aa690c6-7d6e-59f6-bc7e-ddaeddf1a8d1/mcp-claude-in-chrome-blob-'
# file, left/right tile, pupils (x,y) (x,y) inside the picture -> crop aligned on the pupils: distance 150 px, eye line at 330 of 600
T={'tripo_leon':('1797485155240-q72onb-4cfb144a',(228,320),(337,320)),'npc_tailor':('1797485155240-q72onb-4cfb144a',(788,326),(914,326)),'npc_innkeeper':('1797485155241-0sqsms-27004137',(222,381),(344,381)),'convict_m':('1797485155241-0sqsms-27004137',(802,331),(901,331)),'convict_f':('1797485155242-naeujv-acf10625',(224,380),(343,380)),'tripo_griffena':('1797485155242-naeujv-acf10625',(797,436),(918,436)),
'cast_astral':('1797485170736-6vmmbf-ce3f75b8',(100,334),(240,334)),'crowd_office':('1797485170736-6vmmbf-ce3f75b8',(757,215),(883,213)),'crowd_kid':('1797485170737-a8d6dj-6010277b',(238,358),(363,360)),'crowd_waitress':('1797485170737-a8d6dj-6010277b',(655,215),(780,213)),'crowd_teen':('1797485170737-uihec4-589e6691',(296,305),(405,305)),'police_f_chief':('1797485170737-uihec4-589e6691',(749,285),(874,285)),
'grunt_f_spike':('1797485170738-6sr3ig-ae79b475',(194,295),(299,295)),'tripo_vicky':('1797485170738-6sr3ig-ae79b475',(800,353),(958,355)),'tripo_protag':('1797485233929-6o3y84-41250d20',(318,500),(463,500)),'tripo_silver':('1797485276733-q8ag8g-81196c88',(310,358),(458,360)),'tripo_cyberagent':('1797485341670-o3p8lc-444ef31f',(340,242),(470,242)),'tripo_solia':('1797485320770-edch75-1c33b8b2',(313,383),(468,383))}
T['npc_oracle']=T['cast_astral']
import sys
for n,(f,a,b) in T.items():
    im=Image.open(D+f+'.png').convert('RGB'); k=(b[0]-a[0])/150; cx=(a[0]+b[0])/2; cy=(a[1]+b[1])/2; im.transform((600,600),Image.AFFINE,(k,0,cx-300*k,0,k,cy-270*k),Image.BICUBIC,fillcolor=(238,238,238)).save(f'ref/{n}.png')
L=list(T); o=Image.new('RGB',(2100,900))
for i,n in enumerate(L): o.paste(Image.open(f'ref/{n}.png').resize((300,300)),(300*(i%7),300*(i//7)))
o.save('/tmp/r.png')
