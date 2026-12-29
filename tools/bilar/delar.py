from bil import *
def hjul(s,R,b,rr,stil,n=5,mat='falg',djup=.02,navkaps='falg',**k): # hjul runt x-axeln, utsida +x
    h=b/2; x=h-.004
    P0=[(rr-.004,-x+.006),(rr+.010,-x-.004),(rr+.022,-x-.008)]; sw=[(rr+(R-rr)*t,-x-.010-.010*sin(pi*t)) for t in(.35,.55,.75)]; P0+=sw+[(R-.016,-x+.004),(R-.004,-x+.018)]; g=[]
    nr=k.get('spar',3)
    for i in range(nr): c=-h*.62+h*1.24*(i+.5)/nr; g+=[(R,c-.0062),(R-.007,c-.005),(R-.007,c+.005),(R,c+.0062)]
    P0+=[(R-.0005,-x+.034)]+g+[(R-.0005,x-.034)]+[(a,-c) for a,c in P0[::-1]]; s.lathe(P0+[(rr-.004,0)]+P0[:1],'dack',seg=56)
    # fälgbana, kant
    s.lathe([(rr-.006,-h+.004),(rr+.008,-h-.002),(rr+.008,-h+.004),(rr-.012,-h+.022),(rr-.030,-h*.4),(rr-.030,h*.35),(rr-.012,h-.026)],k.get('banamat',mat),seg=56)
    s.lathe([(rr-.012,h-.030),(rr-.010,h-.012),(rr-.002,h-.006),(rr+.007,h+.001),(rr+.010,h-.003),(rr+.004,h-.012)],k.get('kant',mat),seg=64)
    xf=h-djup # ekrarnas framkant vid navet
    def eker(a,r0,r1,w0,w1,x0,x1,tj=.022,da=0,m=None):
        N=9; vs=[];fs=[]
        for i in range(N):
            t=i/(N-1); r=r0+(r1-r0)*t; w=(w0+(w1-w0)*t)/2; xx=x0+(x1-x0)*t+k.get('buk',.006)*sin(pi*t); an=a+da*t; c,q=cos(an),sin(an); tc,tq=-q,c
            for u,v in((-1,-tj),(-1,-.006),(-.72,0),(.72,0),(1,-.006),(1,-tj)): vs.append((xx+v,r*c+tc*w*u,r*q+tq*w*u))
        for i in range(N-1):
            for j in range(5): e=i*6+j; fs.append((e,e+1,e+7,e+6))
            fs.append((i*6+5,i*6,i*6+6,i*6+11))
        o=mobj('e',vs,fs,m or mat); fixn(o); o['vass']=1
    r1=rr-.008; nav=k.get('nav',.034)
    if stil=='eker':
        w0,w1=k.get('w',(.05,.036)); xk=k.get('xk',h-.016)
        for i in range(n):
            a=2*pi*i/n
            if k.get('dubbel'): 
                for q in(-1,1): eker(a+q*k['dubbel']*.55,nav*1.5,r1,w0*.55,w1*.62,xf,xk,da=q*k['dubbel']*.45)
            else: eker(a,nav*1.3,r1,w0,w1,xf,xk,da=k.get('vrid',0))
    elif stil=='y':
        for i in range(n):
            a=2*pi*i/n; eker(a,nav*1.2,r1*.55,.040,.030,xf,xf+.006); 
            for q in(-1,1): eker(a,r1*.52,r1,.024,.020,xf+.006,h-.014,da=q*pi/n*.52)
    elif stil=='nat':
        for i in range(n):
            a=2*pi*i/n
            for q in(-1,1): eker(a,nav*1.4,r1,.013,.012,xf-(.004 if q>0 else 0),h-.018-(.004 if q>0 else 0),da=q*pi/n*1.9,tj=.014)
        for i in range(24): a=2*pi*i/24; s.lathe([(.0,h-.006),(.0042,h-.007),(.0052,h-.014)],'krom',(0,-(rr-.022)*cos(a),(rr-.022)*sin(a)),seg=6)
    elif stil=='turbin':
        s.lathe([(r1,h-.022),(r1*.86,xf+.004),(r1*.80,xf)],mat,seg=48); s.lathe([(r1*.40,xf+.006),(r1*.32,xf+.012),(.02,xf+.014),(0,xf+.014)],mat,seg=40)
        for i in range(n): eker(2*pi*i/n,r1*.36,r1*.84,.030,.052,xf+.006,xf,da=.24,tj=.030)
    elif stil=='stal':
        s.lathe([(r1,h-.034),(r1*.90,xf-.012),(r1*.80,xf+.004),(r1*.58,xf+.002),(r1*.44,xf-.012),(r1*.36,xf-.004),(0,xf-.004)],mat,seg=48)
        for i in range(n): 
            a=2*pi*(i+.5)/n; c,q=cos(a),sin(a); r=r1*.70; vs=[(xf+.0066,r*c+.026*cos(w)*-q+.015*sin(w)*c,r*q+.026*cos(w)*c+.015*sin(w)*q) for w in np.linspace(0,2*pi,16,endpoint=False)]; o=mobj('hal',vs,[tuple(range(16))],'fog'); o.data.polygons[0].normal.x<0 and o.data.flip_normals()
    if stil=='kapsel':
        s.lathe([(r1,h-.034),(r1*.86,h-.020),(r1*.74,h-.012)],mat,seg=48); s.lathe([(r1*.76,h-.016),(r1*.74,h-.003),(r1*.62,h+.006),(r1*.58,h+.001),(r1*.40,h+.006),(r1*.20,h+.020),(0,h+.024)],'krom',seg=56)
        for i in range(n): a=2*pi*(i+.5)/n; r=r1*.88; vs=[(h-.0195,-(r*cos(a)+.013*cos(w)),r*sin(a)+.008*sin(w)) for w in np.linspace(0,2*pi,12,endpoint=False)]; o=mobj('hal',vs,[tuple(range(12))],'fog'); o.data.polygons[0].normal.x<0 and o.data.flip_normals()
    else:
        s.lathe([(nav*1.9,xf-.03),(nav*1.85,xf-.004),(nav*1.4,xf+.004),(nav,xf+.004),(nav*.92,xf+.010),(0,xf+.011)],mat,seg=32); s.lathe([(nav*.8,xf+.0105),(nav*.74,xf+.0130),(0,xf+.0135)],navkaps,seg=24)
        for i in range(k.get('bult',5)): a=2*pi*(i+.5)/k.get('bult',5); s.lathe([(0,xf+.012),(.007,xf+.011),(.0085,xf+.000)],'krom',(0,-nav*1.38*cos(a),nav*1.38*sin(a)),seg=6)
    rd=k.get('skiva',rr*.80); s.lathe([(rd,-.012),(rd,.004),(rd*.62,.004),(rd*.60,.022),(0,.022)],'disk',seg=48); s.lathe([(rd,-.012),(rd,-.020),(rd*.5,-.020)],'disk',seg=48)
    if k.get('halad'): 
        for i in range(36): a=2*pi*i/36; r=rd*(.70+.22*((i%3)/2)); c,q=cos(a),sin(a); vs=[(.0046,r*c+.0035*cos(w),r*q+.0035*sin(w)) for w in np.linspace(0,2*pi,6,endpoint=False)]; mobj('hal',vs,[tuple(range(6))],'fog')
def okdel(s,rr,fram=True,stor=1,mat='ok'): # bromsok, sitter stilla
    rd=rr*.80; vs=[];fs=[]; a0,a1=(.35,1.25) if fram else (pi-1.2,pi-.4); N=9; pr=[(rd*.66,.030*stor),(rd*.70,.040*stor),(rd*.98,.040*stor),(rd*1.06,.030*stor),(rd*1.06,-.045),(rd*.66,-.045)]
    for i in range(N): 
        a=a0+(a1-a0)*i/(N-1); a=pi/2-(a-.8)*(1 if fram else 1) if 0 else a
        for r,x in pr: vs.append((x,-r*cos(a),r*sin(a)))
    k=len(pr)
    for i in range(N-1):
        for j in range(k): e=i*k; fs.append((e+j,e+(j+1)%k,e+k+(j+1)%k,e+k+j))
    fs+=[tuple(range(k)),tuple((N-1)*k+j for j in range(k))]; o=fixn(mobj('ok',vs,fs,mat)); o['vass']=1
def ratt(s,ekrar=3,r=.160,tj=.0145,mat='inred',ekmat='inred',ring=None):
    s.ror([V((r*cos(a),0,r*sin(a))) for a in np.linspace(0,2*pi,48,endpoint=False)],tj,mat,True,seg=10)
    s.lathe([(0,.030),(.040,.026),(.048,.012),(.046,-.010),(0,-.02)],mat,axis='f',seg=28)
    A={2:[0,pi],3:[0,pi,-pi/2],4:[-.35,pi+.35,-pi/2-.5,-pi/2+.5]}[ekrar]
    for a in A: s.ror([V((d*cos(a),-.006*(1-d/r),d*sin(a))) for d in np.linspace(.03,r,6)],[.022,.020,.017,.015,.014,.013],ekmat,seg=8,N=[V((0,1,0))]*6,platt=.35)
    if ring: s.ror([V((ring*cos(a),0,ring*sin(a))) for a in np.linspace(0,2*pi,40,endpoint=False)],.005,'krom',True,seg=6)
def stol(s,x,f,z,skal=False,mat='tyg',hog=.62,bred=.25):
    # dyna och ryggstöd som mjuka kuddar
    def kudde(p0,p1,w,t,sida,m,n=11,nack=0):
        vs=[];fs=[]; k=13; a,b=np.array(p0,float),np.array(p1,float); d=(b-a)/np.hypot(*(b-a)); no=np.array([-d[1],d[0]]); 
        for i in range(n):
            u=i/(n-1); c=a+(b-a)*u; ed=sqrt(max(.02,1-abs(2*u-1)**5)); ww=w*(.93+.07*ed)*(1-nack*ss(.78,.98,u)*.45)
            for sd in(1,-1):
                for j in range(k) if sd>0 else range(k-1,-1,-1):
                    q=2*j/(k-1)-1; e=sqrt(max(.0,1-abs(q)**6)); hj=(t*.5+sida*ss(.55,.92,abs(q))-.0*0)*ed*e if sd>0 else -t*.5*ed*e; hj-= .006*(abs(sin(u*pi*6))<.18)*(abs(q)<.55)*(sd>0); g=c+no*hj; vs.append(P(x+q*ww,g[0],g[1]))
        m2=2*k
        for i in range(n-1):
            for j in range(m2): fs.append((i*m2+j,i*m2+(j+1)%m2,(i+1)*m2+(j+1)%m2,(i+1)*m2+j))
        fs+=[tuple(range(m2)),tuple((n-1)*m2+j for j in range(m2))]; fixn(mobj('kudde',vs,fs,m))
    kudde((f+.30,z+.045),(f-.17,z-.01),bred,.12,.05 if not skal else .09,mat); kudde((f-.19,z+.0),(f-.40,z+hog-.02),bred*.97,.10,-.0-(.055 if not skal else .10),mat,nack=1 if skal else .35)
    if not skal: kudde((f-.405,z+hog+.01),(f-.44,z+hog+.17),.125,.085,-.01,mat,n=8)
    s.box((x,f+.03,z-.10),(.36,.42,.07),'svart',.02)
def inne(s,x=.36,f=-.10,z=.30,dash=.62,zd=.80,wd=.68,skal=False,bak=True,bur=False,tyg='tyg',mitt=True):
    for q in(1,-1): stol(s,q*x,f,z,skal,tyg)
    # instrumentbräda
    vs=[];fs=[];pr=[(-.06,-.30),(-.02,-.18),(.02,-.10),(.0,-.045),(.02,-.005),(.10,.012),(.20,.0),(.28,-.03),(.28,-.30)]; X=np.linspace(-wd,wd,29)
    for a in X:
        cl=.05*np.exp(-((a-x)/.17)**4); 
        for i,(b,h) in enumerate(pr): vs.append(P(a,dash+b-(.16*max(0,abs(a)/wd-.45)**1.5*2.5 if i>4 else 0)-.05*np.exp(-(a/.13)**4)*(i<4),zd+h+cl*(3<=i<=5)))
    k=len(pr)
    for i in range(len(X)-1):
        for j in range(k-1): fs.append((i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j))
    o=fixn(mobj('dash',vs,fs,'inred')); 
    if o.data.polygons[4].normal.z<0: o.data.flip_normals()
    for d in(-.055,.055): s.lathe([(0,0),(.043,0),(.047,.006),(.047,.0)],'svart',(x+d,dash-.012,zd-.028),axis='f',seg=24); s.lathe([(0,.002),(.041,.002),(.041,-.006),(0,-.006)],'tavla',(x+d,dash-.0125,zd-.028),axis='f',seg=24); s.ror([P(x+d,dash-.0205,zd-.028),P(x+d-.022,dash-.0205,zd-.052)],.0016,'ok',seg=5); [s.box((x+d+.034*sin(a),dash-.0195,zd-.028+.034*cos(a)),(.0022,.001,.007),'fog',0,(0,a,0)) for a in np.linspace(-2.2,2.2,9)]
    s.box((0,dash-.085,zd-.12),(.17,.012,.09),'svart',.006); s.box((0,dash-.08,zd-.235),(.17,.012,.05),'alu',.004)
    s.ror([P(x,f+.12+.165,0+z+.44),P(x,dash+.1,zd-.16)],.024,'svart')
    if mitt: s.box((0,f+.18,z-.02),(.17,.95,.16),'inred',.03); s.ror([P(0,f+.32,z+.05),P(0,f+.30,z+.20)],.008,'alu'); s.lathe([(0,.05),(.02,.042),(.024,.02),(.014,0)],'svart',(0,f+.297,z+.19),axis='z',seg=16); s.ror([P(.05,f+.02,z+.06),P(.05,f+.17,z+.11)],.011,'svart')
    if bak:
        for q in(1,-1): stol(s,q*.33,f-.86,z+.03,False,tyg,.52,.30)
    if bur:
        a,b,c,d=bur; # främre båge f,z ; huvudbåge f,z
        for q in(1,-1): s.ror([P(q*.62,a[0],.30),P(q*.60,a[0]-.02,zd+.02),P(q*.52,b[0],b[1]-.03),P(q*.50,c[0],c[1]-.03),P(q*.60,c[0],zd),P(q*.62,c[0],.28)],.019,'alu'); s.ror([P(q*.50,c[0],c[1]-.05),P(q*.50,d[0],d[1])],.019,'alu'); s.ror([P(q*.61,a[0]-.05,.40),P(q*.61,c[0]+.02,.66)],.017,'alu')
        s.ror([P(-.50,c[0],c[1]-.03),P(.50,c[0],c[1]-.03)],.019,'alu'); s.ror([P(-.52,b[0],b[1]-.03),P(.52,b[0],b[1]-.03)],.019,'alu'); s.ror([P(-.5,c[0]-.01,c[1]-.06),P(.6,c[0]-.01,.42)],.017,'alu')
    g=s.c['hytt']; s.box((0,g['b']+.10,g['z']-.10),(.19,.02,.05),'svart',.01)
def spegel(s,f,z,x,mat='kaross',w=.17,h=.10,fot=.07,rund=False,krom=False):
    if rund:
        s.lathe([(0,-.05),(.035,-.045),(.052,-.02),(.055,.0),(.050,.003)],'krom',(x+fot+.055,f,z),axis='f',sp=True,seg=28); s.lathe([(0,-.001),(.050,-.001)],'reflektor',(x+fot+.055,f,z),axis='f',sp=True,seg=28)
        for q in(1,-1): s.ror([P(q*(x-.02),f+.03,z-.07),P(q*(x+fot*.8),f+.015,z-.01)],.006,'krom')
        return
    for q in(1,-1):
        vs=[];fs=[];n=9;k=20
        for i in range(n):
            t=i/(n-1); sc=(1-t**2.6)**.5 if t<1 else 0; sc=max(sc,.03); 
            for j in range(k): a=2*pi*j/k; ca,sa=cos(a),sin(a); u=abs(ca)**.5*np.sign(ca); v=abs(sa)**.5*np.sign(sa); vs.append(P(q*(x+fot+w/2+u*w/2*(.55+.45*sc)-t*.02),f+t*.115,z+v*h/2*(.35+.65*sc)))
        for i in range(n-1):
            for j in range(k): fs.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
        fs.append(tuple((n-1)*k+j for j in range(k))); fs.append(tuple(range(k))); fixn(mobj('spegel',vs,fs,mat))
        vs=[P(q*(x+fot+w/2+abs(cos(a))**.5*np.sign(cos(a))*w*.44),f-.0025,z+abs(sin(a))**.5*np.sign(sin(a))*h*.42) for a in np.linspace(0,2*pi,24,endpoint=False)]; o=mobj('sg',vs,[tuple(range(24))],'reflektor'); o.data.polygons[0].normal.y<0 and o.data.flip_normals()
        s.ror([P(q*(x-.03),f+.05,z-.035),P(q*(x+fot+.02),f+.05,z-.02)],.022,'svart',platt=.6)
def torkare(s,A,lang=.5,mat='svart'):
    for (x0,x1,z0,z1) in A:
        g=s.c['hytt']; h=[]
        for t in np.linspace(0,1,9): p=s.kast((x0+(x1-x0)*t,z0+(z1-z0)*t),'fram',s.gt); h.append(p[0]+p[1]*.012)
        s.ror(h,.0055,mat); p,n=s.kast((x0,z0),'fram',s.gt); s.ror([p+n*.004,h[4]+n*.012],.007,mat)
def avgas(s,p,r=.028,L=.16,sp=False,mat='krom',skal=None): 
    s.lathe([(r*.86,.0+L*.6),(r*.86,.002),(r*.93,-.001),(r,.004),(r,L)],mat,p,axis='f',sp=sp,seg=28,skal=skal); s.lathe([(0,.05),(r*.87,.05)],'fog',p,axis='f',sp=sp,seg=20,skal=skal)
def lykta(s,poly,typ,djup=.06,bowl=None,lins='lins',ram=.004,mat='reflektor',bg='svart',kant='gummi'): # urtag + reflektor + glas i jämnhöjd
    s.urtag(poly,typ,djup,mat if bg is None else bg)
    s.lapp(poly,typ,lins,lyft=.002,kant=.004,bt=s.bt,inne=-.01)
    if kant: s.rorlist(poly,typ,ram,kant,bt=s.bt,d=.025)
    d=typ.replace('2','')
    for (a,z,r) in bowl or []:
        for q in([1,-1] if typ[-1]=='2' else [1]):
            p=s.kast((a*q,z),d,s.bt)[0]; f=-p.y; sg=1 if d=='fram' else -1; prof=[(.0,-.040),(r*.35,-.038),(r*.7,-.026),(r*.94,-.006),(r,.0),(r*1.03,-.002)]
            s.lathe([(b,h*sg) for b,h in prof],'reflektor',(a*q,f-.014*sg,z),axis='f',seg=32); s.lathe([(0,.022*sg),(r*.20,.018*sg),(r*.24,-.006*sg)],'lins',(a*q,f-.046*sg,z),axis='f',seg=16)
def exportera(s,namn,meta,mapp='/home/claude/modell/bil/ut/'):
    pass
