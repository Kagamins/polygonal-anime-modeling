# polygonal-anime-modeling / scripts/03_cage_transfer/smeasure.py
# Origin: Solia 18 Dec -> Silver -> Cyber Agent 19 Dec (original file ca/smeasure.py).
# What: Body tables for a new character, carried from a measured one onto her bones (landmark map).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P smeasure.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Cyber Agent: Silver's tables carried onto her bones (the two skeletons agree within 2 cm; her body hides under the coat on the old model). Silver: body tables read as numbers off her model in the game (hair, shoulder armour and knee guards left out), then checked against the turnaround sheet.
Her frame: faces -Y, pelvis at y -0.056 (the rig sits 7 cm further forward than the Frame's), 1.70 m with heels."""
import numpy as np
I=np.interp; K=.0019; Y0=988.; XC=511.5; M=None; runs=None
YOFF=.081      # add to her y to read a point in the Frame's depth
# z, half width, front and back of the plain trunk on the middle line (breast and seat are domes of their own: forms.py)
TOR=np.array([(.93,.183,-.118,.046),(.96,.182,-.128,.047),(1.00,.177,-.143,.047),(1.04,.166,-.156,.045),(1.08,.150,-.163,.033),(1.10,.142,-.164,.017),(1.12,.132,-.163,.002),(1.14,.119,-.163,-.013),(1.16,.103,-.164,-.022),(1.18,.094,-.165,-.026),(1.20,.093,-.166,-.024),(1.22,.096,-.167,-.015),(1.24,.103,-.168,.000),
 (1.26,.110,-.166,.008),(1.28,.119,-.163,.012),(1.30,.126,-.160,.016),(1.32,.130,-.158,.022),(1.34,.132,-.155,.028),(1.36,.131,-.148,.031),(1.38,.128,-.126,.037),(1.40,.122,-.104,.037),(1.42,.110,-.083,.033),(1.44,.066,-.056,.028),(1.455,.046,-.044,.026),(1.47,.040,-.040,.024),(1.50,.038,-.040,.022)])
# z, inner and outer edge of one leg, front, back. Below the knee the boot covers the leg: its outline less 7 mm
LEG=np.array([(.10,.066,.124,-.050,.020),(.16,.066,.124,-.046,.018),(.20,.066,.126,-.058,.026),(.24,.068,.123,-.055,.022),(.28,.068,.125,-.053,.023),(.32,.063,.129,-.053,.028),(.36,.056,.136,-.057,.034),(.40,.047,.145,-.063,.044),(.44,.039,.152,-.070,.051),(.48,.037,.155,-.078,.051),
 (.52,.040,.152,-.088,.042),(.56,.044,.145,-.094,.026),(.60,.042,.140,-.100,.014),(.64,.036,.144,-.106,.008),(.68,.030,.152,-.117,.012),(.72,.023,.161,-.127,.021),(.76,.014,.170,-.136,.029),(.80,.010,.180,-.142,.036),(.84,.007,.186,-.146,.038),(.88,.006,.184,-.148,.042),(.91,.005,.183,-.146,.044),(.93,.004,.183,-.142,.046)])
# along the arm: x, middle y and z, half depth, half height. Under the bracer the forearm is hidden: a plain taper
ARM=np.array([(.08,-.026,1.392,.056,.050),(.11,-.026,1.391,.050,.046),(.14,-.026,1.388,.043,.041),(.17,-.027,1.383,.039,.038),(.21,-.028,1.369,.037,.037),(.24,-.028,1.360,.034,.034),(.30,-.029,1.352,.032,.033),(.33,-.030,1.350,.031,.032),(.362,-.030,1.351,.034,.034),(.40,-.031,1.349,.035,.036),(.45,-.032,1.346,.032,.032),(.52,-.033,1.343,.028,.028),(.57,-.033,1.341,.027,.025),(.60,-.033,1.340,.027,.024)])
# carry Silver's numbers onto Cyber Agent: heights through the landmark lists, depth by the pelvis offset
ZSV=[0,.170,.250,.601,.93,.993,1.05,1.19,1.25,1.31,1.391,1.425,1.468,1.56,1.70]; ZCA=[0,.152,.232,.588,.925,.991,1.045,1.204,1.264,1.325,1.408,1.442,1.485,1.577,1.72]
DY=-.008
TOR=TOR.copy(); TOR[:,0]=I(TOR[:,0],ZSV,ZCA); TOR[:,2:]+=DY
LEG=LEG.copy(); LEG[:,0]=I(LEG[:,0],ZSV,ZCA); LEG[:,3:]+=DY
ARM=ARM.copy(); ARM[:,1]+=DY+.006; ARM[:,2]+=.017
from scipy.interpolate import PchipInterpolator as P_
_t=P_(TOR[:,0],TOR[:,1:]); _l=P_(LEG[:,0],LEG[:,1:]); _a=P_(ARM[:,0],ARM[:,1:])
CRZ=.925
def body(z):      # xi, xo, yf, yb: one leg below the crotch, the whole trunk above it
    if z<=.925: return _l(max(z,.10))
    if z>=.955: w,f,b=_t(min(z,1.517)); return np.array((0,w,f,b))
    t=(z-.925)/.03; a=_l(.925); w,f,b=_t(.955); return a*(1-t)+np.array((0,w,f,b))*t
def width(z):
    xi,xo,yf,yb=body(z); return [[(-xo,xo)]]*2 if z>CRZ else [[(-xo,-xi),(xi,xo)]]*2
def side(z): xi,xo,yf,yb=body(z); return ((yf,yb),(yf,yb))
arm=lambda x:_a(min(max(x,.08),.60))      # yc, zc, ry, rz
# heights and lengths of the Frame, where the rows of the cage were set, against Silver's: floor, ankle, above it, knee, crotch, hip joint, hip bone, waist, under the bust, bust, shoulder, top of the shoulder, neck, above
ZA=[0,.138,.225,.556,.862,.937,1.0,1.12,1.19,1.243,1.367,1.405,1.50,1.60]; ZB=[0,.152,.232,.588,.925,.991,1.045,1.204,1.264,1.325,1.408,1.442,1.485,1.577]
XA=[0,.158,.366,.612,.70]; XB=[0,.124,.366,.592,.684]
ZMAP=lambda z:I(z,ZA,ZB); ZINV=lambda z:I(z,ZB,ZA); XMAP=lambda x:I(x,XA,XB); XINV=lambda x:I(x,XB,XA)
