# polygonal-anime-modeling / scripts/04_head_vroid/marks.py
# Origin: cast (original file cast/marks.py).
# What: Lines and marks of each reference drawing in the aligned crop.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P marks.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""lines and marks of each reference drawing, in the 600 px reference crop (pupils at 225 and 375, eye line 270)"""
import numpy as np
INK=(.33,.15,.13); SOFT=(.72,.46,.40)
def common(n,A,r):
    '''nose and lower lip the way the drawings do them; softer for the three painted references'''
    yN=270+150*r['n']; yM=270+150*r['m']; soft=n in('tripo_protag','tripo_silver','tripo_cyberagent'); man=n in('tripo_leon','convict_m'); w=150*r['mw']/2
    if not soft:
        h=44 if man else 30; A.fill([(297,yN-h),(290,yN-12),(283 if man else 287,yN-1),(296,yN+3),(306,yN-1),(299,yN-6),(298,yN-16)],(.74,.49,.43),.9,0); A.stroke([(297,yN-h),(291,yN-13),(284 if man else 288,yN-1)],1.0,INK,.8); A.stroke([(284 if man else 288,yN-1),(296,yN+3.5),(306,yN-1)],1.2,INK,.9)
        A.fill([(300-w*.34,yM+17),(300,yM+15),(300+w*.34,yM+17),(300+w*.2,yM+25),(300,yM+28),(300-w*.2,yM+25)],(.72,.47,.42),.85 if man else .55,.5)
    k=1.0 if man else .62
    if not soft: A.lip([(-1.34,0),(-1.22,0),(-1.0,0),(-.5,0),(0,0),(.5,0),(1.0,0),(1.22,0),(1.34,0)],.36*k+.06,(.22,.07,.08))
def draw(n,A):
    S=A.stroke; F=A.fill
    def mir(p): return [(600-a,b) for a,b in p]
    def both(f,p,*k,**q): f(p,*k,**q); f(mir(p),*k,**q)
    if n=='convict_m':
        S([(218,336),(204,350),(190,368),(177,390)],1.9,INK,.95); S([(385,357),(396,368),(404,374),(398,386),(403,396),(410,416)],1.2,INK,.95); S([(404,374),(414,378),(420,390)],1.1,INK,.9); S([(404,374),(402,366)],1.0,INK,.8); S([(412,326),(430,330)],.9,SOFT,.9); S([(352,440),(366,458)],1.1,INK,.9); S([(361,441),(352,457)],1.0,INK,.8); S([(366,445),(358,460)],.9,INK,.7)
    if n=='convict_f':
        both(S,[(170,297),(177,290)],1.0,(.1,.05,.06),.9); both(S,[(180,302),(186,295)],1.0,(.1,.05,.06),.9)
    if n=='tripo_griffena':
        both(F,[(150,250),(165,222),(205,212),(250,226),(262,244),(230,236),(190,236)],(.72,.36,.42),.55,3); both(S,[(170,296),(178,289)],1.0,(.1,.05,.06),.8); both(S,[(181,302),(187,294)],1.0,(.1,.05,.06),.8)
    if n in('cast_astral','npc_oracle'):
        S([(400,318),(412,312),(424,311)],1.1,INK,.8); S([(404,326),(416,321)],1.0,INK,.7)
    if n=='crowd_kid':
        S([(186,328),(195,334),(199,352),(197,372),(192,384),(189,360),(188,340)],1.3,INK,.9); S([(181,322),(190,322)],1.0,INK,.7); S([(386,322),(402,324)],1.2,INK,.8); S([(393,317),(395,329)],1.0,INK,.7); S([(380,325),(388,319)],.9,INK,.6)
        F([(366,350),(392,362),(404,378),(392,410),(372,424),(370,385)],(.80,.80,.80),.75,.6); S([(366,349),(384,357),(404,374)],1.4,INK,.95); S([(366,349),(371,385),(370,425)],1.4,INK,.95); S([(384,372),(384,412)],1.0,INK,.7); S([(384,372),(398,380)],1.0,INK,.7)
    if n=='crowd_waitress':
        both(F,[(470,300),(432,320),(400,337),(400,378),(388,440),(380,470),(520,470),(520,300)],(.965,.905,.790),1,.5); both(S,[(445,315),(428,321),(400,337)],1.5,INK,.95); both(S,[(400,337),(400,358),(400,378)],1.5,INK,.95); both(S,[(400,378),(394,410),(386,446)],1.5,INK,.95)
