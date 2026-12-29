import sys,time; sys.path.insert(0,'/home/claude/modell/bil')
from bil import *; import delar,bilar,prov
def bygg(id):
    reset(); s,meta=getattr(bilar,id)(); s.normaler(); return s,meta
def hjulp(s,meta):
    # visa hjul i renderingen
    f=s.fmat; g=getattr(s,'bmat',f); c=s.c
    for i,(h,y) in enumerate(((f,c['wb']/2),(g,-c['wb']/2))):
        n0=set(bpy.data.objects); delar.hjul(s,**h); delar.okdel(s,h['rr'],i==0,**getattr(s,'okk',{})); new=[o for o in bpy.data.objects if o not in n0]; sp=(meta.get('spf') or meta.get('sp'),meta.get('spb') or meta.get('sp'))[i] or float(s.K['w'](y))+meta.get('ut',-.005)-h['b']/2
        for o in new:
            q=o.copy(); bpy.context.collection.objects.link(q); m=Matrix.Translation(P(sp,y,h['R'])); o.matrix_world=m; q.matrix_world=Matrix.Translation(P(-sp,y,h['R']))@Matrix.Rotation(pi,4,'Z')
if __name__=='__main__':
    id=sys.argv[1]; vy=sys.argv[2] if len(sys.argv)>2 else 'fb'; t=time.time(); s,meta=bygg(id); print('byggd',round(time.time()-t,1),sum(len(o.data.loop_triangles) if o.data.calc_loop_triangles() is None else 0 for o in bpy.data.objects if o.type=='MESH')); hjulp(s,meta); n0=set(bpy.data.objects); delar.ratt(s,**s.rattk)
    for o in set(bpy.data.objects)-n0: o.matrix_world=Matrix.Translation(P(meta['sits'][0],meta.get('hf',-.10)+.105+.165-.0,meta['sits'][1]+.316))@Matrix.Rotation(-.74,4,'X')
    from matplotlib.colors import to_rgb; fa=[x**2.2 for x in to_rgb(meta['farg'])]; prov.rendera(id,vy,farg=fa); print(round(time.time()-t,1))
