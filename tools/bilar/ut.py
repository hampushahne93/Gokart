import sys,json,time; sys.path.insert(0,'/home/claude/modell/bil')
from gor import *; import os
from matplotlib.colors import to_rgb
UT='/home/claude/modell/bil/ut/'; os.makedirs(UT,exist_ok=True)
MATT={'svart':(.016,.016,.018),'gummi':(.012,.012,.013),'inred':(.17,.17,.18),'tyg':(.24,.24,.25),'himmel':(.42,.40,.36),'tavla':(.75,.75,.72),'grill':(.010,.010,.011),'kol':(.02,.02,.022),'fog':(.003,.003,.003),'orange':(.62,.15,.005),'backljus':(.62,.62,.62),'ok':(.45,.02,.015)}; MET={'krom':(.80,.81,.82),'alu':(.42,.43,.45),'reflektor':(.80,.81,.83),'disk':(.30,.29,.28)}
def bak(o,ao):
    me=o.data; c=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=c; me.attributes.render_color_index=me.color_attributes.active_color_index
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.world=sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance=ao
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
def slut(obs,namn,ao=.45,lod=.10,skal=None):
    if skal: # karossens skal bakas utan detaljerna som ligger på ytan
        rest=[o for o in obs if o not in skal]; [setattr(o,'hide_render',True) for o in rest]; a=slaihop(skal,'skal'); bak(a,ao); [setattr(o,'hide_render',False) for o in rest]; b=slaihop(rest,'rest'); bak(b,ao); bpy.ops.object.select_all(action='DESELECT'); a.select_set(True); b.select_set(True); bpy.context.view_layer.objects.active=a; bpy.ops.object.join(); o=bpy.context.object; o.name=namn
    else: o=slaihop(obs,namn); bak(o,ao)
    me=o.data; c=me.color_attributes['Col']; me.color_attributes.active_color=c
    n=len(me.loops); C=np.zeros(n*4,np.float32); c.data.foreach_get('color',C); C=C.reshape(-1,4); vi=np.zeros(n,np.int32); me.loops.foreach_get('vertex_index',vi); 
    names=[m.name.split('.')[0] for m in me.materials]; pm=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',pm); lt=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',lt); lm=np.repeat(pm,lt)
    A=np.clip(C[:,0],0,1)**.9; nya=[]; mapp={}
    for i,nm in enumerate(names):
        m=lm==i; g='matt' if nm in MATT else 'metall' if nm in MET else nm; col=(MATT.get(nm) or MET.get(nm) or (1,1,1)); a=A[m] if nm not in('glas','lins') else 1; a=np.maximum(a,.55) if nm in('inred','tyg','himmel') else np.maximum(a,.25) if nm not in('orange','backljus','tavla','krom','reflektor','bakljus','skylt') else np.maximum(a,.7)
        for k in range(3): C[m,k]=np.sqrt(col[k])*a if g in('matt','metall') else a # roten ger bättre upplösning i mörkret
        C[m,3]=1; mapp[i]=g; 
        if g not in nya: nya.append(g)
    c.data.foreach_set('color',C.ravel())
    for g in nya:
        if g not in bpy.data.materials: bpy.data.materials.new(g)
    pm2=np.array([nya.index(mapp[i]) for i in pm],np.int32); me.materials.clear(); [me.materials.append(bpy.data.materials[g]) for g in nya]; me.polygons.foreach_set('material_index',pm2); me.update()
    if lod:
        l=o.copy(); l.data=o.data.copy(); l.name=namn+'_l'; bpy.context.collection.objects.link(l); m=l.modifiers.new('d','DECIMATE'); m.ratio=lod; bpy.context.view_layer.objects.active=l; bpy.ops.object.modifier_apply(modifier='d')
    return o
def ny(f):
    a=set(bpy.data.objects); f(); return [o for o in bpy.data.objects if o not in a]
def ut(id):
    s,meta=bygg(id); K=slut([o for o in bpy.data.objects if o.type=='MESH'],'kaross',skal=[s.B,s.G]); f=s.fmat; g=getattr(s,'bmat',f); c=s.c; lager=[]
    ut_=[('ratt',lambda:delar.ratt(s,**s.rattk),0),('hjul_f',lambda:delar.hjul(s,**f),.10),('hjul_b',lambda:delar.hjul(s,**g),.10),('ok_f',lambda:delar.okdel(s,f['rr'],True,**getattr(s,'okk',{})),0),('ok_b',lambda:delar.okdel(s,g['rr'],False,**getattr(s,'okk',{})),0)]
    for n,fn,l in ut_:
        dolda=[o for o in bpy.data.objects if o.type=='MESH']
        for o in dolda: o.hide_render=True
        slut(ny(fn),n,.25,l)
    for o in bpy.data.objects: o.hide_render=False
    bpy.ops.export_scene.gltf(filepath=UT+id+'_ra.glb',export_format='GLB',export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_apply=False,export_animations=False)
    sp=[float(s.K['w'](y))+meta.get('ut',-.005)-h['b']/2 for y,h in((c['wb']/2,f),(-c['wb']/2,g))]; bs=K.data.vertices; 
    q=dict(wb=c['wb'],Rf=f['R'],Rb=g['R'],bf=f['b'],bb=g['b'],sf=round(sp[0],3),sb=round(sp[1],3),sits=meta['sits'],hf=meta.get('hf',-.10),farg=meta['farg'],L=round(c['ff']-c['fr'],2),W=round(2*max(b for _,b in c['w']),2),H=c['hytt']['z']+.05,fr=c['fr'],ff=c['ff']); print(id,json.dumps(q),{o.name:len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'}); json.dump(q,open(UT+id+'.json','w'))
if __name__=='__main__':
    for i in sys.argv[1:]: ut(i)
