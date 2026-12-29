# provrendering
from bil import *
def rendera(namn,vyer=('f','b'),W=760,H=440,sam=12,farg=(.75,.75,.74)):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=sam; sc.cycles.use_denoising=True; sc.render.threads_mode='AUTO'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; g=nt.nodes.new('ShaderNodeTexGradient'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,pi/2,0); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.0; r.color_ramp.elements[0].color=(.75,.85,1,1); r.color_ramp.elements[1].position=.52; r.color_ramp.elements[1].color=(.10,.11,.10,1); e=r.color_ramp.elements.new(.47); e.color=(1,1,1,1); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.7
    s=bpy.data.lights.new('s','SUN'); s.energy=3.2; s.angle=.04; so=bpy.data.objects.new('s',s); so.rotation_euler=(.75,.35,.4); bpy.context.collection.objects.link(so)
    bpy.ops.mesh.primitive_plane_add(size=60); a=bpy.data.materials.new('g'); a.use_nodes=True; a.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.13,.13,.13,1); a.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9; bpy.context.object.data.materials.append(a)
    M['kaross'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*farg,1)
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(co); sc.camera=co; c.lens=50; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='AgX'
    V_={'f':((3.7,-5.2,1.75),(0,-.15,.58)),'b':((-3.9,5.0,1.95),(0,.15,.60)),'s':((8.2,0,1.0),(0,0,.62)),'n':((1.6,-3.6,1.0),(.25,-1.4,.55)),'i':((1.7,-1.4,1.75),(.1,.1,.75)),'u':((0,-1,9.5),(0,0,0)),'F':((0,-7.5,.9),(0,0,.6)),'B':((0,7.5,.9),(0,0,.6))}
    ut=[]
    for v in vyer:
        p,t=V_[v]; co.location=p; co.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/home/claude/modell/bil/r_{namn}_{v}.png'; bpy.ops.render.render(write_still=True); ut.append(sc.render.filepath)
    import cv2; I=[cv2.imread(u) for u in ut]; I+= [np.zeros_like(I[0])]*(len(I)%2 if len(I)>1 else 0); k=2 if len(I)>1 else 1; cv2.imwrite(f'/home/claude/modell/bil/r_{namn}.jpg',np.vstack([np.hstack(I[i:i+k]) for i in range(0,len(I),k)]))
