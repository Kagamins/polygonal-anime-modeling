# polygonal-anime-modeling / scripts/03_cage_transfer/forms.py
# Origin: Solia/Silver/Cyber Agent (original file ca/forms.py).
# What: Bust and seat domes (x, z, height, half widths) and their jiggle bone placement.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P forms.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Cyber Agent's two round forms (Silver's numbers carried onto her bones) on rib cage and pelvis (x, z, height, half widths), read off her model, and what follows from them: the jiggle weights and bones"""
import numpy as np
BUST=[.068,1.326,.050,.050,.050]; SEAT=[.086,.996,.022,.056,.066]; SEATZ=.996; SEATB=.0
BUST_OLD=BUST; SEAT_OLD=SEAT
YM=-.083
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def dome(x,z,d): x=np.asarray(x,float); z=np.asarray(z,float); return d[2]*np.exp(-.5*(((x-d[0])/d[3])**2+((z-d[1])/(d[4]*np.where(z>d[1],1.25,.8)))**2)**1.15)
def sides(P): y=P[:,1]; return np.clip((YM-y)/.095,0,1)**.5,np.clip((y-YM)/.10,0,1)**.5      # how much a point faces front, back
JIG=dict(breast_l=(BUST,1,0,.92),breast_r=(BUST,-1,0,.92),glute_l=(SEAT,1,1,.80),glute_r=(SEAT,-1,1,.80))      # form, side, front or back, share at the middle
def jiggle(P):      # share of each point carried by each jiggle bone: all of the middle of the form, none of its edge
    z=P[:,2]; s=sides(P); o={}
    for b,(d,sg,k,top) in JIG.items(): q=dome(P[:,0]*sg,z,[d[0],d[1],1.0,d[3]*1.22,d[4]*1.22]); o[b]=top*ss(.10,.92,q)*s[k]**2*(P[:,0]*sg>-.004)
    return o
# bones twice as long as the forms are deep: a short bone swings wide at every step of a sprint
BONES=dict(breast_l=((BUST[0],-.138,BUST[1]),(BUST[0],-.298,BUST[1]-.006),'spine_03'),glute_l=((SEAT[0],-.018,SEATZ+.004),(SEAT[0],.142,SEATZ-.006),'pelvis'))
FEEL=dict(Bust='k100d50g0',Seat='k140d55g0')
NAMES=dict(breast_l='Acc_Bust_1_'+FEEL['Bust'],breast_r='Acc_Bust_2_'+FEEL['Bust'],glute_l='Acc_Seat_1_'+FEEL['Seat'],glute_r='Acc_Seat_2_'+FEEL['Seat'])
