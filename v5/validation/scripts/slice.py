import numpy as np
from mesh import load, weld
def slice_loops(V,z):
    """Return list of closed loops (Nx2 arrays) from plane z. Assumes no vertex lies exactly on z."""
    zs=V[:,:,2]; above=zs>z
    c=above.sum(1); m=(c==1)|(c==2)
    T=V[m]; ab=above[m]
    segs=[]
    for tri,a in zip(T,ab):
        pts=[]
        for i in range(3):
            p,q=tri[i],tri[(i+1)%3]
            if a[i]!=a[(i+1)%3]:
                t=(z-p[2])/(q[2]-p[2]); pts.append(p[:2]+t*(q[:2]-p[:2]))
        # orient by the outward normal so loops run CCW round solid (independent of vertex order)
        n=np.cross(tri[1]-tri[0],tri[2]-tri[0])
        d=pts[1]-pts[0]
        if d[0]*(-n[1])+d[1]*n[0]<0: pts=[pts[1],pts[0]]
        segs.append(pts)
    S=np.array(segs)  # n,2,2
    key=lambda p:(round(p[0]*1e6),round(p[1]*1e6))
    nxt={}
    for i,(p,q) in enumerate(S):
        nxt.setdefault(key(p),[]).append(i)
    used=np.zeros(len(S),bool); loops=[]
    for i in range(len(S)):
        if used[i]: continue
        loop=[];j=i
        while not used[j]:
            used[j]=True; loop.append(S[j][0])
            cand=[k for k in nxt.get(key(S[j][1]),[]) if not used[k]]
            if not cand: break
            j=cand[0]
        loops.append(np.array(loop))
    return loops
def area(P):
    x,y=P[:,0],P[:,1]; return 0.5*np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y)
def fitcircle(P):
    A=np.c_[2*P,np.ones(len(P))]; b=(P**2).sum(1)
    s=np.linalg.lstsq(A,b,rcond=None)[0]; c=s[:2]; r=np.sqrt(s[2]+c@c); return c,r
def seg_dist(P,Q):
    """min distance from points P (n,2) to closed polyline Q edges"""
    a=Q; b=np.roll(Q,-1,0); ab=b-a; L=(ab**2).sum(1); L[L==0]=1e-30
    best=np.full(len(P),np.inf)
    for i in range(0,len(P),256):
        p=P[i:i+256,None,:]
        t=np.clip(((p-a)*ab).sum(2)/L,0,1)
        d=np.linalg.norm(p-(a+t[...,None]*ab),axis=2).min(1)
        best[i:i+256]=d
    return best
def flat_r(P,c):
    """inscribed radius: min distance from centre to polygon edges"""
    return seg_dist(c[None],P)[0]
