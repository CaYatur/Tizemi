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
def kabar(v, d, cy=.006): r = v - np.c_[np.zeros(len(v)), np.full(len(v), cy), v[:, 2]]; return v + r / (np.linalg.norm(r, axis=1)[:, None] + 1e-9) * np.asarray(d)[:, None]
b_ = PARTS[-1]; z = b_.v[:, 2]; a = np.arctan2(b_.v[:, 0], -(b_.v[:, 1] - .006)); bel = np.exp(-((z - 1.016) / .020) ** 2); b_.v = kabar(b_.v, .0075 * bel + .0030 * bel * np.sin(9 * a + 1.2 * np.sin(2 * a)) + .0022 * np.sin(z * 95 + 3.2 * np.abs(a)) * smooth(z, 1.02, 1.05) * (1 - smooth(z, 1.09, 1.14)) * smooth(np.abs(a), .15, .5))  # kemerin üstünde toplanan kumaş
# göğüs hattı: giysinin altından hafifçe belli olan yumuşak bir kavis
def gogus(x, z): d = z - 1.176; return .0085 * np.exp(-((np.abs(x) - .043) / .036) ** 2) * np.exp(-(d / np.where(d > 0, .046, .033)) ** 2)
b_.v[:, 1] -= gogus(b_.v[:, 0], b_.v[:, 2]) * smooth(-(b_.v[:, 1] - .006), .02, .06)
b_.v[:, 0] -= np.sign(b_.v[:, 0]) * .010 * smooth(np.abs(b_.v[:, 0]), .090, .114) * smooth(b_.v[:, 2], 1.13, 1.18)  # ceketin altında kalan omuzlar kolun kumaşına değmez
body('yaka', 'orgu', [[1.312, 0.0465, 0.0450, 0.0470, .010, 2], [1.335, 0.0445, 0.0430, 0.0450, .010, 2], [1.341, 0.0435, 0.0420, 0.0440, .010, 2], [1.334, 0.0415, 0.0400, 0.0420, .010, 2]], n=10, seg=48, bones=['neck', 'chest'])
body('yakaserit', 'kirmizi', [[1.317, 0.0472, 0.0457, 0.0477, .010, 2], [1.3225, 0.0472, 0.0457, 0.0477, .010, 2]], n=3, seg=48, bones=['neck', 'chest'])
# iç giysi: yarım fermuar; örgü tizemi.js gölgelendiricisinde yüzeye işlenir
def icy(x, z, off): r = spline(TORSO, [z], TT)[0]; w, f_, e = r[1] + .0045 + off, r[2] + .0045 + off, r[5]; return r[4] - f_ * (1 - min(.98, abs(x) / w) ** e) ** (1 / e) - float(gogus(x, z))
def dizi(name, mat, K, bones, **k):  # küçük küplerden sıra. K: (merkez, eksenler, yarı boylar)
    vs = [np.asarray(c) + np.array([[x, y, z] for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) * h @ np.asarray(R) for c, R, h in K]
    return Part(name, mat, np.concatenate(vs), [tuple(8 * i + a for a in f) for i in range(len(K)) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))], None, bones, flat=True, **k)
# yarım fermuar: yüzeyi izleyen eksen boyunca kumaş yatağı, karşılıklı dişler, üstte başlık ve ondan sarkan kulp, altta durdurucu
IZ = np.linspace(1.309, 1.190, 120); IP = np.array([[0, icy(0, z, 0), z] for z in IZ]); IS = np.r_[0, np.cumsum(np.linalg.norm(np.diff(IP, axis=0), axis=1))]
def ick(u):  # tepeden u metre aşağıda: nokta ve eksenler (sağ, içeri, yukarı)
    p = np.array([np.interp(u, IS, IP[:, i]) for i in range(3)]); q = np.array([np.interp(u + .004, IS, IP[:, i]) - np.interp(u - .004, IS, IP[:, i]) for i in range(3)]); Z = unit(-q); return p, np.array([V(1, 0, 0), np.cross(Z, V(1, 0, 0)), Z])
L_ = .1085; PR = ((-.0084, -.0012), (-.0076, .0013), (-.0056, .0017), (-.0040, .0008), (.0040, .0008), (.0056, .0017), (.0076, .0013), (.0084, -.0012)); vs = []; US = np.r_[np.linspace(0, L_ - .004, 26), L_ - .0025, L_ - .0008, L_]
for u in US:
    p, R = ick(u); k_ = 1 if u <= L_ - .004 else (L_ - u) / .004; vs += [p + R[0] * x * (.80 + .20 * k_) - R[1] * (h * k_ - .0012 * (1 - k_)) for x, h in PR]
out('ic_pat', 'siyah', vs, grid(len(US), len(PR), False), V(0, -1, 0), torsow)
dizi('ic_fermuar', 'metal', [(lambda p, R, q: (p + R[0] * q * .0011 - R[1] * .0017, R, (.0019, .0010, .0010)))(*ick(u), q) for u, q in zip(np.arange(.0008, .1020, .00165), np.resize([1, -1], 99))], torsow)
def ickutu(mat, u, h, kal, x=0): p, R = ick(u); return box('ic_cekec', mat, p + R[0] * x - R[1] * kal, h, R.T, torsow)
ickutu('metal', .1035, (.0036, .0014, .0017), .0018)
ickutu('metal', .0150, (.0046, .0017, .0058), .0034); ickutu('metal', .0165, (.0015, .0011, .0040), .0058)
ickutu('metal', .0218, (.0024, .0008, .0022), .0050); ickutu('kirmizi', .0325, (.0031, .0010, .0095), .0046)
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
    s = i/(n-1); fr = np.tile(FR, NP); saw = np.interp(fr, [0, .07, .11, .36, .86, 1], [-.70, .52, .56, .30, -.46, -.70]); amp = .0160 * smooth(s, .0, .42); r = 1 + 0*A; z = Z0 - s * (Z0 - Z1 + hem(A)); x = np.sin(A) * (R[i, 1] + saw * amp); y = .006 - np.cos(A) * (np.where(np.cos(A) > 0, R[i, 2], R[i, 3]) + saw * amp); vs.append(np.stack([x, y, z], 1))
rowm = ['kirmizi' if 21 <= i <= 22 else 'siyah' for i in range(n - 1) for j in range(sg)]
Part('etek', 'siyah', np.concatenate(vs), grid(n, sg, True, flip=True), None, skw, mats=rowm)
# eteğin altında kalan şort ve bacak, pilelerin iç yüzünden dışarı taşamaz
for p_ in PARTS:
    pay = {'sort': .0050, 'sortbacak': .0050, 'bacak': .0095}.get(p_.name)
    if pay is None: continue
    v = p_.v; s_ = (Z0 - v[:, 2]) / (Z0 - Z1 + .010); u_ = np.linspace(0, 1, n); on = s_ <= 1.0; y_ = v[:, 1] - .006; ic = .0160 * smooth(s_, .0, .42) * .70 + pay
    a_ = np.interp(s_, u_, R[:, 1]) - ic; b_ = np.where(y_ < 0, np.interp(s_, u_, R[:, 2]), np.interp(s_, u_, R[:, 3])) - ic; k_ = np.sqrt((v[:, 0] / a_) ** 2 + (y_ / b_) ** 2); k_ = np.where(on & (k_ > 1), 1 / np.maximum(k_, 1e-6), 1); v[:, 0] *= k_; v[:, 1] = .006 + y_ * k_
body('kemer', 'beyaz', [[.961, .1190, .0905, .0935, .006, 2.1], [.9645, .1220, .0935, .0965, .006, 2.1], [.9945, .1165, .0890, .0905, .006, 2.1], [.9980, .1130, .0855, .0870, .006, 2.1]], n=10, seg=72, bones=['hips'])
def rot(ax, a): ax = unit(V(*ax)); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
# gümüş toka, ortası kırmızı; yanında kemer köprüsü
def kemery(x, z=.979): w, f_ = np.interp(z, [.9645, .9945], [.1220, .1165]), np.interp(z, [.9645, .9945], [.0935, .0890]); return .006 - f_ * (1 - (abs(x) / w) ** 2.1) ** (1 / 2.1)
eg = np.array([[1, 0, 0], [0, 1, .15], [0, 0, 1]])  # kemerin eğimi
box('toka', 'metal', (-.016, kemery(-.016) - .0010, .9795), (.0185, .0036, .0190), eg, 'hips'); box('toka2', 'kirmizi', (-.016, kemery(-.016) - .0040, .9795), (.0082, .0018, .0122), eg, 'hips')
kx = .045; box('koprü', 'beyaz', (kx, kemery(kx) - .0004, .9795), (.0052, .0030, .0195), rot((0, 0, 1), .26) @ eg, 'hips')
# mont: kısa, bol, önü açık. Açı 0 önde
# göğsün altında serbest sallanan etek: önde, yanlarda ve arkada ikişer kemik
for s, q in (('L', 1), ('R', -1)):
    P = [V(q * .107, -.0705, 1.165), V(q * .114, -.078, 1.050), V(q * .114, -.0755, .962)]; bone('mont1' + s, P[0], P[1], 'chest'); bone('mont2' + s, P[1], P[2], 'mont1' + s); bone('montYan' + s, (q * .146, .026, 1.145), (q * .150, .027, 1.050), 'chest'); bone('montYan2' + s, (q * .150, .027, 1.050), (q * .149, .027, .962), 'montYan' + s)
bone('montArka', (0, .114, 1.155), (0, .120, 1.050), 'chest'); bone('montArka2', (0, .120, 1.050), (0, .124, .962), 'montArka')
def montsal(v, W):  # W'nin alt kısmını sallanan kemiklere devreder; açı 0 önde
    z, x = v[:, 2], v[:, 0]; A = np.abs(np.arctan2(x, -(v[:, 1] - .008))); h = 1 - smooth(z, 1.060, 1.170); lo = 1 - smooth(z, 1.005, 1.085); W = {n: w * (1 - h) for n, w in W.items()}
    yan = np.interp(A, [.85, 1.75, 2.0, PI], [0, 1, 1, 0]); ark = np.interp(A, [2.0, PI], [0, 1]); on = 1 - yan - ark
    for s, q in (('L', 1), ('R', -1)): m = x * q > 0; W['mont1' + s] = h * on * (1 - lo) * m; W['mont2' + s] = h * on * lo * m; W['montYan' + s] = h * yan * (1 - lo) * m; W['montYan2' + s] = h * yan * lo * m
    W['montArka'] = h * ark * (1 - lo); W['montArka2'] = h * ark * lo; return W
def jw(v):  # kırmızı çizgi ve altı kolu hiç izlemez: kol kalkınca da dümdüz kalır. Yalnız omuz başı köprücükle oynar
    z = v[:, 2]; ax = np.abs(v[:, 0]); b = smooth(z, 1.02, 1.12); arm = smooth(ax, .070, .118) * smooth(z, 1.2075, 1.250); W = {'spine': (1 - b) * .8 + 0*z, 'hips': (1 - b) * .2, 'chest': b * (1 - arm)}
    for s, q in (('L', 1), ('R', -1)): m = (v[:, 0] * q > 0); W['shoulder' + s] = b * arm * m
    return montsal(v, W)
JR = [[.962, .1500, .1230, .1180, .006, 2.2], [.985, .1545, .1290, .1215, .006, 2.2], [1.030, .1540, .1300, .1190, .007, 2.2], [1.090, .1510, .1285, .1130, .008, 2.25], [1.140, .1480, .1250, .1085, .008, 2.3], [1.185, .1420, .1170, .1030, .008, 2.4], [1.228, .1310, .0955, .0960, .009, 2.4], [1.264, .1070, .0700, .0830, .011, 2.3], [1.288, .0750, .0570, .0680, .012, 2.1], [1.300, .0650, .0510, .0610, .013, 2.0]]
JT = [r[0] for r in JR]; acik = lambda z: np.interp(z, [.962, 1.03, 1.12, 1.20, 1.26, 1.30], [.70, .60, .50, .455, .47, .52])  # ön açıklık: yakada dar, etekte geniş
def ceket(name, mat, z0, z1, off, n, seg, u0=0., u1=1., solid=0, mats=None, ek=lambda z: 0*z, **k):
    # u: 0 sol ön kenar, 1 sağ ön kenar (arkadan dolanır). Ön kenarlar gövdeden ayrılıp sarkar.
    R = spline([list(r) for r in JR], np.linspace(z0, z1, n), JT); vs = []; U = np.linspace(u0, u1, seg)
    for z, w, f, b, cy, e in R:
        g_ = acik(z); A = g_ + (2*PI - 2*g_) * U; s, c = sp(np.sin(A), e), sp(np.cos(A), e); kn = np.minimum(A - g_, 2*PI - g_ - A); alt = 1 - smooth(z, .99, 1.17); on = np.exp(-(np.maximum(kn, 0) / .42) ** 2)
        x = w * s; y = cy - np.where(c > 0, f, b) * c; q = np.sign(np.sin(A)); yan = np.abs(np.sin(A)); ark = smooth(-np.cos(A), .1, .8)
        # kıvrımlar: koltuk altından öne inen verev, etekte sarkma, arkada kürek altı
        kv_ = lambda z0, eg, k, a_, m0, m1: a_ * np.exp(-np.abs((z - z0 + eg * (yan - .7)) / k) ** 1.5) * smooth(yan, m0, m1) * (1 - .75 * smooth(yan, .90, .99))
        d_ = .0045 * alt * np.sin(5.2 * (A - PI) + q * 1.1) + kv_(1.128, .10, .013, .0085, .35, .75) - kv_(1.103, .11, .013, .0070, .30, .75) + kv_(1.064, .075, .012, .0070, .42, .85) - kv_(1.044, .080, .011, .0050, .42, .85) - .0040 * np.exp(-((z - 1.085) / .016) ** 2) * ark * np.cos(3 * (A - PI)) + .0045 * np.exp(-((z - 1.120 - .03 * np.cos(2 * A)) / .012) ** 2) * ark + .0070 * np.exp(-((z - 1.018) / .015) ** 2)
        r_ = np.hypot(x, y - cy) + 1e-9; k_ = 1 + (d_ + off) / r_; x = x * k_ + q * on * alt * .010; y = cy + (y - cy) * k_ - on * alt * .012
        vs.append(np.stack([x, y, np.full(seg, z) - on * alt * .012 + ek(A)], 1))
    return Part(name, mat, np.concatenate(vs), grid(n, seg, False), None, jw, mats=mats, solid=solid, **k)
ceket('mont', 'beyaz', .985, 1.2030, 0, 40, 124, solid=.005)
ceket('montbel', 'siyah', .962, .9995, .0020, 9, 124, -.0015, 1.0015, solid=.0084)
# fermuar: ön kenar boyunca eşit genişlikte koyu bant, ince metal kordon ve açıklığa bakan dişler
for q in (0, 1):
    NF = 160; du = .012; g_ = ceket('x', 'metal', .964, 1.298, .0012, NF, 2, *((0., du) if q == 0 else (1., 1. - du))); PARTS.remove(g_); G = g_.v.reshape(NF, 2, 3); S_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 0], axis=0), axis=1))]
    def kk(u, q=q, G=G, S_=S_):  # kenarda u metre yukarıda: nokta ve eksenler (kumaşa doğru, dışa, yukarı)
        a, b = [np.array([np.interp(u + d, S_, G[:, c, i]) for i in range(3)]) for d, c in ((0, 0), (0, 1))]; Z = unit(np.array([np.interp(u + .006, S_, G[:, 0, i]) - np.interp(u - .006, S_, G[:, 0, i]) for i in range(3)])); X = b - a; X = unit(X - Z * X.dot(Z)); Y = np.cross(X, Z) * (1 if q == 0 else -1); return a, np.array([X, Y * np.sign(-Y[1] + 1e-9), Z])
    for mat, KP in (('siyah', ((.0052, -.0012), (.0046, .0013), (.0006, .0016), (-.0006, .0008), (-.0006, -.0044), (.0040, -.0070))), ('metal', ((.0008, .0004), (.0004, .0021), (-.0008, .0025), (-.0019, .0018), (-.0022, .0004), (-.0016, -.0012), (-.0004, -.0014)))):
        US = np.linspace(0, S_[-1], 84); vs = [p + R[0] * x + R[1] * h for p, R in map(kk, US) for x, h in KP]; Part('fermuar', mat, np.array(vs), grid(len(US), len(KP), False, flip=q == 1), None, jw)
    dizi('fermuar', 'metal', [(lambda p, R: (p - R[0] * .0032 + R[1] * .0006, R, (.0016, .0011, .0011)))(*kk(u)) for u in np.arange(.0030, S_[-1] - .002, .0037)], jw); p, R = kk(.0012); dizi('fermuar', 'metal', [(p - R[0] * .0022 + R[1] * .0008, R, (.0032, .0018, .0026))], jw)
# omuz parçası ve kırmızı şeridi koltuk altından da kesintisiz dolanır; koltuk altını dolduran kumaş da aynı siyahtır
ceket('omuz', 'siyah', 1.2030, 1.300, 0, 30, 148, solid=.005); ceket('omuzserit', 'kirmizi', 1.1965, 1.2065, .0012, 4, 148, .008, .992)
# dik yaka: boyundan ayrı durur, uçları dışa açılır
v = []; NY, SY = 16, 80
for i, t in enumerate(np.linspace(0, 1, NY)):
    g_ = .50 + .10 * t; A = np.linspace(g_, 2*PI - g_, SY); on = np.exp(-((np.minimum(A, 2*PI - A) - g_) / .55) ** 2); w, f, b, cy = [np.interp(t, [0, .35, 1], q_) for q_ in ((.0660, .0745, .0840), (.0520, .0660, .0760), (.0615, .0690, .0760), (.013, .015, .018))]; s, c = np.sin(A), np.cos(A)
    v.append(np.stack([w * s + np.sign(s) * on * .012 * t, cy - np.where(c > 0, f, b) * c - on * .010 * t, 1.291 + .053 * t * (1 - .10 * on)], 1))
Part('montyaka', 'siyah', np.concatenate(v), grid(NY, SY, False), None, ['chest', 'neck'], solid=.006, pw=2)
# kol: bol, bilekte lastik
for s, q in (('L', 1), ('R', -1)):
    f = (lambda P: P) if q > 0 else MIR; B = ['upperArm' + s, 'lowerArm' + s]; at = lambda u: SH + d * u if u < .232 else EL + unit(WR - EL) * (u - .232); aw = lambda v, s=s, q=q, d=d: (lambda u, c: {'shoulder' + s: c, 'upperArm' + s: (1 - smooth(u, .175, .275)) * (1 - c), 'lowerArm' + s: smooth(u, .175, .275) * (1 - c)})(((v * V(q, 1, 1) - SH) @ unit(WR - SH)) / np.linalg.norm(WR - SH) * .444, 1 - smooth(((v * V(q, 1, 1) - SH) @ d), -.085, -.050))
    P = [[*(at(u) - V(0, 0, .030) * max(0, (-.030 - u) / .034)), a, b] for u, a, b in ((-.064, .003, .006), (-.056, .015, .022), (-.045, .022, .033), (-.018, .033, .043), (.008, .0405, .049), (.035, .0460, .0530), (.10, .0480, .0520), (.18, .0460, .0490), (.235, .0455, .0480), (.30, .0510, .0530), (.350, .0545, .0555), (.384, .0460, .0480), (.400, .0315, .0335))]
    # kumaş kıvrımları: dirsek içinde toplanır, bileğe doğru büzülür; dış kolda şerit
    NR, NS = 56, 48; t = tube('kolluk', 'beyaz', f(P), n=NR, seg=NS, up=(0, -1, 0), bones=aw, caps=(False, False), solid=.003); u = np.repeat(np.linspace(0, 1, NR), NS); an = np.tile(2*PI*np.arange(NS)/NS, NR); c = np.repeat(spline([p[:3] for p in f(P)], NR), NS, 0); D = t.v - c; Dn = D / (np.linalg.norm(D, axis=1)[:, None] + 1e-9); on_ = -Dn[:, 1]
    dirsek = np.exp(-((u - .575) / .060) ** 2) * (.35 + .65 * smooth(on_, -.4, .8)); buz = smooth(u, .74, .90) * (1 - smooth(u, .965, 1.)); egik = np.exp(-((u - .40) / .07) ** 2) + np.exp(-((u - .76) / .06) ** 2)
    wr = .0078 * np.sin(u * 66 + 1.5 * np.cos(an)) * dirsek + .0034 * np.cos(9 * an + 1.3 * np.sin(2 * an)) * buz + .0050 * np.sin(u * 40 + 1.9 * np.sin(an)) * egik; t.v = c + D + Dn * wr[:, None]
    cu = (spline([p[:3] for p in f(P)], NR) * V(q, 1, 1) - SH) @ d; KR = int((cu < .052).sum()); DC = 24 if q > 0 else 0; dc = lambda k: min((k - DC) % NS, (DC - 1 - k) % NS)
    t.mats = ['kirmizi' if KR <= r_ <= KR + 3 else 'siyah' if r_ == KR + 5 or (r_ > KR + 5 and dc(k_) < 2) else 'kirmizi' if r_ > KR + 5 and dc(k_) == 2 else 'beyaz' for r_ in range(NR - 1) for k_ in range(NS)]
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
arc = [[math.sin(t) * (.1262 + .0060 * abs(math.sin(2 * t))), .012, CH + .140 + math.cos(t) * (.1402 if abs(t) < PI/2 else .10), .0135 + .003 * abs(math.sin(t)), .0055] for t in np.linspace(-1.85, 1.85, 19)]
tube('kulaklikbant', 'beyaz', arc, n=64, seg=16, up=(0, 1, 0), e=3, bones='head'); tube('kulaklikserit', 'kirmizi', [[x * 1.030, y, CH + .140 + (z - CH - .140) * 1.030, .0050, .0036] for x, y, z, a, b in arc[3:-3]], n=50, seg=10, up=(0, 1, 0), e=3, bones='head')
def disc(name, mat, x0, x1, r, q, cy=.012, cz=CH + .088, prof=None, seg=40):
    pr = prof or [(0, .80), (.12, .95), (.5, 1), (.88, .95), (1, .82)]; return tube(name, mat, [[q * (x0 + (x1 - x0) * u), cy, cz, r * k, r * k * 1.12] for u, k in pr], n=16, seg=seg, up=(0, 0, 1), e=2.4, bones='head')
for q in (1, -1):
    disc('yastik', 'siyah', .090, .122, .040, q); disc('kapak', 'beyaz', .119, .141, .037, q); disc('halka', 'kirmizi', .1365, .1435, .0300, q); disc('kapakic', 'siyah', .1375, .1450, .0258, q)
tube('mikrofonkol', 'siyah', [[.128, -.014, CH + .062, .0028, .0028], [.118, -.050, CH + .034, .0026, .0026], [.080, -.086, CH + .016, .0024, .0024], [.052, -.106, CH + .017, .0024, .0024]], n=24, seg=10, bones='head'); tube('mikrofon', 'siyah', [[.056, -.105, CH + .017, .0045, .0045], [.050, -.1075, CH + .0175, .0070, .0070], [.042, -.110, CH + .018, .0070, .0070], [.037, -.111, CH + .018, .0040, .0040]], n=12, seg=16, bones='head')

# --- tarza göre açılan aksesuarlar (adları ek_ ile başlar)
for q in (1, -1):
    a = q * .62; o = V(math.sin(a), 0, math.cos(a)); b = V(math.sin(a) * .1262, .012, CH + .140 + math.cos(a) * .1342); tip = unit(o + V(q * .10, 0, .25))
    tube('ek_kulak', 'siyah', [[*(b - o * .004), .031, .010], [*(b + o * .012), .0305, .012], [*(b + o * .030 + tip * .004), .021, .0095], [*(b + o * .046 + tip * .010), .010, .006], [*(b + o * .056 + tip * .014), .0015, .0015]], n=16, seg=20, up=(0, -1, 0), e=2.3, bones='head')
    tube('ek_kulak', 'isik', [[*(b + o * .008 - V(0, .0085, 0)), .019, .0055], [*(b + o * .024 + tip * .003 - V(0, .0075, 0)), .013, .0045], [*(b + o * .040 + tip * .009 - V(0, .0045, 0)), .0015, .001]], n=10, seg=14, up=(0, -1, 0), e=2.3, bones='head')
A_ = np.linspace(-1.18, 1.18, 60); vv = []; rw = [(-1, 0), (-.8, .0016), (0, .0022), (.8, .0016), (1, 0)]
for a in A_: h_ = .0185 * (1 - .35 * (abs(a) / 1.18) ** 3); vv += [[math.sin(a) * (.1060 + d_), .010 - math.cos(a) * (.1160 + d_), CH + .094 + k_ * h_ - .006 * math.cos(a) * (k_ < 0) * -k_] for k_, d_ in rw]
Part('ek_vizor', 'cam', vv, grid(60, 5, False, flip=True), None, 'head')
for k_, r_ in ((1, .0014), (-1, .0014)): tube('ek_vizor', 'isik', [[math.sin(a) * .1066, .010 - math.cos(a) * .1166, CH + .094 + k_ * .0185 * (1 - .35 * (abs(a) / 1.18) ** 3) - (.006 * math.cos(a) if k_ < 0 else 0), r_, r_] for a in np.linspace(-1.18, 1.18, 24)], n=60, seg=8, up=(0, 0, 1), bones='head')
