**Türkçe** · [English](README.en.md)

# Ezgi

![Ezgi, beş tarzıyla](gorsel/kapak.webp)

CaYaDev'in özgün 3D sahne karakteri. Yirmili yaşlarında bir solist: siyahtan kırmızıya dönen saçlar, kulaklık mikrofon, kısa bir ceket ve biri uzun biri kısa çoraplar.

**[Tarayıcıda dene](https://cayatur.github.io/Ezgi/)** · [Encore'da sahnede](https://github.com/CaYatur/CaYaGame-Encore)

## Modelde ne var

| | |
|---|---|
| Üçgen | tam sürüm yaklaşık 160 bin, hafif sürüm yaklaşık 70 bin |
| İskelet | gövde, kollar, bacaklar, parmaklar; ayrıca atkuyruğu (7), yan tutamlar (4) ve etek (16) kemikleri |
| Yüz | 8 göz ifadesi, 8 ağız şekli (a, e, i, o, u, gülüş, sırıtış, dinlenme) |
| Tarz | Sahne, Gece, Gündüz, Neon, Altın Encore |
| Aksesuar | vizör, kedi kulakları, kurdele (ayrı parçalar) |

## Dosyalar

- `model/ezgi.glb`: Blender, Unity, Godot, Unreal gibi programlar için. Dokuları içinde.
- `model/ezgi-ekli.glb`: aynı modelin yanında vizör, kedi kulakları ve kurdele. Üçü de açık gelir, istemediğini gizle.
- `model/ezgi-hafif.glb`: aksesuarlı model, daha az üçgen.
- `model/ezgi.blend`: Blender 5.1 kaynağı.
- `oyun/`: web için küçültülmüş sürüm ve dokular (5,2 MB ve 2,1 MB).
- `ezgi.js`: three.js için çizgi film gölgelendirmesi, kontur, tarzlar, hareketler, saç ve etek fiziği.
- `kaynak/`: modeli sıfırdan üreten Blender betikleri.

## three.js ile kullanım

```js
import * as THREE from 'three';
import { load } from './ezgi.js';

THREE.ColorManagement.enabled = false;
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
const ezgi = await load(THREE, './oyun/', { light: false });
scene.add(ezgi.root);
ezgi.style('gece'); // sahne, gece, gunduz, neon, altin

// her karede
ezgi.u.uAsp.value = camera.aspect;
ezgi.perform(dt, { t, beat, kind: 'chorus', energy: 0.8, on: true, since: 0.1, vowel: 'a' });
```

`beat` kesirli vuruş sayısı, `on` o anda hece söyleyip söylemediği, `since` hecenin başından beri geçen saniye. Belirli bir hareket için `ezgi.force = 'hype'` (`idle`, `sing`, `step`, `hype`, `point`, `peace`). Doğrusal HDR hattında `load(..., { linear: 1 })` ver, yukarıdaki iki renk satırını kullanma.

Göz ifadeleri ve ağızlar tek resimde 4×2 dizilir. Başka bir programda ifade değiştirmek için doku kaydırmasını yatayda 0,25, dikeyde 0,5 adımla değiştir.

## Yeniden üretme

```
cd kaynak
blender -b -P yap.py
blender -b -P temizle.py -- ../model/ezgi.blend
node kucult.mjs ../model/ezgi-ekli.glb ../oyun/ezgi.glb
```

Yüz ve saç resimleri `ciz.cjs` ile çizilir (puppeteer-core ve Chrome ister).

## Lisans

Model, dokular ve görseller [CC BY 4.0](LICENSE-MODEL.md): adını anarak her işte, ticari olarak da kullanabilirsin. Kod [MIT](LICENSE). three.js MIT, Geist yazı tipi SIL OFL 1.1.
