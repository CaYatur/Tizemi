**Türkçe** · [English](README.en.md)

# Tizemi

![Tizemi, beş tarzıyla](gorsel/kapak.webp)

Yirmili yaşlarında bir solist: siyahtan kırmızıya dönen saçlar, kulaklık mikrofon, önü açık kısa bir ceket ve biri uzun biri kısa çoraplar.

**[Tarayıcıda dene](https://cayatur.github.io/Tizemi/)** · [Encore'da sahnede](https://github.com/CaYatur/CaYaGame-Encore) · [Sahne arkadaşı Kovaru](https://github.com/CaYatur/Kovaru)

## Modelde ne var

| | |
|---|---|
| Üçgen | tam sürüm yaklaşık 260 bin, hafif sürüm yaklaşık 178 bin |
| İskelet | gövde, kollar, bacaklar, parmaklar; ayrıca kurdele ucu (`kuyruk1`-`kuyruk7`), yan tutamlar (4), saç uçları (`sacUc`, `sacArka`), ceketin eteği (`mont1`, `mont2`, `montYan`, `montYan2`, `montArka`, `montArka2`) ve etek (16) kemikleri |
| Yüz | 8 göz ifadesi, 8 ağız şekli (a, e, i, o, u, gülüş, sırıtış, dinlenme) |
| Tarz | Sahne, Gece, Gündüz, Neon, Altın Encore |
| Aksesuar | vizör, kedi kulakları, kurdele (ayrı parçalar) |

## Dosyalar

- `model/tizemi.glb`: Blender, Unity, Godot, Unreal gibi programlar için. Dokuları içinde.
- `model/tizemi-dokulu.glb`: kumaş örgüsü ve yüz tonu resme işlenmiş sürüm (4096 renk ve kabartma dokusu). Blender ve Unity'de sayfadakine en yakın görünüm. `tizemi-dokulu-ekli.glb` aksesuarları da taşır.
- `model/tizemi-ekli.glb`: aynı modelin yanında vizör, kedi kulakları ve kurdele. Üçü de açık gelir, istemediğini gizle.
- `model/tizemi-hafif.glb`: aksesuarlı model, daha az üçgen.
- `model/tizemi.blend`: Blender 5.1 kaynağı.
- `oyun/`: web için küçültülmüş sürüm ve dokular (dokularla birlikte 6,1 MB ve 4,6 MB).
- `tizemi.js`: three.js için çizgi film gölgelendirmesi, kontur, tarzlar, hareketler, saç, ceket ve etek fiziği.
- `2d/`: hazır 2D çizimler (saydam PNG).
- `kaynak/`: modeli sıfırdan üreten Blender betikleri.

## three.js ile kullanım

```js
import * as THREE from 'three';
import { load } from './tizemi.js';

THREE.ColorManagement.enabled = false;
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
const tizemi = await load(THREE, './oyun/', { light: false });
scene.add(tizemi.root);
tizemi.style('gece'); // sahne, gece, gunduz, neon, altin

// her karede
tizemi.u.uAsp.value = camera.aspect;
tizemi.perform(dt, { t, beat, kind: 'chorus', energy: 0.8, on: true, since: 0.1, vowel: 'a' });
```

`beat` kesirli vuruş sayısı, `on` o anda hece söyleyip söylemediği, `since` hecenin başından beri geçen saniye. Belirli bir hareket için `tizemi.force = 'hype'` (`idle`, `sing`, `step`, `hype`, `point`, `peace`). Doğrusal HDR hattında `load(..., { linear: 1 })` ver, yukarıdaki iki renk satırını kullanma.

Göz ifadeleri ve ağızlar tek resimde 4×2 dizilir. Başka bir programda ifade değiştirmek için doku kaydırmasını yatayda 0,25, dikeyde 0,5 adımla değiştir.

## Yeniden üretme

```
cd kaynak
blender -b -P yap.py
blender -b -P temizle.py -- ../model/tizemi.blend
node kucult.mjs ../model/tizemi-ekli.glb ../oyun/tizemi.glb
node kucult.mjs ../model/tizemi-hafif.glb ../oyun/tizemi-hafif.glb
blender -b -P dokulu.py -- ham.glb
node doku.cjs <puppeteer-core yolu> ham.glb
node renksiz.mjs ../model/tizemi.glb ../model/tizemi-ekli.glb ../model/tizemi-hafif.glb
```

Yüz ve saç resimleri `ciz.cjs`, kumaş resimleri `doku.cjs` ile üretilir (puppeteer-core, three ve Chrome ister).

## 2D sürüm

<img src="2d/tam-boy.png" width="210" alt="Tam boy çizim"> <img src="2d/chibi-selam.png" width="210" alt="Chibi, el sallıyor"> <img src="2d/chibi-cosku.png" width="210" alt="Chibi, zıplıyor">

`2d/` klasöründeki PNG'lerin arka planı saydam: çıkartma, profil resmi, yayın kaplaması, afiş ya da 2D oyunda doğrudan kullanabilirsin. Çizimler modelden üretilir, elle çizilmiş ayrı bir dosya yoktur. Yeni bir duruş için `kaynak/2d/isler.json` dosyasına bir satır ekle (duruş, açı, tarz, göz, ağız), sonra:

```
cd kaynak/2d
node cek.cjs <puppeteer-core yolu>
python murekkep.py
```

Duruşlar ve chibi ölçüleri `pozlar.js`, 2D göz ve ağızlar `yuzler.cjs` içinde. Python tarafı numpy, scipy ve Pillow ister. Görseller animasyonlu değildir, her PNG tek karedir.

## Lisans

Model, dokular ve görseller [CC BY 4.0](LICENSE-MODEL.md): adını anarak her işte, ticari olarak da kullanabilirsin. Kod [MIT](LICENSE). three.js MIT, Geist yazı tipi SIL OFL 1.1.
