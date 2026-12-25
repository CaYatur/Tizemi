# Örgü araçları: halkalardan gövde, eğri boyunca saç tutamı, ağırlıklar
import bpy, math, numpy as np
from mathutils import Vector
PARTS = []; BONES = {}
def V(*a): return np.array(a, float)
def unit(v): return v / (np.linalg.norm(v) + 1e-12)
def smooth(x, a=0., b=1.): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def spline(P, n, t=None):
    # merkezcil Catmull-Rom; P: (k, d)
    P = np.array(P, float); k = len(P); d = np.r_[0, np.cumsum(np.maximum(1e-6, np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1)) ** .5)] if t is None else np.array(t, float)
    u = np.linspace(d[0], d[-1], n) if np.isscalar(n) else np.array(n); M = np.zeros_like(P); h = np.diff(d)
    for i in range(k):
        if i == 0: M[i] = (P[1] - P[0]) / h[0]
        elif i == k - 1: M[i] = (P[-1] - P[-2]) / h[-1]
        else: a, b = (P[i] - P[i-1]) / h[i-1], (P[i+1] - P[i]) / h[i]; M[i] = (a * h[i] + b * h[i-1]) / (h[i] + h[i-1])
    out = np.zeros((len(u), P.shape[1]))
    for j, x in enumerate(u):
        i = min(k - 2, max(0, np.searchsorted(d, x, side='right') - 1)); s = (x - d[i]) / h[i]
        out[j] = (2*s**3 - 3*s*s + 1) * P[i] + (s**3 - 2*s*s + s) * h[i] * M[i] + (3*s*s - 2*s**3) * P[i+1] + (s**3 - s*s) * h[i] * M[i+1]
    return out
def sp(v, n): return np.sign(v) * np.abs(v) ** (2. / n)
class Part:
    def __init__(s, name, mat, v, f, uv=None, bones=None, mats=None, normals=None, **k): s.name, s.mat, s.v, s.f, s.uv, s.bones, s.mats, s.n, s.k = name, mat, np.array(v, float), f, uv, bones, mats, normals, k; PARTS.append(s)
def grid(rows, cols, wrap, off=0, flip=False):
    F = []
    for i in range(rows - 1):
        for j in range(cols if wrap else cols - 1):
            a, b, c, d = i*cols + j, i*cols + (j+1) % cols, (i+1)*cols + (j+1) % cols, (i+1)*cols + j; F.append((a, d, c, b) if flip else (a, b, c, d))
    return F
def guv(rows, cols, wrap):
    def g(i, j): return (j / (cols if wrap else cols - 1), i / (rows - 1))
    U = []
    for i in range(rows - 1):
        for j in range(cols if wrap else cols - 1): U.append([g(i, j), g(i, j+1), g(i+1, j+1), g(i+1, j)])
    return U
# Dikey gövde halkaları: [z, yarı genişlik, ön, arka, merkez y, üs, merkez x]
def body(name, mat, rings, n=40, seg=48, off=0., bones=None, a0=0., a1=2*math.pi, mod=None, caps=(False, False), t=None, **k):
    R = spline([[r[0], r[1], r[2], r[3], r[4] if len(r) > 4 else 0, r[5] if len(r) > 5 else 2.2, r[6] if len(r) > 6 else 0] for r in rings], n, np.linspace(0, 1, len(rings)) if t is None else t)
    wrap = abs(a1 - a0 - 2*math.pi) < 1e-6; A = a0 + (a1 - a0) * np.arange(seg) / (seg if wrap else seg - 1); vs = []
    for i, (z, w, f, b, cy, e, cx) in enumerate(R):
        s, c = sp(np.sin(A), e), sp(np.cos(A), e); m = mod(i / (n-1), A) if mod else 1.; vs.append(np.stack([cx + (w+off) * s * m, cy - np.where(c > 0, f+off, b+off) * c * m, np.full(seg, z)], 1))
    v = np.concatenate(vs); F = grid(n, seg, wrap, flip=R[-1, 0] < R[0, 0]); U = guv(n, seg, wrap)
    if R[-1, 0] < R[0, 0]: U = [[u[0], u[3], u[2], u[1]] for u in U]
    for q, i in ((caps[0], 0), (caps[1], n-1)):
        if q: c = len(v); v = np.vstack([v, v[i*seg:(i+1)*seg].mean(0)]); F += [(i*seg + (j+1) % seg, i*seg + j, c) if (i == 0) != (R[-1, 0] < R[0, 0]) else (i*seg + j, i*seg + (j+1) % seg, c) for j in range(seg)]; U += [[(.5, .5)] * 3] * seg
    return Part(name, mat, v, F, U, bones, **k)
# Eğri boyunca tüp: P: [[x, y, z, r1, r2]], up: r2 ekseni için ipucu
def tube(name, mat, P, n=24, seg=16, up=(0, -1, 0), e=2., bones=None, caps=(True, True), flat=0., **k):
    R = spline([list(p) + ([p[3]] if len(p) == 4 else []) for p in P], n); C = R[:, :3]; T = np.gradient(C, axis=0); vs = []; A = 2*math.pi*np.arange(seg)/seg
    for i in range(n): t = unit(T[i]); s = unit(np.cross(t, V(*up))); u = np.cross(s, t); vs.append(C[i] + np.outer(sp(np.cos(A), e) * R[i, 3], s) + np.outer(sp(np.sin(A), e) * R[i, 4], u))
    v = np.concatenate(vs); F = grid(n, seg, True, flip=True); U = [[u[0], u[3], u[2], u[1]] for u in guv(n, seg, True)]  # yüzler dışa bakar
    for q, i in ((caps[0], 0), (caps[1], n-1)):
        if q: c = len(v); v = np.vstack([v, C[i]]); F += [(i*seg + j, i*seg + (j+1) % seg, c) if i == 0 else (i*seg + (j+1) % seg, i*seg + j, c) for j in range(seg)]; U += [[(.5, i/(n-1))] * 3] * seg
    return Part(name, mat, v, F, U, bones, **k)
# Saç tutamı: mercek kesitli, sivri uçlu şerit. col: doku sütunu (0-3)
def lock(P, w, col=0, th=.3, n=18, out=None, root=.55, tip=1.7, mid=.42, bones='head', v0=0., v1=1., twist=0., mat='hair', center=None, name='sac', zmap=None, nm=.30):
    C = spline(P, n); T = np.gradient(C, axis=0); s = np.linspace(0, 1, n); W = w * (root + (1-root) * smooth(s, 0, .35)) * (1 - np.clip((s - mid) / (1 - mid), 0, 1) ** tip); W = np.maximum(W, w * .015); K = 9; a = np.linspace(-1, 1, 7); vs = []; ns = []
    for i in range(n):
        t = unit(T[i]); o = C[i] - (center if center is not None else out(C[i]) if out else V(0, .01, 1.47)); o = unit(o - t * o.dot(t)); q = twist * s[i]; side = unit(np.cross(t, o)); o, side = o * math.cos(q) + side * math.sin(q), side * math.cos(q) - o * math.sin(q); h = th * W[i]
        ring = [C[i] + side * x * W[i] + o * h * (1 - x*x) ** .8 for x in a] + [C[i] + side * x * W[i] - o * h * .45 * (1 - x*x) for x in a[::-1][1:6]]; vs += ring; K = len(ring)
    F = grid(n, K, True); U = []
    for i in range(n-1):
        for j in range(K):
            def g(ii, jj):
                jj %= K; u = (jj if jj <= 6 else 12 - jj) / 6; t = v0 + (v1 - v0) * s[ii] if zmap is None else min(.995, max(.005, (zmap[0] - vs[ii*K + jj][2]) / (zmap[0] - zmap[1])))
                return ((col + .06 + .88 * u) / 4, 1 - t)
            U.append([g(i, j), g(i, j+1), g(i+1, j+1), g(i+1, j)])
    return Part(name, mat, np.array(vs), F, U, bones, hair=True, nmix=nm, kontur=np.repeat(.12 + .88 * smooth(W, .001, .012), K))  # sivri uçta kontur incelir
def bone(name, a, b, parent=None): BONES[name] = (V(*a), V(*b), parent)
def segd(p, a, b): d = b - a; t = np.clip(((p - a) @ d) / (d @ d + 1e-12), 0, 1); return np.linalg.norm(p - (a + t[:, None] * d), axis=1)
def weights(part):
    b = part.bones
    if callable(b): return b(part.v)
    if isinstance(b, str): return {b: np.ones(len(part.v))}
    if isinstance(b, dict): return b
    pw = part.k.get('pw', 5); D = {n: 1 / (segd(part.v, BONES[n][0], BONES[n][1]) + .004) ** pw for n in b}; S = sum(D.values()); W = {n: d / S for n, d in D.items()}; W = {n: np.where(w < .04, 0, w) for n, w in W.items()}; S = sum(W.values()); return {n: w / S for n, w in W.items()}
