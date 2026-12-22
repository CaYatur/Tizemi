# --- kıyafet
def rings(z0, z1, k, grow=lambda t: (0, 0, 0)):
    R = spline(TORSO, np.linspace(z0, z1, k), TT); return [[*r[:1], r[1] + grow(i/(k-1))[0], r[2] + grow(i/(k-1))[1], r[3] + grow(i/(k-1))[2], r[4], r[5]] for i, r in enumerate(R)]
BD = ['hips', 'spine', 'chest', 'neck']
def torsow(v):
    z = v[:, 2]; a, b, c = smooth(z, .955, 1.03), smooth(z, 1.07, 1.15), smooth(z, 1.285, 1.345); return {'hips': 1 - a, 'spine': a * (1 - b), 'chest': b * (1 - c), 'neck': c}
body('bluz', 'siyah', rings(.955, 1.322, 12, lambda t: (.0045, .0045, .0045)), n=60, seg=72, bones=torsow)
body('yaka', 'siyah', [[1.312, .0445, .043, .045, .010, 2], [1.335, .0425, .041, .043, .010, 2], [1.341, .0415, .040, .042, .010, 2], [1.334, .0395, .038, .040, .010, 2]], n=10, seg=48, bones=['neck', 'chest'])
body('yakaserit', 'kirmizi', [[1.317, .0452, .0437, .0457, .010, 2], [1.3225, .0452, .0437, .0457, .010, 2]], n=3, seg=48, bones=['neck', 'chest'])
# şort
body('sort', 'siyah', rings(.79, .99, 10, lambda t: (.0065, .0065, .0065)), n=36, seg=72, bones=['hips', 'upperLegL', 'upperLegR'], pw=3)
for s, q in (('L', 1), ('R', -1)):
    P = [[q * x, y, z, a + .0075, b + .0075] for x, y, z, a, b in LEG[:3]]; P[-1][2] = .705; tube('sortbacak', 'siyah', P, n=20, seg=36, bones=['hips', 'upperLeg' + s], caps=(False, False), pw=6)
# pilili asimetrik etek: solu uzun. Etek kemikleri 8 yönde ikişer
SKN = 8; Z0, Z1 = .992, .745
def hem(A): return .032 * np.sin(A - .35) + .008
for i in range(SKN):
    a = 2*PI*i/SKN; o = V(math.sin(a), -math.cos(a), 0); p = [V(0, .006, 0) + o * V(r, r2, 0) + V(0, 0, z) for r, r2, z in ((.108, .078, .955), (.150, .124, .86), (.178, .160, .745))]; bone(f'etek{i+1}a', p[0], p[1], 'hips'); bone(f'etek{i+1}b', p[1], p[2], f'etek{i+1}a')
def skw(v):
    A = np.arctan2(v[:, 0], -(v[:, 1] - .006)) % (2*PI) / (2*PI) * SKN; z = v[:, 2]; h = 1 - smooth(z, .90, .975); lo = 1 - smooth(z, .80, .895); W = {'hips': 1 - h}
    for i in range(SKN): d = np.abs((A - i + SKN/2) % SKN - SKN/2); w = np.clip(1 - d, 0, 1) * h; W[f'etek{i+1}a'] = w * (1 - lo); W[f'etek{i+1}b'] = w * lo
    return W
NP = 20; sg = NP * 6; n = 26; A = 2*PI*np.arange(sg)/sg; R = spline([[0, .1065, .0775, .077], [.10, .118, .090, .096], [.32, .152, .124, .130], [.65, .176, .155, .163], [1, .192, .178, .186]], n, [0, .1, .32, .65, 1]); vs = []
for i in range(n):
    s = i/(n-1); fr = (A / (2*PI) * NP) % 1; saw = np.interp(fr, [0, .17, .34, .84, 1], [-.62, .30, .5, -.45, -.62]); amp = .0165 * smooth(s, .10, .5); r = 1 + 0*A; z = Z0 - s * (Z0 - Z1 + hem(A)); x = np.sin(A) * (R[i, 1] + saw * amp); y = .006 - np.cos(A) * (np.where(np.cos(A) > 0, R[i, 2], R[i, 3]) + saw * amp); vs.append(np.stack([x, y, z], 1))
rowm = ['kirmizi' if 21 <= i <= 22 else 'siyah' for i in range(n - 1) for j in range(sg)]
Part('etek', 'siyah', np.concatenate(vs), grid(n, sg, True, flip=True), None, skw, mats=rowm)
body('kemer', 'beyaz', [[.968, .1115, .0835, .0835, .006, 2.1], [.973, .1140, .0855, .0855, .006, 2.1], [.992, .1125, .084, .084, .006, 2.1], [.997, .1085, .080, .080, .006, 2.1]], n=10, seg=72, bones=['hips'])
def box(name, mat, c, half, R=None, bones=None, bev=.25):
    c = V(*c); h = V(*half); b = min(h) * bev * 1.6; vs = []; 
    for z, k in ((-h[2], 1), (-h[2] + b, 0), (h[2] - b, 0), (h[2], 1)):
        X, Y = h[0] - b * k, h[1] - b * k; e = b * .8; ring = [(X - e, -Y), (X, -Y + e), (X, Y - e), (X - e, Y), (-X + e, Y), (-X, Y - e), (-X, -Y + e), (-X + e, -Y)]; vs += [V(x, y, z) for x, y in ring]
    vs = np.array(vs); vs = vs @ (np.array(R).T if R is not None else np.eye(3)) + c; F = grid(4, 8, True) + [tuple(range(7, -1, -1)), tuple(range(24, 32))]; return Part(name, mat, vs, F, None, bones, flat=True)
def rot(ax, a): ax = unit(V(*ax)); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
sl = np.array([[1, 0, .32], [0, 1, 0], [0, 0, 1]])
box('toka', 'metal', (.0, -.0815, .982), (.017, .004, .014), sl, 'hips'); box('toka2', 'kirmizi', (.0, -.0855, .982), (.0075, .002, .0095), sl, 'hips')
# mont: kısa, bol, önü açık. Açı 0 önde
JB = ['spine', 'chest', 'shoulderL', 'shoulderR', 'upperArmL', 'upperArmR']
def jw(v):
    z = v[:, 2]; ax = np.abs(v[:, 0]); b = smooth(z, 1.02, 1.12); arm = smooth(ax, .095, .165) * smooth(z, 1.12, 1.22); W = {'spine': (1 - b) * .8 + 0*z, 'hips': (1 - b) * .2, 'chest': b * (1 - arm * .75)}
    for s, q in (('L', 1), ('R', -1)): m = (v[:, 0] * q > 0); W['shoulder' + s] = b * arm * .40 * m; W['upperArm' + s] = b * arm * .35 * m
    return W
JR = [[1.012, .137, .108, .106, .008, 2.3], [1.030, .150, .121, .118, .008, 2.3], [1.075, .163, .132, .124, .008, 2.3], [1.130, .166, .132, .122, .008, 2.4], [1.185, .163, .122, .118, .008, 2.5], [1.228, .151, .100, .108, .009, 2.5], [1.264, .121, .074, .088, .011, 2.3], [1.288, .076, .056, .068, .012, 2.1], [1.300, .064, .050, .060, .013, 2.0]]
JT = [r[0] for r in JR]; g0 = .46; gap = lambda i: 0
def jacket(name, mat, z0, z1, off, a0, a1, n, seg, solid=0, **k): return body(name, mat, [list(r) for r in spline(JR, np.linspace(z0, z1, 9), JT)], n=n, seg=seg, off=off, a0=a0, a1=a1, bones=jw, solid=solid, **k)
jacket('mont', 'beyaz', 1.012, 1.300, 0, g0, 2*PI - g0, 48, 110, solid=.005, inner='kirmizi')
jacket('montbel', 'siyah', .990 + .012, 1.034, .0022, g0 - .01, 2*PI - g0 + .01, 8, 110, solid=.006)
for a in (g0, 2*PI - g0): jacket('fermuar', 'metal', 1.030, 1.298, .0015, a - .014, a + .014, 40, 4, solid=.003)
jacket('omuz', 'siyah', 1.205, 1.298, .0018, g0 + .05, 2*PI - g0 - .05, 20, 110); jacket('omuzserit', 'kirmizi', 1.1975, 1.2065, .0024, g0 + .05, 2*PI - g0 - .05, 4, 110)
body('montyaka', 'siyah', [[1.292, .066, .052, .061, .013, 2.05], [1.312, .069, .060, .064, .014, 2.05], [1.338, .077, .070, .073, .016, 2.05]], n=14, seg=80, a0=.52, a1=2*PI - .52, bones=['chest', 'neck'], solid=.006, inner='kirmizi', pw=2)
# sırtta eğik ses çubukları
for i, h in enumerate((.020, .038, .058, .034, .048, .024)):
    x = (i - 2.5) * .0165; zc = 1.112; v = []; 
    for zz in np.linspace(-h, h, 8):
        r = spline(JR, [zc + zz], JT)[0]
        for dx in (-.0052, .0052): X = x + dx + zz * .32; v.append([X, r[4] + (r[3] + .0016) * (1 - min(.98, abs(X) / r[1]) ** r[5]) ** (1 / r[5]), zc + zz])
    Part('cubuk', 'kirmizi' if i != 2 else 'siyah', np.array(v), grid(8, 2, False, flip=True), None, jw)
# kol: bol, bilekte lastik
for s, q in (('L', 1), ('R', -1)):
    f = (lambda P: P) if q > 0 else MIR; B = ['upperArm' + s, 'lowerArm' + s]; at = lambda u: SH + d * u if u < .232 else EL + unit(WR - EL) * (u - .232); aw = lambda v, s=s, q=q: (lambda u, c: {'shoulder' + s: c * .45, 'chest': c * .15, 'upperArm' + s: (1 - smooth(u, .175, .275)) * (1 - c * .6), 'lowerArm' + s: smooth(u, .175, .275) * (1 - c * .6)})(((v * V(q, 1, 1) - SH) @ unit(WR - SH)) / np.linalg.norm(WR - SH) * .444, 1 - smooth(((v * V(q, 1, 1) - SH) @ d), -.01, .07))
    P = [[*at(u), a, b] for u, a, b in ((-.062, .016, .026), (-.045, .024, .036), (-.018, .037, .048), (.008, .0475, .0565), (.035, .0545, .062), (.10, .0555, .059), (.18, .0500, .053), (.235, .0485, .051), (.30, .0520, .053), (.355, .0545, .0545), (.388, .0440, .045), (.400, .0310, .033))]
    # hafif kumaş kırışıkları
    t = tube('kolluk', 'beyaz', f(P), n=44, seg=32, up=(0, -1, 0), bones=aw, caps=(False, False), solid=.003); u = np.repeat(np.linspace(0, 1, 44), 32); an = np.tile(2*PI*np.arange(32)/32, 44); c = np.repeat(spline([p[:3] for p in f(P)], 44), 32, 0); wr = (.0028 * np.sin(u * 62 + 1.6 * np.cos(an)) * (np.exp(-((u - .54) / .12) ** 2) + 1.1 * np.exp(-((u - .88) / .07) ** 2))); D = t.v - c; t.v = c + D * (1 + wr / (np.linalg.norm(D, axis=1) + 1e-9))[:, None]
    tube('manset', 'siyah', f([[*at(u), a, a * 1.06] for u, a in ((.394, .0325), (.400, .0345), (.414, .0325), (.430, .0275), (.434, .0235))]), n=16, seg=36, up=(0, -1, 0), bones=['lowerArm' + s], caps=(False, False)); tube('manserit', 'kirmizi', f([[*at(u), a, a * 1.06] for u, a in ((.411, .0338), (.4175, .0325))]), n=3, seg=36, up=(0, -1, 0), bones=['lowerArm' + s], caps=(False, False))
    t.mats = ['kirmizi' if 14 <= r_ <= 16 else 'siyah' if r_ == 18 else 'beyaz' for r_ in range(43) for _ in range(32)]
# parmaksız eldiven yalnızca sağda, bileklik solda
tube('bileklik', 'kirmizi', [[*(WR - HD * .004), .0240, .0200], [*(WR + HD * .002), .0258, .0216], [*(WR + HD * .008), .0258, .0212], [*(WR + HD * .012), .0248, .0196]], n=8, seg=28, up=tuple(inw), bones=['handL'], caps=(False, False))
# çoraplar: sol diz üstü siyah, sağ kısa beyaz
def sock(s, q, z1, mat, off): 
    z = np.array([p[2] for p in LEG])[::-1]; X = np.array(LEG)[::-1]; Q = spline(X, np.linspace(.14, z1, 12), z); return tube('corap', mat, [[q * x, y, zz, a + off, b + off] for x, y, zz, a, b in Q], n=50, seg=36, bones=['upperLeg' + s, 'lowerLeg' + s], caps=(False, False), pw=7)
def band(s, q, z0, z1, mat, off): 
    z = np.array([p[2] for p in LEG])[::-1]; X = np.array(LEG)[::-1]; Q = spline(X, np.linspace(z0, z1, 4), z); return tube('lastik', mat, [[q * x, y, zz, a + off, b + off] for x, y, zz, a, b in Q], n=5, seg=36, bones=['upperLeg' + s, 'lowerLeg' + s], caps=(False, False), pw=7)
sock('L', 1, .640, 'siyah', .0028); band('L', 1, .618, .643, 'siyah', .0052); band('L', 1, .626, .634, 'kirmizi', .0060); sock('R', -1, .392, 'beyaz', .0028); band('R', -1, .370, .396, 'beyaz', .0052); band('R', -1, .379, .387, 'kirmizi', .0060)
# sağ bacakta kayış
band('R', -1, .605, .619, 'siyah', .0022); box('kayistoka', 'metal', (-.128, -.004, .612), (.002, .008, .009), None, ['upperLegR'])
# botlar
for s, q in (('L', 1), ('R', -1)):
    B = ['foot' + s, 'toes' + s]; X = np.array(LEG)[::-1]; z = X[:, 2]
    bt = [[q * .069, .010, .040, .0405, .0480], [q * .069, .012, .085, .0375, .0455], [q * .069, .015, .125, .0385, .0440], [q * .069, .014, .17, .0445, .049], [q * .0695, .014, .235, .0520, .0555], [q * .070, .013, .272, .0550, .0585], [q * .070, .013, .280, .0545, .058]]
    tube('konc', 'siyah', bt, n=26, seg=40, bones=['lowerLeg' + s, 'foot' + s], caps=(False, False), solid=.004, pw=8); tube('koncserit', 'beyaz', [[q * .0697, .0135, .252, .0552, .0588], [q * .070, .013, .268, .0567, .0602]], n=4, seg=40, bones=['lowerLeg' + s], caps=(False, False))
    rs = [[.066, .012, .016], [.062, .029, .034], [.046, .0400, .047], [.012, .0430, .052], [-.028, .0425, .0475], [-.062, .0445, .040], [-.098, .0475, .0345], [-.130, .0450, .0300], [-.154, .0330, .0235], [-.166, .0110, .0125]]; toe = lambda y: .014 * smooth(-y, .06, .175) ** 1.5; rs = [[y, w, r - .002 + toe(y), r] for y, w, r in rs]
    bt_ = tube('bot', 'siyah', [[q * (.069 + .006 * smooth(-y, 0, .1)), y, h, w, r] for y, w, h, r in rs], n=36, seg=36, up=(0, 0, 1), e=2.7, bones=B, pw=6); bt_.mats = ['beyaz' if r_ >= 29 else 'siyah' for r_ in range(35) for _ in range(36)] + ['siyah'] * 36 + ['beyaz'] * 36
    ol = lambda g: [[y - (g if i == 9 else -g if i == 0 else 0), w + g] for i, (y, w, h, r) in enumerate(rs)]
    for nm, m, z0, z1, g in (('taban', 'beyaz', -.034, .010, .0050), ('tabanserit', 'kirmizi', -.017, -.008, .0066)):
        O = spline([[y, w, 0] for y, w in ol(g)], 40); L = [[q * (.069 + .006 * smooth(-y, 0, .1)) + w * sg_, y] for sg_, part in ((1, O), (-1, O[::-1])) for y, w, _ in part]; L = np.array(L); m_ = len(L); vs = []
        for zz, k in ((z0, .955), (z0 + .004, 1), (z1 - .004, 1), (z1, .97)) if nm == 'taban' else ((z0, 1), (z1, 1)): c = L.mean(0); P2 = c + (L - c) * k; tr = .014 * smooth(-(P2[:, 1]), .06, .175) ** 1.5; vs.append(np.c_[P2, zz + tr])
        r_ = len(vs); v = np.concatenate(vs); F = grid(r_, m_, True, flip=q > 0); 
        if nm == 'taban': F += [tuple(range(m_))[::(1 if q > 0 else -1)], tuple(range((r_-1)*m_, r_*m_))[::(-1 if q > 0 else 1)]]
        Part(nm, m, v, F, None, B, pw=6)
    box('topuk', 'kirmizi', (q * .069, .0685, .062), (.012, .004, .020), None, B); band_ = [spline(bt, [zz_], [p[2] for p in bt])[0] for zz_ in (.196, .206, .216)]; tube('kayis', 'beyaz', [[c[0], c[1], c[2], c[3] + .0035, c[4] + .0035] for c in band_], n=5, seg=40, bones=['lowerLeg' + s], caps=(False, False)); c = band_[1]; box('kayistoka', 'metal', (c[0] + q * (c[3] + .004), c[1] - .008, .206), (.003, .010, .010), None, ['lowerLeg' + s])
    # bağcıklar
    for k in range(3): zz = .098 + k * .032; c = spline(bt, [zz], [p[2] for p in bt])[0]; box('bagcik', 'kirmizi' if k == 2 else 'beyaz', (c[0], c[1] - c[4] - .003, zz), (.017, .0035, .0045), rot((1, 0, 0), .05), ['lowerLeg' + s, 'foot' + s])
# kulaklık
arc = [[math.sin(t) * .1235, .012, CH + .140 + math.cos(t) * (.1315 if abs(t) < PI/2 else .10), .0125 + .003 * abs(math.sin(t)), .0050] for t in np.linspace(-1.85, 1.85, 19)]
tube('kulaklikbant', 'beyaz', arc, n=64, seg=16, up=(0, 1, 0), e=3, bones='head'); tube('kulaklikserit', 'kirmizi', [[x * 1.030, y, CH + .140 + (z - CH - .140) * 1.030, .0050, .0036] for x, y, z, a, b in arc[3:-3]], n=50, seg=10, up=(0, 1, 0), e=3, bones='head')
def disc(name, mat, x0, x1, r, q, cy=.012, cz=CH + .088, prof=None, seg=40):
    pr = prof or [(0, .80), (.12, .95), (.5, 1), (.88, .95), (1, .82)]; return tube(name, mat, [[q * (x0 + (x1 - x0) * u), cy, cz, r * k, r * k * 1.12] for u, k in pr], n=16, seg=seg, up=(0, 0, 1), e=2.4, bones='head')
for q in (1, -1):
    disc('yastik', 'siyah', .090, .122, .040, q); disc('kapak', 'beyaz', .119, .141, .037, q); disc('halka', 'kirmizi', .1365, .1435, .0300, q); disc('kapakic', 'siyah', .1375, .1450, .0258, q)
    for k in (-1, 0, 1): h = (.007, .0125, .0085)[k + 1]; box('isik', 'isik', (q * .1455, .012 + k * .0098, CH + .088), (.0012, .0029, h * 1.1), np.array([[1, 0, 0], [0, 1, -.30], [0, 0, 1]]), 'head')
tube('mikrofonkol', 'siyah', [[.128, -.014, CH + .062, .0028, .0028], [.118, -.050, CH + .034, .0026, .0026], [.080, -.086, CH + .016, .0024, .0024], [.052, -.106, CH + .017, .0024, .0024]], n=24, seg=10, bones='head'); tube('mikrofon', 'siyah', [[.056, -.105, CH + .017, .0045, .0045], [.050, -.1075, CH + .0175, .0070, .0070], [.042, -.110, CH + .018, .0070, .0070], [.037, -.111, CH + .018, .0040, .0040]], n=12, seg=16, bones='head')

# --- tarza göre açılan aksesuarlar (adları ek_ ile başlar)
for q in (1, -1):
    a = q * .62; o = V(math.sin(a), 0, math.cos(a)); b = V(math.sin(a) * .1235, .012, CH + .140 + math.cos(a) * .1315); tip = unit(o + V(q * .10, 0, .25))
    tube('ek_kulak', 'siyah', [[*(b - o * .004), .031, .010], [*(b + o * .012), .0305, .012], [*(b + o * .030 + tip * .004), .021, .0095], [*(b + o * .046 + tip * .010), .010, .006], [*(b + o * .056 + tip * .014), .0015, .0015]], n=16, seg=20, up=(0, -1, 0), e=2.3, bones='head')
    tube('ek_kulak', 'isik', [[*(b + o * .008 - V(0, .0085, 0)), .019, .0055], [*(b + o * .024 + tip * .003 - V(0, .0075, 0)), .013, .0045], [*(b + o * .040 + tip * .009 - V(0, .0045, 0)), .0015, .001]], n=10, seg=14, up=(0, -1, 0), e=2.3, bones='head')
A_ = np.linspace(-1.18, 1.18, 60); vv = []; rw = [(-1, 0), (-.8, .0016), (0, .0022), (.8, .0016), (1, 0)]
for a in A_: h_ = .0185 * (1 - .35 * (abs(a) / 1.18) ** 3); vv += [[math.sin(a) * (.1060 + d_), .010 - math.cos(a) * (.1160 + d_), CH + .094 + k_ * h_ - .006 * math.cos(a) * (k_ < 0) * -k_] for k_, d_ in rw]
Part('ek_vizor', 'cam', vv, grid(60, 5, False, flip=True), None, 'head')
for k_, r_ in ((1, .0014), (-1, .0014)): tube('ek_vizor', 'isik', [[math.sin(a) * .1066, .010 - math.cos(a) * .1166, CH + .094 + k_ * .0185 * (1 - .35 * (abs(a) / 1.18) ** 3) - (.006 * math.cos(a) if k_ < 0 else 0), r_, r_] for a in np.linspace(-1.18, 1.18, 24)], n=60, seg=8, up=(0, 0, 1), bones='head')
