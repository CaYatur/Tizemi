# yüz hatları: gölgenin nereye düşmeye yatkın olduğu (perçem altı, burun yanı ve altı, elmacık altı, dudak altı)
def yuzgolge(v):
    g = lambda x, m, k: np.exp(-((x - m) / k) ** 2); x, z = v[:, 0], v[:, 2] - CH; ax = np.abs(x); on = v[:, 1] < 0
    # yanak: elmanın altında ve burun yanında yumuşak gölge, tepesi aydınlık
    r = np.sqrt(((ax - .0470) / .0230) ** 2 + ((z - .0640) / .0185) ** 2); a = np.arctan2(z - .0640, ax - .0470)
    alt = .0 * np.exp(-((r - 1.45) / .60) ** 2) * smooth(-np.sin(a + .30), -.30, 1.); cene = .018 * smooth(ax, .030, .060) * smooth(.024 + .55 * (ax - .030) - z, -.008, .010)
    # derinlik: kâkülün altı, göz çukurunun burun yanı, yüzün iki kenarı, alt dudağın altı
    ic = .040 * g(ax, .0150, .0090) * g(z, .1060, .0170); kenar = .055 * smooth(ax + .10 * np.maximum(.060 - z, 0), .050, .071) * (1 - smooth(z, .110, .150)); dud = .022 * g(ax, 0, .013) * g(z, .0205, .0045)
    return 1 - np.clip(.24 * smooth(z - .145, -.012, .010) + cene + alt + ic + kenar + dud, 0, .30) * on
# çizer gölgesi: ışığa bağlı olmayan yumuşak ton. Renk özniteliğinin alfasında saklanır: .5 nötr, altı gölge, üstü parlama
def yuzton(v):
    g = lambda x, m, k: np.exp(-((x - m) / k) ** 2); x, z = v[:, 0], v[:, 2] - CH; ax = np.abs(x); on = 1. * (v[:, 1] < 0); arda = lambda a, b, k=.005: smooth(z, a - k, a + k) * (1 - smooth(z, b - k, b + k)); golge = .10 + .90 * (1 - smooth(x, -.004, .004))
    t = np.clip((.0640 - z) / .036, 0, 1); hat = .0660 - .026 * t  # elmacık kemiğinin altından ağız köşesine inen hat
    s_ = .46 * g(ax, .0078, .0036) * arda(.064, .090, .012) * golge + .80 * g(ax, 0, .0062) * g(z, .0548, .0030) + .34 * g(ax, .0165, .0095) * g(z, .1120, .0120) + .40 * g(ax, .0430, .0210) * g(z, .1235, .0060)
    s_ += .20 * g(ax, hat + .003, .0120) * smooth(z, .024, .044) * (1 - smooth(z, .050, .070)) + .62 * smooth(ax, .0570, .0760) * (1 - smooth(z, .110, .140)) + .55 * (1 - smooth(z + .10 * ax, -.001, .0130)) + .40 * g(ax, 0, .0115) * g(z, .0205, .0036) + .12 * g(ax, .0235, .0050) * g(z, .0330, .0060)
    p_ = .85 * g(x, .0012, .0026) * arda(.066, .098, .008) + .95 * g(x, .0014, .0034) * g(z, .0620, .0034) + .60 * g(ax, .0420, .0125) * g(z, .0640, .0085) + .60 * g(ax, 0, .0120) * g(z, .0095, .0060) + .40 * g(ax, 0, .0110) * g(z, .0275, .0028)
    return .5 + .5 * np.clip(p_ * .55 - s_ * .42, -1, 1) * on  # çizgi film yüzü: neredeyse düz aydınlık
# --- Blender'a kur, iskelete bağla, dışa aktar
COL = {'ten': '#f7cfb9', 'goz': '#ffffff', 'agiz': '#ffffff', 'hair': '#ffffff', 'siyah': '#1b1a20', 'sort': '#1b1a20', 'orgu': '#24222b', 'beyaz': '#f1ede8', 'kirmizi': '#d92332', 'metal': '#c9ccd4', 'isik': '#ff5a45', 'cam': '#ff8a70'}
def lin(h): c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]
MATS = {}
for k, h in COL.items():
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = lin(h); b.inputs['Roughness'].default_value = .35 if k == 'metal' else .75; b.inputs['Metallic'].default_value = .8 if k == 'metal' else 0; MATS[k] = m
    if k == 'isik': b.inputs['Emission Color'].default_value = lin(h); b.inputs['Emission Strength'].default_value = 2
    tex = {'goz': 'goz', 'agiz': 'agiz', 'hair': 'sac'}.get(k)
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{ROOT}/cizim/{tex}.png'); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if k != 'hair': nt.links.new(t.outputs['Alpha'], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
arm = bpy.data.armatures.new('iskelet'); ao = bpy.data.objects.new('Tizemi', arm); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT'); U3 = V(0, 0, LIFT)
for n, (a, b, p) in BONES.items(): e = arm.edit_bones.new(n); e.head = Vector(a + U3); e.tail = Vector(b + U3); e.parent = arm.edit_bones[p] if p else None
bpy.ops.object.mode_set(mode='OBJECT'); OBJ = []
def mesh(name, v, f): me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v], [], f); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def apply(o): dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o
def bind(o, W):
    for n, w in W.items():
        w = np.broadcast_to(w, (len(o.data.vertices),))
        if w.max() < .01: continue
        g = o.vertex_groups.new(name=n)
        for i in np.nonzero(w > .01)[0]: g.add([int(i)], float(w[i]), 'REPLACE')
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = ao; o.parent = ao; OBJ.append(o)
def verts(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
# ten kaynaştırma
def fuse(ps, vox, sm, dec=1.):
    os_ = [mesh('p', p.v, p.f) for p in ps]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.join(); o = os_[0]; m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m = o.modifiers.new('s', 'CORRECTIVE_SMOOTH' if False else 'SMOOTH'); m.factor = .5; m.iterations = sm
    if dec < 1: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = dec
    return apply(o)
def finish(o, mat, W, name): 
    o.name = name; o.data.materials.clear(); o.data.materials.append(MATS[mat]); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; bind(o, W); o.data.transform(__import__('mathutils').Matrix.Translation(Vector(U3))); 
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
def elgolge(v, q):  # parmak araları ve avuç içi: komşu parmağa yakın yüzey koyulaşır
    v = v * V(q, 1, 1); D_ = []
    for nm in FING:
        P, r = FING[nm]; ds = [segd(v, P[k], P[k+1]) for k in range(3)]; D_.append(np.min(ds, 0) - r)
    D_ = np.sort(np.array(D_[:4]), 0); ara = np.exp(-np.maximum(D_[1], 0) / .0030); u = (v - WR) @ HD
    return 1 - np.clip(.0 * ara * smooth(u, .080, .096) + .10 * smooth(-u, -.012, .004), 0, .34)
for ad_, mat_, L_ in (('el', SKIN, handparts), ('eldiven', 'siyah', eldiven)):
    for q, hp in L_:
        s = 'L' if q > 0 else 'R'; o = fuse(hp, .00115, 12, .13); v = verts(o); B = ['hand' + s] + [f'{n}{k}{s}' for n in FING for k in (1, 2, 3)]; pt = Part('x', SKIN, v, [], None, B, pw=6); PARTS.remove(pt); W = weights(pt); ca = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); G_ = elgolge(v, q) if ad_ == 'el' else np.ones(len(v)); [setattr(ca.data[i], 'color', (g_, g_, g_, .5)) for i, g_ in enumerate(G_)]; at_ = o.data.attributes.new('koru', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.zeros(len(v), 'f')); finish(o, mat_, W, ad_ + s); print('EL', ad_, s, len(o.data.polygons))
SOLID = []
for p in PARTS:
    o = mesh(p.name, p.v, p.f); me = o.data; me.materials.append(MATS[p.mat])
    if p.mats:
        names = [p.mat] + sorted(set(p.mats) - {p.mat}); [me.materials.append(MATS[n]) for n in names[1:]]
        for f, n in zip(me.polygons, p.mats): f.material_index = names.index(n)
    for f in me.polygons: f.use_smooth = not p.k.get('flat')
    if p.uv:
        ul = me.uv_layers.new(name='UVMap'); 
        for f, u in zip(me.polygons, p.uv):
            for l, c in zip(f.loop_indices, u): ul.data[l].uv = c
    else: me.uv_layers.new(name='UVMap')
    if True: TN = yuzton(p.v) if p.name == 'bas' else p.k.get('kontur', np.full(len(p.v), .5 if p.mat != 'hair' else 1.)); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); [setattr(ca.data[i], 'color', (g_, g_, g_, TN[i])) for i, g_ in enumerate(1 - .25 * smooth(p.v[:, 2], 1.325, 1.345) if p.name == 'boyun' else yuzgolge(p.v) if p.name == 'bas' else np.ones(len(p.v)))]
    if p.name.startswith(('bas', 'lastik', 'mans', 'kapak', 'halka', 'yastik', 'etek', 'kolluk', 'kulaklikbant', 'corap', 'bacak', 'tirnak', 'eldiven', 'fermuar', 'omuzserit', 'botburun', 'botserit', 'taban', 'ic_')): at_ = me.attributes.new('koru', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.ones(len(me.vertices), 'f'))
    W = weights(p); bind(o, W)
    if p.k.get('solid'):
        if p.k.get('inner'): me.materials.append(MATS[p.k['inner']])
        m = o.modifiers.new('k', 'SOLIDIFY'); m.thickness = p.k['solid']; m.offset = -1; m.use_rim = True
        if p.k.get('inner'): m.material_offset = 1; m.material_offset_rim = 0
        bpy.context.view_layer.objects.active = o; o.modifiers.move(1, 0); bpy.ops.object.modifier_apply(modifier='k')
    if p.n is not None or p.k.get('hair'):
        me = o.data; co = verts(o); nn = np.array([vv.normal for vv in me.vertices])
        if p.n is not None: g = p.n(co); mx = p.k.get('nmix', 1.)
        else: g = co - V(0, .012, 0) * 1; g = co - np.c_[np.zeros(len(co)), np.full(len(co), .012), np.minimum(co[:, 2], HC[2])]; g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; mx = p.k.get('nmix', .60); mx = np.where((nn * g).sum(1) < -.2, 0, mx)[:, None]
        nn = nn * (1 - mx) + g * mx; nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; me.normals_split_custom_set_from_vertices([tuple(x) for x in nn])
    if p.mat != 'hair' and p.mat not in ('goz', 'agiz') and p.name not in ('bas', 'kolluk', 'omuz', 'etek', 'bot', 'botburun', 'taban', 'tabanserit', 'fermuar') and len(o.data.polygons) > 500:
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .85 if p.name in ('omuz', 'omuzserit', 'bluz') else .70 if p.name in ('mont', 'montyaka') else .48 if p.k.get('solid') else .45; bpy.context.view_layer.objects.active = o; o.modifiers.move(len(o.modifiers) - 1, 0); bpy.ops.object.modifier_apply(modifier='d')
    o.data.transform(__import__('mathutils').Matrix.Translation(Vector(U3)))
# malzemeye göre birleştir: aynı malzemeler tek çizim
bpy.ops.object.select_all(action='DESELECT'); groups = {}
for o in OBJ: k = o.name.split('.')[0] if o.name.startswith('ek_') else 'yuz' if o.data.materials[0].name in ('goz', 'agiz') else 'sac' if o.data.materials[0].name == 'hair' else 'beden'; groups.setdefault(o.data.materials[0].name if k == 'yuz' else k, []).append(o)
for k, os_ in groups.items():
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.join(); os_[0].name = k; os_[0].data.name = k
    mm = {}; me = os_[0].data; remap = []
    for m in me.materials: remap.append(mm.setdefault(m.name, len(mm)))
    idx = [remap[f.material_index] for f in me.polygons]; me.materials.clear(); [me.materials.append(MATS[n]) for n in mm]
    for f, i in zip(me.polygons, idx): f.material_index = i
    os_[0].vertex_groups.active_index = 0; bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    me.calc_loop_triangles(); print('PARCA', k, len(me.vertices), 'nokta', len(me.loop_triangles), 'üçgen', list(mm))
os.makedirs(f'{ROOT}/model', exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
for n_, b_ in (('cam', .38),):
    m_ = MATS[n_]; m_.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = b_; m_.surface_render_method = 'BLENDED'
def cikar(ad, ek=True):
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(ek or not x.name.startswith('ek_')) for x in bpy.data.objects]
    bpy.ops.export_scene.gltf(filepath=f'{ROOT}/model/{ad}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_skins=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_image_format='AUTO', export_copyright='Çağan Turgut')
cikar('tizemi', False); cikar('tizemi-ekli'); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/model/tizemi.blend', compress=True)
# hafif sürüm: telefon ve uzak çekimler
for o in [x for x in bpy.data.objects if x.type == 'MESH' and x.name in groups]:
    n = len(o.data.polygons)
    if o.name not in ('sac', 'beden'): continue
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = {'sac': .66, 'beden': .42}[o.name]
    if 'koru' in o.data.attributes: q_ = np.zeros(len(o.data.vertices), 'f'); o.data.attributes['koru'].data.foreach_get('value', q_); g_ = o.vertex_groups.new(name='koru'); g_.add([int(i) for i in np.nonzero(q_ > .5)[0]], 1., 'REPLACE'); m.vertex_group = 'koru'; m.invert_vertex_group = True; m.vertex_group_factor = 10; pf_ = sum(1 for p_ in o.data.polygons if q_[p_.vertices[0]] > .5) / n; m.ratio = pf_ + (1 - pf_) * .34  # oran korunan parçaları da sayar
    bpy.context.view_layer.objects.active = o; o.modifiers.move(len(o.modifiers) - 1, 0); bpy.ops.object.modifier_apply(modifier='d'); 'koru' in o.vertex_groups and o.vertex_groups.remove(o.vertex_groups['koru']); o.data.calc_loop_triangles(); print('PARCA hafif', o.name, len(o.data.loop_triangles))
cikar('tizemi-hafif'); print('BİTTİ')
