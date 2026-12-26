# polygonal-anime-modeling / scripts/08_outfits/paint_silver.py
# Origin: Silver (original file sv/paint_sv.py).
# What: Paint by place example (baked rest position -> colour per texel).
# Local imports: smeasure (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P paint_silver.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Silver's colours, painted by place: every texel knows where it lies on her (baked position), which kind of part it is, and how much it is shaded"""
import numpy as np, cv2
import smeasure as sm
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); g = lambda x, m, s: np.exp(-.5 * ((x - m) / s) ** 2)
RED = (.64, .06, .10); BLK = (.085, .085, .10); WHT = (.75, .75, .785); MET = (.43, .435, .49); DRK = (.06, .06, .07)
def paint(P, AO, ID, MK, KN, SKIN):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; ax = np.abs(x); AO = cv2.GaussianBlur(AO, (0, 0), 1.6); k = {n: ID == i for i, n in enumerate(KN)}
    zt = np.linspace(.90, 1.52, 80); ym = np.array([(sm.body(float(q))[2] + sm.body(float(q))[3]) / 2 for q in zt]); fr = ss(.012, -.012, y - np.interp(z, zt, ym)); frl = ss(.01, -.02, y - np.interp(.95, zt, ym))
    C = np.zeros(P.shape, np.float32); C[:] = WHT
    def put(m, col, a=1.0): a = (np.clip(a, 0, 1) * m)[..., None]; C[:] = C * (1 - a) + np.array(col, np.float32) * a
    B = k['body']; put(B, BLK); sk = np.array((.800, .672, .630))
    # skin: neck and upper chest between the sleeves; hips and thighs between the leg line of the suit and the thigh band
    put(B & (z > 1.27), sk, ss(.124, .117, ax))
    cf = .918 + .215 * np.clip(ax / .150, 0, 1.25) ** 1.2; cb = .938 + .205 * np.clip(ax / .150, 0, 1.25) ** .8; cut = fr * cf + (1 - fr) * cb
    band = .842 + .046 * np.clip((ax - .085) / .095, -1, 1) * frl + .012 * (1 - frl); leg = B & (z < 1.25) & (ax < .30) & (z > .55)
    put(leg & (z > band - .03), sk, ss(.0015, -.0015, z - cut)); put(leg & (z < 1.235), RED, ss(-.0015, .0015, z - cut) * ss(.0125, .0095, z - cut))
    put(B, sk * (.80, .60, .62), .55 * leg * ss(.0015, -.0015, z - cut) * g(ax, 0, .0016) * (y > 0))                                       # the cleft
    H = k['hand']; put(H, BLK); put(H, sk, ss(.44, .56, MK))
    # chest armour: red along the neckline and down the middle
    A = k['armor'] | k['chest']; ch = k['chest']; top = 1.292 + .125 * np.clip(ax / .105, 0, 1) ** 1.05
    put(ch, RED, fr * ss(.021, .018, top - z)); put(ch, RED, fr * ss(.0125, .0105, ax) * ss(1.30, 1.29, z)); put(ch, RED, fr * ss(.012, .009, np.abs(z - (1.262 - .030 * g(ax, .068, .032) + .018 * g(ax, 0, .020)) - .004)) * 0)
    put(ch, (.72, .72, .76), (1 - fr) * g(ax, 0, .0012) * .8); put(ch, (.72, .72, .76), (1 - fr) * g(z, 1.33 + .25 * ax, .0012) * .7 * (ax > .02))   # panel lines on the back plate
    put(k['band'], RED, ss(-.0275, -.0245, z - band))
    put(k['metal'], MET); put(k['orb'], RED); put(k['orb'], (.95, .35, .35), .35 * ss(.82, .98, AO)); put(k['trim'], RED); put(k['sole'], DRK); put(k['boot'], DRK, ss(.009, .006, z))
    put(A & (z < .62) & (z > .17), (.74, .74, .78), .7 * g(z, .49 - .9 * (y + .05), .0012) * (y < -.02))                                    # a seam across the shin plate
    def tint(m, dark, lo, hi): a = ((1 - ss(lo, hi, AO)) * m)[..., None]; C[:] = C * (1 - a) + C * np.array(dark, np.float32) * a
    white = A | k['band'] | k['boot']; tint(white, (.66, .64, .78), .30, .85); tint(k['metal'], (.45, .45, .55), .25, .75); tint(B, (.80, .60, .62), .25, .62); tint(H, (.85, .7, .7), .1, .4); tint(k['orb'] | k['trim'], (.55, .4, .45), .2, .6)
    return (np.clip(C, 0, 1) * 255).astype(np.uint8)
