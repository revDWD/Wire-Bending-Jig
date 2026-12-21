from plates import *
import numpy as np
np.set_printoptions(precision=4,suppress=True,linewidth=150)
r=analyse('../../stl/v5_rosette_plate_3p25.stl',4.7501); C=r['C']-34
rad=np.linalg.norm(C,axis=1); ang=np.degrees(np.arctan2(C[:,1],C[:,0]))%360
for k in range(0,7):
    m=np.abs(rad-5*k)<0.01; a=np.sort(ang[m])
    print('ring r=%d n=%d rad err %.5f  first angle %.4f  dAng %s'%(5*k,m.sum(),np.abs(rad[m]-5*k).max(),a[0] if len(a) else 0,np.unique(np.round(np.diff(a),3))))
print('unassigned',sum(np.abs(rad-5*np.round(rad/5))>0.01))
o=r['outer']-34; R=np.linalg.norm(o,axis=1); print('outer radius min/max %.4f %.4f nverts %d'%(R.min(),R.max(),len(o)))
# min wall per ring pair
hh=r['hh_wall']; 
for k in range(7):
    m=np.abs(rad-5*k)<0.01; print(' ring',k,'min hole-hole wall %.4f nn %.4f'%(hh[m].min(),r['nn'][m].min()))
