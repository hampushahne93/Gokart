# Egna yttexturer: asfalt med stenkorn och gräsmatta med strån, sömlösa
import numpy as np, cv2
from scipy.spatial import cKDTree
rng=np.random.default_rng(4); N=1024
def vor(n,lo,hi):
    p=rng.uniform(0,N,(n,2)); q=np.vstack([p+[a*N,b*N] for a in(-1,0,1) for b in(-1,0,1)]); q=q; t=cKDTree(q); Y,X=np.mgrid[0:N,0:N]; d,i=t.query(np.c_[X.ravel()+.5,Y.ravel()+.5],k=2); return d[:,0].reshape(N,N),d[:,1].reshape(N,N),(i[:,0]%n).reshape(N,N)
d1,d2,i=vor(26000,0,0); val=np.clip(rng.normal(.50,.17,26000),.16,1.0); kant=np.clip((d2-d1)/1.7,0,1); c=val[i]*(.38+.62*kant); h=kant*(.6+.4*val[i])
e1,e2,k=vor(1500,0,0); stor=np.clip(rng.normal(.58,.2,1500),.2,1); m=np.clip(((e2-e1)-14)/3,0,1)*(rng.random(1500)[k]<.30)*np.clip((9-e1)/2,0,1); c=c*(1-m)+stor[k]*m; h=np.maximum(h,m*1.1)
wr=lambda a,s:cv2.GaussianBlur(np.tile(a.astype(np.float32),(3,3)),(0,0),s)[N:2*N,N:2*N]
c=wr(c,.6); c*=1+.12*(wr(rng.random((N,N)),30)-.5)*30; c=c/c.mean()*.42
cv2.imwrite('public/assets/asf_C.webp',(np.clip(c,0,1)*255).astype(np.uint8)[...,None].repeat(3,2),[cv2.IMWRITE_WEBP_QUALITY,88])
h=wr(h,1.0); gx=(np.roll(h,-1,1)-np.roll(h,1,1))*1.6; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*1.6; l=np.sqrt(gx**2+gy**2+1); n=np.stack([1/l,gy/l,-gx/l],-1); cv2.imwrite('public/assets/asf_N.webp',((n*.5+.5)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
S=2; g=np.zeros((N*S,N*S,3),np.uint8); g[:]=(12,24,20); M=N*S
for lager in range(5):
    for _ in range(15000):
        x,y=rng.uniform(0,M,2); a=rng.uniform(0,6.28); L=rng.uniform(26,64); b=rng.uniform(-.7,.7); t=(lager+rng.random())/5; col=np.array([18+26*t,52+92*t,34+66*t])*rng.uniform(.8,1.2); 
        if rng.random()<.07: col=np.array([70,140,150])*rng.uniform(.6,1.05)*(.5+.5*t)
        P=[]; 
        for q in range(5): P.append([x+np.cos(a+b*q/4)*L*q/4,y+np.sin(a+b*q/4)*L*q/4])
        P=np.array(P)
        for ox in(-M,0,M):
            for oy in(-M,0,M):
                R=P+[ox,oy]
                if R[:,0].max()<0 or R[:,0].min()>M or R[:,1].max()<0 or R[:,1].min()>M: continue
                cv2.polylines(g,[(R*8).astype(np.int32)],0,tuple(int(v) for v in np.clip(col,0,255)),int(rng.integers(2,5)),cv2.LINE_AA,3)
g=cv2.resize(g,(N,N),interpolation=cv2.INTER_AREA); cv2.imwrite('public/assets/gras2.webp',g,[cv2.IMWRITE_WEBP_QUALITY,86]); f=(g[...,::-1]/255.)**2.2; print('gräs medel',f.mean((0,1)),'asfalt',(c**2.2).mean())
