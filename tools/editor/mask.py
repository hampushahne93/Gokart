# Målar banans underlag: asfalt, grus, skogsbotten, torrt och högt gräs
import json,sys,numpy as np,cv2
from scipy.ndimage import distance_transform_edt as edt
d=json.load(open(sys.argv[1])); x0,y0,W,H=d['ext']; z0=-(y0+H); s=min(3.,2048/max(W,H)); w,h=round(W*s),round(H*s); S=4; f=lambda p:[int(round((p[0]-x0)*s*S)),int(round((p[1]-z0)*s*S))]
rng=np.random.default_rng(3); brus=lambda c:cv2.resize(rng.random((max(2,int(h/s/c)),max(2,int(w/s/c)))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
P=d['P']; n=len(P); T=[]
for i in range(n): a,b=P[i-1],P[(i+1)%n]; l=np.hypot(b[0]-a[0],b[1]-a[1]); T.append(((b[0]-a[0])/l,(b[1]-a[1])/l))
def vag(e):
    m=np.zeros((h*S,w*S),np.uint8)
    for i in range(n):
        j=(i+1)%n; q=[]
        for k,t in ((i,1),(j,1),(j,-1),(i,-1)): r=t*(P[k][2]/2+e); q.append(f((P[k][0]+T[k][1]*r,P[k][1]-T[k][0]*r)))
        cv2.fillConvexPoly(m,cv2.convexHull(np.array(q)),255)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
bana=vag(.15); asf=bana.copy(); plan=np.zeros((h*S,w*S),np.uint8)
for u in d['hus']: q=np.array([f(p) for p in u]); cv2.fillConvexPoly(plan,cv2.convexHull(q),255); cv2.polylines(plan,[q],True,255,int(6*s*S))
plan=cv2.resize(plan,(w,h),interpolation=cv2.INTER_AREA); utom=edt(bana<128)/s; plan[utom<2.5]=0; asf=np.maximum(asf,plan)
gr=np.zeros((h*S,w*S),np.uint8)
for g in d['grus']: cv2.circle(gr,f(g),int(g[2]*s*S),255,-1)
gr=cv2.resize(gr,(w,h),interpolation=cv2.INTER_AREA); gr=cv2.GaussianBlur(gr,(0,0),1.2); gr[utom<1.3]=0; gr=np.minimum(gr,255-asf)
sk=np.zeros((h,w),np.float32)
for t in d['trad']: cv2.circle(sk,(int((t[0]-x0)*s),int((t[1]-z0)*s)),int(4.5*s),1.,-1)
sk=cv2.GaussianBlur(sk,(0,0),2.2*s); sk=np.clip(sk*1.1,0,1)*(1-asf/255)
torr=np.clip(.16+.45*np.exp(-utom/2.5)+.30*(brus(22)-.45)+.18*(brus(7)-.5),0,1); vild=np.clip((utom-13)/38,0,1)*np.clip(.62+.7*brus(30),0,1); vild=np.maximum(vild,sk*.6)
cv2.imwrite(f"public/bana/{d['id']}1.webp",np.dstack([np.zeros_like(asf),gr,asf]),[cv2.IMWRITE_WEBP_QUALITY,92]); cv2.imwrite(f"public/bana/{d['id']}2.webp",(np.dstack([vild,torr,sk])*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88]); print('mask',w,h)
