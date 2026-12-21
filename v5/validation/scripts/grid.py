from plates import *
import numpy as np
np.set_printoptions(precision=4,suppress=True,linewidth=150)
r=analyse('../../stl/v5_hex_plate_3p25.stl',4.7501); C=r['C']
ys=np.unique(np.round(C[:,1],3)); print('rows',len(ys),ys, 'dy',np.unique(np.round(np.diff(ys),4)))
print('holes',len(C))
for y in ys:
    x=np.sort(C[np.abs(C[:,1]-y)<1e-3,0])
    print('y=%.3f n=%d x0=%.4f x1=%.4f dx=%s centre=%.4f'%(y,len(x),x[0],x[-1],np.unique(np.round(np.diff(x),4)),(x[0]+x[-1])/2))
print('ycentre',(ys[0]+ys[-1])/2)
# ideal triangular lattice error
nnD=np.linalg.norm(C[:,None]-C[None],axis=2); np.fill_diagonal(nnD,99)
print('neighbours at 5.000+-0.001 per hole: ',np.bincount((np.abs(nnD-5)<1e-3).sum(1)))
# facet count: angles of loop vertices at max radius
o=r['outer']; print('outer bbox',o.min(0),o.max(0))
# corner radius: points near corner (0,0)
c0=o[(o[:,0]<4.01)&(o[:,1]<4.01)]; cc,rr=fitcircle(c0[(c0[:,0]<3.99)&(c0[:,1]<3.99)]); print('corner fit',cc,rr)
