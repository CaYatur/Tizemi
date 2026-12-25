# --- saç
RAD = V(.0935, .110, .110); rnd = np.random.RandomState(7)
def Eh(az, el, k): az, el = math.radians(az), math.radians(el); return HC + V(math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)) * RAD * k
# enseye ve yanlara dökülen uçlar başla birlikte değil, kendi kemikleriyle hafifçe sallanır
for s, q in (('L', 1), ('R', -1)): bone('sacUc' + s, (q * .112, .036, CH + .020), (q * .140, .042, CH - .085), 'head'); bone('sacArka' + s, (q * .055, .117, CH + .020), (q * .068, .145, CH - .072), 'head')
def ucw(v):
    x = v[:, 0]; az = np.degrees(np.abs(np.arctan2(x, -(v[:, 1] - .012)))); h = 1 - smooth(v[:, 2] - CH, -.045, .045); ark = np.clip((az - 100) / 50, 0, 1); sol = np.clip(.5 + x / .10, 0, 1)
    return {'head': 1 - h, 'sacUcL': h * (1 - ark) * (x > 0), 'sacUcR': h * (1 - ark) * (x <= 0), 'sacArkaL': h * ark * sol, 'sacArkaR': h * ark * (1 - sol)}
hout = lambda c: V(0, .012, min(c[2], CH + .15))
# taban: kafa derisini örten kabuk
G, gn, gs = headgrid(70, 80, .0045); A = np.degrees(HA(gs)); A = np.minimum(A, 360 - A); line = np.interp(A, [0, 25, 50, 70, 85, 100, 125, 180], [.172, .170, .166, .156, .120, .060, .030, .022]); keep = []
for i in range(gn - 1):
    for j in range(gs):
        a, b, c, e = i*gs + j, i*gs + (j+1) % gs, (i+1)*gs + (j+1) % gs, (i+1)*gs + j
        if G[a, 2] - CH > line[j]: keep.append((a, b, c, e))
n0 = len(G); G = np.vstack([G, G[-gs:].mean(0)]); keep += [((gn-1)*gs + j, (gn-1)*gs + (j+1) % gs, n0) for j in range(gs)]
ZM = (CH + .275, CH - .125)  # saç dokusu yüksekliğe göre oturur: parlama ve renk geçişi tutamdan tutama kesilmez
Part('sactaban', 'hair', G, keep, [[(.375, 1 - (ZM[0] - G[i, 2]) / .40) for i in f] for f in keep], 'head', hair=True)
_lock = lock
def lock(P, w, col=0, **k): dz = rnd.uniform(-.013, .013); k.setdefault('zmap', (ZM[0] + dz, ZM[1] + dz)); k.setdefault('nm', .62); return _lock(P, w, col, **k)
# kâkül: ayrım sağ yanında (x<0), tutamlar sola doğru taranır
# az sayıda iri tutam: soldaki büyük savrulan perçem, ortada sivri tutam, sağda karşı tutam
for P, w, tip in [
    ([(-20, 82, 1.12), (4, 62, 1.215), (26, 36, 1.240), (44, 8, 1.215), (54, -20, 1.165), (52, -40, 1.115)], .049, 1.4),
    ([(-14, 82, 1.06), (-10, 60, 1.150), (-6, 38, 1.215), (0, 12, 1.225), (6, -20, 1.155)], .043, 1.45),
    ([(-26, 82, 1.085), (-36, 60, 1.180), (-46, 34, 1.225), (-55, 6, 1.205), (-60, -22, 1.155), (-56, -42, 1.110)], .047, 1.4),
    ([(-20, 80, 1.03), (-24, 58, 1.115), (-29, 36, 1.170), (-33, 12, 1.175), (-27, -12, 1.135)], .040, 1.45),
    ([(-12, 80, 1.02), (8, 58, 1.11), (20, 36, 1.160), (28, 12, 1.170), (27, -11, 1.130)], .040, 1.45)]:
    lock([Eh(*p) for p in P], w, 1 if w == .049 else 0, zmap=(CH + .275, CH + .015) if w == .049 else ZM, th=.32, nm=.70, mid=.40, tip=tip, root=.80, n=56, center=HC)
for az, e_ in ((-64, -14), (-46, 4), (-16, 17), (15, 17), (44, 4), (64, -14)): lock([Eh(az * .4, 84, 1.04), Eh(az * .8, 58, 1.09), Eh(az * .95, 38, 1.105), Eh(az, 26, 1.09), Eh(az, e_, 1.065)], .040, 0, th=.24, nm=.78, mid=.5, tip=1.5, root=.85, n=22, center=HC)
# yüzü çerçeveleyen yan tutamlar: kulaklığın önünden iner, ucu içe kıvrılır
def side(q, L, w, az, kk, tilt=0, b=None, col=1, uc=0.): return lock([Eh(q * 40, 74, 1.08), Eh(q * (az - 12), 42, 1.15), Eh(q * az, 8, kk), HC + V(q * .099 * kk / 1.14, -.058 + tilt, -.085), HC + V(q * (.099 + .03 * L), -.068 + tilt, -.12 - L * .50), HC + V(q * (.086 + uc), -.080 + tilt, -.13 - L)], w, col, th=.40, nm=.70, n=34, mid=.42, tip=1.6, root=.6, center=HC, bones=b or 'head')
for s, q in (('L', 1), ('R', -1)):
    L = .062 if q > 0 else .082; p0, p1 = HC + V(q * .098, -.056, -.085), HC + V(q * .084, -.066, -.13 - L); pm = (p0 + p1) / 2 + V(q * .008, 0, 0); bone('sacYan1' + s, p0, pm, 'head'); bone('sacYan2' + s, pm, p1, 'sacYan1' + s)
    sb = lambda v, s=s, p0=p0, p1=p1: (lambda t: {'head': 1 - smooth(t, -.05, .25), 'sacYan1' + s: smooth(t, -.05, .25) * (1 - smooth(t, .35, .75)), 'sacYan2' + s: smooth(t, .35, .75)})((p0[2] - v[:, 2]) / (p0[2] - p1[2]))
    side(q, L, .0290, 66, 1.165, 0, sb); side(q, L - .040, .0150, 57, 1.150, -.004, sb, uc=-.012); side(q, L - .012, .0170, 76, 1.165, .012, sb, uc=.030)
# tepe ve arka: omuza inen katlı kesim. Uçlar dışa savrulur; ucta (kivrik) metre kadar yukarı döner.
def back(az, ztip, w, k0, col, flare, th=.4, wob=0, mid=.5, kivrik=.0, n=22, tip=1.6, root=.85):
    a = math.radians(az); o = V(math.sin(a), -math.cos(a), 0); q = V(o[1], -o[0], 0) * wob; z = CH + ztip; H = HC[2] - .070 - z; el = V(.099, .112, 0) * .95
    lock([Eh(az * .9 + 14, 87, 1.07), Eh(az, 58, k0 * 1.03), Eh(az, 20, k0 * 1.05), HC + o * el / .95 * k0 + V(0, 0, -.070), HC + o * el * (k0 + flare * .16) - q * .5 + V(0, 0, -.070 - H * .40), HC + o * el * (k0 + flare * .48) + q * .1 + V(0, 0, -.070 - H * .74), HC + o * el * (k0 + flare) + q + V(0, 0, -.070 - H + kivrik)], w, col, th=th, n=n, mid=mid, nm=.74, tip=tip, root=root, center=HC, bones=ucw)
rs = np.random.RandomState(11); sal = lambda a: rs.uniform(-a, a)
# iç kat: ense, tümü kızıl
for i, az in enumerate(np.linspace(84, 276, 8)): back(az, -.078 + .014 * (i % 2) + sal(.004), .056, .985, 3, .10 + .08 * (i % 2), .24, .010 * (-1) ** i, .40, tip=1.45)
# orta kat: omuz hizasında, uçları savrulan
for i, az in enumerate(np.linspace(84, 276, 9)): back(az + sal(3), -.064 + .020 * (i % 2) + sal(.005), .054, 1.10, 1, .20 + .12 * (i % 2), .30, .018 * (-1) ** i + sal(.006), .32, tip=1.3)
# üst kat: daha kısa, daha açık
for i, az in enumerate(np.linspace(96, 264, 7)): back(az + 4 + sal(3), -.020 + .022 * (i % 2) + sal(.005), .056, 1.165, 1, .22 + .12 * ((i + 1) % 2), .32, -.018 * (-1) ** i + sal(.006), .30, tip=1.3)
for i, az in enumerate(np.linspace(118, 242, 4)): back(az, .026 + .016 * (i % 2), .054, 1.19, 1, .16, .36, .012 * (-1) ** i, .34, tip=1.4)
# yanlarda akan tutamlar: önden bakınca kulaklığın altından dökülür. Her tutam birlikte başlar, ucunda üç tele ayrılır.
# e: 0 önce açılıp aşağı düşen uç, 1 sonda dışa savrulan uç
def tel(q, xt, zt, y, w, kv, e, s0=0., tip=1.15, th=.30):
    z0, H = -.050, .090 - zt; x0 = .100 + s0; at = lambda k, u, dy=0., dz=0.: HC + V(q * (x0 + (xt - x0) * k), y + dy, z0 - H * u + dz); ar = lambda a_, b_: a_ * (1 - e) + b_ * e
    lock([Eh(q * 104, 52, 1.09), Eh(q * 108, 16, 1.12), HC + V(q * x0, y * .8, z0), at(ar(.40, .10), .30), at(ar(.80, .34), .58), at(ar(1.0, .70), .83, -.004), at(1., 1., -.010, kv)], w, 1, th=th, n=22, mid=.42, nm=.52, tip=tip, root=.30, out=lambda c: c + V(-q * .55, 1, 0), bones=ucw)
for q in (1, -1):
    for xt, zt, y, w, kv, e, sp_ in ((.119, -.096, .034, .027, .000, .0, .5), (.137, -.084, .044, .029, .000, .25, .7), (.155, -.062, .038, .028, .004, .6, .8), (.166, -.026, .026, .023, .012, 1., .7)):
        for k, (dx, dz, w_, de) in enumerate(((0, 0, 1., 0), (.011, .015, .66, .20), (-.012, -.006, .62, -.20))): tel(q, xt + dx * sp_ + sal(.002), zt + dz * sp_ + sal(.003), y - .005 * k, w * w_, kv, min(1., max(0., e + de)), s0=dx * .35)
for az in (74, -74): lock([Eh(az * .3 - 6, 85, 1.04), Eh(az * .85, 58, 1.085), Eh(az, 24, 1.105), Eh(az * 1.03, -10, 1.125), Eh(az * 1.08, -40, 1.10)], .050, 1, th=.28, nm=.78, mid=.40, tip=1.7, n=30, center=HC)
# tepede asi tutam
lock([Eh(-30, 80, 1.10), Eh(-34, 76, 1.24), HC + V(-.010, -.052, .158), HC + V(.022, -.090, .152), HC + V(.040, -.112, .136)], .0075, 0, th=.6, root=.7, mid=.3, tip=1.2, center=HC)

# kurdele: başın sol üst yanında. "kuyruk" kemikleri eski sürümlerle uyum için durur; artık kurdelenin uçlarını sallar.
K0 = Eh(50, 47, 1.365); o_ = unit(K0 - HC); T1 = unit(np.cross(o_, V(0, 0, 1))); T2 = unit(np.cross(T1, o_))  # yüzeye teğet iki yön
CT = spline([K0, K0 + o_ * .008 - T2 * .030, K0 + o_ * .008 - T2 * .062, K0 + o_ * .002 - T2 * .100], 61); NT = 7; idx = [int(round(i * 60 / NT)) for i in range(NT + 1)]
for i in range(NT): bone(f'kuyruk{i+1}', CT[idx[i]], CT[idx[i+1]], f'kuyruk{i}' if i else 'head')
def tw(v):
    D = np.linalg.norm(v[:, None] - CT[None], axis=2); s = D.argmin(1) / 60 * NT; W = {}
    for i in range(NT): c = i + .5; W[f'kuyruk{i+1}'] = np.clip(1 - np.abs(s - c), 0, 1) if 0 < i < NT-1 else (np.clip(1.5 - s, 0, 1) if i == 0 else np.clip(s - (NT - 1.5), 0, 1))
    S = sum(W.values()); return {k: w / S for k, w in W.items()}
for q in (1, -1):  # iki ilmek, iki uç
    d = unit(T1 * q + T2 * .22 + o_ * .06)
    tube('ek_kurdele', 'kirmizi', [[*(K0 + d * a + o_ * z), w, .0024] for a, z, w in ((.000, .004, .007), (.018, .016, .014), (.042, .020, .021), (.055, .009, .022), (.042, .000, .020), (.018, .001, .013), (.000, .002, .007))], n=40, seg=12, up=tuple(d), e=3, bones='head')
    tube('ek_kurdele', 'kirmizi', [[*(K0 + o_ * .003), .006, .0024], [*(K0 + o_ * .008 + T1 * q * .012 - T2 * .032), .011, .0024], [*(K0 + o_ * .009 + T1 * q * .023 - T2 * .068), .014, .0024], [*(K0 + o_ * .003 + T1 * q * .030 - T2 * .098), .015, .0020]], n=20, seg=12, up=tuple(o_), e=3, bones=tw)
tube('ek_kurdele', 'kirmizi', [[*(K0 + T2 * .011 + o_ * .006), .006, .006], [*(K0 + T2 * .008 + o_ * .007), .0095, .0085], [*(K0 - T2 * .008 + o_ * .007), .0095, .0085], [*(K0 - T2 * .011 + o_ * .006), .006, .006]], n=10, seg=18, bones='head')
