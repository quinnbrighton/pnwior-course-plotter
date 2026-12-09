"""How well does the compressed tidal fit keep the model's sharp current boundaries?"""
import numpy as np,json,math,datetime as dt
from scipy.spatial import cKDTree
R='/home/user/pnwior'
z=np.load(R+'/data/raw/sscofs/sscofs_surface_uv_20261025_20261109.npz')
T=z['time_s_since_2018'];U=z['u_ms'].astype('f4')*1.94384;V=z['v_ms'].astype('f4')*1.94384;lon=z['lonc'].astype('f8');lat=z['latc'].astype('f8')
T,iu=np.unique(T,return_index=True);U=U[iu];V=V[iu];N=U.shape[1]
xy=np.c_[(lon+122.45)*60*math.cos(math.radians(47.67)),(lat-47.67)*60]
d,nb=cKDTree(xy).query(xy,k=4)
pairs=set()
for i in range(N):
    for j,dd in zip(nb[i,1:],d[i,1:]):
        if dd<0.35: pairs.add((min(i,j),max(i,j)))
P=np.array(sorted(pairs)); print('pairs',len(P),'median spacing nm',np.median(np.hypot(*(xy[P[:,0]]-xy[P[:,1]]).T)).round(3))
def jump(u,v): return np.hypot(u[...,P[:,0]]-u[...,P[:,1]],v[...,P[:,0]]-v[...,P[:,1]])
J=jump(U,V); print('raw model: share of pairs with jump >=0.3 kn',(J>=0.3).mean().round(4),'>=0.5',(J>=0.5).mean().round(4))
t0=dt.datetime(2018,1,1);r0=dt.datetime(2026,10,25)
ref=json.load(open(R+'/data/processed/refpred.json'))
hrs=np.array([((t0+dt.timedelta(seconds=float(t)))-r0).total_seconds()/3600 for t in T])
STN=['PUG1515','PUG1606','PUG1502','PUG1517'];LAGS=[-2,-1,0,1,2]
def rv(w,lag):
    x=(hrs+lag)*2;i=np.floor(x).astype(int);f=x-i;v=np.array(ref[w]['v']);return v[i]*(1-f)+v[i+1]*f
cols=[np.ones(len(T))]
for w in STN:
    for l in LAGS: cols.append(rv(w,l))
    a=rv(w,0);cols.append(a*np.abs(a))
X=np.array(cols).T;Y=np.hstack([U,V])
# hold out the last 3 days so the comparison is on unseen times
n=len(T)-72;B=np.linalg.lstsq(X[:n],Y[:n],rcond=None)[0];Yh=X[:n]@B
Uu,Sg,Vt=np.linalg.svd(Yh,full_matrices=False)
Jt=J[n:]
for K in (12,24,25):
    Q=Vt[:K];C=np.linalg.lstsq(X[:n],Uu[:,:K]*Sg[:K],rcond=None)[0];F=(X[n:]@C)@Q;Jf=jump(F[:,:N],F[:,N:])
    for thr in (0.3,0.5):
        a=Jt>=thr;b=Jf>=thr; print('K',K,'thr',thr,'model fronts',a.mean().round(4),'fit fronts',b.mean().round(4),'recall',(a&b).sum()/a.sum(),'precision',(a&b).sum()/max(1,b.sum()))
    print('   corr of jump size',np.corrcoef(Jt.ravel()[::7],Jf.ravel()[::7])[0,1].round(3))
# persistence: fronts that recur at the same tide phase
print('share of model front-pairs (>=0.3) active in >25% of hours:',((J>=0.3).mean(0)>0.25).mean().round(4))
