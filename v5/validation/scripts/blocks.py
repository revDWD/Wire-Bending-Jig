from parts import *
N,V=load('../../stl/v5_angle_blocks_and_wall_bars.stl')
def bore_info(o,hs):
    C=[];D=[];W=[];VD=[]
    for h in hs:
        c,_=fitcircle(h); C.append(c); D.append(2*flat_r(h,c)); VD.append(2*np.linalg.norm(h-c,axis=1).max()); W.append(seg_dist(h,o).min())
    C=np.array(C); bb=[seg_dist(hs[i],hs[j]).min() for i in range(len(hs)) for j in range(i+1,len(hs)) if np.linalg.norm(C[i]-C[j])<5.5]
    return C,np.array(D),np.array(VD),np.array(W),bb
import sys
for z in ([] if __name__!="__main__" else [3.0001,0.0011,5.9989,0.15]):
    print('=== z',z)
    parts=group(slice_loops(V,z))
    for o,hs in parts:
        C,D,VD,W,bb=bore_info(o,hs)
        ls=[x for x in lines(o) if x[2]>3]
        kind='block' if len(hs)==2 and o.max(0)[1]-o.min(0)[1]>7 else 'bar'
        s='%s bbox %s-%s area %.3f bores %d flatD %s vertD %.4f spacing %s bore-edge wall min %.4f bore-bore wall %s'%(kind,np.round(o.min(0),3),np.round(o.max(0),3),area(o),len(hs),np.round(D,4),VD.max(),np.round(np.linalg.norm(np.diff(C,axis=0),axis=1),4),W.min(),np.round(bb,4))
        if kind=='block':
            # the two longest lines are the sides
            ls=sorted(lines(o),key=lambda x:-x[2])
            # tip sides: lines whose angle nearly symmetric about 180; pick pair touching leftmost point
            xm=o[:,0].min(); sides=[x for x in lines(o) if min(x[0][0],x[1][0])<xm+1]
            a1,a2=sides[0][3],sides[1][3]
            d1=np.array([np.cos(np.radians(a1)),np.sin(np.radians(a1))]); d2=np.array([np.cos(np.radians(a2)),np.sin(np.radians(a2))])
            ang=180-np.degrees(np.arccos(np.clip(d1@d2,-1,1)))
            # tip arc points: outline points with x < the side-line endpoints near tip
            ex=max(min(sides[0][0][0],sides[0][1][0]),min(sides[1][0][0],sides[1][1][0]))
            tp=o[o[:,0]<=ex+1e-6]; tc,tr=fitcircle(tp) if len(tp)>=3 else (np.zeros(2),np.nan)
            # axis: bisector y vs bore y
            s+=' | tip angle %.4f deg, tip arc R %.4f (n=%d pts), sides len %.3f/%.3f, bore y %s vs tip y %.4f'%(ang,tr,len(tp),sides[0][2],sides[1][2],np.round(C[:,1],4),tc[1])
        if z==3.0001 or kind=='bar' or True: print(s)
