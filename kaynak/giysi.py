# --- kıyafet
def rings(z0, z1, k, grow=lambda t: (0, 0, 0)):
    R = spline(TORSO, np.linspace(z0, z1, k), TT); return [[*r[:1], r[1] + grow(i/(k-1))[0], r[2] + grow(i/(k-1))[1], r[3] + grow(i/(k-1))[2], r[4], r[5]] for i, r in enumerate(R)]
def box(name, mat, c, half, R=None, bones=None, bev=.25):
    c = V(*c); h = V(*half); b = min(h) * bev * 1.6; vs = []; 
    for z, k in ((-h[2], 1), (-h[2] + b, 0), (h[2] - b, 0), (h[2], 1)):
        X, Y = h[0] - b * k, h[1] - b * k; e = b * .8; ring = [(X - e, -Y), (X, -Y + e), (X, Y - e), (X - e, Y), (-X + e, Y), (-X, Y - e), (-X, -Y + e), (-X + e, -Y)]; vs += [V(x, y, z) for x, y in ring]
    vs = np.array(vs); vs = vs @ (np.array(R).T if R is not None else np.eye(3)) + c; F = grid(4, 8, True) + [tuple(range(7, -1, -1)), tuple(range(24, 32))]; return Part(name, mat, vs, F, None, bones, flat=True)
BD = ['hips', 'spine', 'chest', 'neck']
def torsow(v):
    z = v[:, 2]; a, b, c = smooth(z, .955, 1.03), smooth(z, 1.07, 1.15), smooth(z, 1.285, 1.345); return {'hips': 1 - a, 'spine': a * (1 - b), 'chest': b * (1 - c), 'neck': c}
body('bluz', 'orgu', rings(.955, 1.322, 12, lambda t: (.0045, .0045, .0045)), n=60, seg=72, bones=torsow)
body('yaka', 'orgu', [[1.312, 0.0465, 0.0450, 0.0470, .010, 2], [1.335, 0.0445, 0.0430, 0.0450, .010, 2], [1.341, 0.0435, 0.0420, 0.0440, .010, 2], [1.334, 0.0415, 0.0400, 0.0420, .010, 2]], n=10, seg=48, bones=['neck', 'chest'])
body('yakaserit', 'kirmizi', [[1.317, 0.0472, 0.0457, 0.0477, .010, 2], [1.3225, 0.0472, 0.0457, 0.0477, .010, 2]], n=3, seg=48, bones=['neck', 'chest'])
# iç giysi: yarım fermuar; örgü ve dikişler tizemi.js gölgelendiricisinde yüzeye işlenir
def icy(x, z, off): r = spline(TORSO, [z], TT)[0]; w, f_, e = r[1] + .0045 + off, r[2] + .0045 + off, r[5]; return r[4] - f_ * (1 - min(.98, abs(x) / w) ** e) ** (1 / e)
def icserit(name, mat, pts, w, off=.0012, n=30, **k):  # pts: [x, z] eğrisi boyunca şerit
    C = spline([[p[0], p[1]] for p in pts], n); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[T[:, 1], -T[:, 0]]; vs = []
    for c, m_ in zip(C, N):
        for h in (-w, -w * .5, 0, w * .5, w): x, z = c + m_ * h; vs.append([x, icy(x, z, off * (1 if abs(h) < w else .3)), z])
    return out(name, mat, vs, grid(n, 5, False), V(0, -1, 0), torsow, **k)
for q in (1, -1): icserit('ic_pat', 'siyah', [[q * .0058, 1.308], [q * .0058, 1.250], [q * .0058, 1.196]], .0020, .0020)
icserit('ic_fermuar', 'metal', [[0, 1.308], [0, 1.250], [0, 1.198]], .0024, .0016)
y_ = icy(0, 1.226, .0045); box('ic_cekec', 'metal', (0, y_, 1.232), (.0046, .0016, .0050), None, 'chest'); box('ic_cekec', 'kirmizi', (0, y_ - .0006, 1.217), (.0030, .0012, .0105), None, 'chest')
# şort
body('sort', 'sort', rings(.79, .99, 10, lambda t: (.0065, .0065, .0065)), n=36, seg=72, bones=['hips', 'upperLegL', 'upperLegR'], pw=3)
for s, q in (('L', 1), ('R', -1)):
    P = [[q * x, y, z, a + .0045, b + .0045] for x, y, z, a, b in LEG[:3]]; P[-1][2] = .705; tube('sortbacak', 'sort', P, n=20, seg=36, bones=['hips', 'upperLeg' + s], caps=(False, False), pw=6)
# pilili asimetrik etek: solu uzun. Etek kemikleri 8 yönde ikişer
SKN = 8; Z0, Z1 = .992, .745
def hem(A): return .010 + 0 * A
for i in range(SKN):
    a = 2*PI*i/SKN; o = V(math.sin(a), -math.cos(a), 0); p = [V(0, .006, 0) + o * V(r, r2, 0) + V(0, 0, z) for r, r2, z in ((.108, .080, .955), (.146, .118, .86), (.180, .160, .745))]; bone(f'etek{i+1}a', p[0], p[1], 'hips'); bone(f'etek{i+1}b', p[1], p[2], f'etek{i+1}a')
def skw(v):
    A = np.arctan2(v[:, 0], -(v[:, 1] - .006)) % (2*PI) / (2*PI) * SKN; z = v[:, 2]; h = 1 - smooth(z, .90, .975); lo = 1 - smooth(z, .80, .895); W = {'hips': 1 - h}
    for i in range(SKN): d = np.abs((A - i + SKN/2) % SKN - SKN/2); w = np.clip(1 - d, 0, 1) * h; W[f'etek{i+1}a'] = w * (1 - lo); W[f'etek{i+1}b'] = w * lo
    return W
NP = 18; FR = np.array([0, .035, .07, .11, .36, .62, .86, .965]); sg = NP * len(FR); n = 26; A = 2*PI*((np.arange(NP)[:, None] + FR[None]) / NP).ravel(); R = spline([[0, .1085, .0805, .081], [.10, .1175, .0885, .092], [.32, .1400, .1105, .117], [.65, .1690, .1420, .148], [1, .1930, .1700, .174]], n, [0, .1, .32, .65, 1]); vs = []
for i in range(n):
    s = i/(n-1); fr = (A / (2*PI) * NP) % 1; saw = np.interp(fr, [0, .07, .11, .36, .86, 1], [-.60, .46, .52, .34, -.42, -.60]); amp = .0150 * smooth(s, .02, .55); r = 1 + 0*A; z = Z0 - s * (Z0 - Z1 + hem(A)); x = np.sin(A) * (R[i, 1] + saw * amp); y = .006 - np.cos(A) * (np.where(np.cos(A) > 0, R[i, 2], R[i, 3]) + saw * amp); vs.append(np.stack([x, y, z], 1))
rowm = ['kirmizi' if 21 <= i <= 22 else 'siyah' for i in range(n - 1) for j in range(sg)]
Part('etek', 'siyah', np.concatenate(vs), grid(n, sg, True, flip=True), None, skw, mats=rowm)
# eteğin altında kalan şort ve bacak, pilelerin iç yüzünden dışarı taşamaz
for p_ in PARTS:
    pay = {'sort': .0050, 'sortbacak': .0050, 'bacak': .0095}.get(p_.name)
    if pay is None: continue
    v = p_.v; s_ = (Z0 - v[:, 2]) / (Z0 - Z1 + .010); u_ = np.linspace(0, 1, n); on = s_ <= 1.0; y_ = v[:, 1] - .006; ic = .0150 * smooth(s_, .02, .55) * .60 + pay
    a_ = np.interp(s_, u_, R[:, 1]) - ic; b_ = np.where(y_ < 0, np.interp(s_, u_, R[:, 2]), np.interp(s_, u_, R[:, 3])) - ic; k_ = np.sqrt((v[:, 0] / a_) ** 2 + (y_ / b_) ** 2); k_ = np.where(on & (k_ > 1), 1 / np.maximum(k_, 1e-6), 1); v[:, 0] *= k_; v[:, 1] = .006 + y_ * k_
body('kemer', 'beyaz', [[.968, 0.1215, 0.0895, 0.0895, .006, 2.1], [.973, 0.1240, 0.0915, 0.0915, .006, 2.1], [.992, 0.1225, 0.0900, 0.0900, .006, 2.1], [.997, 0.1185, 0.0860, 0.0860, .006, 2.1]], n=10, seg=72, bones=['hips'])
def rot(ax, a): ax = unit(V(*ax)); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
sl = np.array([[1, 0, .32], [0, 1, 0], [0, 0, 1]])
box('toka', 'metal', (.0, -.0845, .982), (.017, .004, .014), sl, 'hips'); box('toka2', 'kirmizi', (.0, -.0885, .982), (.0075, .002, .0095), sl, 'hips')
# mont: kısa, bol, önü açık. Açı 0 önde
JB = ['spine', 'chest', 'shoulderL', 'shoulderR', 'upperArmL', 'upperArmR']
def jw(v):
    z = v[:, 2]; ax = np.abs(v[:, 0]); b = smooth(z, 1.02, 1.12); arm = smooth(ax, .082, .142) * smooth(z, 1.12, 1.22); W = {'spine': (1 - b) * .8 + 0*z, 'hips': (1 - b) * .2, 'chest': b * (1 - arm * .75)}
    for s, q in (('L', 1), ('R', -1)): m = (v[:, 0] * q > 0); W['shoulder' + s] = b * arm * .40 * m; W['upperArm' + s] = b * arm * .35 * m
    return W
JR = [[1.012, .116, .092, .090, .008, 2.2], [1.030, .126, .102, .099, .008, 2.2], [1.075, .137, .110, .105, .008, 2.2], [1.130, .141, .1155, .104, .008, 2.3], [1.185, .140, .1130, .101, .008, 2.4], [1.228, .131, .0935, .095, .009, 2.4], [1.264, .107, .069, .082, .011, 2.3], [1.288, .074, .056, .067, .012, 2.1], [1.300, .064, .050, .060, .013, 2.0]]
JT = [r[0] for r in JR]; g0 = .46; gap = lambda i: 0
def jacket(name, mat, z0, z1, off, a0, a1, n, seg, solid=0, **k): return body(name, mat, [list(r) for r in spline(JR, np.linspace(z0, z1, 9), JT)], n=n, seg=seg, off=off, a0=a0, a1=a1, bones=jw, solid=solid, **k)
jacket('mont', 'beyaz', 1.012, 1.2030, 0, g0, 2*PI - g0, 32, 110, solid=.005, inner='kirmizi')
jacket('montbel', 'siyah', .990 + .012, 1.034, .0022, g0 - .01, 2*PI - g0 + .01, 8, 110, solid=.006)
for a in (g0, 2*PI - g0): jacket('fermuar', 'metal', 1.030, 1.298, .0015, a - .014, a + .014, 40, 4, solid=.003)
jacket('omuz', 'siyah', 1.2030, 1.300, 0, g0, 2*PI - g0, 26, 110, solid=.005, inner='kirmizi'); jacket('omuzserit', 'kirmizi', 1.1975, 1.2065, .0016, g0 + .05, 2*PI - g0 - .05, 4, 110)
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
    P = [[*(at(u) - V(0, 0, .030) * max(0, (-.030 - u) / .034)), a, b] for u, a, b in ((-.064, .003, .006), (-.056, .015, .022), (-.045, .022, .033), (-.018, .033, .043), (.008, .0405, .049), (.035, .0455, .0525), (.10, .0460, .0495), (.18, .0420, .0450), (.235, .0410, .0435), (.30, .0435, .0450), (.355, .0460, .0465), (.388, .0385, .0400), (.400, .0310, .033))]
    # kumaş kıvrımları: dirsek içinde toplanır, bileğe doğru büzülür; dış kolda şerit
    NR, NS = 56, 48; t = tube('kolluk', 'beyaz', f(P), n=NR, seg=NS, up=(0, -1, 0), bones=aw, caps=(False, False), solid=.003); u = np.repeat(np.linspace(0, 1, NR), NS); an = np.tile(2*PI*np.arange(NS)/NS, NR); c = np.repeat(spline([p[:3] for p in f(P)], NR), NS, 0); D = t.v - c; Dn = D / (np.linalg.norm(D, axis=1)[:, None] + 1e-9); on_ = -Dn[:, 1]
    dirsek = np.exp(-((u - .575) / .060) ** 2) * (.35 + .65 * smooth(on_, -.4, .8)); buz = smooth(u, .74, .90) * (1 - smooth(u, .965, 1.)); egik = np.exp(-((u - .40) / .07) ** 2) + np.exp(-((u - .76) / .06) ** 2)
    wr = .0034 * np.sin(u * 88 + .9 * np.cos(an)) * dirsek + .0017 * np.cos(9 * an + 1.3 * np.sin(2 * an)) * buz + .0016 * np.sin(u * 34 + 1.4 * np.sin(an)) * egik; t.v = c + D + Dn * wr[:, None]
    cu = (spline([p[:3] for p in f(P)], NR) * V(q, 1, 1) - SH) @ d; KR = int((cu < .052).sum()); DC = 24 if q > 0 else 0; dc = lambda k: min((k - DC) % NS, (DC - 1 - k) % NS)
    t.mats = ['kirmizi' if KR <= r_ <= KR + 3 else 'siyah' if r_ == KR + 5 or (r_ > KR + 5 and dc(k_) < 2) else 'kirmizi' if r_ > KR + 5 and dc(k_) == 2 else 'beyaz' for r_ in range(NR - 1) for k_ in range(NS)]
    # kol yüzeyinde yama: a = ön yüzden dışa açı, uz = boyuna konum
    TV = t.v.reshape(NR, NS, 3); CC = c.reshape(NR, NS, 3); fr = int(np.argmin(TV[NR//2, :, 1])); yon = 1 if (TV[NR//2, (fr + 6) % NS, 0] - TV[NR//2, fr, 0]) * q > 0 else -1
    def kpt(uz, a, off):
        r_ = np.clip(uz * (NR - 1), 0, NR - 1.001); k_ = (fr + yon * a / (2*PI) * NS) % NS; i0, j0 = int(r_), int(k_); a_, b_ = r_ - i0, k_ - j0; g_ = lambda X: (X[i0, j0] * (1 - b_) + X[i0, (j0 + 1) % NS] * b_) * (1 - a_) + (X[i0 + 1, j0] * (1 - b_) + X[i0 + 1, (j0 + 1) % NS] * b_) * a_
        p_ = g_(TV); return p_ + unit(p_ - g_(CC)) * off
    def kyama(name, mat, u0, u1, a0, a1, off, n=7, eg=0., **k):
        vs = [kpt(uz, a + eg * (uz - (u0 + u1) / 2), off) for uz in np.linspace(u0, u1, n) for a in np.linspace(a0, a1, n)]; return out(name, mat, vs, grid(n, n, False), kpt((u0 + u1) / 2, (a0 + a1) / 2, 1) - kpt((u0 + u1) / 2, (a0 + a1) / 2, 0), aw, **k)
    if q > 0:  # solda fermuarlı kalem cebi
        kyama('kolcep', 'siyah', .435, .535, .12, .86, .0066, n=9, solid=.0050); kyama('kolcep', 'metal', .452, .461, .18, .80, .0078, solid=.0012); kyama('kolcep', 'kirmizi', .461, .490, .20, .30, .0086, n=4, solid=.0014)
    tube('manset', 'siyah', f([[*at(u), a, a * 1.06] for u, a in ((.394, .0325), (.400, .0345), (.414, .0325), (.430, .0275), (.434, .0235))]), n=16, seg=36, up=(0, -1, 0), bones=['lowerArm' + s], caps=(False, False)); tube('manserit', 'kirmizi', f([[*at(u), a, a * 1.06] for u, a in ((.411, .0338), (.4175, .0325))]), n=3, seg=36, up=(0, -1, 0), bones=['lowerArm' + s], caps=(False, False))
# bileklik solda
tube('bileklik', 'kirmizi', [[*(WR - HD * .004), .0246, .0212], [*(WR + HD * .002), .0264, .0230], [*(WR + HD * .008), .0268, .0230], [*(WR + HD * .012), .0262, .0220]], n=8, seg=28, up=tuple(inw), bones=['handL'], caps=(False, False))
# çoraplar: sol diz üstü siyah, sağ kısa beyaz
def sock(s, q, z1, mat, off): 
    z = np.array([p[2] for p in LEG])[::-1]; X = np.array(LEG)[::-1]; Q = spline(X, np.linspace(.14, z1, 12), z); return tube('corap', mat, [[q * x, y, zz, a + off, b + off] for x, y, zz, a, b in Q], n=32, seg=32, bones=['upperLeg' + s, 'lowerLeg' + s], caps=(False, False), pw=7)
def band(s, q, z0, z1, mat, off): 
    z = np.array([p[2] for p in LEG])[::-1]; X = np.array(LEG)[::-1]; Q = spline(X, np.linspace(z0, z1, 4), z); return tube('lastik', mat, [[q * x, y, zz, a + off, b + off] for x, y, zz, a, b in Q], n=5, seg=36, bones=['upperLeg' + s, 'lowerLeg' + s], caps=(False, False), pw=7)
sock('L', 1, .640, 'siyah', .0028); band('L', 1, .618, .643, 'siyah', .0052); band('L', 1, .626, .634, 'kirmizi', .0060); sock('R', -1, .392, 'beyaz', .0028); band('R', -1, .370, .396, 'beyaz', .0052); band('R', -1, .379, .387, 'kirmizi', .0060)
# sağ bacakta kayış
band('R', -1, .605, .619, 'siyah', .0022); box('kayistoka', 'metal', (-.1448, -.004, .612), (.002, .008, .009), None, ['upperLegR'])
# botlar: tabandan konca tek yüzey. z kesitleri: [z, ön uç, arka uç, yarı genişlik]
BT_ = [[.006, .158, .0590, .0400], [.018, .1645, .0630, .0435], [.030, .1640, .0650, .0445], [.042, .1570, .0655, .0435], [.053, .1420, .0650, .0415], [.061, .1220, .0640, .0400], [.070, .0980, .0625, .0388], [.082, .0735, .0605, .0378], [.098, .0545, .0580, .0370], [.120, .0415, .0565, .0368], [.150, .0355, .0575, .0390], [.190, .0365, .0625, .0450], [.235, .0415, .0690, .0515], [.268, .0445, .0715, .0545], [.284, .0450, .0720, .0550]]
BZ = [r[0] for r in BT_]; BS = spline(BT_, 400, BZ); toe = lambda y: .013 * smooth(-y, .07, .175) ** 1.5
def bs(z, A, off=0.):  # z ve açıdan (0 önde) yüzey noktası, ayağın kendi ekseninde
    z = np.asarray(z, float); A = np.asarray(A, float); F_, B_, W_ = [np.interp(z, BS[:, 0], BS[:, k]) for k in (1, 2, 3)]; lo = 1 - smooth(z, .055, .115); e = 2.05 + .45 * lo; cy = (B_ - F_) / 2; hl = (F_ + B_) / 2
    y = cy - (hl + off) * sp(np.cos(A), e); x = (W_ + off) * sp(np.sin(A), e) * (1 - lo * (.17 * smooth(y, -.055, .055) + .10 * smooth(-y, .09, .17))); kr = .0011 * np.sin(z * 330 + np.cos(A)) * np.exp(-((z - .124) / .022) ** 2); return np.stack(np.broadcast_arrays(x * (1 + kr * 22), y * (1 + kr * 12), z + toe(y) * lo), -1)
def bw(s):
    def f(v): c = smooth(v[:, 2], .075, .150); t = smooth(-v[:, 1], .062, .105) * (1 - c); return {'lowerLeg' + s: c, 'foot' + s: (1 - c) * (1 - t), 'toes' + s: t}
    return f
def bput(q, P): return np.asarray(P) * V(q, 1, 1) + V(q * .0705, .004, 0)
def bpatch(name, mat, s, q, Z, A, off, solid=0): r_, c_ = A.shape; return Part(name, mat, bput(q, bs(Z, A, off).reshape(-1, 3)), grid(r_, c_, False, flip=q < 0), None, bw(s), **({'solid': solid} if solid else {}))
def btube(name, mat, s, q, P, r, n=14, seg=8): return tube(name, mat, [[*p, r, r] for p in bput(q, P)], n=n, seg=seg, up=(0, 0, 1), bones=bw(s))
for s, q in (('L', 1), ('R', -1)):
    n, m_ = 46, 48; zz = np.interp(np.linspace(0, 1, n), [0, .55, 1], [.006, .110, .284]); A = 2*PI*np.arange(m_)/m_; G = bs(zz[:, None], A[None]); Part('bot', 'siyah', bput(q, G.reshape(-1, 3)), grid(n, m_, True, flip=q < 0), None, bw(s), solid=.004)
    # üst kenarda dolgulu bant
    K_ = bs(np.full(37, .283), np.linspace(0, 2*PI, 37)); btube('botkenar', 'siyah', s, q, K_, .0042, 44, 6)
    # beyaz burun: sınırı y = sabit eğrisidir
    zc = np.linspace(.006, .0605, 26); lim = .118; TH = []
    for z_ in zc: a_ = np.linspace(0, 1.9, 500); yy = -bs(np.full(500, z_), a_)[:, 1]; TH.append(a_[max(1, (yy > lim).sum() - 1)])
    TH = np.array(TH); u_ = np.linspace(-1, 1, 41); bpatch('botburun', 'beyaz', s, q, np.repeat(zc[:, None], 41, 1), TH[:, None] * u_[None], .0016)
    # bağcık yolu: iki yanda kabarık şerit, çapraz bağcıklar, halkalar
    LZ = np.linspace(.084, .232, 6); aw_ = lambda z: np.interp(z, [.07, .10, .15, .25], [.40, .56, .62, .50])
    for sg_ in (1, -1):
        zz_ = np.linspace(.074, .2835, 22); w_ = np.linspace(0, 1, 4); bpatch('botserit', 'siyah', s, q, np.repeat(zz_[:, None], 4, 1), sg_ * (aw_(zz_)[:, None] - .10 + w_[None] * .34), .0026, .0024)
        for k, z_ in enumerate(LZ):
            c = bput(q, bs(z_, sg_ * (aw_(z_) + .05), .0030)); o = unit(c - V(q * .0705, .012, z_ - .02 * (z_ < .1))); tube('halka2', 'metal', [[*(c - o * .001), .0030, .0030], [*(c + o * .0012), .0030, .0030], [*(c + o * .0016), .0018, .0018]], n=5, seg=10, up=(0, 0, 1), bones=bw(s))
    for k in range(5):
        for sg_ in (1, -1): t_ = np.linspace(-1, 1, 9); z_ = LZ[k] + (LZ[k+1] - LZ[k]) * (t_ + 1) / 2; btube('bagcik', 'beyaz', s, q, bs(z_, sg_ * t_ * (aw_(z_) + .05), .0040 + .0012 * (sg_ > 0) * (1 - t_ ** 2)), .0019, 12, 6)
    t_ = np.linspace(-1, 1, 9); btube('bagcik', 'kirmizi', s, q, bs(np.full(9, LZ[-1]), t_ * (aw_(LZ[-1]) + .05), .0046), .0024, 12, 6)
    # bilek kayışı ve eğik toka, topuk çekeceği
    zk = np.linspace(.2445, .2575, 5); A_ = np.linspace(.86, 2*PI - .86, 60); bpatch('kayis', 'kirmizi', s, q, np.repeat(zk[:, None], 60, 1), np.repeat(A_[None], 5, 0), .0028, .0020)
    c = bput(q, bs(.251, PI/2 - .12, .0056)); box('kayistoka', 'metal', tuple(c), (.0022, .0085, .0095), np.array([[1, 0, 0], [0, 1, .30], [0, 0, 1]]), bw(s))
    zk = np.linspace(.046, .088, 10); bpatch('topuk', 'kirmizi', s, q, np.repeat(zk[:, None], 7, 1), PI + np.linspace(-.24, .24, 7)[None] * np.ones((10, 1)), .0022, .0020)
    # taban: ayağın izinden, yuvarlatılmış kenarlı
    A = 2*PI*np.arange(60)/60; L = bs(np.full(60, .018), A); c = L.mean(0)
    def sole(off, z): L_ = bs(np.full(60, .018), A, off); return np.c_[L_[:, 0], L_[:, 1], np.full(60, z) + toe(L_[:, 1]) * 1.05 - .004 * smooth(L_[:, 1], .0, .05) * (z < -.02)]
    P_ = [sole(o_, z_) for o_, z_ in ((-.0060, -.034), (-.0010, -.0330), (.0022, -.0295), (.0034, -.0230), (.0036, -.0120), (.0034, .0040), (.0022, .0098), (-.0010, .0120), (-.0060, .0122))]; v = bput(q, np.concatenate(P_)); F = grid(9, 60, True, flip=q < 0); Part('taban', 'beyaz', v, F + [tuple(range(60))[::(-1 if q > 0 else 1)]], None, bw(s))
    P_ = [sole(o_, z_) for o_, z_ in ((.0030, -.0185), (.0046, -.0175), (.0046, -.0105), (.0030, -.0095))]; Part('tabanserit', 'kirmizi', bput(q, np.concatenate(P_)), grid(4, 60, True, flip=q < 0), None, bw(s))
# kulaklık
arc = [[math.sin(t) * (.1235 + .0060 * abs(math.sin(2 * t))), .012, CH + .140 + math.cos(t) * (.1375 if abs(t) < PI/2 else .10), .0125 + .003 * abs(math.sin(t)), .0050] for t in np.linspace(-1.85, 1.85, 19)]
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
