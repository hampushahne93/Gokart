exec(open('kart.py').read())
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
if 'glb' in sys.argv:
    for o in (chassi,ratt,hf,hr,hjalm):
        me=o.data; c=me.color_attributes.new('Col','BYTE_COLOR','CORNER') ; me.color_attributes.active_color=c; me.attributes.render_color_index=0
    for o in (hf,hr): o.hide_render=True
    hjalm.location=(0,0,0); hjalm.hide_render=True
    me=chassi.data; si=[m.name for m in me.materials].index('skylt'); uv=me.uv_layers.active.data
    for p in me.polygons:
        if p.material_index==si and abs(p.center.x)<.4:
            for l in p.loop_indices: uv[l].uv.x=1-uv[l].uv.x
    for v in me.vertices: v.co.x*=-1
    me.flip_normals()
    sc.world.light_settings.distance=.35
    for o in (chassi,ratt):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    for o in (hf,hr,hjalm):
        for d in o.data.color_attributes[0].data: d.color=(1,1,1,1)
    for o in list(sc.objects):
        if o in(chassi,hf,hr,hjalm): 
            l=o.copy(); l.data=o.data.copy(); l.name=o.name+'_l'; bpy.context.collection.objects.link(l); m=l.modifiers.new('d','DECIMATE'); m.ratio=.17 if o==chassi else .3; bpy.context.view_layer.objects.active=l; bpy.ops.object.modifier_apply(modifier='d')
    ratt.location=(0,0,0); ratt.rotation_euler=(0,0,0)
    bpy.ops.export_scene.gltf(filepath='./kart_ra.glb',export_format='GLB',export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_apply=False,export_animations=False)
else:
    M['kaross'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.55,.02,.02,1)
    def inst(o,p,r=0): 
        c=bpy.data.objects.new('i',o.data); c.location=p; c.rotation_euler=(0,0,r); bpy.context.collection.objects.link(c)
    for s in(-1,1): inst(hf,(s*.61,FY,.13),.15); inst(hr,(s*.60,RY,.14))
    hf.hide_render=hr.hide_render=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.7,1); s=bpy.data.lights.new('s','SUN'); s.energy=4; s.angle=.05; so=bpy.data.objects.new('s',s); so.rotation_euler=(.7,.3,.5); bpy.context.collection.objects.link(so)
    bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(mat('g',(.12,.12,.12),.9))
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(co); sc.camera=co; c.lens=50; sc.render.resolution_x=900; sc.render.resolution_y=640; sc.view_settings.view_transform='AgX'
    for i,p in enumerate([(-1.9,-2.3,1.2),(-.45,-.8,2.15)]):
        co.location=p; co.rotation_euler=(V((0,0,.18 if i==0 else 1.98))-V(p)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'./r{i}.png'; bpy.ops.render.render(write_still=True)
