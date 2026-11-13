import numpy as np, json, math
from PIL import Image
SRC=".tools/work/src.webp"; OUT="orbit/build"
a=np.array(Image.open(SRC).convert("L")); m=a<128; H,W=m.shape
C=np.array([400.0,411.0])   # big star centre
N=1440
th=np.linspace(0,2*np.pi,N,endpoint=False)
rr=np.zeros(N)
rad=np.arange(0,340,0.5)
ct,st=np.cos(th),np.sin(th)
for i in range(N):
    x=C[0]+rad*ct[i]; y=C[1]+rad*st[i]
    xi=np.clip(np.round(x).astype(int),0,W-1); yi=np.clip(np.round(y).astype(int),0,H-1)
    blk=m[yi,xi]
    if not blk[0]:
        # find first black run start
        idx=np.nonzero(blk)[0]
        if idx.size==0: rr[i]=0; continue
        j=idx[0]
    else:
        j=0
    # last black of that run
    k=j
    while k+1<len(rad) and blk[k+1]: k+=1
    rr[i]=rad[k]+0.5
# light circular smoothing (keep cusps)
kern=np.array([1,2,3,2,1],float); kern/=kern.sum()
rs=np.convolve(np.r_[rr[-2:],rr,rr[:2]], kern, "same")[2:-2]
pts=np.stack([C[0]+rs*ct, C[1]+rs*st],1)
print("r range", rs.min().round(1), rs.max().round(1), "at angles", np.degrees(th[rs.argmax()]).round(0))
json.dump(pts.tolist(), open(f"{OUT}/star_silhouette.json","w"))
# check render
from PIL import ImageDraw
img=Image.open(SRC).convert("RGB"); d=ImageDraw.Draw(img,"RGBA")
d.line([tuple(p) for p in pts]+[tuple(pts[0])], fill=(255,0,0,255), width=2)
img.save(f"{OUT}/check_sil.png")
print("saved")
