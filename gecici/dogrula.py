import bpy, sys, re, math, json
from mathutils import Vector
f, cik = sys.argv[-2:]; bpy.ops.wm.open_mainfile(filepath=f, load_ui=False)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; ms = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
R = {'blender': bpy.app.version_string, 'kemik': sorted(b.name for b in arm.data.bones), 'parca': {}, 'malzeme': sorted(m.name for m in bpy.data.materials), 'resim': {i.name: [list(i.size), bool(i.packed_file), i.filepath] for i in bpy.data.images}}
for n, o in ms.items():
    o.data.calc_loop_triangles(); mats = [m.name for m in o.data.materials]; say = {}
    for t in o.data.loop_triangles: k = mats[t.material_index]; say[k] = say.get(k, 0) + 1
    P = [v.co for v in o.data.vertices]; R['parca'][n] = {'ucgen': say, 'kutu': [[round(min(p[i] for p in P), 4) for i in range(3)], [round(max(p[i] for p in P), 4) for i in range(3)]], 'grup': len(o.vertex_groups)}
b = open(f, 'rb').read(); R['yol'] = sorted({m.group().decode('latin1')[:120] for m in re.finditer(rb'(?:/home/|/tmp/|/Users/|[A-Za-z]:[\\/](?:Users|tmp))[^\x00]{3,200}', b)}); R['boy'] = len(b); R['bas'] = b[:17].decode('latin1')
json.dump(R, open(cik + '/dogrula.json', 'w'), ensure_ascii=False, indent=1)
for n, o in ms.items(): o.hide_render = n.startswith('ek_')
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.use_denoising = False; s.cycles.device = 'CPU'; s.render.resolution_x, s.render.resolution_y = 900, 1300; s.render.resolution_percentage = 100; s.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .82, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 2.2; l.rotation_euler = (math.radians(50), 0, math.radians(-30)); s.collection.objects.link(l)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 85
for ad, yaw, z, d in (('on', -.45, .82, 5.2), ('arka', 2.75, .82, 5.2), ('yakin', -.35, 1.32, 1.9)):
    p = Vector((-math.sin(yaw) * d, -math.cos(yaw) * d, z + .05)); c.location = p; c.rotation_euler = (Vector((0, 0, z)) - p).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = f'{cik}/{ad}.png'; bpy.ops.render.render(write_still=True)
print('TAMAM')
