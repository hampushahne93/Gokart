import sys; from gor import *; from matplotlib.colors import to_rgb
for id in sys.argv[1:]:
    s,meta=bygg(id); hjulp(s,meta); fa=[x**2.2 for x in to_rgb(meta['farg'])]; prov.rendera(id,'',farg=fa) if 0 else None
    import prov as p; src=open('/home/claude/modell/bil/prov.py').read().replace("ut=[]\n","ut=[]; sc.render.film_transparent=True; bpy.data.objects['Plane'].is_shadow_catcher=True; c.lens=62\n").replace("import cv2; I=","return\n    import cv2; I=").replace("W=760,H=440,sam=12","W=480,H=256,sam=24").replace("'f':((3.7,-5.2,1.75),(0,-.15,.58))","'f':((4.3,-6.0,1.75),(0,0,.58))"); g={}; exec(src,g); g['M']=M; g['rendera'](id,'f',farg=fa)
    from PIL import Image; im=Image.open(f'/home/claude/modell/bil/r_{id}_f.png'); im.resize((300,160),Image.LANCZOS).save(f'/home/claude/gokart/public/assets/bil/{id}.webp',quality=86)
