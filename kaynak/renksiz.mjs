// İndirilen modellerden oyuna özel nokta rengini çıkarır: Blender ve Unity onu saydamlık sanıp gözleri soluklaştırır.
// kucult.mjs'ten SONRA çalıştır. node renksiz.mjs <dosya.glb> ...
import fs from 'node:fs';
for (const f of process.argv.slice(2)) {
  const B = fs.readFileSync(f), jl = B.readUInt32LE(12), J = JSON.parse(B.subarray(20, 20 + jl)), bin = B.subarray(28 + jl), parts = [], views = []; let len = 0, n = 0;
  for (const m of J.meshes) for (const p of m.primitives) for (const k of Object.keys(p.attributes)) if (/^COLOR_/.test(k)) { delete p.attributes[k]; n++; }
  const acc = new Map(), av = (i) => { if (!acc.has(i)) acc.set(i, acc.size); return acc.get(i); }; for (const m of J.meshes) for (const p of m.primitives) { for (const k in p.attributes) p.attributes[k] = av(p.attributes[k]); p.indices = av(p.indices); } for (const s of J.skins || []) s.inverseBindMatrices = av(s.inverseBindMatrices); const old = J.accessors; J.accessors = [...acc.keys()].map((i) => old[i]);
  const vm = new Map(), tasi = (i) => { if (!vm.has(i)) { const { byteOffset = 0, ...v } = J.bufferViews[i], b = bin.subarray(byteOffset, byteOffset + v.byteLength), z = (4 - b.length % 4) % 4; vm.set(i, views.length); views.push({ ...v, byteOffset: len }); parts.push(b, Buffer.alloc(z)); len += b.length + z; } return vm.get(i); };
  for (const a of J.accessors) a.bufferView = tasi(a.bufferView); for (const i of J.images || []) i.bufferView = tasi(i.bufferView); J.bufferViews = views; J.buffers = [{ byteLength: len }];
  let js = Buffer.from(JSON.stringify(J)); js = Buffer.concat([js, Buffer.alloc((4 - js.length % 4) % 4, 32)]); const h = Buffer.alloc(20), h2 = Buffer.alloc(8); h.write('glTF', 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + js.length + len, 8); h.writeUInt32LE(js.length, 12); h.write('JSON', 16); h2.writeUInt32LE(len, 0); h2.write('BIN\0', 4, 'latin1'); fs.writeFileSync(f, Buffer.concat([h, js, h2, ...parts])); console.log(f, n, 'renk çıktı', ((28 + js.length + len) / 1e6).toFixed(1), 'MB');
}
