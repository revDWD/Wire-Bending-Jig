from slice import *
import numpy as np, sys
np.set_printoptions(precision=4,suppress=True,linewidth=160)
def lines(P,tol=1e-4,minlen=0.5):
    """merge consecutive collinear edges; return list of (start,end,length,angle)"""
    n=len(P); d=np.roll(P,-1,0)-P; L=np.linalg.norm(d,axis=1); keep=L>1e-9
    P=P[keep]; d=d[keep]; L=L[keep]; a=np.arctan2(d[:,1],d[:,0])
    # rotate so we start at a direction change
    da=np.abs((np.diff(np.r_[a,a[0]])+np.pi)%(2*np.pi)-np.pi)
    s=np.argmax(da)+1; P=np.roll(P,-s,0);d=np.roll(d,-s,0);L=np.roll(L,-s);a=np.roll(a,-s)
    out=[];i=0
    while i<len(P):
        j=i; 
        while j+1<len(P) and abs((a[j+1]-a[i]+np.pi)%(2*np.pi)-np.pi)<tol: j+=1
        ln=L[i:j+1].sum()
        if ln>=minlen: out.append((P[i],P[(j+1)%len(P)],ln,np.degrees(a[i])))
        i=j+1
    return out
def group(loops):
    ar=[area(l) for l in loops]; outs=[l for l,a in zip(loops,ar) if a>0]; holes=[l for l,a in zip(loops,ar) if a<0]
    parts=[]
    for o in outs:
        mn,mx=o.min(0),o.max(0)
        hs=[h for h in holes if (h.mean(0)>mn).all() and (h.mean(0)<mx).all()]
        parts.append((o,hs))
    return parts
def inside(pt,P):
    x,y=pt; c=False; n=len(P)
    for i in range(n):
        x1,y1=P[i];x2,y2=P[(i+1)%n]
        if (y1>y)!=(y2>y) and x<x1+(y-y1)*(x2-x1)/(y2-y1): c=not c
    return c
def min_width(o,step=0.02,r=0.6):
    """Opening test: rasterise outline, find interior pixels not covered by any disc of radius r fully inside.
    Returns area (mm^2) of the region narrower than 2r, and its bounding points."""
    mn=o.min(0)-0.1; mx=o.max(0)+0.1
    xs=np.arange(mn[0],mx[0],step); ys=np.arange(mn[1],mx[1],step)
    X,Y=np.meshgrid(xs,ys); pts=np.c_[X.ravel(),Y.ravel()]
    # inside test vectorised
    a=o;b=np.roll(o,-1,0); ins=np.zeros(len(pts),bool)
    for (x1,y1),(x2,y2) in zip(a,b):
        m=((y1>pts[:,1])!=(y2>pts[:,1]))
        xi=x1+(pts[:,1]-y1)*(x2-x1)/np.where(y2==y1,1e-30,y2-y1)
        ins^=m&(pts[:,0]<xi)
    dist=np.zeros(len(pts)); dist[ins]=seg_dist(pts[ins],o)
    centres=pts[ins&(dist>=r)]
    # covered = inside points within r of some valid centre
    ip=pts[ins]; cov=np.zeros(len(ip),bool)
    # grid hash centres
    from collections import defaultdict
    h=defaultdict(list); cs=r
    for k,c in enumerate(centres): h[(int(c[0]//cs),int(c[1]//cs))].append(k)
    for k,p in enumerate(ip):
        gx,gy=int(p[0]//cs),int(p[1]//cs); best=False
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                ids=h.get((gx+dx,gy+dy))
                if ids and (np.linalg.norm(centres[ids]-p,axis=1)<=r+1.5*step).any(): best=True;break
            if best: break
        cov[k]=best
    return ip[~cov], step*step
