# Ezgi: modelin tamamını kodla kurar. blender -b -P yap.py
import bpy, bmesh, math, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from araclar import *; import araclar
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.read_factory_settings(use_empty=True); PI = math.pi
CH = 1.345; HC = V(0, .010, CH + .140); LIFT = .034
# --- iskelet
SH, d = V(.112, .008, 1.252), unit(V(.66, .0, -.75)); EL = SH + d * .232; WR = EL + unit(V(.63, -.10, -.77)) * .212; HD = unit(V(.60, -.10, -.79)); HE = WR + HD * .082
bone('hips', (0, .005, .86), (0, .005, .985)); bone('spine', (0, .005, .985), (0, .004, 1.10), 'hips'); bone('chest', (0, .004, 1.10), (0, .010, 1.285), 'spine'); bone('neck', (0, .012, 1.285), (0, .008, 1.375), 'chest'); bone('head', (0, .008, 1.375), (0, .008, 1.60), 'neck')
FING = {}
for s, q in (('L', 1), ('R', -1)):
    m = V(q, 1, 1); bone('shoulder' + s, V(.022, .010, 1.262) * m, SH * m, 'chest'); bone('upperArm' + s, SH * m, EL * m, 'shoulder' + s); bone('lowerArm' + s, EL * m, WR * m, 'upperArm' + s); bone('hand' + s, WR * m, HE * m, 'lowerArm' + s)
    bone('upperLeg' + s, V(.074, .004, .845) * m, V(.071, -.004, .455) * m, 'hips'); bone('lowerLeg' + s, V(.071, -.004, .455) * m, V(.068, .016, .085) * m, 'upperLeg' + s); bone('foot' + s, V(.068, .016, .085) * m, V(.074, -.085, .024) * m, 'lowerLeg' + s); bone('toes' + s, V(.074, -.085, .024) * m, V(.076, -.150, .020) * m, 'foot' + s)
SIDE = unit(np.cross(HD, V(0, 1, 0))); PN = unit(np.cross(HD, SIDE))  # el düzlemi: parmaklar y ekseninde yan yana
FW = V(0, -1, 0)  # başparmak yönü (öne)
for i, (nm, off, ln, r) in enumerate([('index', .026, (.036, .023, .019), .0080), ('middle', .009, (.040, .026, .020), .0083), ('ring', -.008, (.037, .024, .019), .0079), ('little', -.024, (.029, .018, .016), .0070)]):
    a = WR + HD * (.082 - abs(off - .009) * .25) + FW * off; P = [a]; D = HD.copy(); inw = unit(np.cross(HD, FW)); inw = inw if inw[0] < 0 else -inw
    for k, l in enumerate(ln): D = unit(D + inw * (.14 + .12 * k) + FW * off * 1.2); P.append(P[-1] + D * l)
    FING[nm] = (P, r)
a = WR + HD * .020 + FW * .026; P = [a]; D = unit(HD * .62 + FW * .70 + inw * .32)
for l in (.036, .029, .023): P.append(P[-1] + D * l); D = unit(D + HD * .28)
FING['thumb'] = (P, .0090)
for s, q in (('L', 1), ('R', -1)):
    for nm, (P, r) in FING.items():
        for k in range(3): bone(f'{nm}{k+1}{s}', P[k] * V(q, 1, 1), P[k+1] * V(q, 1, 1), f'{nm}{k}{s}' if k else 'hand' + s)
MIR = lambda P: [[-p[0], *p[1:]] for p in P]
# --- ten: gövde, boyun, bacak, kol tek parça olarak kaynaştırılır
TORSO = [[.800, .118, .080, .092, .006, 2.3], [.860, .142, .088, .104, .006, 2.3], [.915, .133, .083, .090, .006, 2.2], [.985, .099, .070, .068, .006, 2.1], [1.045, .107, .076, .070, .006, 2.1], [1.115, .123, .094, .078, .004, 2.2], [1.165, .128, .096, .082, .004, 2.3], [1.215, .128, .076, .082, .006, 2.4], [1.255, .100, .054, .068, .008, 2.3], [1.285, .056, .041, .047, .010, 2.1], [1.315, .0385, .037, .039, .010, 2.0], [1.400, .0375, .036, .038, .008, 2.0]]
TT = [r[0] for r in TORSO]; BT = ['hips', 'spine', 'chest', 'neck', 'shoulderL', 'shoulderR']
SKIN = 'ten'; skinparts = []
def sk(p): skinparts.append(p); PARTS.remove(p); return p
NK = [r for r in TORSO if r[0] >= 1.285]; body('boyun', SKIN, NK, n=16, seg=40, bones=['neck', 'chest', 'head'], pw=4)
LEG = [[.080, .006, .875, .078, .086], [.080, .004, .80, .0775, .084], [.077, .000, .70, .0665, .0715], [.073, -.004, .58, .0545, .0570], [.071, -.006, .455, .0425, .0445], [.0705, .004, .385, .0425, .0455], [.070, .012, .31, .0435, .0480], [.069, .014, .21, .0345, .0370], [.068, .014, .12, .0255, .0285], [.068, .014, .06, .0270, .0320]]
ARM = [[*(SH - d * .018), .0390, .0420], [*(SH + d * .04), .0385, .0415], [*(SH + d * .12), .0325, .0345], [*EL, .0275, .0285], [*(EL * .75 + WR * .25), .0285, .0285], [*(EL * .35 + WR * .65), .0225, .0240], [*WR, .0165, .0205]]
for s, q in (('L', 1), ('R', -1)):
    f = (lambda P: P) if q > 0 else MIR; tube('bacak', SKIN, f(LEG[:9]), n=56, seg=36, up=(0, -1, 0), bones=['upperLeg' + s, 'lowerLeg' + s], pw=7, caps=(False, False)); tube('bilek', SKIN, f([[*(EL * .3 + WR * .7), .0220, .0235], [*(EL * .12 + WR * .88), .0180, .0215], [*(WR + HD * .004), .0180, .0205]]), n=12, seg=26, up=(0, -1, 0), bones=['lowerArm' + s, 'hand' + s], pw=8, caps=(False, False))
# eller
handparts = []
for q in (1, -1):
    m = V(q, 1, 1); pal = [[*(WR - HD * .012), .0205, .0165], [*(WR + HD * .012 + FW * .002), .0250, .0150], [*(WR + HD * .045 + FW * .002), .0345, .0140], [*(WR + HD * .074 + FW * .001), .0350, .0120], [*(WR + HD * .086 + FW * .001), .0320, .0085]]; f = (lambda P: P) if q > 0 else MIR; hp = []
    t = tube('avuc', SKIN, f(pal), n=22, seg=24, up=tuple(inw * V(q, 1, 1)), e=2.5); hp.append(t); PARTS.remove(t)
    for nm, (P, r) in FING.items():
        C = spline(P, 12); C = np.vstack([C[0] - unit(C[1] - C[0]) * .012, C]); rr = r * np.interp(np.linspace(0, 1, 13), [0, .1, .75, .93, 1], [1.0, 1.02, .86, .66, .30]); t = tube('parmak', SKIN, f([[*c, x, x] for c, x in zip(C, rr)]), n=26, seg=12, up=tuple(inw * V(q, 1, 1))); hp.append(t); PARTS.remove(t)
    handparts.append((q, hp))
# --- baş
FT = [(.0005, .007, -.0790, -.0650, .46), (.003, .0205, -.0835, -.0420, .46), (.009, .0340, -.0862, -.0130, .46), (.019, .0475, -.0872, .016, .44), (.033, .0597, -.0872, .042, .38), (.051, .0690, -.0866, .066, .28), (.071, .0742, -.0856, .083, .17), (.096, .0785, -.0842, .096, .09), (.126, .0822, -.0850, .104, .03), (.155, .0815, -.0835, .105, 0), (.184, .0738, -.0735, .097, 0), (.208, .0590, -.0540, .078, 0), (.225, .0385, -.0320, .050, 0), (.234, .0140, -.0080, .020, 0)]
def headgrid(n=90, seg=112, off=0.):
    R = spline([[*r] for r in FT], n, np.linspace(0, 1, len(FT))); A = 2*PI*np.arange(seg)/seg; vs = []
    for (z, w, yf, yb, tl) in R:
        y0 = min(yf + w * 1.12, .008, (yf + yb) / 2 + .012 if z > .02 else 9); c, s = np.cos(A), np.sin(A); ef = 2.0 + .35 * smooth(z, .04, .10); x = w * sp(s, np.where(c > 0, ef, 2.0)); y = np.where(c > 0, y0 - (y0 - yf) * sp(c, ef), y0 - (yb - y0) * c); zz = z + tl * (y - yf); fr = np.where(c > 0, 1., 0.)
        ax = np.abs(x); bump = .0085 * np.exp(-(x / .0062) ** 2) * np.where(zz < .0575, np.exp(-((zz - .0575) / .0052) ** 2), np.exp(-((zz - .0575) / .0125) ** 2)) + .0022 * np.exp(-(x / .007) ** 2 - ((zz - .085) / .017) ** 2) - .0042 * np.exp(-((ax - .0385) / .0175) ** 2 - ((zz - .086) / .0150) ** 2) + .0024 * np.exp(-((ax - .040) / .017) ** 2 - ((zz - .052) / .014) ** 2) + .0014 * np.exp(-(x / .013) ** 2 - ((zz - .0265) / .0045) ** 2) - .0010 * np.exp(-(x / .012) ** 2 - ((zz - .0185) / .0035) ** 2)
        y = y - bump * fr; vs.append(np.stack([x * (1 + off / np.maximum(w, .02)), y + off * -np.sign(c) * np.abs(c), CH + zz + off * smooth(z, .14, .22)], 1))
    return np.concatenate(vs), n, seg
def facen(v): e = (v - V(0, .012, CH + .112)) / V(.082, .094, .120) ** 2; return e / np.linalg.norm(e, axis=1)[:, None]
HV, hn, hs = headgrid(); F = grid(hn, hs, True); nb = len(HV); HV = np.vstack([HV, HV[:hs].mean(0), HV[-hs:].mean(0)]); F += [((j+1) % hs, j, nb) for j in range(hs)] + [((hn-1)*hs + j, (hn-1)*hs + (j+1) % hs, nb + 1) for j in range(hs)]
Part('bas', SKIN, HV, F, None, 'head', normals=facen, nmix=.72)
# yüz çizimi: önden izdüşümle yüze oturan iki ince katman
def decal(name, mat, x0, x1, z0, z1, off, cell):
    n = 25; xs = np.linspace(x0, x1, n); zs = np.linspace(CH + z0, CH + z1, n); G, gn, gs = headgrid(260, 420); fr = G[G[:, 1] < -.005]; vs = []
    for z in zs:
        for x in xs:
            dd = (fr[:, 0] - x) ** 2 + (fr[:, 2] - z) ** 2; k = np.argpartition(dd, 8)[:8]; w = 1 / (dd[k] + 1e-9); vs.append([x, min((fr[k, 1] * w).sum() / w.sum(), np.sort(fr[k[:8], 1])[2]) - off, z])
    vs = np.array(vs); Y = vs[:, 1].reshape(n, n)
    for _ in range(8 if name == 'agiz' else 1): P_ = np.pad(Y, 1, mode='edge'); Y = (P_[:-2, 1:-1] + P_[2:, 1:-1] + P_[1:-1, :-2] + P_[1:-1, 2:] + Y * 2) / 6
    Y0 = vs[:, 1].reshape(n, n); Y -= max(0, (Y - Y0).max()); vs[:, 1] = Y.ravel(); U = [[(u[0] * cell[0], 1 - cell[1] + u[1] * cell[1]) for u in f] for f in guv(n, n, False)]; Part(name, mat, vs, grid(n, n, False), U, 'head', normals=facen, nmix=1.)
decal('gozler', 'goz', -.078, .078, .0395, .1565, .0011, (.25, .5)); decal('agiz', 'agiz', -.036, .036, .005, .059, .0010, (.25, .5))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giysi.py'), encoding='utf8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sac.py'), encoding='utf8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kur.py'), encoding='utf8').read())
