import numpy as np, sys
from mesh import load
from slice import *
def analyse(path,z):
    N,V=load(path); loops=slice_loops(V,z)
    ar=np.array([area(l) for l in loops]); oi=np.argmax(np.abs(ar))
    outer=loops[oi]; holes=[l for i,l in enumerate(loops) if i!=oi]
    res=dict(nloops=len(loops),outer_area=ar[oi],outer_bbox=(outer.min(0),outer.max(0)),hole_signs=set(np.sign(ar[np.arange(len(loops))!=oi]).tolist()))
    C=[];R=[];FR=[];VR=[];NV=[]
    for h in holes:
        c,r=fitcircle(h); C.append(c);R.append(r);FR.append(flat_r(h,c));VR.append(np.linalg.norm(h-c,axis=1).max());NV.append(len(h))
    C=np.array(C);R=np.array(R);FR=np.array(FR);VR=np.array(VR)
    res.update(C=C,R=R,FR=FR,VR=VR,NV=np.array(NV))
    # hole to edge wall
    res['edge_wall']=np.array([seg_dist(h,outer).min() for h in holes])
    # hole-hole wall (exact polygon distance for near neighbours)
    D=np.linalg.norm(C[:,None]-C[None],axis=2); np.fill_diagonal(D,np.inf)
    hh=np.full(len(holes),np.inf); nn=D.min(1)
    for i in range(len(holes)):
        for j in np.where(D[i]<D[i].min()+0.5)[0]:
            hh[i]=min(hh[i],seg_dist(holes[i],holes[j]).min())
    res['hh_wall']=hh; res['nn']=nn; res['outer']=outer
    return res
