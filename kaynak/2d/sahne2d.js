// Tizemi/Kovaru modelinden 2D çizim katmanları: düz renk, derinlik+malzeme, yön. Çizgiler murekkep.py'de atılır.
import * as T from '/vendor/three.js';
const FS = `varying vec3 vN; varying vec3 vV; varying vec2 vUv; varying vec3 vW; varying vec3 vP; varying float vK; varying float vT;
uniform vec3 uC,uS,uH0,uH1,uH2,uHS,uI; uniform sampler2D uMap; uniform float uKind,uPas,uTen,uBas; uniform vec3 uGun; uniform vec2 uZ;
void main(){ vec3 N=normalize(vN); if(!gl_FrontFacing)N=-N; float d=dot(N,uGun)*.5+.5-(1.-vK)*1.6;
 if(uPas>1.5){ gl_FragColor=vec4(normalize(mat3(viewMatrix)*N)*.5+.5,1.); return; }
 if(uPas>.5){ float z=clamp((-(viewMatrix*vec4(vW,1.)).z-uZ.x)/uZ.y,0.,.9999)*255.; gl_FragColor=vec4(floor(z)/255.,fract(z),uI.x,1.); return; }
 vec3 a=uC,s=uS; float es=uTen>.5?.50:min(uC.r,min(uC.g,uC.b))>.80?.60:.47;
 if(uKind>1.5&&uKind<2.5){ vec4 t=texture2D(uMap,vUv); a=t.r<.5?mix(uH0,uH1,t.r*2.):mix(uH1,uH2,t.r*2.-1.); s=a*vec3(.62,.54,.70); float tel=smoothstep(.47,.44,t.b); a=mix(a,s,tel*.8); es=.44; if(d>es+.05&&t.g>.42&&abs(dot(N,normalize(vV))-.70)<.17)a=mix(a,uHS,.85); }
 if(uTen>.5&&vP.y>uBas-.075&&vP.z>.022)d=uTen>1.5?1.:max(d,vK<.90?.3:1.); // yüz aydınlık, yalnız kâkül altı gölgeli
 vec3 c=d>es?a:s; if(uTen<.5&&uKind<.5&&d<.20)c=s*.86; if(uTen<.5&&uKind<.5&&max(uC.r,max(uC.g,uC.b))<.30&&d>.875)c=uC*1.10+vec3(.052,.048,.070); if(uKind>2.5&&d>.86)c=vec3(1.); gl_FragColor=vec4(c,1.); }`;
const KIM = { siyah: 1, sort: 2, orgu: 3, beyaz: 4, kirmizi: 5, ten: 6, metal: 7, isik: 8, hair: 9, cam: 10 };
// chibi gözünün 3D göze oranı: en, boy
const GOZ = [1.14, 1.20];
// 2D yüz takımı düz boyanır, ışık almaz
const DUZ = `varying vec2 vUv; uniform vec2 uOff; uniform sampler2D uMap; uniform float uSolgun; void main(){ vec4 t=texture2D(uMap,vUv+uOff); if(t.a<.01)discard; gl_FragColor=vec4(t.rgb,t.a*uSolgun); }`;
const resim = async (u) => { const im = new Image(); im.src = u; await im.decode(); const t = new T.CanvasTexture(im); t.flipY = false; t.anisotropy = 8; return t; };
// chibi yüzü: gözün altı kısalır, yanak genişler, burun yatışır, göz çizimi büyür; yanlara savrulan saç toplanır. 3D chibi çizen de bunu kullanabilir
export function yuz(z, id) { const R = z.R, bas = R.head.p, say = new Set(); let g0; z.root.traverse((o) => { if (o.isMesh && o.material === z.m.goz) g0 = o.geometry; }); g0.computeBoundingBox(); const eb = g0.boundingBox, ey = eb.min.y + (eb.max.y - eb.min.y) * .42; let ex = 0, m = 0; for (let i = 0; i < g0.attributes.position.count; i++) { const x = g0.attributes.position.getX(i); if (x > 0) { ex += x; m++; } } ex /= m; const zon = eb.max.z;
  z.root.traverse((o) => { if (!o.isSkinnedMesh || say.has(o.geometry)) return; const g = o.geometry; say.add(g); const p = g.attributes.position, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, q = new Float32Array(p.count * 3), basi = o.skeleton.bones.findIndex((b) => b.name === 'head'), goz = o.material === z.m.goz, agz = o.material === z.m.agiz, ten = o.material === z.m.ten, sac = o.material === z.m.hair; const yan = new Set(o.skeleton.bones.map((b, i) => (/^sac/.test(b.name) ? i : -1)));
    for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), w = p.getZ(i), k = 0; for (const c of ['X', 'Y', 'Z', 'W']) if (si['get' + c](i) === basi || yan.has(si['get' + c](i))) k += sw['get' + c](i);
      if (goz) { const c = x > 0 ? ex : -ex; x = c * .99 + (x - c) * GOZ[0]; y = ey - .006 + (y - ey) * GOZ[1]; w += .004; }
      if (k > 0) { if (ten && !goz && Math.abs(x) < .02 && w > zon - .012 && y < ey - .004 && y > ey - .062) w = Math.min(w, zon - .004); const a = Math.max(0, ey - y); if (!goz) { y += k * (Math.min(a, .14) * .34); x *= 1 + k * .10 * Math.min(1, a / .05); } if (agz) { x *= 1.12; w += .004; } if (sac) { const b = Math.abs(x) - .100, u = Math.min(1, a / .05); if (b > 0) x = Math.sign(x) * (.100 + b * (1 - .46 * u)); } }
      q[i * 3] = x; q[i * 3 + 1] = y; q[i * 3 + 2] = w; } g.setAttribute('position', new T.BufferAttribute(q, 3)); }); }
export async function kur(id, chibi) {
  T.ColorManagement.enabled = false; const M = await import(`/${id}.js`), z = await M.load(T, '/oyun/', { light: false }), sc = new T.Scene(); sc.add(z.root); z.outs.forEach((o) => { o.visible = false; o.userData.kapali = 1; });
  z.u.uAmb.value.setRGB(0.45, 0.45, 0.45); z.u.uLC.value.setRGB(0.55, 0.55, 0.55); z.u.uRim.value.setRGB(0, 0, 0);
  for (const n of ['goz', 'agiz']) { z.m[n].uniforms.uMap.value = await resim(`/kaynak/2d/${n}2d.png`); z.m[n].uniforms.uSolgun = { value: 1 }; z.m[n].fragmentShader = DUZ; z.m[n].needsUpdate = true; }
  if (chibi) { z.kolEsik = -0.45; yuz(z, id); for (const n of ['goz', 'agiz']) { z.m[n].vertexShader = z.m[n].vertexShader.replace('q.z+=.0075', n === 'goz' ? 'q.z+=.055' : 'q.z+=.035'); z.m[n].needsUpdate = true; } } const pas = { value: 0 }, Z = { value: new T.Vector2(0, 1) }, G = { value: new T.Vector3(-0.62, 0.62, 0.48).normalize() }, yeni = {}, dekal = [], kati = [];
  z.root.traverse((o) => { if (!o.isMesh || o.userData.kapali) return; const e = o.material, n = Object.keys(z.m).find((k) => z.m[k] === e); if (n === 'goz' || n === 'agiz') { dekal.push(o); return; } if (n === 'cam') { o.visible = false; o.userData.kapali = 1; return; } const U = e.uniforms; o.material = yeni[n] ||= new T.ShaderMaterial({ vertexShader: e.vertexShader, fragmentShader: FS, uniforms: { ...U, uPas: pas, uBas: { value: z.R.head.p.y - .012 }, uZ: Z, uGun: G, uTen: { value: n === 'ten' ? (chibi ? 2 : 1) : 0 }, uI: { value: new T.Vector3((KIM[n] || 11) / 20, 0, 0) } }, side: T.DoubleSide, vertexColors: n === 'ten' }); if (n === 'hair') { o.material.transparent = true; o.material.blending = 0; o.renderOrder = 3; } kati.push(o); });
  return { z, sc, pas, Z, dekal, M, T };
}
// kemik ölçüleri: [kalınlık, boy]; çocuk kemikler ana kemiğin ölçüsüyle taşınır, eğilme olmaz
export function kucult(K, B) {
  const { z } = K, R = z.R, iz = (n) => { for (let k = n; k; k = R[k] && R[k].par) if (B[k]) return B[k]; return [1, 1]; }, S = {}; for (const n in R) S[n] = B[n] || (/^kuyruk/.test(n) ? B.kuyruk : /^sacYan/.test(n) ? B.yan : /^sac/.test(n) ? B.head : /^mont/.test(n) ? B.mont : /^(index|middle|ring|little|thumb)/.test(n) ? B['hand' + n.slice(-1)] : /^etek/.test(n) ? B.etek : B[n.replace(/[LR]$/, '')]) || [1, 1];
  for (const n in S) if (/^(index|middle|ring|little|thumb)/.test(n)) S[n] = B.hand; z.root.updateMatrixWorld(true); const kok = z.root.matrixWorld, P = {}, Q = {}, bul = (n) => { if (P[n]) return; const b = z.bones[n], par = R[n].par, q = new T.Quaternion(); b.getWorldQuaternion(q); Q[n] = q; if (!par) { P[n] = b.getWorldPosition(new T.Vector3()); return; } bul(par); const s = S[par], o = b.position.clone(); o.set(o.x * s[0], o.y * s[1], o.z * s[0]); if (/^etek\da/.test(n)) o.multiplyScalar(1); P[n] = o.applyQuaternion(Q[par]).add(P[par]); }; Object.keys(R).forEach(bul);
  const alt = Math.min(...['L', 'R'].map((s) => P['foot' + s].y - (R['foot' + s].p.y) * S['foot' + s][0])), W = {}; for (const n in P) W[n] = new T.Matrix4().compose(P[n].clone().sub(new T.Vector3(0, alt, 0)), Q[n], new T.Vector3(S[n][0], S[n][1], S[n][0]));
  const gor = new Set(); z.root.traverse((o) => { if (!o.isSkinnedMesh || gor.has(o.skeleton)) return; const s = o.skeleton; gor.add(s); s.update = () => {}; if (!s.boneTexture) s.computeBoneTexture(); const m = new T.Matrix4(); s.bones.forEach((b, i) => { m.multiplyMatrices(W[b.name] || b.matrixWorld, s.boneInverses[i]).toArray(s.boneMatrices, i * 16); }); s.boneTexture.needsUpdate = true; }); return P;
}
export function cek(K, r, { w, h, y, boy, x = 0 }) {
  const { z, sc, pas, Z, dekal } = K, fov = 9, d = boy / 2 / Math.tan(fov * Math.PI / 360), c = new T.PerspectiveCamera(fov, w / h, 0.1, 100); c.position.set(x, y + 0.02 * d, d); c.lookAt(x, y, 0); Z.value.set(d - 1.2, 2.4); z.u.uAsp.value = c.aspect; r.setPixelRatio(1); r.setSize(w, h, false); const o = [];
  for (const k of [0, 1, 2]) { pas.value = k; dekal.forEach((m) => { m.visible = k === 0; }); r.render(sc, c); o.push(r.domElement.toDataURL('image/png')); } pas.value = 0; dekal.forEach((m) => { m.visible = true; }); r.render(sc, c); return o;
}
export { T };
