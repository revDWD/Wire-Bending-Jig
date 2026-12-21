from parts import *
from blocks import bore_info
N,V=load('../../stl/v5_svg_former_examples.stl')
import sys
for z in [float(a) for a in sys.argv[1:]] or [3.0001,0.0011,5.9989]:
    print('=== z',z)
    for o,hs in group(slice_loops(V,z)):
        C,D,VD,W,bb=bore_info(o,hs)
        print('former bbox %s-%s size %s area %.3f outline verts %d bores %d flatD %s centres %s spacing %s bore-outline wall min %s bore-bore wall %s'%(np.round(o.min(0),3),np.round(o.max(0),3),np.round(o.max(0)-o.min(0),3),area(o),len(o),len(hs),np.round(D,4),np.round(C,3).tolist(),np.round(np.linalg.norm(np.diff(C,axis=0),axis=1),4),np.round(W,4),np.round(bb,4)))
        if z==3.0001:
            # minimum interior angle at outline vertices (sharp tips)
            P=o; a=np.roll(P,1,0)-P; b=np.roll(P,-1,0)-P
            cosang=(a*b).sum(1)/np.linalg.norm(a,axis=1)/np.linalg.norm(b,axis=1)
            cr=a[:,0]*b[:,1]-a[:,1]*b[:,0]
            ang=np.degrees(np.arccos(np.clip(cosang,-1,1)))
            convex=cr<0  # CCW outline: convex vertex when cross(prev-p, next-p) < 0
            ia=np.where(convex,ang,360-ang)
            idx=np.argsort(ia)[:6]
            print('   sharpest interior angles (deg) at:',[(round(ia[i],1),tuple(np.round(P[i],2))) for i in idx])
            narrow,px=min_width(o,step=0.025,r=0.6)
            print('   area not reachable by 1.2mm-dia disc: %.4f mm^2 (%d px)'%(len(narrow)*px,len(narrow)))
            if len(narrow):
                # cluster
                from collections import defaultdict
                lab=-np.ones(len(narrow),int);k=0
                for i in range(len(narrow)):
                    if lab[i]>=0: continue
                    st=[i];lab[i]=k
                    while st:
                        j=st.pop(); nb=np.where((lab<0)&(np.linalg.norm(narrow-narrow[j],axis=1)<0.03))[0]; lab[nb]=k; st+=nb.tolist()
                    k+=1
                for c in range(k):
                    p=narrow[lab==c]
                    if len(p)*px<0.02: continue
                    # width profile: for the cluster, approximate feature length = extent
                    print('     region %d: %.4f mm^2, extent %.2f mm, around %s'%(c,len(p)*px,np.linalg.norm(p.max(0)-p.min(0)),np.round(p.mean(0),2)))
