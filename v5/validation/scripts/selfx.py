# Exhaustive (grid-culled) edge-vs-triangle intersection test. Every unique edge is tested
# against every triangle whose AABB overlaps the edge's AABB (cells of size CELL), skipping
# triangles sharing a vertex with the edge. Catches all non-coplanar triangle-triangle crossings.
import numpy as np, sys
from mesh import load, weld
def run(path,cell=1.0,eps=1e-9):
    N,V=load(path); verts,F=weld(V)
    E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=1),axis=0)
    T=verts[F]; tmin=T.min(1)-1e-6; tmax=T.max(1)+1e-6
    A=verts[E[:,0]]; B=verts[E[:,1]]; emin=np.minimum(A,B)-1e-6; emax=np.maximum(A,B)+1e-6
    o=verts.min(0)
    def cells(mn,mx):
        lo=np.floor((mn-o)/cell).astype(int); hi=np.floor((mx-o)/cell).astype(int)
        return lo,hi
    # bucket triangles
    lo,hi=cells(tmin,tmax); dims=hi.max(0)+2
    from collections import defaultdict
    buck=defaultdict(list)
    for t in range(len(F)):
        for i in range(lo[t,0],hi[t,0]+1):
            for j in range(lo[t,1],hi[t,1]+1):
                for k in range(lo[t,2],hi[t,2]+1):
                    buck[(i,j,k)].append(t)
    elo,ehi=cells(emin,emax)
    pe=[];pt=[]
    for e in range(len(E)):
        s=set()
        for i in range(elo[e,0],ehi[e,0]+1):
            for j in range(elo[e,1],ehi[e,1]+1):
                for k in range(elo[e,2],ehi[e,2]+1):
                    s.update(buck.get((i,j,k),()))
        if s:
            s=np.fromiter(s,int); pe.append(np.full(len(s),e)); pt.append(s)
    pe=np.concatenate(pe); pt=np.concatenate(pt)
    # AABB filter + no shared vertex
    m=(emin[pe]<=tmax[pt]).all(1)&(emax[pe]>=tmin[pt]).all(1)
    fv=F[pt]; ev=E[pe]
    share=(fv==ev[:,[0]]).any(1)|(fv==ev[:,[1]]).any(1)
    pe=pe[m&~share]; pt=pt[m&~share]
    n=len(pe)
    # segment-triangle (Moller-Trumbore), strict interior on both
    a=A[pe]; d=B[pe]-a; t0=T[pt,0]; e1=T[pt,1]-t0; e2=T[pt,2]-t0
    pv=np.cross(d,e2); det=np.einsum('ij,ij->i',e1,pv)
    ok=np.abs(det)>1e-12
    inv=np.where(ok,1/np.where(ok,det,1),0)
    tv=a-t0; u=np.einsum('ij,ij->i',tv,pv)*inv
    q=np.cross(tv,e1); v=np.einsum('ij,ij->i',d,q)*inv; s=np.einsum('ij,ij->i',e2,q)*inv
    tol=1e-7
    hit=ok&(u>tol)&(v>tol)&(u+v<1-tol)&(s>tol)&(s<1-tol)
    # coplanar near-overlap (parallel & coplanar) count as a warning
    nrm=np.cross(e1,e2); nrm/=np.linalg.norm(nrm,axis=1)[:,None]
    dist0=np.abs(np.einsum('ij,ij->i',a-t0,nrm)); dist1=np.abs(np.einsum('ij,ij->i',B[pe]-t0,nrm))
    cop=(~ok)&(dist0<1e-6)&(dist1<1e-6)
    # coplanar overlap: sample points of the edge strictly inside the triangle (barycentric)
    ci=np.where(cop)[0]; covl=0
    for tt in (0.1,0.3,0.5,0.7,0.9):
        P=a[ci]+tt*d[ci]-t0[ci]
        E1=e1[ci];E2=e2[ci]
        d00=np.einsum('ij,ij->i',E1,E1);d01=np.einsum('ij,ij->i',E1,E2);d11=np.einsum('ij,ij->i',E2,E2)
        d20=np.einsum('ij,ij->i',P,E1);d21=np.einsum('ij,ij->i',P,E2)
        den=d00*d11-d01*d01
        bv=(d11*d20-d01*d21)/den; bw=(d00*d21-d01*d20)/den
        covl+=int(((bv>1e-6)&(bw>1e-6)&(bv+bw<1-1e-6)).sum())
    return n,int(hit.sum()),int(cop.sum()),covl,len(E)
if __name__=='__main__':
    for f in sys.argv[1:]:
        print(f.split('/')[-1],'pairs tested %d, crossings %d, coplanar pairs %d, coplanar overlaps %d, edges %d'%run(f))
