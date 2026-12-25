# Tizemi: modelin tamamını kodla kurar. blender -b -P yap.py
import bpy, bmesh, math, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from araclar import *; import araclar
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.read_factory_settings(use_empty=True); PI = math.pi
CH = 1.345; HC = V(0, .010, CH + .140); LIFT = .034
# --- iskelet
SH, d = V(.099, .008, 1.250), unit(V(.66, .0, -.75)); EL = SH + d * .232; WR = EL + unit(V(.63, -.10, -.77)) * .212; HD = unit(V(.60, -.10, -.79)); HE = WR + HD * .082
bone('hips', (0, .005, .86), (0, .005, .985)); bone('spine', (0, .005, .985), (0, .004, 1.10), 'hips'); bone('chest', (0, .004, 1.10), (0, .010, 1.285), 'spine'); bone('neck', (0, .012, 1.285), (0, .008, 1.375), 'chest'); bone('head', (0, .008, 1.375), (0, .008, 1.60), 'neck')
FING = {}
for s, q in (('L', 1), ('R', -1)):
    m = V(q, 1, 1); bone('shoulder' + s, V(.022, .010, 1.262) * m, SH * m, 'chest'); bone('upperArm' + s, SH * m, EL * m, 'shoulder' + s); bone('lowerArm' + s, EL * m, WR * m, 'upperArm' + s); bone('hand' + s, WR * m, HE * m, 'lowerArm' + s)
    bone('upperLeg' + s, V(.074, .004, .845) * m, V(.071, -.004, .455) * m, 'hips'); bone('lowerLeg' + s, V(.071, -.004, .455) * m, V(.068, .016, .085) * m, 'upperLeg' + s); bone('foot' + s, V(.068, .016, .085) * m, V(.074, -.085, .024) * m, 'lowerLeg' + s); bone('toes' + s, V(.074, -.085, .024) * m, V(.076, -.150, .020) * m, 'foot' + s)
SIDE = unit(np.cross(HD, V(0, 1, 0))); PN = unit(np.cross(HD, SIDE))  # el düzlemi: parmaklar y ekseninde yan yana
FW = V(0, -1, 0)  # başparmak yönü (öne)
for i, (nm, off, ln, r) in enumerate([('index', .0250, (.038, .025, .021), .0077), ('middle', .0085, (.042, .028, .022), .0079), ('ring', -.0080, (.039, .026, .021), .0075), ('little', -.0235, (.031, .020, .018), .0067)]):
    a = WR + HD * (.082 - abs(off - .009) * .25) + FW * off; P = [a]; D = HD.copy(); inw = unit(np.cross(HD, FW)); inw = inw if inw[0] < 0 else -inw
    for k, l in enumerate(ln): D = unit(D + inw * (.14 + .12 * k) + FW * (off - .001) * (3.0 - .9 * k)); P.append(P[-1] + D * l)
    FING[nm] = (P, r)
a = WR + HD * .020 + FW * .026; P = [a]; D = unit(HD * .66 + FW * .66 + inw * .34)
for l in (.034, .029, .024): P.append(P[-1] + D * l); D = unit(D + HD * .34)
FING['thumb'] = (P, .0092)
EK = .88  # el ölçeği
FING = {nm: ([WR + (p - WR) * EK for p in P], r * EK) for nm, (P, r) in FING.items()}
for s, q in (('L', 1), ('R', -1)):
    for nm, (P, r) in FING.items():
        for k in range(3): bone(f'{nm}{k+1}{s}', P[k] * V(q, 1, 1), P[k+1] * V(q, 1, 1), f'{nm}{k}{s}' if k else 'hand' + s)
MIR = lambda P: [[-p[0], *p[1:]] for p in P]
# --- ten: gövde, boyun, bacak, kol tek parça olarak kaynaştırılır
TORSO = [[.800, .118, .083, .094, .006, 2.3], [.860, .134, .088, .101, .006, 2.3], [.915, .124, .083, .089, .006, 2.2], [.985, .101, .073, .072, .006, 2.1], [1.045, .103, .073, .071, .006, 2.1], [1.115, .113, .088, .075, .004, 2.2], [1.165, .117, .0965, .077, .004, 2.3], [1.215, .115, .0795, .077, .006, 2.4], [1.255, .091, .053, .066, .008, 2.3], [1.285, .056, .043, .049, .010, 2.1], [1.315, .0405, .039, .041, .010, 2.0], [1.400, .0393, .038, .040, .008, 2.0]]
TT = [r[0] for r in TORSO]; BT = ['hips', 'spine', 'chest', 'neck', 'shoulderL', 'shoulderR']
SKIN = 'ten'; skinparts = []
def sk(p): skinparts.append(p); PARTS.remove(p); return p
NK = [r for r in TORSO if r[0] >= 1.285]; body('boyun', SKIN, NK, n=16, seg=40, bones=['neck', 'chest', 'head'], pw=4)
LEG = [[.080, .006, .875, .0780, .0870], [.080, .004, .80, .0785, .0860], [.0795, .000, .70, .0720, .0765], [.0775, -.004, .58, .0620, .0642], [.0745, -.006, .455, .0492, .0510], [.0730, .004, .385, .0490, .0520], [.0715, .012, .31, .0490, .0535], [.0695, .014, .21, .0370, .0395], [.068, .014, .12, .0260, .0290], [.068, .014, .06, .0270, .0320]]
ARM = [[*(SH - d * .018), .0390, .0420], [*(SH + d * .04), .0385, .0415], [*(SH + d * .12), .0325, .0345], [*EL, .0275, .0285], [*(EL * .75 + WR * .25), .0285, .0285], [*(EL * .35 + WR * .65), .0225, .0240], [*WR, .0165, .0205]]
for s, q in (('L', 1), ('R', -1)):
    f = (lambda P: P) if q > 0 else MIR; tube('bacak', SKIN, f(LEG[:9]), n=32, seg=32, up=(0, -1, 0), bones=['upperLeg' + s, 'lowerLeg' + s], pw=7, caps=(False, False)); tube('bilek', SKIN, f([[*(EL * .3 + WR * .7), .0220, .0235], [*(EL * .12 + WR * .88), .0180, .0215], [*(WR + HD * .004), .0180, .0205]]), n=12, seg=26, up=(0, -1, 0), bones=['lowerArm' + s, 'hand' + s], pw=8, caps=(False, False))
# eller: avuç, başparmak kökü, boğumlu parmaklar; sağda parmaksız eldiven, tırnaklar ojeli
def out(name, mat, v, f, dis, bones=None, **k):  # yüzleri "dis" yönüne bakan küçük parça
    v = np.array(v, float); a, b, c = v[f[len(f)//2][0]], v[f[len(f)//2][1]], v[f[len(f)//2][2]]
    if np.cross(b - a, c - a) @ dis < 0: f = [tuple(reversed(x)) for x in f]
    return Part(name, mat, v, f, None, bones, **k)
handparts, eldiven = [], []; E_ = lambda x: WR + (x - WR) * EK
PRF = {0: ([0, .10, .28, .45, .62, .74, .88, .95, 1], [1.04, 1.04, .94, .95, .85, .84, .74, .56, .24]), 1: ([0, .16, .34, .50, .64, .78, .90, .96, 1], [1.16, 1.06, .92, .98, .90, .90, .74, .54, .24])}
def fcurve(nm, n=16): P, r = FING[nm]; C = spline(P, n); return C, r * np.interp(np.linspace(0, 1, n), *PRF[nm == 'thumb'])
def palmdir(nm, D): ax = FW if nm != 'thumb' else unit(FW * .55 - HD); w = np.cross(D, ax); w = unit(w - D * (w @ D)); return w if w @ inw > 0 else -w
for q in (1, -1):
    m = V(q, 1, 1); s_ = 'L' if q > 0 else 'R'; f = (lambda P: P) if q > 0 else MIR; hp, gp = [], []; UPV = tuple(inw * m)
    pal = [[-.014, 0, .0192, .0158], [.006, .001, .0215, .0152], [.030, .002, .0278, .0142], [.056, .0015, .0308, .0126], [.071, .001, .0298, .0092], [.0785, .001, .0265, .0062]]
    P0 = [[*(WR + HD * a + FW * b), w, t_] for a, b, w, t_ in pal]
    def add(L, nm, P, **k): t = tube(nm, SKIN, f(P), up=UPV, **k); PARTS.remove(t); L.append(t)
    add(hp, 'avuc', P0, n=26, seg=28, e=2.35)
    TP = FING['thumb'][0]; TB = [E_(WR + HD * .006 + FW * .009 + inw * .003), E_(WR + HD * .024 + FW * .021 + inw * .006), TP[0] * .45 + TP[1] * .55]; ten_ = lambda o: [[*TB[0], .0095 + o, .0100 + o], [*TB[1], .0118 + o, .0118 + o], [*TB[2], .0100 + o, .0098 + o]]
    add(hp, 'basparmakkok', ten_(0), n=14, seg=18)
    for nm in FING:
        C, rr = fcurve(nm); C0 = C[0] - unit(C[1] - C[0]) * .018; add(hp, 'parmak', [[*c, x, x * .95] for c, x in zip(np.vstack([C0, C]), np.r_[rr[0], rr])], n=30, seg=16)
        # tırnak
        T_ = np.gradient(C, axis=0); us = np.linspace(.79, 1.0, 7); vs = []
        for k_, u in enumerate(us):
            c = np.array([np.interp(u, np.linspace(0, 1, 16), C[:, a]) for a in range(3)]); D_ = unit(np.array([np.interp(u, np.linspace(0, 1, 16), T_[:, a]) for a in range(3)])); nrm = -palmdir(nm, D_); sd = np.cross(D_, nrm); r_ = FING[nm][1] * np.interp(u, [.79, .88, .95, 1.0], [.83, .76, .66, .52]); wd = [.70, .90, .97, 1., .98, .86, .55][k_]
            for a in np.linspace(-.98, .98, 7) * wd: vs.append((c + (nrm * math.cos(a) + sd * math.sin(a)) * (r_ + .0006)) * m)
        out('tirnak', 'kirmizi', vs, grid(7, 7, False), nrm * m, [f'{nm}3{s_}'])
    handparts.append((q, hp))
    if q < 0:
        o = .0030; add(gp, 'e', [[*p[:3], p[3] + o + (.0034 if k_ == 0 else .0022 if k_ == 1 else 0), p[4] + o + (.0062 if k_ == 0 else .0044 if k_ == 1 else 0)] for k_, p in enumerate(P0)], n=26, seg=28, e=2.35); add(gp, 'e', ten_(o), n=14, seg=18)
        for nm in FING:
            C, rr = fcurve(nm, 40); e_ = 13 if nm != 'thumb' else 14; Q = [[*c, x + o, x * .95 + o] for c, x in zip(C[:e_], rr[:e_])]; Q[0][:3] = C[0] - unit(C[1] - C[0]) * .010; add(gp, 'e', Q, n=14, seg=18)
        eldiven.append((q, gp))
        B1 = ['handR']; hs = lambda a, b, off: (lambda R: [[(R[:3] + FW * R[3] * math.sin(t) * (1 + off / R[3]) - inw * (R[4] + off) * abs(math.cos(t)) ** .85) * m for t in np.linspace(a, b, 15)]])
        G = spline([[*p] for p in P0], 60, np.array([p[0] for p in pal]) / .0925 + .014 / .0925)
        def serit(nm, mat, z0, z1, a0, a1, off, n=5):  # elin sırtında şerit
            vs = []
            for z in np.linspace(z0, z1, n): R_ = np.array([np.interp(z, np.linspace(-.014, .0785, 60), G[:, k]) for k in range(5)]); vs += [(R_[:3] + FW * (R_[3] + off) * sp(math.sin(t), 2.35) - inw * (R_[4] + off) * sp(math.cos(t), 2.35)) * m for t in np.linspace(a0, a1, 15)]
            return out(nm, mat, vs, grid(n, 15, False), -inw * m, B1, solid=.0012)
        serit('eldivenserit', 'kirmizi', .012, .021, -1.35, 1.35, .0066); serit('eldivenserit', 'beyaz', .034, .0365, -.95, .95, .0042); serit('eldivenserit', 'kirmizi', .0395, .042, -.95, .95, .0042)
# --- baş
FT = [(-.0052, .0068, -.0745, -.0600, .28), (-.0036, .0138, -.0803, -.0400, .29), (.0004, .0226, -.0832, -.0130, .31), (.0108, .0388, -.0845, .012, .34), (.0270, .0574, -.0846, .038, .34), (.0455, .0694, -.0846, .062, .28), (.0660, .0758, -.0844, .080, .20), (.0850, .0790, -.0840, .092, .11), (.1060, .0802, -.0842, .100, .06), (.128, .0820, -.0846, .104, .03), (.155, .0815, -.0830, .105, 0), (.184, .0738, -.0735, .097, 0), (.208, .0590, -.0540, .078, 0), (.225, .0385, -.0320, .050, 0), (.234, .0140, -.0080, .020, 0)]
# yüzün orta çizgisi, yandan profil: yükseklik, öne çıkıntı, yanlara yayılma
PR = np.array([(-.004, .0000, .014), (.0080, .0038, .013), (.0155, .0010, .016), (.0225, -.0010, .017), (.0285, .0012, .013), (.0345, .0002, .016), (.0392, .0015, .013), (.0450, .0006, .010), (.0520, .0012, .0075), (.0560, .0042, .0062), (.0605, .0076, .0054), (.0660, .0058, .0056), (.0740, .0036, .0062), (.0860, .0020, .0072), (.1000, -.0010, .012), (.1140, -.0008, .020), (.1260, .0010, .030), (.1450, .0, .040)])
PS = spline([[*r] for r in PR], 400, np.linspace(0, 1, len(PR)))
def HA(seg): t = 2*PI*np.arange(seg)/seg; return t - .5 * np.sin(t)  # noktalar yüzün önünde sıklaşır
# göz çukuru: iris ve göz akı yüzeyin gerisinde durur, kirpik yüzeyde kalır
def cukur(x, z): r = np.sqrt(((np.abs(x) - .0423) / .0186) ** 2 + ((z - .0934) / .0198) ** 2); return .0034 * (1 - smooth(r, .72, 1.20))
def headgrid(n=112, seg=136, off=0., goz=False):
    R = spline([[*r] for r in FT], n, np.linspace(0, 1, len(FT))); A = HA(seg); vs = []; g = lambda x, m, k: np.exp(-((x - m) / k) ** 2)
    for (z, w, yf, yb, tl) in R:
        y0 = min(yf + w * 1.05, .008, (yf + yb) / 2 + .012 if z > .02 else 9); c, s = np.cos(A), np.sin(A); ef = 2.0 + .22 * smooth(z, .04, .10); x = w * sp(s, np.where(c > 0, ef, 2.0)); y = np.where(c > 0, y0 - (y0 - yf) * sp(c, ef), y0 - (yb - y0) * c); dy = y - y0; zz = z + tl * (dy + np.sqrt(dy * dy + .0004)) / 2 + .13 * np.minimum(y, y0) - .13 * yf; fr = np.where(c > 0, 1., 0.); ax = np.abs(x)
        o_ = np.argsort(PS[:, 0]); pz = np.interp(zz, PS[o_, 0], PS[o_, 1]); pw_ = np.interp(zz, PS[o_, 0], PS[o_, 2])
        bump = pz * np.exp(-(x / pw_) ** 2) - .0046 * g(ax, .0430, .022) * g(zz, .098, .019) + .0056 * g(ax, .0490, .021) * g(zz, .0575, .0185)  # profil, göz çukuru, elmacık, yanak altı
        y = y - bump * fr + (cukur(x, zz) * fr if goz else 0); vs.append(np.stack([x * (1 + off / np.maximum(w, .02)), y + off * -np.sign(c) * np.abs(c), CH + zz + off * smooth(z, .14, .22)], 1))
    return np.concatenate(vs), n, seg
def facen(v): e = (v - V(0, .012, CH + .112)) / V(.082, .094, .120) ** 2; return e / np.linalg.norm(e, axis=1)[:, None]
HV, hn, hs = headgrid(112, 144, goz=True); F = grid(hn, hs, True); nb = len(HV); HV = np.vstack([HV, HV[:hs].mean(0), HV[-hs:].mean(0)]); F += [((j+1) % hs, j, nb) for j in range(hs)] + [((hn-1)*hs + j, (hn-1)*hs + (j+1) % hs, nb + 1) for j in range(hs)]
Part('bas', SKIN, HV, F, None, 'head', normals=facen, nmix=(.68 + .32 * (1 - smooth(np.sqrt(((np.abs(HV[:, 0]) - .0423) / .0186) ** 2 + ((HV[:, 2] - CH - .0934) / .0198) ** 2), 1.0, 1.7)) * (HV[:, 1] < 0))[:, None])
# yüz çizimi: önden izdüşümle yüze oturan iki ince katman
def decal(name, mat, x0, x1, z0, z1, off, cell, vo=0., n=25, goz=False):
    xs = np.linspace(x0, x1, n); zs = np.linspace(CH + z0, CH + z1, n); G, gn, gs = headgrid(260, 420, goz=goz); fr = G[G[:, 1] < -.005]; vs = []
    for z in zs:
        for x in xs:
            dd = (fr[:, 0] - x) ** 2 + (fr[:, 2] - z) ** 2; k = np.argpartition(dd, 8)[:8]; w = 1 / (dd[k] + 1e-9); vs.append([x, min((fr[k, 1] * w).sum() / w.sum(), np.sort(fr[k[:8], 1])[2]) - off, z])
    vs = np.array(vs); Y = vs[:, 1].reshape(n, n)
    for _ in range(8 if name == 'agiz' else 0 if goz else 1): P_ = np.pad(Y, 1, mode='edge'); Y = (P_[:-2, 1:-1] + P_[2:, 1:-1] + P_[1:-1, :-2] + P_[1:-1, 2:] + Y * 2) / 6
    Y0 = vs[:, 1].reshape(n, n); Y -= max(0, (Y - Y0).max()); vs[:, 1] = Y.ravel(); U = [[(u[0] * cell[0], 1 - vo - cell[1] + u[1] * cell[1]) for u in f] for f in guv(n, n, False)]; Part(name, mat, vs, grid(n, n, False), U, 'head', normals=facen, nmix=1.)
decal('gozler', 'goz', -.078, .078, .0395, .1565, .0009, (.25, .25), 0., 71, True); decal('kirpik', 'goz', -.078, .078, .0395, .1565, .0013, (.25, .25), .5, 31); decal('agiz', 'agiz', -.036, .036, .0087, .0627, .0010, (.25, .25))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giysi.py'), encoding='utf8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sac.py'), encoding='utf8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kur.py'), encoding='utf8').read())
