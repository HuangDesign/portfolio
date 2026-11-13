import numpy as np, json
from PIL import Image
SRC=".tools/work/src.webp"; OUT="orbit/build"
a=np.array(Image.open(SRC).convert("L")); m=a<128; H,W=m.shape
E=json.load(open(f"{OUT}/ellipse.json"))
c=np.array(E["center"]); A=E["a"]; B=E["b"]; ang=E["angle"]
u=np.array([np.cos(ang),np.sin(ang)]); v=np.array([-u[1],u[0]])
N=1440
t=np.linspace(0,2*np.pi,N,endpoint=False)
P=c+np.outer(np.cos(t),u*A)+np.outer(np.sin(t),v*B)
dP=c+np.outer(-np.sin(t),u*A)+np.outer(np.cos(t),v*B)  # derivative wrt t
# normal to curve
tang=dP/np.linalg.norm(dP,axis=1,keepdims=True)
nrm=np.stack([-tang[:,1],tang[:,0]],1)
s=np.linspace(-40,40,321)
X=np.clip(np.round(P[:,None,0]+s[None,:]*nrm[:,None,0]).astype(int),0,W-1)
Y=np.clip(np.round(P[:,None,1]+s[None,:]*nrm[:,None,1]).astype(int),0,H-1)
blk=m[Y,X]
w=np.full(N,np.nan)
for i in range(N):
    row=blk[i]
    if not row[160]:  # center not black -> ellipse is off ribbon here
        continue
    lo=160; hi=160
    while lo>0 and row[lo-1]: lo-=1
    while hi<320 and row[hi+1]: hi+=1
    w[i]=s[hi]-s[lo]
ok=~np.isnan(w)
print("measured", ok.sum(), "of", N, "w pct", np.nanpercentile(w[ok],[5,50,95]).round(1))
# reject big (star) runs
good = ok & (w<50)
print("good", good.sum())
def fit(th,y,K):
    M=[np.ones_like(th)]
    for k in range(1,K+1): M+=[np.cos(k*th),np.sin(k*th)]
    M=np.stack(M,1); co,*_=np.linalg.lstsq(M,y,rcond=None); return co
def ev(co,th,K):
    o=np.full_like(th,co[0],float)
    for k in range(1,K+1): o+=co[2*k-1]*np.cos(k*th)+co[2*k]*np.sin(k*th)
    return o
K=3; co=fit(t[good],w[good],K); ws=ev(co,t,K)
print("width range",ws.min().round(1),ws.max().round(1))
for deg in range(0,360,30):
    i=int(deg/360*N); print(deg, "w=%.1f"%ws[i], "meas=%.1f"%w[i] if ok[i] else "meas=NA")
json.dump({"coef":co.tolist(),"K":K},open(f"{OUT}/width.json","w"))
