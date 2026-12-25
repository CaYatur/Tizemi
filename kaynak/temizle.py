# .blend içindeki klasör yollarını siler: blender -b -P temizle.py -- dosya.blend
import bpy, sys, re, os
f = os.path.abspath(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=f, load_ui=False)
for s in bpy.data.scenes: s.render.filepath = '//'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=False, relative_remap=False)
b = bytearray(open(f, 'rb').read()); n = 0
for m in list(re.finditer(rb'[A-Za-z]:[\\/][^\x00]{3,1020}', bytes(b))):
    if re.match(rb'[A-Za-z]:[\\/](Users|Program Files|tmp|.*[\\/]cizim[\\/])', m.group(), re.I): print('SİL', len(m.group()), m.group()[-40:]); b[m.start():m.end()] = bytes(len(m.group())); n += 1
for m in list(re.finditer(rb'/(?:home|Users|tmp)/[\x20-\x7e\x80-\xff]{3,1020}(?=\x00)', bytes(b))): print('SİL', len(m.group()), m.group()[-40:]); b[m.start():m.end()] = bytes(len(m.group())); n += 1  # Linux ve macOS yolları
for m in list(re.finditer(rb'(//\.\.[\\/]cizim[\\/][a-z-]+\.png)\x00([^\x00]+)', bytes(b))): b[m.start(2):m.end(2)] = bytes(len(m.group(2))); n += 1  # kısa yolun arkasında kalan eski yol
open(f, 'wb').write(b); print('TEMİZ', n)
