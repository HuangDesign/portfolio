import numpy as np, json
from PIL import Image
import potrace

SRC=".tools/work/src.webp"; OUT="orbit/build"
a=np.array(Image.open(SRC).convert("L")); m=a<128; H,W=m.shape
rows=[bytes(r) for r in m.astype(np.uint8)]
def fill(sx,sy):
    seen=bytearray(H*W); out=np.zeros((H,W),bool); st=[(sy,sx)]; seen[sy*W+sx]=1
    while st:
        y,x=st.pop(); out[y,x]=True
        if x+1<W and rows[y][x+1] and not seen[y*W+x+1]: seen[y*W+x+1]=1; st.append((y,x+1))
        if x>0 and rows[y][x-1] and not seen[y*W+x-1]: seen[y*W+x-1]=1; st.append((y,x-1))
        if y+1<H and rows[y+1][x] and not seen[(y+1)*W+x]: seen[(y+1)*W+x]=1; st.append((y+1,x))
        if y>0 and rows[y-1][x] and not seen[(y-1)*W+x]: seen[(y-1)*W+x]=1; st.append((y-1,x))
    return out

def f(v): return ("%.2f"%v).rstrip("0").rstrip(".")
def curve_d(curve):
    p0=curve.start_point
    d=f"M{f(p0.x)} {f(p0.y)}"
    for seg in curve:
        if seg.is_corner:
            p=seg.c; e=seg.end_point
            d+=f"L{f(p.x)} {f(p.y)}L{f(e.x)} {f(e.y)}"
        else:
            c1,c2,e=seg.c1,seg.c2,seg.end_point
            d+=f"C{f(c1.x)} {f(c1.y)} {f(c2.x)} {f(c2.y)} {f(e.x)} {f(e.y)}"
    return d+"Z"

masks={"big":fill(476,418),"low":fill(150,650),"star":fill(579,645)}
out={}
for name,mk in masks.items():
    path=potrace.Bitmap(~mk).trace(turdsize=2, alphamax=1.0, opttolerance=0.2)
    curves=[c for c in path]
    ds=[curve_d(c) for c in curves]
    print(name,"curves",len(curves),[ (round(c.start_point.x),round(c.start_point.y)) for c in curves])
    out[name]={"d":ds}
    # bbox
    xs=[];ys=[]
    for c in curves:
        for seg in c:
            pts=[seg.c,seg.end_point] if seg.is_corner else [seg.c1,seg.c2,seg.end_point]
            for p in pts: xs.append(p.x); ys.append(p.y)
    print("   bbox", round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1))
json.dump(out, open(f"{OUT}/paths.json","w"))
