# polygonal-anime-modeling / scripts/08_outfits/paint_cyberagent.py
# Origin: Cyber Agent (original file ca/paint_ca.py).
# What: Paint by place with colours matched to the old texture medians.
# Local imports: smeasure (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P paint_cyberagent.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Cyber Agent's colours, painted by place: every texel knows where it lies on her (baked rest position), which kind of part it is, and how shaded it is"""
import numpy as np, cv2
import smeasure as sm
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); g = lambda x, m, s: np.exp(-.5 * ((x - m) / s) ** 2)
SUIT = (.30, .10, .52); MAG = (.56, .08, .64); WHT = (.80, .79, .85); YEL = (.86, .68, .09); BLK = (.10, .095, .15); COAT = (.33, .085, .55); LIN = (.20, .05, .34); PINK = (.80, .16, .50)      # matched to the body texture of her model in the game
def paint(P, AO, ID, MK, KN, SKIN):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; ax = np.abs(x); AO = cv2.GaussianBlur(AO, (0, 0), 1.6); k = {n: ID == i for i, n in enumerate(KN)}
    zt = np.linspace(.90, 1.52, 80); ym = np.array([(sm.body(float(q))[2] + sm.body(float(q))[3]) / 2 for q in zt]); fr = ss(.012, -.012, y - np.interp(z, zt, ym)); frl = ss(.01, -.02, y - np.interp(.95, zt, ym))
    C = np.zeros(P.shape, np.float32); C[:] = SUIT; sk = np.array((.800, .672, .630))
    def put(m, col, a=1.0): a = (np.clip(a, 0, 1) * m)[..., None]; C[:] = C * (1 - a) + np.array(col, np.float32) * a
    B = k['body']
    # leotard: purple above a high-cut line, skin on hips and thighs down to the stocking tops, black stockings below
    cf = .925 + .19 * np.clip(ax / .150, 0, 1.25) ** 1.2; cb = .945 + .17 * np.clip(ax / .150, 0, 1.25) ** .8; cut = fr * cf + (1 - fr) * cb
    leg = B & (z < 1.25) & (ax < .30) & (z > .55); stk = .800 + .012 * frl - .010 * (1 - frl)
    put(leg & (z > stk), sk, ss(.0015, -.0015, z - cut)); put(leg, BLK, ss(.0015, -.0015, z - stk))
    put(leg & (z < 1.235) & (z > stk), WHT, ss(-.0015, .0015, z - cut) * ss(.0085, .0065, z - cut))                         # white piping on the leg opening
    for sgn in (1, -1):                                                                                                      # garter straps, front and back
        put(leg & (z > stk - .005) & (z < cut + .004), BLK, ss(.0075, .0055, np.abs(x - sgn * .088)) * (np.sign(x) == sgn))
    put(B, sk * (.80, .60, .62), .55 * leg * ss(.0015, -.0015, z - cut) * g(ax, 0, .0016) * (y > 0))
    put(B & (z > 1.0) & (z < 1.215) & (y < 0), WHT, ss(.0035, .0022, np.abs(ax - (.060 + .30 * np.clip(1.215 - z, 0, None) ** 1.4))) * fr)   # piping down the front of the suit
    put(B & (z > 1.28) & (z < 1.40), sk, fr * ss(.016, .012, ax) * ss(1.39, 1.385, z) * ss(1.296, 1.302, z))             # keyhole over the cleavage
    put(B & (y > 0) & (z > 1.16) & (z < 1.44), MAG, (1 - fr) * ss(.0015, -.0015, (1.24 + .55 * ax) - z) * ss(-.0015, .0015, (1.44 - .30 * ax) - z) * (ax < .14))   # the magenta back panel, a V
    # corset: magenta, white piping round the cups, a white band under them with a yellow V
    Ch = k['chest']; put(Ch, MAG)
    low = 1.212 - .020 * ss(.03, 0, ax); top = 1.300 + .080 * ss(0, .062, ax) - .035 * ss(.075, .13, ax)
    put(Ch, WHT, ss(.030, .026, z - low)); put(Ch, YEL, ss(.031, .027, z - low) * ss(.002, -.002, ax - (.040 - 1.3 * (z - low))))
    put(Ch, WHT, ss(.0065, .0045, top - z) * (z > low + .03))
    put(k['yoke'], BLK); put(k['yoke'], YEL, fr * ss(.0060, .0040, z - (1.392 + .40 * ax)) * (z < 1.44) * (ax < .12))
    # coat: violet, a white band at the elbow, panel lines on the back yoke and down the back vent
    Co = k['coat']; put(Co, COAT)
    put(Co, WHT, ss(.002, 0, np.abs(ax - .386) - .009) * (ax > .30))
    put(Co, LIN, .75 * (y > .02) * (ss(.0028, .0012, np.abs(z - (1.32 - .55 * ax)) ) * (ax < .16) * (z > 1.22) + ss(.0022, .001, ax) * (z < 1.03)))
    put(k['lining'], LIN); put(k['cuff'], MAG); put(k['trim'], WHT); put(k['pad'], MAG); put(k['pad'], WHT, ss(1.392, 1.385, z) + ss(.212, .222, ax))
    A = k['armor']; put(A, WHT)
    put(A, YEL, ss(1.0, .9, np.abs(y + .047) / .022 + np.abs(z - .955) / .040) * (ax > .15))                                  # diamonds on the hip plates
    put(A, YEL, ss(1.0, .9, np.abs(ax - .101) / .013 + np.abs(z - .818) / .024) * (y < -.09) * (z < .86))                    # and on the stocking plates
    Bt = k['boot']; put(Bt, MAG); put(Bt, WHT, ss(.124, .132, ax) * (z > .26) * (z < .56) * ss(-.02, .0, y))                  # white strip on the outer side of the shin
    put(Bt, WHT, ss(.016, .012, z) + ss(-.212, -.222, y) * (z < .06))
    put(k['heel'], WHT); put(k['hand'], MAG); put(k['ear'], MAG); put(k['ear'], (.55, .14, .50), .5 * ss(.55, .25, AO)); put(k['orb'], PINK); put(k['metal'], (.60, .61, .66))
    def tint(m, dark, lo, hi): a = ((1 - ss(lo, hi, AO)) * m)[..., None]; C[:] = C * (1 - a) + C * np.array(dark, np.float32) * a
    tint(A | k['trim'] | k['heel'], (.66, .64, .78), .30, .85); tint(Co | k['lining'], (.62, .55, .75), .25, .75); tint(B | Ch | Bt | k['cuff'] | k['pad'] | k['yoke'], (.78, .62, .72), .25, .62); tint(k['hand'], (.85, .75, .82), .10, .35)
    return (np.clip(C, 0, 1) * 255).astype(np.uint8)
