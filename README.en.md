[Türkçe](README.md) · **English**

# Tizemi

![Tizemi in her five styles](gorsel/kapak.webp)

A vocalist in her twenties: hair that fades from black to red, a headset microphone, an open cropped jacket, and one long and one short sock.

**[Try her in the browser](https://cayatur.github.io/Tizemi/?en)** · [On stage in Encore](https://github.com/CaYatur/CaYaGame-Encore) · [Her stage partner, Kovaru](https://github.com/CaYatur/Kovaru)

## What the model contains

| | |
|---|---|
| Triangles | about 260 thousand in the full version, about 178 thousand in the light one |
| Skeleton | body, arms, legs and fingers, plus bones for the ribbon tail (`kuyruk1`-`kuyruk7`), side locks (4), hair ends (`sacUc`, `sacArka`), jacket hem (`mont1`, `mont2`, `montYan`, `montYan2`, `montArka`, `montArka2`) and skirt (16) |
| Face | 8 eye expressions, 8 mouth shapes (a, e, i, o, u, smile, grin, rest) |
| Styles | Stage, Midnight, Daylight, Neon, Gold Encore |
| Accessories | visor, cat ears, ribbon (separate parts) |

## Files

- `model/tizemi.glb`: for Blender, Unity, Godot, Unreal and similar. Textures included.
- `model/tizemi-dokulu.glb`: fabric weave and face tones baked into textures (4096 colour and relief maps). The closest match to the page in Blender and Unity. `tizemi-dokulu-ekli.glb` also carries the accessories.
- `model/tizemi-ekli.glb`: the same model plus visor, cat ears and ribbon. All three are visible at first, hide what you do not need.
- `model/tizemi-hafif.glb`: the model with accessories and fewer triangles.
- `model/tizemi.blend`: Blender 5.1 source.
- `oyun/`: compact web version and textures (6.1 MB and 4.6 MB with textures).
- `tizemi.js`: toon shading, outline, styles, moves, hair, jacket and skirt physics for three.js.
- `2d/`: ready-made 2D drawings (transparent PNG).
- `kaynak/`: the Blender scripts that build the model from scratch.

## Use with three.js

```js
import * as THREE from 'three';
import { load } from './tizemi.js';

THREE.ColorManagement.enabled = false;
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
const tizemi = await load(THREE, './oyun/', { light: false });
scene.add(tizemi.root);
tizemi.style('gece'); // sahne, gece, gunduz, neon, altin

// every frame
tizemi.u.uAsp.value = camera.aspect;
tizemi.perform(dt, { t, beat, kind: 'chorus', energy: 0.8, on: true, since: 0.1, vowel: 'a' });
```

`beat` is the fractional beat count, `on` says whether she is singing a syllable right now, `since` is the time in seconds since that syllable started. For one fixed move set `tizemi.force = 'hype'` (`idle`, `sing`, `step`, `hype`, `point`, `peace`). In a linear HDR pipeline pass `load(..., { linear: 1 })` and leave out the two colour lines above.

Eye expressions and mouths are laid out 4×2 in one image. To change them in another program, move the texture offset in steps of 0.25 across and 0.5 down.

## Rebuild

```
cd kaynak
blender -b -P yap.py
blender -b -P temizle.py -- ../model/tizemi.blend
node kucult.mjs ../model/tizemi-ekli.glb ../oyun/tizemi.glb
node kucult.mjs ../model/tizemi-hafif.glb ../oyun/tizemi-hafif.glb
blender -b -P dokulu.py -- ham.glb
node doku.cjs <puppeteer-core path> ham.glb
node renksiz.mjs ../model/tizemi.glb ../model/tizemi-ekli.glb ../model/tizemi-hafif.glb
```

The face and hair images are drawn by `ciz.cjs`, the fabric images are baked by `doku.cjs` (needs puppeteer-core, three and Chrome).

## 2D version

<img src="2d/tam-boy.png" width="210" alt="Full-body drawing"> <img src="2d/chibi-selam.png" width="210" alt="Chibi, waving"> <img src="2d/chibi-cosku.png" width="210" alt="Chibi, jumping">

The PNGs in `2d/` have a transparent background: use them directly as stickers, avatars, stream overlays, posters or in a 2D game. They are generated from the model, there is no separate hand-drawn file. For a new pose add a line to `kaynak/2d/isler.json` (pose, angle, style, eyes, mouth), then:

```
cd kaynak/2d
node cek.cjs <path to puppeteer-core>
python murekkep.py
```

Poses and chibi proportions live in `pozlar.js`, the 2D eyes and mouths in `yuzler.cjs`. The Python step needs numpy, scipy and Pillow. The images are not animated, each PNG is a single frame.

## License

The model, textures and images are [CC BY 4.0](LICENSE-MODEL.md): use them in any work, also commercially, with credit. The code is [MIT](LICENSE). three.js is MIT, the Geist typeface is SIL OFL 1.1.
