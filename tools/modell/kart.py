import bpy,bmesh,math,sys
from mathutils import Vector as V
from math import sin,cos,pi
bpy.ops.wm.read_factory_settings(use_empty=True)
M={}
def mat(n,c,r=.5,m=0,**k):
    a=bpy.data.materials.new(n); a.use_nodes=True; b=a.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; M[n]=a; return a
mat('kaross',(.8,.8,.8),.28); mat('plast',(.018,.018,.02),.55); mat('ram',(.30,.31,.33),.34,1); mat('krom',(.75,.76,.78),.18,1); mat('alu',(.55,.56,.58),.38,1); mat('motor',(.10,.10,.11),.45,.7); mat('dack',(.021,.021,.022),.82); mat('falg',(.62,.50,.22),.3,1); mat('sate',(.03,.03,.035),.35); mat('tank',(.75,.72,.62),.35); mat('rod',(.5,.02,.015),.4); mat('skylt',(.9,.9,.9),.4); mat('kylare',(.12,.125,.13),.6,.8); mat('grepp',(.02,.02,.022),.9)
PARTS=[]
def ob(n,me,m,sub=0,bev=0,sm=True,sol=0):
    o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); me.materials.append(M[m])
    if sm:
        for p in me.polygons: p.use_smooth=True
    if sol: d=o.modifiers.new('s','SOLIDIFY'); d.thickness=sol; d.offset=0
    if bev: d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=2; d.limit_method='ANGLE'; d.angle_limit=.6; d.harden_normals=False
    if sub: d=o.modifiers.new('u','SUBSURF'); d.levels=d.render_levels=sub
    if bev: 
        w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=True
    PARTS.append(o); return o
def mesh(vs,fs,uv=None):
    me=bpy.data.meshes.new('m'); me.from_pydata(vs,[],fs); me.update(); 
    if uv: 
        l=me.uv_layers.new(name='UVMap')
        for lp in me.loops: l.data[lp.index].uv=uv[lp.vertex_index]
    return me
def catm(P,n):
    P=[V(p) for p in P]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; o=[]
    for i in range(1,len(Q)-2):
        for j in range(n):
            t=j/n; a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-1]]
def tube(P,r,m='ram',n=6,k=12,closed=False,rf=None):
    C=catm(P,n) if n>1 else [V(p) for p in P]
    if closed: C=C[:-1]
    vs=[];fs=[]; up=V((0,0,1)); N=len(C); prev=None
    for i,c in enumerate(C):
        t=(C[(i+1)%N]-C[i-1]) if closed else (C[min(i+1,N-1)]-C[max(i-1,0)]); t.normalize()
        if prev is None: a=t.cross(up if abs(t.z)<.9 else V((1,0,0))).normalized()
        else: a=(prev-t*prev.dot(t)).normalized()
        prev=a; b=t.cross(a); q=r*(rf(i/(N-1)) if rf else 1)
        for j in range(k): f=2*pi*j/k; vs.append(c+a*cos(f)*q+b*sin(f)*q)
    for i in range(N if closed else N-1):
        for j in range(k): i2=(i+1)%N; fs.append((i*k+j,i2*k+j,i2*k+(j+1)%k,i*k+(j+1)%k)[::-1])
    if not closed: fs+= [tuple(range(k)),tuple(range((N-1)*k,N*k))[::-1]]
    return ob('tub',mesh(vs,fs),m)
def box(c,s,m,bev=.006,rot=(0,0,0),sub=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); me=bpy.data.meshes.new('b'); 
    for v in bm.verts: v.co=V((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    bm.to_mesh(me); o=ob('box',me,m,sub,bev); o.location=c; o.rotation_euler=rot; return o
def lathe(prof,m,c=(0,0,0),k=48,axis='x',sharp=.7):
    vs=[];fs=[]; n=len(prof)
    for j in range(k):
        f=2*pi*j/k
        for a,r in prof: 
            p=(a,r*cos(f),r*sin(f)) if axis=='x' else (r*cos(f),a,r*sin(f)) if axis=='y' else (r*cos(f),r*sin(f),a); vs.append(V(p)+V(c))
    for j in range(k):
        for i in range(n-1): fs.append((j*n+i,j*n+i+1,((j+1)%k)*n+i+1,((j+1)%k)*n+i))
    me=mesh(vs,fs); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); o=ob('lat',me,m)
    e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=sharp; return o
def loft(secs,m,sub=1,cap=True):
    k=len(secs[0]); vs=[v for s in secs for v in s]; fs=[]
    for i in range(len(secs)-1):
        for j in range(k): fs.append((i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k))
    if cap: fs+=[tuple(range(k)),tuple(range((len(secs)-1)*k,len(secs)*k))[::-1]]
    me=mesh(vs,fs); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); return ob('loft',me,m,sub)
def grid(f,nu,nv,m,sol=.004,sub=0,uv=False):
    vs=[f(i/(nu-1),j/(nv-1)) for i in range(nu) for j in range(nv)]; fs=[(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]
    return ob('grid',mesh(vs,fs,[(i/(nu-1),j/(nv-1)) for i in range(nu) for j in range(nv)] if uv else None),m,sub,0,True,sol)
# framåt = -y, höger sida (förarens vänstra) = +x i Blender efter spegling spelar ingen roll
FY,RY=-.56,.50
# ram: två långbalkar, tvärbalkar, främre bågar
for s in(-1,1):
    tube([(s*.17,-.66,.055),(s*.21,-.50,.05),(s*.30,-.30,.05),(s*.33,0,.05),(s*.33,.36,.05),(s*.32,.62,.055)],.015,n=8)
    tube([(s*.16,-.64,.06),(s*.24,-.60,.07),(s*.40,FY,.095),(s*.47,FY,.105)],.0135)
    tube([(s*.33,-.26,.05),(s*.50,-.24,.07),(s*.60,-.18,.09),(s*.61,.16,.09),(s*.52,.25,.07),(s*.33,.27,.05)],.010,'krom')
    tube([(s*.17,-.62,.055),(s*.15,-.80,.07),(s*.13,-.88,.09)],.0095,'krom')
    tube([(s*.17,-.60,.06),(s*.15,-.76,.15),(s*.13,-.86,.17)],.0095,'krom')
    tube([(s*.28,.56,.06),(s*.28,.72,.10),(s*.28,.80,.14)],.012)
    box((s*.33,RY,.105),(.012,.09,.12),'alu',.004); lathe([(-.012,.0),(-.012,.032),(.012,.032),(.012,.0)],'alu',(s*.33,RY,.14),24)
    # styrspindel
    lathe([(-.045,0),(-.045,.012),(.045,.012),(.045,0)],'krom',(s*.485,FY,.13),16,'z'); tube([(s*.485,FY,.13),(s*.545,FY,.13)],.013,'krom',1)
    tube([(s*.05,-.47,.10),(s*.46,-.49,.12)],.007,'krom',1); lathe([(-.008,0),(-.008,.014),(.008,.014),(.008,0)],'krom',(s*.46,-.49,.12),14,'z')
tube([(-.33,.10,.05),(.33,.10,.05)],.0145,n=1); tube([(-.32,.60,.055),(.32,.60,.055)],.0145,n=1); tube([(-.21,-.50,.05),(.21,-.50,.05)],.0145,n=1); tube([(-.17,-.65,.055),(-.1,-.69,.057),(.1,-.69,.057),(.17,-.65,.055)],.0145)
tube([(-.13,-.88,.09),(.13,-.88,.09)],.0095,'krom',1); tube([(-.13,-.86,.17),(.13,-.86,.17)],.0095,'krom',1)
# golvplåt
grid(lambda u,v:V(((u-.5)*2*(.15+.16*min(1,v*1.9)),-.68+v*.70,.034+(.0 if v>.06 else .02*(1-v/.06)))),7,14,'alu',.003)
# bakaxel, broms, kedjedrev
tube([(-.56,RY,.14),(.56,RY,.14)],.0205,'krom',1,20)
lathe([(-.003,.03),(-.003,.092),(.003,.092),(.003,.03)],'krom',(-.215,RY,.14),40); box((-.215,RY-.075,.17),(.045,.055,.07),'rod',.008)
import random
def drev(x,r,t,c,h=.006):
    vs=[];fs=[];n=t*4
    for s in(-h/2,h/2):
        for i in range(n): q=r+(.006 if i%4 in(1,2) else -.003); a=2*pi*i/n; vs.append(V((x+s,c[0]+q*cos(a),c[1]+q*sin(a))))
    for i in range(n): fs.append((i,(i+1)%n,n+(i+1)%n,n+i))
    fs+=[tuple(range(n))[::-1],tuple(range(n,2*n))]; ob('drev',mesh(vs,fs),'krom',sm=False)
drev(.245,.088,40,(RY,.14)); drev(.245,.026,11,(.20,.145))
for q in(1,-1): tube([(.245,.20+.004,.145+q*.028),(.245,RY,.14+q*.09)],.0055,'motor',1,6)
tube([(.262,.14,.19),(.262,.24,.205),(.262,RY,.255),(.262,RY+.10,.21)],.014,'plast',6,8)
# motor med kylflänsar, höger om stolen
mx,my=.375,.20
box((mx,my,.13),(.17,.19,.13),'motor',.016); lathe([(-.02,0),(-.02,.075),(-.012,.082),(.03,.082),(.036,.06),(.036,0)],'alu',(mx+.095,my,.14),36)
for i in range(9): box((mx,my-.012,.205+i*.0135),(.150-abs(i-4)*.003,.150,.006),'alu',.002)
lathe([(.0,0),(.0,.052),(.13,.052),(.13,0)],'motor',(mx,my-.012,.195),28,'z'); box((mx,my-.012,.335),(.125,.125,.022),'rod',.007); lathe([(0,0),(0,.012),(.03,.012),(.036,.008),(.05,.008),(.05,0)],'krom',(mx,my-.012,.345),14,'z'); tube([(mx,my-.012,.39),(mx+.05,my-.06,.42),(mx+.09,my-.02,.30),(mx+.09,my+.04,.2)],.0055,'rod',8,8)
for a in(-1,1):
    for b in(-1,1): lathe([(0,0),(0,.007),(.008,.007),(.008,0)],'krom',(mx+a*.048,my-.012+b*.048,.345),6,'z')
box((mx-.005,my+.115,.25),(.05,.06,.055),'alu',.008); box((mx+.01,my+.21,.29),(.13,.13,.12),'plast',.022); 
for i in(-1,1): tube([(mx+.01+i*.035,my+.26,.31),(mx+.01+i*.035,my+.315,.312)],.019,'plast',1,16)
tube([(mx+.02,my-.09,.22),(mx+.05,my-.16,.20),(mx+.10,my-.17,.17),(mx+.13,my-.05,.15),(mx+.13,my+.20,.155),(mx+.09,my+.36,.18)],.021,'krom',10,14); 
o=lathe([(-.13,0),(-.13,.018),(-.115,.045),(-.09,.052),(.09,.052),(.115,.045),(.13,.02),(.20,.02),(.20,.014),(.12,.012)],'krom',(0,0,0),28,'y'); o.location=(mx+.06,my+.46,.195)
# kylare till vänster
box((-.42,.10,.24),(.055,.20,.30),'kylare',.004)
for i in range(22): box((-.449,.10,.105+i*.0128),(.006,.186,.0035),'alu',.0)
box((-.42,.10,.40),(.06,.21,.03),'alu',.006); box((-.42,.10,.08),(.06,.21,.03),'alu',.006); tube([(-.42,.18,.40),(-.36,.36,.36),(.05,.455,.26),(.30,.32,.30)],.013,'plast',10,10); tube([(-.42,.18,.08),(-.34,.34,.10),(.1,.38,.11),(.32,.27,.16)],.013,'plast',10,10)
# stol: gjutet skal
def seat(u,v):
    P=catm([(0,-.20,.10),(0,-.06,.062),(0,.11,.060),(0,.235,.125),(0,.322,.30),(0,.392,.47),(0,.425,.575)],6); i=v*(len(P)-1); a=int(min(i,len(P)-2)); p=P[a].lerp(P[a+1],i-a); w=(.155+.030*sin(min(1,v*1.4)*pi))*(1-.18*max(0,v-.72)/.28); q=(u-.5)*2; side=abs(q)**3.2
    lift=(.115 if v<.45 else .115-.0*(v)) ; t=V((0,-.96,.28)) if v>.5 else V((0,-.15,1)) if v<.25 else V((0,-.15,1)).lerp(V((0,-.96,.28)),(v-.25)/.25).normalized()
    ed=1-max(0,v-.80)/.2*.75; ed*=.35+.65*min(1,v/.25); return V((w*math.copysign(abs(q)**.72,q),p.y,p.z))+t*lift*side*1.25*ed
grid(seat,29,40,'sate',.007)
for s in(-1,1): tube([(s*.33,.42,.06),(s*.27,.37,.20),(s*.19,.335,.33)],.009,'krom'); lathe([(-.006,0),(-.006,.018),(.006,.018),(.006,0)],'krom',(s*.183,.325,.33),16)
# tank mellan benen
loft([[V((x*w,y,z)) for x,z in [(-1,.045),(-1,.10*h),(-.72,.17*h),(.72,.17*h),(1,.10*h),(1,.045)]] for y,w,h in [(-.42,.055,.7),(-.40,.075,1.),(-.24,.10,1.15),(-.20,.09,1.0)]],'tank',2); lathe([(0,0),(0,.026),(.02,.026),(.022,.02),(.022,0)],'rod',(0,-.30,.19),20,'z')
# rattstång, ratt byggs separat; pedaler
tube([(0,-.50,.09),(0,-.168,.492)],.0105,'krom',1); box((0,-.50,.075),(.05,.04,.03),'alu',.005); tube([(-.11,-.50,.05),(0,-.33,.30),(.11,-.50,.05)],.009,'ram',8)
for s,c in((-1,'alu'),(1,'alu')): tube([(s*.10,-.61,.04),(s*.115,-.62,.13),(s*.12,-.635,.215)],.008,'krom'); box((s*.12,-.632,.20),(.065,.012,.075),c,.004,(.12,0,0))
box((0,-.70,.08),(.2,.02,.06),'plast',.006)
# kaross
def sec(x,yo,zs,ys): # frontspoilerns tvärsnitt (y,z)
    pr=[(-.0,.030),(-.075,.040),(-.105,.070),(-.098,.110),(-.045,.150),(.055,.195),(.095,.190),(.085,.120),(.080,.045)]
    return [V((x,yo+a*ys,.030+(b-.03)*zs)) for a,b in pr]
xs=[(-.645,-.66,.55,.55),(-.63,-.70,.85,.8),(-.56,-.775,1.12,1.),(-.42,-.85,1.0,1.05),(-.25,-.905,.86,1.1),(0,-.925,.80,1.12)]; xs+= [(-a,b,c,d) for a,b,c,d in xs[-2::-1]]
loft([sec(*q) for q in xs],'kaross',2)
# läpp under
loft([[V((x,yo-.104*d,.028)),V((x,yo-.112*d,.034)),V((x,yo-.05*d,.040)),V((x,yo-.05*d,.026))] for x,yo,c,d in xs[1:-1]],'plast',1)
def nas(u,v): q=(u-.5)*2; w=.150-.028*v+.012*sin(v*pi)-.03*max(0,v-.86)/.14; return V((q*w,-.795+.40*v**1.12+.075*q*q-.018*sin(v*pi),.195+.435*v+.012*(1-q*q)*v))
grid(nas,15,20,'kaross',.006)
def naS(u,v): return nas(.17+.66*u,.36+.42*v)+V((0,-.006,.004))
grid(naS,11,11,'skylt',0,0,True)
def pod(s):
    S=[]
    for y,xo,z0,z1,w in [(-.335,.485,.075,.155,.035),(-.32,.505,.05,.20,.075),(-.25,.535,.04,.225,.105),(-.05,.555,.036,.215,.118),(.15,.555,.036,.215,.118),(.25,.535,.045,.235,.10),(.30,.52,.07,.225,.06)]:
        S.append([V((s*(xo+a*w),y,z0+(z1-z0)*b)) for a,b in [(-1,.05),(-1,.85),(-.65,1),(.25,.97),(.82,.72),(1,.38),(.92,.06),(0,0)]])
    loft(S,'kaross',2)
    f=lambda u,v:V((s*(.555+.118*(.955-.20*v+.03*sin(v*pi)))+s*.004,s*(.17-.24*u)-.0,.075+.105*v)); grid(f,9,7,'skylt',0,0,True)
pod(1);pod(-1)
# bakre stötfångare
R=[(-.66,.70,.7),(-.655,.76,1),(-.60,.815,1.05),(-.45,.835,1.0),(-.2,.84,.92),(0,.842,.90)]; R+= [(-a,b,c) for a,b,c in R[-2::-1]]
loft([[V((x,y+a,.14+b*c)) for a,b in [(-.035,-.055),(.02,-.075),(.052,-.05),(.055,.055),(.02,.085),(-.035,.065)]] for x,y,c in R],'plast',2)
grid(lambda u,v:V(((.5-u)*.30,.902,.095+.10*v)),5,4,'skylt',0,0,True)
box((0,.90,.215),(.09,.012,.022),'rod',.003)
def slut(n):
    global PARTS
    dg=bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); bm=bmesh.new(); mats=[]; me2=bpy.data.meshes.new(n)
    for o in PARTS:
        e=o.evaluated_get(dg); m=e.to_mesh(); m.transform(o.matrix_world); nm=o.data.materials[0]
        if nm not in mats: mats.append(nm)
        i=mats.index(nm)
        t=bmesh.new(); t.from_mesh(m); 
        if not t.loops.layers.uv: t.loops.layers.uv.new('UVMap')
        for f in t.faces: f.material_index=i
        tm=bpy.data.meshes.new('t'); t.to_mesh(tm); bm.from_mesh(tm); t.free()
    bm.to_mesh(me2); bm.free(); 
    for x in mats: me2.materials.append(x)
    for o in PARTS: bpy.data.objects.remove(o)
    PARTS=[]; o=bpy.data.objects.new(n,me2); bpy.context.collection.objects.link(o); print(n,sum(len(p.vertices)-2 for p in me2.polygons)); return o
chassi=slut('chassi')
# ratt, vriden runt egen axel; origo i navet
P=[]
for i in range(28):
    a=2*pi*i/28; x,z=.15*cos(a),.15*sin(a); z=max(z,-.105) if z<0 else z; P.append((x,0,z))
C=[V(p) for p in P]; tube(P+[P[0]],.0135,'grepp',4,14,True)
for a in(90,-30,210): f=math.radians(a); tube([(0,.0,0),(.07*cos(f),0,.07*sin(f)),(.143*cos(f),0,max(-.103,.143*sin(f)))],.008,'alu',4,8)
lathe([(-.012,0),(-.012,.045),(.008,.045),(.012,.03),(.012,0)],'alu',(0,0,0),30,'y'); box((0,.016,.045),(.10,.022,.062),'plast',.006); grid(lambda u,v:V(((u-.5)*.082,.0285,.022+.046*v)),2,2,'skylt',0,0,True)
ratt=slut('ratt'); ratt.location=(0,-.165,.496); ratt.rotation_euler=(-math.atan2(.332,.402)+.10,0,0)
# hjul: slickdäck och fälg
def hjul(n,r,w):
    h=w/2; prof=[(-h*.62,.066),(-h*.80,.070),(-h*.98,.082),(-h,.098),(-h*.96,r-.022),(-h*.86,r-.007),(-h*.72,r-.001),(-h*.4,r),(0,r+.0005),(h*.4,r),(h*.72,r-.001),(h*.86,r-.007),(h*.96,r-.022),(h,.098),(h*.98,.082),(h*.80,.070),(h*.62,.066)]
    lathe(prof,'dack',(0,0,0),56,'x',1.2)
    for s in(-1,1): lathe([(s*h*.80,.071),(s*h*.86,.074),(s*h*.88,.070),(s*h*.80,.064),(s*h*.5,.058),(s*h*.35,.050),(s*h*.30,.030),(s*h*.30,0)],'falg',(0,0,0),40,'x',.6)
    for s in(-1,1):
        lathe([(s*h*.30,0),(s*h*.30,.024),(s*h*.62,.024),(s*h*.66,.018),(s*h*.66,0)],'krom',(0,0,0),20)
        for i in range(3): a=2*pi*i/3; lathe([(s*h*.32,0),(s*h*.32,.0075),(s*h*.46,.0075),(s*h*.46,0)],'krom',(0,.037*cos(a),.037*sin(a)),6)
    return slut(n)
hf=hjul('hjul_f',.130,.130); hr=hjul('hjul_b',.140,.205)

# hjälm: skal, visir, list och krage. Origo mitt i huvudet, framåt = -y
mat('hjalm',(.85,.85,.85),.16); mat('visir',(.012,.014,.02),.05,.3); mat('foder',(.03,.03,.032),.85)
def hf_(az,el):
    c=cos(el); x=.128*c*sin(az); y=-.152*c*cos(az); z=.143*sin(el)
    fr=max(0,cos(az))**2; lo=max(0,-sin(el)); y-=fr*lo*.052*(1-max(0,lo-.62)*1.2); x*=1-.10*lo; 
    if sin(el)>0: z*=1+.02*max(0,-cos(az))
    return V((x,y,z))
NA,NE=72,40; E0,E1=-1.02,pi/2; vs=[];fs=[];mi=[]
def inv(az,el): a=abs((az+pi)%(2*pi)-pi); return (max(0,(a/1.22))**6+(abs(el-.06)/.27)**4)<1
for j in range(NE+1):
    el=E0+(E1-E0)*j/NE
    for i in range(NA): az=2*pi*i/NA-pi; p=hf_(az,el); vs.append(p*(.984 if inv(az,el) else 1))
for j in range(NE):
    for i in range(NA):
        a=2*pi*(i+.5)/NA-pi; e=E0+(E1-E0)*(j+.5)/NE; fs.append((j*NA+i,j*NA+(i+1)%NA,(j+1)*NA+(i+1)%NA,(j+1)*NA+i)); mi.append(inv(a,e))
for w,m in((False,'hjalm'),(True,'visir')):
    me=mesh(vs,[f for f,q in zip(fs,mi) if q==w]); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(me); ob('h',me,m,0)
R=[]
for k in range(48):
    t=2*pi*k/48; c,s_=cos(t),sin(t); az=1.22*math.copysign(abs(c)**(1/3.),c); el=.06+.27*math.copysign(abs(s_)**(1/2.),s_); R.append(hf_(az,el)*1.004)
tube(R+[R[0]],.0035,'plast',1,8,True)
tube([hf_(2*pi*k/48,E0)*1.0 for k in range(49)],.007,'foder',1,10,True)
for s in(-1,1): lathe([(0,0),(0,.019),(.004,.019),(.007,.014),(.007,0)],'plast',(s*.1215,-.012,.012),24)

for q in range(4): box((0,-.1615+.0016*q,-.066-.0075*q),(.062-.006*q,.010,.0042),'plast',.0015)

for s in(-1,1): box((s*.035,-.085,.112),(.022,.055,.010),'plast',.004,(.62,0,0))
loft([[V((.128*cos(a)*.82,.02-.135*sin(a)*.8,-.098)) for a in [2*pi*q/24 for q in range(24)]],[V((.082*cos(a),.02-.085*sin(a),-.12)) for a in [2*pi*q/24 for q in range(24)]],[V((.070*cos(a),.028-.072*sin(a),-.19)) for a in [2*pi*q/24 for q in range(24)]],[V((.085*cos(a),.036-.080*sin(a),-.235)) for a in [2*pi*q/24 for q in range(24)]]],'foder',1)
hjalm=slut('hjalm'); hjalm.location=(0,0,2)
