import numpy as np, json, re, math, sys
OUT="orbit"
SIL=np.array(json.load(open(f"{OUT}/build/star_silhouette.json")))
P=json.load(open(f"{OUT}/build/paths.json"))

# ---- big star: ray-cast silhouette, repair ribbon junction, keep tips ----
CEN=np.array([400.0,411.0])
rx=SIL[:,0]-CEN[0]; ry=SIL[:,1]-CEN[1]
rr=np.hypot(rx,ry); th=np.arctan2(ry,rx); deg=np.degrees(th)
n=len(rr); r3=rr.copy()
window=(deg>-82)&(deg<-28)
idx=np.nonzero(window)[0]; i0,i1=idx[0],idx[-1]
x0,x1=deg[i0],deg[i1]; h=x1-x0
m0=(rr[i0+2]-rr[i0-2])/(deg[i0+2]-deg[i0-2]); m1=(rr[i1+2]-rr[i1-2])/(deg[i1+2]-deg[i1-2])
tt=(deg[i0:i1+1]-x0)/h
h00=2*tt**3-3*tt**2+1; h10=tt**3-2*tt**2+tt; h01=-2*tt**3+3*tt**2; h11=tt**3-tt**2
r3[i0:i1+1]=h00*rr[i0]+h10*h*m0+h01*rr[i1]+h11*h*m1
k=np.array([1,2,3,2,1],float); k/=k.sum()
pad=np.r_[r3[-2:],r3,r3[:2]]; r3=np.convolve(pad,k,"same")[2:-2]; r3[~window]=rr[~window]
SILs=np.stack([CEN[0]+r3*np.cos(th),CEN[1]+r3*np.sin(th)],1)[::2]

def catmull(points, closed=True):
    p0=points; N=len(p0); out=["M%.2f %.2f"%tuple(p0[0])]
    for i in range(N if closed else N-1):
        pm=p0[(i-1)%N]; a0=p0[i]; p1=p0[(i+1)%N]; p2=p0[(i+2)%N]
        c1=a0+(p1-pm)/6.0; c2=p1-(p2-a0)/6.0
        out.append("C%.2f %.2f %.2f %.2f %.2f %.2f"%(c1[0],c1[1],c2[0],c2[1],p1[0],p1[1]))
    return "".join(out)+("Z" if closed else "")
star_path=catmull(SILs)

# ---- orbit ----
CX,CY,A_,B_,ANG = 400.0,411.0,468.0,344.0,math.radians(-36.0)
BEAD=0.76
C=np.array([CX,CY])
u=np.array([math.cos(ANG),math.sin(ANG)]); v=np.array([-u[1],u[0]])
def pt(t): return C+np.outer(np.cos(t),u*A_)+np.outer(np.sin(t),v*B_)

d=P["star"]["d"][0]
nums=[float(x) for x in re.findall(r"-?\d+(?:\.\d+)?",d)]
SP=np.array(nums).reshape(-1,2); SC=np.array([579.3,645.5])
bead_path=catmull((SP-SC)*BEAD)

T=6.0; K=72
t0=math.radians(74)
ts_dense=np.linspace(0,2*np.pi,20000,endpoint=False)
Pts=pt(ts_dense)
lens=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Pts,axis=0),axis=1))]
frac=lens[:-1]/lens[-1]
def tang_angle(f):
    i=int(np.searchsorted(frac,f%1.0)); tt_=ts_dense[i%len(ts_dense)]
    tg=-np.sin(tt_)*u*A_+np.cos(tt_)*v*B_
    return math.degrees(math.atan2(tg[1],tg[0]))
raw=[]
for kk in range(K):
    a=tang_angle(kk/K)
    while raw and a-raw[-1]>180: a-=360
    while raw and a-raw[-1]<-180: a+=360
    raw.append(a)
angles=[6.0*math.sin(math.radians(a-raw[0])) for a in raw]
scales=[1+0.03*math.sin(2*math.pi*kk/K) for kk in range(K)]
keytimes=" ".join("%.5f"%(kk/K) for kk in range(K+1))
vals_rot=" ".join("%.2f"%a for a in angles+[angles[0]])
vals_scl=" ".join("%.4f"%s for s in scales+[scales[0]])

# ---- framing ----
edge=BEAD*113+8
allpts=np.vstack([SILs, pt(ts_dense)])
x0,x1=allpts[:,0].min()-edge, allpts[:,0].max()+edge
y0,y1=allpts[:,1].min()-edge, allpts[:,1].max()+edge
side=max(x1-x0,y1-y0)*1.03
cx,cy=(x0+x1)/2,(y0+y1)/2
vb=(cx-side/2,cy-side/2,side,side)

ts=t0+np.linspace(0,2*np.pi,240,endpoint=False)
orbit_d=catmull(pt(ts))
RING_W=26

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.1f} {vb[1]:.1f} {vb[2]:.1f} {vb[3]:.1f}" width="1080" height="1080" role="img" aria-label="星轨 — 小星绕大星运行的无限循环动画">
  <title>星轨 · Orbit</title>
  <g id="mark" fill="none" stroke="currentColor" stroke-width="{RING_W}">
    <path id="orbit-ring" d="{orbit_d}" stroke-linecap="round"/>
    <path id="big-star" d="{star_path}" fill="currentColor" stroke="none"/>
    <g id="bead" stroke="none" fill="currentColor">
      <animateMotion dur="{T}s" repeatCount="indefinite" rotate="0" path="{orbit_d}"/>
      <g>
        <animateTransform attributeName="transform" type="rotate" dur="{T}s" repeatCount="indefinite" values="{vals_rot}" keyTimes="{keytimes}" calcMode="linear"/>
        <g>
          <animateTransform attributeName="transform" type="scale" dur="{T}s" repeatCount="indefinite" values="{vals_scl}" keyTimes="{keytimes}" calcMode="linear"/>
          <path d="{bead_path}"/>
        </g>
      </g>
    </g>
  </g>
</svg>
'''
open(f"{OUT}/logo-orbit.svg","w").write(svg)
json.dump({"vb":vb},open(f"{OUT}/build/frame.json","w"))
print("wrote",len(svg),"bytes; viewBox",[round(x,1) for x in vb])
