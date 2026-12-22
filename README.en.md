[Türkçe](README.md) · **English**

# Ezgi

![Ezgi in her five styles](gorsel/kapak.webp)

CaYaDev's original 3D stage character. A vocalist in her twenties: hair that fades from black to red, a headset microphone, a cropped jacket, and one long and one short sock.

**[Try her in the browser](https://cayatur.github.io/Ezgi/?en)** · [On stage in Encore](https://github.com/CaYatur/CaYaGame-Encore)

## What the model contains

| | |
|---|---|
| Triangles | about 160 thousand in the full version, about 70 thousand in the light one |
| Skeleton | body, arms, legs and fingers, plus bones for the ponytail (7), side locks (4) and skirt (16) |
| Face | 8 eye expressions, 8 mouth shapes (a, e, i, o, u, smile, grin, rest) |
| Styles | Stage, Midnight, Daylight, Neon, Gold Encore |
| Accessories | visor, cat ears, ribbon (separate parts) |

## Files

- `model/ezgi.glb`: for Blender, Unity, Godot, Unreal and similar. Textures included.
- `model/ezgi-ekli.glb`: the same model plus visor, cat ears and ribbon. All three are visible at first, hide what you do not need.
- `model/ezgi-hafif.glb`: the model with accessories and fewer triangles.
- `model/ezgi.blend`: Blender 5.1 source.
- `oyun/`: compact web version and textures (5.2 MB and 2.1 MB).
- `ezgi.js`: toon shading, outline, styles, moves, hair and skirt physics for three.js.
- `kaynak/`: the Blender scripts that build the model from scratch.

## Use with three.js

```js
import * as THREE from 'three';
import { load } from './ezgi.js';

THREE.ColorManagement.enabled = false;
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
const ezgi = await load(THREE, './oyun/', { light: false });
scene.add(ezgi.root);
ezgi.style('gece'); // sahne, gece, gunduz, neon, altin

// every frame
ezgi.u.uAsp.value = camera.aspect;
ezgi.perform(dt, { t, beat, kind: 'chorus', energy: 0.8, on: true, since: 0.1, vowel: 'a' });
```

`beat` is the fractional beat count, `on` says whether she is singing a syllable right now, `since` is the time in seconds since that syllable started. For one fixed move set `ezgi.force = 'hype'` (`idle`, `sing`, `step`, `hype`, `point`, `peace`). In a linear HDR pipeline pass `load(..., { linear: 1 })` and leave out the two colour lines above.

Eye expressions and mouths are laid out 4×2 in one image. To change them in another program, move the texture offset in steps of 0.25 across and 0.5 down.

## Rebuild

```
cd kaynak
blender -b -P yap.py
blender -b -P temizle.py -- ../model/ezgi.blend
node kucult.mjs ../model/ezgi-ekli.glb ../oyun/ezgi.glb
```

The face and hair images are drawn by `ciz.cjs` (needs puppeteer-core and Chrome).

## License

The model, textures and images are [CC BY 4.0](LICENSE-MODEL.md): use them in any work, also commercially, with credit. The code is [MIT](LICENSE). three.js is MIT, the Geist typeface is SIL OFL 1.1.
