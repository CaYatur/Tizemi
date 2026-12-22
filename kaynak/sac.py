# --- saç
RAD = V(.0935, .110, .110); rnd = np.random.RandomState(7)
def Eh(az, el, k): az, el = math.radians(az), math.radians(el); return HC + V(math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)) * RAD * k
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
# yüzü çerçeveleyen yan tutamlar
def side(q, L, w, az, kk, tilt=0, b=None, col=1): return lock([Eh(q * 40, 74, 1.08), Eh(q * (az - 12), 42, 1.15), Eh(q * az, 8, kk), HC + V(q * .099 * kk / 1.14, -.058 + tilt, -.085), HC + V(q * (.098 + .02 * L), -.068 + tilt, -.12 - L * .50), HC + V(q * .084, -.080 + tilt, -.13 - L)], w, col, th=.40, nm=.70, n=34, mid=.42, tip=1.7, root=.6, center=HC, bones=b or 'head')
for s, q in (('L', 1), ('R', -1)):
    L = .055 if q > 0 else .115; p0, p1 = HC + V(q * .098, -.056, -.085), HC + V(q * .082, -.066, -.13 - L); pm = (p0 + p1) / 2 + V(q * .008, 0, 0); bone('sacYan1' + s, p0, pm, 'head'); bone('sacYan2' + s, pm, p1, 'sacYan1' + s)
    sb = lambda v, s=s, p0=p0, p1=p1: (lambda t: {'head': 1 - smooth(t, -.05, .25), 'sacYan1' + s: smooth(t, -.05, .25) * (1 - smooth(t, .35, .75)), 'sacYan2' + s: smooth(t, .35, .75)})((p0[2] - v[:, 2]) / (p0[2] - p1[2]))
    side(q, L, .0290, 66, 1.165, 0, sb)
# tepe ve arka: üst üste binen iki kat küt kesim
def back(az, ztip, w, k0, col, flare, th=.4, wob=0, mid=.5):
    a = math.radians(az); o = V(math.sin(a), -math.cos(a), 0); q = V(o[1], -o[0], 0) * wob; z = CH + ztip; H = HC[2] - .070 - z
    lock([Eh(az * .9 + 14, 87, 1.07), Eh(az, 58, k0 * 1.03), Eh(az, 20, k0 * 1.05), HC + o * V(.099, .112, 0) * k0 + V(0, 0, -.070), HC + o * V(.090, .100, 0) * k0 - q * .6 + V(0, 0, -.070 - H * .45), HC + o * V(.086, .096, 0) * (k0 + flare * .3) + q * .2 + V(0, 0, -.070 - H * .78), HC + o * V(.088, .098, 0) * (k0 + flare) + q + V(0, 0, -.070 - H)], w, col, th=th, n=38, mid=mid, nm=.74, tip=1.7, root=.85, center=HC)
for i, az in enumerate(np.linspace(100, 260, 6)): back(az, -.060 + .014 * (i % 2), .060, .985, 3, .00 + .03 * (i % 2), .24, .008 * (-1) ** i, .62)
for i, az in enumerate(np.linspace(94, 266, 6)): back(az, -.022 + .014 * (i % 2), .060, 1.125, 1, .00 + .04 * (i % 2), .38, .012 * (-1) ** i, .44)
for i, az in enumerate(np.linspace(108, 252, 4)): back(az + 4, .014 + .018 * (i % 2), .056, 1.175, 1, .02, .42, -.012 * (-1) ** i, .40)
for az in (74, -74): lock([Eh(az * .3 - 6, 85, 1.04), Eh(az * .85, 58, 1.085), Eh(az, 24, 1.105), Eh(az * 1.03, -10, 1.125), Eh(az * 1.08, -40, 1.10)], .050, 1, th=.28, nm=.78, mid=.40, tip=1.7, n=30, center=HC)
# tepede asi tutam
lock([Eh(-30, 80, 1.10), Eh(-34, 76, 1.24), HC + V(-.010, -.052, .158), HC + V(.022, -.090, .152), HC + V(.040, -.112, .136)], .0075, 0, th=.6, root=.7, mid=.3, tip=1.2, center=HC)
# yan atkuyruğu (kendi solunda): kemik zinciri boyunca iri dalga
TB = Eh(128, 34, 1.10); TC = [TB, TB + V(.040, .022, .030), TB + V(.078, .034, -.005), TB + V(.092, .040, -.085), TB + V(.074, .042, -.19), TB + V(.082, .034, -.30), TB + V(.112, .024, -.40), TB + V(.104, .014, -.50), TB + V(.080, .004, -.575)]
CT = spline(TC, 61); NT = 7; idx = [int(round(i * 60 / NT)) for i in range(NT + 1)]
for i in range(NT): bone(f'kuyruk{i+1}', CT[idx[i]], CT[idx[i+1]], f'kuyruk{i}' if i else 'head')
def tw(v):
    D = np.linalg.norm(v[:, None] - CT[None], axis=2); s = D.argmin(1) / 60 * NT; W = {}
    for i in range(NT): c = i + .5; W[f'kuyruk{i+1}'] = np.clip(1 - np.abs(s - c), 0, 1) if 0 < i < NT-1 else (np.clip(1.5 - s, 0, 1) if i == 0 else np.clip(s - (NT - 1.5), 0, 1))
    S = sum(W.values()); return {k: w / S for k, w in W.items()}
tang = np.gradient(CT, axis=0); 
def tail(ph, r, s0, s1, w, col, th=.42, wave=0.):
    P = []; u = np.linspace(s0, s1, 9)
    for k, s in enumerate(u):
        i = min(60, int(round(s * 60))); t = unit(tang[i]); a = unit(np.cross(t, V(0, 1, 0))); b = np.cross(t, a); R = r * np.interp(s, [0, .06, .22, .5, .8, 1], [.20, .45, 1., 1.05, .72, .25]); q = ph + wave * s; P.append(CT[i] + (a * math.cos(q) + b * math.sin(q)) * R)
    c = CT; return lock(P, w, col, th=th, n=40, mid=.55, tip=1.8, root=.42, out=lambda p: CT[np.linalg.norm(CT - p, axis=1).argmin()] + V(1e-4, 0, 0), bones=tw, zmap=None, nm=.35)
for i in range(7): tail(2*PI*i/7, .029, 0, (.84, 1., .91, .97, .87, .99, .93)[i], .027, 2, wave=.8)
for i in range(5): tail(2*PI*i/5 + .4, .017, 0, (.9, 1., .84, .97, .88, 1., .93)[i], .023, 3, wave=.7)
# toka: kırmızı-beyaz eğik halka
t = unit(tang[2]); a = unit(np.cross(t, V(0, 1, 0))); b = np.cross(t, a)
for off, r, m, h in ((3, .0165, 'siyah', .016), (4, .0185, 'kirmizi', .006)): tube('toka', m, [[*(CT[off] - t * h / 2), r * .93, r * .93], [*(CT[off] - t * h * .3), r, r], [*(CT[off] + t * h * .3), r, r], [*(CT[off] + t * h / 2), r * .93, r * .93]], n=6, seg=24, bones='kuyruk1')

# kurdele: atkuyruğunun bağlandığı yerde
K0 = CT[3] + V(.004, -.016, .012)
for q in (1, -1):
    d = unit(V(.42, -.62 * q - .15, .30 * q + .18)); up_ = V(.8, .3, .2)
    tube('ek_kurdele', 'kirmizi', [[*(K0 + d * a + V(0, 0, z)), w, .0042] for a, z, w in ((.002, .003, .010), (.028, .013, .024), (.062, .015, .033), (.078, .002, .034), (.062, -.012, .030), (.028, -.010, .020), (.002, -.003, .010))], n=40, seg=12, up=tuple(np.cross(d, V(0, 0, 1))), e=3, bones='kuyruk1')
    tube('ek_kurdele', 'kirmizi', [[*(K0), .009, .0028], [*(K0 + V(.012, -.018 * q - .012, -.050)), .015, .0028], [*(K0 + V(.020, -.034 * q - .014, -.112)), .020, .0028], [*(K0 + V(.022, -.044 * q - .012, -.150)), .021, .0022]], n=20, seg=12, up=(1, .2, 0), e=3, bones='kuyruk2')
tube('ek_kurdele', 'beyaz', [[*(K0 + V(0, 0, .013)), .009, .009], [*(K0 + V(0, 0, .009)), .0125, .0125], [*(K0 - V(0, 0, .009)), .0125, .0125], [*(K0 - V(0, 0, .013)), .009, .009]], n=10, seg=18, bones='kuyruk1')
