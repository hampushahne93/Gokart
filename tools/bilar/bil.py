# Bygger bilar: kaross av mjuka tvärsnitt, urtag för hjulhus/lyktor/rutor, detaljer som läggs på ytan
import bpy,bmesh,sys,math,numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from mathutils.interpolate import poly_3d_calc
from scipy.interpolate import PchipInterpolator,BSpline
from scipy.ndimage import gaussian_filter1d
from math import sin,cos,pi,sqrt,atan2,hypot
M={}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); M.clear()
    for n,c,r,m in [('kaross',(.8,.8,.8),.3,0),('svart',(.016,.016,.018),.55,0),('gummi',(.012,.012,.013),.7,0),('krom',(.78,.79,.8),.12,1),('alu',(.5,.51,.53),.35,1),('glas',(.03,.035,.035),.03,0),('lins',(.8,.82,.85),.03,0),('reflektor',(.75,.76,.78),.16,1),('orange',(.75,.2,.01),.15,0),('bakljus',(.42,.008,.008),.12,0),('backljus',(.7,.7,.7),.15,0),('inred',(.035,.035,.038),.75,0),('tyg',(.07,.07,.075),.9,0),('dack',(.02,.02,.021),.85,0),('falg',(.6,.61,.63),.3,1),('disk',(.32,.31,.3),.38,1),('ok',(.45,.02,.015),.4,0),('skylt',(.85,.85,.82),.4,0),('grill',(.012,.012,.013),.6,0),('kol',(.02,.02,.022),.3,0),('himmel',(.25,.24,.22),.9,0),('fog',(.004,.004,.004),.9,0),('tavla',(.75,.75,.72),.6,0)]:
        a=bpy.data.materials.new(n); a.use_nodes=True; b=a.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
        if n in('kaross',): b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.04
        if n in('glas','lins'): b.inputs['Alpha'].default_value=.42 if n=='glas' else .18; a.surface_render_method='BLENDED'
        M[n]=a
def P(x,f,z): return V((x,-f,z))
def keyf(k,sg=.04):
    k=sorted(k); f=np.array([a for a,_ in k]); v=np.array([b for _,b in k],float); g=np.arange(f[0]-.4,f[-1]+.4,.01); y=PchipInterpolator(f,v)(np.clip(g,f[0],f[-1])) if len(k)>1 else np.full_like(g,v[0]); y=gaussian_filter1d(y,sg/.01,mode='nearest') if sg else y
    return lambda q: np.interp(q,g,y)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def bsp(C,n,k=2):
    C=np.array(C,float); m=len(C); t=np.r_[[0]*k,np.linspace(0,1,m-k+1),[1]*k]; u=np.linspace(0,1,n); return BSpline(t,C,k)(u)
def mobj(name,vs,fs,mat,smooth=True,mats=None,fm=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],fs); 
    for m in (mats or [mat]): me.materials.append(M[m])
    if fm: 
        for p,i in zip(me.polygons,fm): p.material_index=i
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def fixn(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def bvh(o): 
    bm=bmesh.new(); bm.from_mesh(o.data); t=BVHTree.FromBMesh(bm); bm.free(); return t
def boolean(o,c,mat='svart'):
    c.data.materials.clear(); c.data.materials.append(M[mat]); fixn(c); n0=len(o.data.polygons)
    if mat not in [m.name for m in o.data.materials]: o.data.materials.append(M[mat])
    for solver in('MANIFOLD','EXACT'):
        d=o.modifiers.new('b','BOOLEAN'); d.operation='DIFFERENCE'; d.solver=solver; d.object=c
        if solver=='EXACT': d.material_mode='TRANSFER'
        dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear()
        if len(me.polygons)>20 and abs(len(me.polygons)-n0)>0: o.data=me; break
    bpy.data.objects.remove(c); return o
class Bil:
    def __init__(s,**c): s.c=c; s.del_=[]; s.kropp(); 
    # ---------- karosskroppen
    def kropp(s):
        c=s.c; ff,fr=c['ff'],c['fr']; K={k:keyf(c[k],c.get('sg',.05)) for k in('w','zb','zs','zt','zh') if k in c}; g=lambda k,d:keyf(c.get(k,d) if isinstance(c.get(k,d),list) else [(0,c.get(k,d))],.05); ts,tb,rs,zm=g('ts',.05),g('tb',.05),g('rs',.05),g('zm',.5); s.K=K
        rp,rq,ck=c.get('rp',.3),c.get('rq',.28),c.get('ck',.16); L=ff-fr; u=np.linspace(0,1,c.get('ns',84)); 
        e=.12; t=np.concatenate([rp*(1-np.cos(np.linspace(0,pi/2,12))),np.linspace(rp,L-rq,62)[1:-1],L-rq*(1-np.cos(np.linspace(pi/2,0,12)))]); F=ff-t; n=40; R=[]
        for f in F:
            W,zb,zs,zt=[float(K[k](f)) for k in('w','zb','zs','zt')]; zh=float(K['zh'](f)) if 'zh' in K else zt*.55+zs*.45; d=ff-f; q=f-fr
            def el(a,r): return 1-sqrt(max(0,1-(1-min(1,a/r))**2))
            W-=ck*el(d,rp)+c.get('ckb',ck)*el(q,rq); v1=c.get('rv',.05); top=v1*el(d,.12)+c.get('rvb',v1)*el(q,.12); zt-=top; zs-=top; zh-=top; zb+=.05*el(d,.12)+.05*el(q,.12)
            a,b,r,m=float(ts(f)),float(tb(f)),float(rs(f)),float(zm(f)); m=zb+(zs-zb)*m
            C=[(0,zb),(W*.4,zb),(W-b-.09,zb),(W-b,zb+.004),(W-b*.4,zb+.09),(W,m),(W-a*.35,m+(zs-m)*.5),(W-a,zs-r),(W-a-r*.18,zs-r*.18),(W-a-r,zs+ (zh-zs)*.12),(W*.55,zh),(W*.22,zt),(0,zt)]
            p=bsp(C,n); R.append(np.c_[p[:,0],np.full(n,f),p[:,1]])
        R=np.array(R)
        # buktiga skärmar
        for (f0,A,sg,h) in c.get('buk',[]):
            z=R[...,2]; zz=np.clip((z-.18)/(h-.18),0,1); prof=np.sin(np.minimum(zz*1.25,1)*pi/2)*(1-ss(.86,1.02,(z-.18)/(h-.18))); x=R[...,0]; wv=ss(.55,.95,x/np.maximum(x.max(1,keepdims=True),.01)); R[...,0]+=A*np.exp(-np.abs((R[...,1]-f0)/sg)**3)*prof*wv
        for (f0,A,sg,x0,sx) in c.get('ovan',[]): # upphöjda skärmkrön
            top=(np.arange(n)>=n*.62)[None]; R[...,2]+=A*np.exp(-((R[...,1]-f0)/sg)**2)*np.exp(-((R[...,0]-x0)/sx)**2)*top
        pF,pB=keyf(c.get('pf',[(0,0)]),.012),keyf(c.get('pb',[(0,0)]),.012)
        def varp(q):
            q=q.copy(); f=q[...,1]; a=ss(ff-c.get('lf',.5),ff-.06,f); b=1-ss(fr+.06,fr+c.get('lb',.5),f); x=q[...,0]/c['w'][len(c['w'])//2][1]; q[...,1]=f+a*(pF(q[...,2])-c.get('bf',.10)*np.abs(x)**2.2)+b*(-pB(q[...,2])+c.get('bb',.07)*np.abs(x)**2.2); return q
        full=lambda r:np.concatenate([r,r[-2:0:-1]*[-1,1,1]]); m=2*n-2; vs=[];fs=[]
        rings=[full(r) for r in R]
        def lock(r):
            cz=(r[:,2].min()+r[:,2].max())/2; return [np.c_[r[:,0]*k,r[:,1],cz+(r[:,2]-cz)*k] for k in np.linspace(1,0,12)[1:-1]]
        A=lock(rings[0])[::-1]; B=lock(rings[-1]); allr=A+rings+B; pts=varp(np.array(allr)); N=len(allr)
        vs=pts.reshape(-1,3).tolist(); ci=[len(vs),len(vs)+1]; vs+= [pts[0].mean(0).tolist(),pts[-1].mean(0).tolist()]
        for i in range(N-1):
            for j in range(m): a,b=i*m+j,i*m+(j+1)%m; fs.append((a,b,b+m,a+m))
        for j in range(m): fs.append((ci[0],(j+1)%m,j)); fs.append((ci[1],(N-1)*m+j,(N-1)*m+(j+1)%m))
        s.B=fixn(mobj('kaross',[P(*v) for v in vs],fs,'kaross')); s.B0=s.B.copy(); s.B0.data=s.B.data.copy(); s.bt=bvh(s.B); s.top=lambda x,f:s.kast((x,f),'upp',s.bt)[0].z
    # ---------- kupén
    def kupe(s):
        c=s.c; g=c['hytt']; ns,nf=34,26
        def loop(fa,fb,w0,w1,bowf,bowb,rad): # sidor bak->fram, front, sida fram->bak, bak
            y=np.linspace(fb,fa,ns); w=lambda f:np.interp((f-fb)/(fa-fb),*zip(*(w0)))*w1; A=np.c_[w(y),y]; x=np.linspace(1,-1,nf+2)[1:-1]; Fr=np.c_[x*w(fa),fa+bowf*(1-np.abs(x)**2.2)]; Bk=np.c_[-x*w(fb),fb-bowb*(1-np.abs(x)**2.2)]; q=np.concatenate([A,Fr,A[::-1]*[-1,1],Bk]); return gaussian_filter1d(q,rad,axis=0,mode='wrap')
        w0=g.get('plan',[(0,.93),(.45,1),(1,.93)]); Lb=loop(g['a'],g['d'],w0,g['wb'],g.get('bf',.10),g.get('bb',.08),g.get('rb',2.)); Lr=loop(g['b'],g['c'],w0,g['wr'],g.get('bfr',.05),g.get('bbr',.04),g.get('rr',2.2)); m=len(Lb); zr=g['z']; kr=g.get('kron',.045); rk=g.get('rk',.05)
        zb=np.array([min(s.top(x,f),9) for x,f in Lb])-.035; crown=lambda q: kr*(1-np.clip((np.abs((q[:,1]-(g['b']+g['c'])/2)/((g['b']-g['c'])/2+.05))**2.4+np.abs(q[:,0]/g['wr'])**2.4)/2,0,1)); tilt=g.get('tilt',0)
        def bygg(ins,dz=0,botten=0):
            R=[]; inn=lambda L,d: L-d*nrm(L)
            def nrm(L): t=np.roll(L,-1,0)-np.roll(L,1,0); t/=np.maximum(np.hypot(*t.T),1e-6)[:,None]; return np.c_[t[:,1],-t[:,0]]
            zt=zr-rk+tilt*(Lr[:,1]-g['b'])
            for t in np.linspace(0,1,14): q=Lb*(1-t)+Lr*t; q=inn(q,ins)+nrm(q)*g.get('buk',.016)*sin(pi*t); R.append(np.c_[q,zb*(1-t)+zt*t-botten*(1-t)])
            Q0=inn(Lr,ins); d_=(Lr-Lb)/(zr-zb)[:,None]; ln=np.maximum(np.hypot(*d_.T),1e-6); d_=d_*(np.minimum(ln,2.2)/ln)[:,None]; Q1=Q0+d_*rk; Q2=Q1-nrm(Lr)*rk*1.5
            for a in np.linspace(0,1,8)[1:]: q=Q0*(1-a)**2+2*a*(1-a)*Q1+a*a*Q2; R.append(np.c_[q,zt+(rk-dz)*(2*a*(1-a)+a*a)])
            top=R[-1]; cx=np.array([0,(g['b']+g['c'])/2]); 
            for k in np.linspace(1,0,11)[1:-1]: q=cx+(top[:,:2]-cx)*k; R.append(np.c_[q,zr-dz+tilt*(q[:,1]-g['b'])+kr*(1-k**2)])
            R=np.array(R); N=len(R); vs=R.reshape(-1,3).tolist(); vs.append([0,cx[1],zr-dz+kr+tilt*(cx[1]-g['b'])]); fs=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(N-1) for j in range(m)]; e=len(vs)-1; fs+=[(e,(N-1)*m+j,(N-1)*m+(j+1)%m) for j in range(m)]; cb=len(vs); vs.append([0,cx[1],float(R[0][:,2].min())-.02]); nb=len(fs); fs+=[(cb,(j+1)%m,j) for j in range(m)]; return vs,fs,nb,m
        vs,fs,_,m=bygg(0); s.G=fixn(mobj('hytt',[P(*v) for v in vs],fs,'kaross')); s.G0=s.G.copy(); s.G0.data=s.G.data.copy(); s.gt=bvh(s.G)
        vs,fs,nb,m=bygg(.007,.007); s.glas=mobj('glas',[P(*v) for v in vs],fs[:13*m],'glas')
        vs,fs,_,m=bygg(.045,.03,.03); inre=mobj('i',[P(*v) for v in vs],fs,'himmel'); boolean(s.G,inre,'himmel')
        s.Lb=Lb; s.zb=zb
        for typ,poly in c['rutor']:
            for t_,p_ in s.sp(typ,poly): boolean(s.G,s.prisma(p_,t_),'gummi')
            s.rorlist(poly,typ,.0065,c.get('rutlist','gummi'),bt=s.gt)
        # hål ner i kupén
        q=Lb-.085*np.sign(Lb)*[1,0]; cy=(g['a']+g['d'])/2; hal=c.get('hal',(g['a']-.12,g['d']+.10)); q=np.c_[np.clip(q[:,0],-(g['wb']-.07),g['wb']-.07),np.clip(q[:,1],hal[1],hal[0])]; q=gaussian_filter1d(q,1.5,axis=0,mode='wrap'); zg=c.get('golv',.24); vs=[(*a,1.6) for a in q]+[(*a,zg) for a in q]; k=len(q); fs=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k))[::-1],tuple(range(k,2*k))]; boolean(s.B,mobj('c',[P(*v) for v in vs],fs,'inred'),'inred')
    # ---------- hjälp: kasta punkter på ytan
    def kast(s,p,typ,bt=None):
        a,b=p; D={'v':(P(2.2,a,b),V((-1,0,0))),'h':(P(-2.2,a,b),V((1,0,0))),'fram':(P(a,4,b),V((0,1,0))),'bak':(P(a,-4,b),V((0,-1,0))),'upp':(P(a,b,3),V((0,0,-1)))}[typ]; best=None
        for t in ([bt] if bt else [s.bt]+([s.gt] if hasattr(s,'gt') else [])):
            h=t.ray_cast(*D)
            if h[0] is not None and (best is None or h[3]<best[2]): best=(h[0],h[1],h[3])
        if best is None: 
            t=bt or s.bt; o=D[0]+D[1]*1.4; h=t.find_nearest(o); return h[0],h[1]
        n=best[1]; return best[0],(n if n.dot(D[1])<0 else -n)
    def tata(s,poly,d=.03,stangd=True):
        o=[]; k=len(poly)
        for i in range(k if stangd else k-1):
            a,b=np.array(poly[i],float),np.array(poly[(i+1)%k],float); m=max(1,int(np.hypot(*(b-a))/d+.5)); o+=[tuple(a+(b-a)*j/m) for j in range(m)]
        return o if stangd else o+[tuple(poly[-1])]
    def prisma(s,poly,typ,djup=None,cap=0):
        q=s.tata(poly,.05); lo,hi=(.0,2.5)
        if djup is not None:
            h=[s.kast(p,typ,s.bt)[0] for p in q]; ax={'v':0,'h':0,'fram':1,'bak':1,'upp':2}[typ]; sg={'v':1,'h':-1,'fram':-1,'bak':1,'upp':1}[typ]; lo=min(p[ax]*sg for p in h)-djup
        def pt(p,t): a,b=p; return {'v':P(t,a,b),'h':P(-t,a,b),'fram':P(a,t,b),'bak':P(a,-t,b),'upp':P(a,b,t)}[typ]
        if djup is None and typ=='upp': lo=.8
        if djup is None and typ in('fram','bak'): m=(s.c['hytt']['b']+s.c['hytt']['c'])/2; lo=m if typ=='fram' else -m
        k=len(q); vs=[pt(p,lo) for p in q]+[pt(p,hi+(.0)) for p in q]; fs=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k))[::-1],tuple(range(k,2*k))]; return mobj('p',vs,fs,'svart')
    def urtag(s,poly,typ,djup,mat='svart'):
        for t,p in s.sp(typ,poly): boolean(s.B,s.prisma(p,t,djup),mat)
    def sp(s,typ,poly): # speglar: 'sid' = båda sidor, 'fram2'/'bak2'/'upp2' = speglad i x
        if typ=='sid': return [('v',poly),('h',poly)]
        if typ[-1]=='2': return [(typ[:-1],poly),(typ[:-1],[(-a,b) for a,b in poly][::-1])]
        return [(typ,poly)]
    def lapp(s,poly,typ,mat,lyft=.003,kant=.006,d=.03,bt=None,inne=-.004,uv=False): # platta som följer ytan
        for t,p in s.sp(typ,poly):
            q=np.array(s.tata(p,d)); A=.5*(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)).sum(); q=q if A>0 else q[::-1]; tn=np.roll(q,-1,0)-np.roll(q,1,0); tn/=np.maximum(np.hypot(*tn.T),1e-9)[:,None]; nn=np.c_[-tn[:,1],tn[:,0]]; q2=q+nn*kant; lo,hi=q.min(0),q.max(0); I=[]
            from matplotlib.path import Path
            gx=np.arange(lo[0]+d*.6,hi[0],d); gy=np.arange(lo[1]+d*.6,hi[1],d); 
            if len(gx) and len(gy): G=np.array([(a,b) for a in gx for b in gy]); pa=Path(q2); G=G[pa.contains_points(G)]; I=[g for g in G if np.min(np.hypot(*(q2-g).T))>d*.45]
            pts=[V(a) for a in q2]+[V(a) for a in I]; k=len(q2); r=delaunay_2d_cdt(pts,[],[list(range(k))],1,1e-6); vs2,fc=r[0],r[2]; D_={'v':V((1,0,0)),'h':V((-1,0,0)),'fram':V((0,-1,0)),'bak':V((0,1,0)),'upp':V((0,0,1))}[t]; h=[s.kast(a,t,bt) for a in vs2]; vs=[a+(n+D_*(2.5 if lyft>.018 else 0)).normalized()*lyft for a,n in h]; no=[n for a,n in h]; b=len(vs); 
            for a in q: x,n=s.kast(a,t,bt); vs.append(x+n*inne); 
            m=[min(range(len(vs2)),key=lambda i:(vs2[i]-V(a)).length_squared) for a in q2]; fs=[tuple(f) for f in fc]+[(m[i],m[(i+1)%k],b+(i+1)%k,b+i) for i in range(k)]
            o=mobj('lapp',vs,fs,mat); fixn(o); c=sum((V(v) for v in vs),V())/len(vs); 
            f0=o.data.polygons[0]; 
            if f0.normal.dot(s.kast(q.mean(0),t,bt)[1])<0: o.data.flip_normals()
            if uv:
                L=o.data.uv_layers.new(name='UVMap'); 
                for l in o.data.loops: co=o.data.vertices[l.vertex_index].co; X=co.x if t=='bak' else -co.x; X=X if t!='bak' else X; L.data[l.index].uv=((-X if t=='fram' else X)/(hi[0]-lo[0])*(1 if t=='fram' else 1)+.5,(co.z-lo[1])/(hi[1]-lo[1]))
    def ror(s,pts,r,mat,stangd=False,seg=8,N=None,platt=1): # slang längs punkter
        pts=[V(p) for p in pts]; k=len(pts); vs=[];fs=[]; up=N[0] if N else None
        for i,p in enumerate(pts):
            a=pts[(i-1)%k] if stangd or i else p; b=pts[(i+1)%k] if stangd or i<k-1 else p; t=(b-a); t=t.normalized() if t.length>1e-9 else V((0,1,0)); n=(N[i] if N else (up or (V((0,0,1)) if abs(t.z)<.9 else V((1,0,0))))); n=(n-t*n.dot(t)); n=n.normalized() if n.length>1e-6 else V((1,0,0)); up=n; q=t.cross(n); rr=r[i] if isinstance(r,(list,tuple)) else r
            for j in range(seg): w=2*pi*j/seg; vs.append(p+(n*cos(w)*platt+q*sin(w))*rr)
        for i in range(k if stangd else k-1):
            for j in range(seg): a=i*seg+j; b=i*seg+(j+1)%seg; c=((i+1)%k)*seg; fs.append((a,b,c+(j+1)%seg,c+j))
        if not stangd: fs+=[tuple(range(seg))[::-1],tuple((k-1)*seg+j for j in range(seg))]
        o=mobj('ror',vs,fs,mat); return fixn(o)
    def rorlist(s,poly,typ,r,mat,stangd=True,bt=None,lyft=0,platt=1,d=.035):
        for t,p in s.sp(typ,poly): h=[s.kast(a,t,bt) for a in s.tata(p,d,stangd)]; s.ror([a+n*lyft for a,n in h],r,mat,stangd,N=[n for a,n in h],platt=platt)
    def fog(s,poly,typ,stangd=False,b=.0045,mat='fog',lyft=.0008):
        for t,p in s.sp(typ,poly):
            h=[s.kast(a,t) for a in s.tata(p,.025,stangd)]; k=len(h); vs=[];fs=[]
            for i,(a,n) in enumerate(h):
                q=(h[(i+1)%k][0] if stangd or i<k-1 else a)-(h[i-1][0] if stangd or i else a); w=q.cross(n).normalized()*b/2; vs+=[a+w+n*lyft,a-w+n*lyft]
            for i in range(k if stangd else k-1): j=(i+1)%k; fs.append((2*i,2*i+1,2*j+1,2*j))
            o=mobj('fog',vs,fs,mat)
            if o.data.polygons[0].normal.dot(h[0][1])<0: o.data.flip_normals()
    def box(s,p,d,mat,bev=.01,rot=(0,0,0),seg=2,sp=False):
        for q in ([1,-1] if sp else [1]):
            bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,verts=bm.verts,vec=(d[0],d[1],d[2])); 
            if bev: bmesh.ops.bevel(bm,geom=bm.edges,offset=min(bev,min(d)*.49),segments=seg,affect='EDGES',profile=.5)
            me=bpy.data.meshes.new('box'); bm.to_mesh(me); bm.free(); me.materials.append(M[mat]); me.shade_smooth(); o=bpy.data.objects.new('box',me); bpy.context.collection.objects.link(o); from mathutils import Euler
            me.transform(Matrix.Translation(P(p[0]*q,p[1],p[2]))@Euler((rot[0],rot[1]*q,rot[2]*q)).to_matrix().to_4x4()); 
            o['platt']=1
    def lathe(s,prof,mat,p=(0,0,0),axis='x',seg=40,sp=False,skal=None): # prof: (r, längs axeln)
        for q in ([1,-1] if sp else [1]):
            vs=[];fs=[]
            for r,h in prof:
                for j in range(seg): w=2*pi*j/seg; a,b=r*cos(w),r*sin(w); a,b=(a*skal[0],b*skal[1]) if skal else (a,b); vs.append(V({'x':(h*q,a,b),'f':(a,-h,b),'z':(a,b,h)}[axis])+P(p[0]*q,p[1],p[2]))
            for i in range(len(prof)-1):
                for j in range(seg): a=i*seg+j;b=i*seg+(j+1)%seg; fs.append((a,b,b+seg,a+seg))
            o=fixn(mobj('lathe',vs,fs,mat)); o['vass']=1
    # ---------- hjulhus och skärmkanter
    def hjulhus(s,Ra=None,lapp=.007,flare=0,in_=.40):
        c=s.c; s.Ra=Ra or c['R']+.055
        for i,f in enumerate((c['wb']/2,-c['wb']/2)):
            ra=s.Ra if not isinstance(s.Ra,(tuple,list)) else s.Ra[i]; zc=c['R']+c.get('zc',0)
            for sd in(1,-1):
                vs=[];k=56; w=float(s.K['w'](f))
                for x in(w-in_,w+.4):
                    for j in range(k): a=2*pi*j/k; vs.append(P(sd*x,f+ra*cos(a),zc+ra*sin(a)))
                fs=[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)]+[tuple(range(k))[::-1],tuple(range(k,2*k))]; boolean(s.B,mobj('h',vs,fs,'svart'),'svart')
            a0=math.asin(max(-1,min(1,(float(s.K['zb'](f))+.035-zc)/ra))); zq=lambda q:math.asin(max(-1,min(.6,(max(float(s.K['zb'](f)),float(s.K['zb'](f+q*ra)))+.022-zc)/ra))); W=np.linspace(zq(1),pi-zq(-1),44); e=flare[i] if isinstance(flare,(tuple,list)) else flare
            for t,sd in(('v',1),('h',-1)):
                if e:
                    G=[]; 
                    for a in W:
                        yt=s.kast((f+(ra+c.get('fl',.085))*cos(a),zc+(ra+c.get('fl',.085))*sin(a)),t,s.bt)[0]; inn=s.kast((f+(ra+.006)*cos(a),zc+(ra+.006)*sin(a)),t,s.bt)[0]; x0,x1=yt.x*sd,max(yt.x*sd,inn.x*sd)+e; r=[]
                        for q in np.linspace(0,1,8): rr=ra+(c.get('fl',.085)+.015)*(1-q)-.004*q; r.append(P(sd*(x0-.012+(x1-x0+.012)*sin(q*pi/2)**.8),f+rr*cos(a),zc+rr*sin(a)))
                        r.append(P(sd*(x1-.012),f+(ra-.010)*cos(a),zc+(ra-.010)*sin(a))); r.append(P(sd*(x1-e-.05),f+(ra-.006)*cos(a),zc+(ra-.006)*sin(a))); G.append(r)
                    m=len(G[0]); vs=[v for r in G for v in r]; fs=[(i_*m+j,i_*m+j+1,(i_+1)*m+j+1,(i_+1)*m+j) for i_ in range(len(G)-1) for j in range(m-1)]; o=mobj('flare',vs,fs,c.get('flaremat','kaross')); 
                    if o.data.polygons[len(fs)//2].normal.x*sd<0: o.data.flip_normals()
                    o['vass']=1
                elif lapp:
                    h=[s.kast((f+(ra+.004)*cos(a),zc+(ra+.004)*sin(a)),t,s.bt) for a in W]; s.ror([a-n*.001 for a,n in h],lapp,c.get('kantmat','kaross'),N=[n for a,n in h],platt=.7)
    # ---------- slutför
    def normaler(s):
        for o,o0 in((s.B,s.B0),(s.G,s.G0)):
            if o is None: continue
            t=bvh(o0); m0=o0.data; vn=[v.normal.copy() for v in m0.vertices]; me=o.data; ut=[None]*len(me.loops)
            for p in me.polygons:
                h=t.find_nearest(p.center); pa=h[3]<.0025 and abs(p.normal.dot(h[1]))>.9
                for l in p.loop_indices:
                    n=p.normal
                    if pa:
                        co=me.vertices[me.loops[l].vertex_index].co; q=t.find_nearest(co)
                        if q[3]<.003: f=m0.polygons[q[2]]; vs=[m0.vertices[i].co for i in f.vertices]; w=poly_3d_calc(vs,q[0]); n=sum((vn[i]*a for i,a in zip(f.vertices,w)),V()).normalized()
                    ut[l]=tuple(n)
            me.shade_smooth(); me.normals_split_custom_set(ut); bpy.data.objects.remove(o0)
def slaihop(obs,namn):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        if o.get('vass') or o.get('platt'):
            bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=.6,keep_sharp_edges=False) if hasattr(bpy.ops.object,'shade_smooth_by_angle') else None; o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=namn; return o
