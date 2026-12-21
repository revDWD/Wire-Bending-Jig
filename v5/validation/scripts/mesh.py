import numpy as np, sys
def load(path):
    d=open(path,'rb').read()
    n=np.frombuffer(d,dtype='<u4',count=1,offset=80)[0]
    assert len(d)==84+50*n, "not a binary STL of expected size"
    rec=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
    r=np.frombuffer(d,dtype=rec,count=n,offset=84)
    return r['n'].astype(float), r['v'].astype(float)
def weld(V,tol=1e-5):
    P=V.reshape(-1,3); k=np.round(P/tol).astype(np.int64)
    u,inv=np.unique(k,axis=0,return_inverse=True)
    verts=np.zeros((len(u),3)); verts[inv]=P
    return verts, inv.reshape(-1,3)
def find(p,i):
    while p[i]!=i:
        p[i]=p[p[i]]; i=p[i]
    return i
def check(path):
    N,V=load(path); verts,F=weld(V); nt=len(F)
    out={'tris':nt,'verts':len(verts)}
    out['bbox']=(V.reshape(-1,3).min(0),V.reshape(-1,3).max(0))
    cr=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); area=0.5*np.linalg.norm(cr,axis=1)
    out['min_area']=area.min()
    # degenerate: zero area or repeated vertex index, or extremely thin (height<1e-6)
    rep=(F[:,0]==F[:,1])|(F[:,1]==F[:,2])|(F[:,0]==F[:,2])
    L=np.stack([np.linalg.norm(V[:,(i+1)%3]-V[:,i],axis=1) for i in range(3)],1)
    h=2*area/np.maximum(L.max(1),1e-30)
    out['degenerate']=int((rep|(area<1e-9)|(h<1e-5)).sum()); out['min_height']=h.min()
    sf=np.sort(F,axis=1); _,c=np.unique(sf,axis=0,return_counts=True); out['dup_faces']=int((c>1).sum())
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); fid=np.tile(np.arange(nt),3)
    M=len(verts)
    key=E[:,0]*M+E[:,1]; rkey=E[:,1]*M+E[:,0]
    uk,ck=np.unique(key,return_counts=True); out['dup_directed']=int((ck>1).sum())
    ok=np.isin(rkey,uk); out['unpaired']=int((~ok).sum())
    # opposite exactly once
    d=dict(zip(uk.tolist(),ck.tolist()))
    out['opp_not_once']=int(sum(1 for r in rkey.tolist() if d.get(r,0)!=1))
    # shells
    p=np.arange(nt)
    order=np.argsort(key); sk=key[order]
    pos=np.searchsorted(sk,rkey); pos=np.clip(pos,0,len(sk)-1)
    hit=sk[pos]==rkey
    a=fid[hit]; b=fid[order[pos[hit]]]
    for x,y in zip(a.tolist(),b.tolist()):
        rx,ry=find(p,x),find(p,y)
        if rx!=ry: p[rx]=ry
    roots=np.array([find(p,i) for i in range(nt)])
    ur,lab=np.unique(roots,return_inverse=True); out['shells']=len(ur)
    vol=np.einsum('ij,ij->i',V[:,0],np.cross(V[:,1],V[:,2]))/6
    sv=np.bincount(lab,weights=vol); out['shell_vols']=sv; out['volume']=vol.sum()
    # stored normals vs winding
    un=cr/np.maximum(np.linalg.norm(cr,axis=1)[:,None],1e-30)
    out['normal_disagree']=int((np.einsum('ij,ij->i',un,N)<0.9).sum())
    # Euler
    ue=np.unique(np.sort(E,axis=1),axis=0)
    out['euler']=len(verts)-len(ue)+nt
    out['zmin_on_bed_tris']=int(((np.abs(V[:,:,2])<1e-6).all(1)).sum())
    out['shell_zmin']=[V.reshape(-1,3)[np.repeat(lab==i,3),2].min() for i in range(len(ur))]
    return out,V,F,verts,lab
if __name__=='__main__':
    for f in sys.argv[1:]:
        o=check(f)[0]
        print(f.split('/')[-1])
        for k,v in o.items():
            if k=='shell_vols': print('  shell_vols min/max',v.min(),v.max(),'neg',int((v<=0).sum()))
            elif k=='shell_zmin': print('  shell zmin max',max(v),'min',min(v))
            else: print(' ',k,v)
