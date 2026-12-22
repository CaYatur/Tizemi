# --- saç
RAD = V(.0935, .110, .110); rnd = np.random.RandomState(7)
def Eh(az, el, k): az, el = math.radians(az), math.radians(el); return HC + V(math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)) * RAD * k
hout = lambda c: V(0, .012, min(c[2], CH + .15))
# taban: kafa derisini örten kabuk
G, gn, gs = headgrid(70, 80, .0045); A = np.degrees(2*PI*np.arange(gs)/gs); A = np.minimum(A, 360 - A); line = np.interp(A, [0, 25, 50, 70, 85, 100, 125, 180], [.170, .166, .150, .118, .098, .060, .030, .022]); keep = []
for i in range(gn - 1):
    for j in range(gs):
        a, b, c, e = i*gs + j, i*gs + (j+1) % gs, (i+1)*gs + (j+1) % gs, (i+1)*gs + j
        if G[a, 2] - CH > line[j]: keep.append((a, b, c, e))
n0 = len(G); G = np.vstack([G, G[-gs:].mean(0)]); keep += [((gn-1)*gs + j, (gn-1)*gs + (j+1) % gs, n0) for j in range(gs)]
Part('sactaban', 'hair', G, keep, [[(.36, .97)] * len(f) for f in keep], 'head', hair=True)
# kâkül: ayrım sağ yanında (x<0), tutamlar sola doğru taranır
PX = -14
for az, el, w, r, kk, cv in [(-56, -40, .0225, -34, 1.12, -4), (-41, -20, .0235, -28, 1.15, -5), (-25, -6, .0235, -20, 1.17, -6), (-8, -13, .0245, -9, 1.185, 7), (10, -3, .0230, 4, 1.175, 7), (25, -15, .0245, 16, 1.18, 8), (41, -13, .0235, 26, 1.155, 7), (57, -38, .0230, 36, 1.12, 5), (-33, -11, .021, -24, 1.135, -4), (1, -6, .022, -2, 1.14, 5), (18, -8, .022, 10, 1.14, 6), (49, -24, .021, 31, 1.115, 5)]:
    lock([Eh(PX + r * .3, 86, 1.075), Eh(PX * .8 + (az - PX) * .48, 60, 1.15), Eh(PX * .4 + (az - PX * .4) * .82, 34, kk + .03), Eh(az - cv * .4, 12, kk + .015), Eh(az + cv, el, kk - .045)], w, 0, th=.46, mid=.36, tip=1.35, root=.85, center=HC)
for az, el, w in [(-60, -30, .024), (-46, -4, .026), (-31, 4, .027), (-15, 5, .027), (1, 6, .027), (17, 5, .027), (32, 3, .027), (47, -5, .026), (61, -28, .024)]: lock([Eh(az * .4, 84, 1.05), Eh(az * .8, 58, 1.10), Eh(az * .95, 32, 1.125), Eh(az, 14, 1.115), Eh(az + 3, el, 1.075)], w, 0, th=.35, mid=.5, tip=1.5, root=.8, center=HC)
for az, el, w, cv in [(-48, -12, .0095, -5), (-17, -12, .0085, 6), (2, 0, .0085, 5), (17, -18, .0085, 7), (33, -2, .0095, 6), (50, -26, .009, 4)]: lock([Eh(PX + az * .25, 82, 1.10), Eh(az * .72, 56, 1.185), Eh(az * .95, 30, 1.205), Eh(az, 8, 1.195), Eh(az + cv, el, 1.15)], w, 0, th=.6, mid=.3, tip=1.2, center=HC)
# yüzü çerçeveleyen yan tutamlar
def side(q, L, w, az, kk, tilt=0, b=None, col=1): return lock([Eh(q * 40, 74, 1.08), Eh(q * (az - 12), 42, 1.15), Eh(q * az, 8, kk), HC + V(q * .098 * kk / 1.14, -.055 + tilt, -.085), HC + V(q * (.094 + .01 * L), -.062 + tilt, -.12 - L * .55), HC + V(q * .080, -.066 + tilt, -.13 - L)], w, col, th=.5, n=26, mid=.42, tip=1.5, root=.6, center=HC, bones=b or 'head')
for s, q in (('L', 1), ('R', -1)):
    L = .085 if q > 0 else .165; p0, p1 = HC + V(q * .098, -.056, -.085), HC + V(q * .082, -.066, -.13 - L); pm = (p0 + p1) / 2 + V(q * .008, 0, 0); bone('sacYan1' + s, p0, pm, 'head'); bone('sacYan2' + s, pm, p1, 'sacYan1' + s)
    sb = lambda v, s=s, p0=p0, p1=p1: (lambda t: {'head': 1 - smooth(t, -.05, .25), 'sacYan1' + s: smooth(t, -.05, .25) * (1 - smooth(t, .35, .75)), 'sacYan2' + s: smooth(t, .35, .75)})((p0[2] - v[:, 2]) / (p0[2] - p1[2]))
    side(q, L, .0195, 66, 1.14, 0, sb); side(q, L * .62, .0165, 74, 1.13, .014, sb); side(q, L * .8, .011, 60, 1.165, -.006, sb); side(q, L * .5, .0155, 80, 1.10, .026, sb, 3)
# tepe ve arka: üst üste binen iki kat küt kesim
def back(az, ztip, w, k0, col, flare, th=.4, wob=0, mid=.5):
    a = math.radians(az); o = V(math.sin(a), -math.cos(a), 0); q = V(o[1], -o[0], 0) * wob; z = CH + ztip; H = HC[2] - .070 - z
    lock([Eh(az * .9 + 14, 87, 1.07), Eh(az, 58, k0 * 1.03), Eh(az, 20, k0 * 1.05), HC + o * V(.099, .112, 0) * k0 + V(0, 0, -.070), HC + o * V(.090, .100, 0) * k0 - q * .6 + V(0, 0, -.070 - H * .45), HC + o * V(.086, .096, 0) * (k0 + flare * .3) + q * .2 + V(0, 0, -.070 - H * .78), HC + o * V(.088, .098, 0) * (k0 + flare) + q + V(0, 0, -.070 - H)], w, col, th=th, n=34, mid=mid, tip=1.45, root=.85, center=HC)
for i, az in enumerate(np.linspace(84, 276, 13)): back(az, -.052 + .020 * (i % 3), .030, 1.05, 3, .12 + .08 * (i % 2), .3, .012 * (-1) ** i)
for i, az in enumerate(np.linspace(78, 282, 11)): back(az + rnd.uniform(-3, 3), -.030 + .024 * (i % 3), .036, 1.13, 1, .10 + .10 * (i % 2), .42, .014 * (-1) ** i)
for i, az in enumerate(np.linspace(94, 266, 8)): back(az + 5, .010 + .030 * (i % 2), .0235, 1.185, 1, .12, .5, -.014 * (-1) ** i, .4)
for i, az in enumerate((112, 140, 171, 205, 236)): back(az, .055 + .02 * (i % 2), .011, 1.225, 1, .10, .7, .012 * (-1) ** i, .3)
for az in (62, 75, -62, -75, 88, -88): lock([Eh(az * .3 - 6, 85, 1.08), Eh(az * .85, 58, 1.16), Eh(az, 24, 1.185), Eh(az * 1.03, -6, 1.15), Eh(az * 1.06, -36, 1.08)], .025, 1, th=.42, mid=.42, tip=1.4, center=HC)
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
    c = CT; return lock(P, w, col, th=th, n=40, mid=.55, tip=1.35, root=.42, out=lambda p: CT[np.linalg.norm(CT - p, axis=1).argmin()] + V(1e-4, 0, 0), bones=tw)
for i in range(9): tail(2*PI*i/9, .030, 0, (.80, 1., .88, .96, .83, .99, .86, .93, .90)[i], .021, 2, wave=.9)
for i in range(7): tail(2*PI*i/7 + .4, .017, 0, (.9, 1., .84, .97, .88, 1., .93)[i], .019, 3, wave=.7)
for i in range(6): tail(2*PI*i/6 + .2, .040, 0, .62 + .06 * (i % 3), .0135, 2, wave=1.3)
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
