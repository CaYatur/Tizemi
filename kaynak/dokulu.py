# Dokulu sürümün ilk adımı: kıyafet ve ten için tek bir resme sığan yüzey açılımı. blender -b -P dokulu.py -- <çıktı.glb>
import bpy, sys, os, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = os.path.abspath(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/model/tizemi.blend', load_ui=False)
KUMAS = {'ten', 'siyah', 'sort', 'kirmizi', 'beyaz', 'orgu'}
obs = [o for o in bpy.data.objects if o.type == 'MESH' and any(m and m.name in KUMAS for m in o.data.materials)]
bpy.ops.object.select_all(action='DESELECT')
for o in obs: o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]; bpy.context.scene.tool_settings.mesh_select_mode = (False, False, True)
def sec(adlar):
    for o in obs:
        ok = [m.name in adlar for m in o.data.materials]
        for v in o.data.vertices: v.select = False
        for e in o.data.edges: e.select = False
        for p in o.data.polygons: p.select = ok[p.material_index]
# her malzeme ayrı açılır: renk sınırı resimde değil, modelin kenarında kalır ve tırtıklanmaz
for ad in sorted(KUMAS):
    sec({ad}); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    for o in obs:
        for p in o.data.polygons:
            if o.data.materials[p.material_index].name == ad:
                for l in p.loop_indices: o.data.uv_layers.active.data[l].uv.x += 2. * sorted(KUMAS).index(ad)
sec(KUMAS); bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=.0008, shape_method='AABB')
bpy.ops.object.mode_set(mode='OBJECT'); alan = yer = 0; ada = 0
for o in obs:
    uv = o.data.uv_layers.active.data
    for p in o.data.polygons:
        if o.data.materials[p.material_index].name not in KUMAS: continue
        q = [uv[i].uv for i in p.loop_indices]; alan += p.area; yer += abs(sum(q[i].x * q[(i+1) % len(q)].y - q[(i+1) % len(q)].x * q[i].y for i in range(len(q)))) / 2
print('AÇILIM', round(alan, 3), 'm2', 'doluluk', round(yer, 3), 'olcek', math.sqrt(alan / yer))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_skins=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_image_format='AUTO', export_copyright='Çağan Turgut')
