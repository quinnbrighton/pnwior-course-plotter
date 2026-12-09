import numpy as np,json,sys,glob,datetime as dt,math
S=sys.argv[1]; REFS=sys.argv[2].split(',')
lon=np.load(S+'/ofs/sel_lon.npy');lat=np.load(S+'/ofs/sel_lat.npy')
fs=sorted(glob.glob(S+'/ofs/h/*.npz'))
T=[];U=[];V=[]
for f in fs:
    z=np.load(f); T.append(float(z['t']));U.append(z['u']);V.append(z['v'])
T=np.array(T);o=np.argsort(T);T,iu=np.unique(T[o],return_index=True);U=np.array(U)[o][iu];V=np.array(V)[o][iu]
t0=dt.datetime(2018,1,1); print(len(T),t0+dt.timedelta(seconds=T[0]),t0+dt.timedelta(seconds=T[-1]),'max|u|',np.abs(U).max())
# grid
LON0,LAT0,DLON,DLAT=-122.62,47.40,0.0045,0.003; NX=int(round(0.33/DLON))+1; NY=int(round(0.57/DLAT))+1
ix=np.round((lon-LON0)/DLON).astype(int);iy=np.round((lat-LAT0)/DLAT).astype(int)
ok=(ix>=0)&(ix<NX)&(iy>=0)&(iy<NY); cell=iy*NX+ix
cells=np.unique(cell[ok]); print('cells',len(cells))
cu=np.zeros((len(T),len(cells)));cv=np.zeros_like(cu)
pos={c:i for i,c in enumerate(cells)}; ci=np.array([pos.get(c,-1) if k else -1 for c,k in zip(cell,ok)])
cnt=np.bincount(ci[ci>=0],minlength=len(cells))
for k in range(len(T)):
    cu[k]=np.bincount(ci[ci>=0],weights=U[k][ci>=0],minlength=len(cells))/cnt
    cv[k]=np.bincount(ci[ci>=0],weights=V[k][ci>=0],minlength=len(cells))/cnt
cu*=1.94384;cv*=1.94384
ref=json.load(open(S+'/refpred.json'))
r0=dt.datetime(2026,10,25)
def rv(w,tsec,lag_h):
    x=((t0+dt.timedelta(seconds=float(tsec))+dt.timedelta(hours=lag_h))-r0).total_seconds()/1800
    v=ref[w]['v']; i=int(math.floor(x)); f=x-i; return v[i]*(1-f)+v[i+1]*f
LAGS=(-1,0,1)
X=np.array([[1.0]+[rv(w,t,l) for w in REFS for l in LAGS] for t in T])
Bu,_,_,_=np.linalg.lstsq(X,cu,rcond=None);Bv,_,_,_=np.linalg.lstsq(X,cv,rcond=None)
ru=cu-X@Bu;rvv=cv-X@Bv
sp=np.hypot(cu,cv); print('mean speed kn',sp.mean().round(3),'rms resid kn',np.sqrt((ru**2+rvv**2).mean()).round(3),'explained',(1-(ru**2+rvv**2).sum()/((cu-cu.mean(0))**2+(cv-cv.mean(0))**2).sum()).round(3))
# holdout: fit on first 80%, test last 20%
n=int(len(T)*0.8); B1,_,_,_=np.linalg.lstsq(X[:n],cu[:n],rcond=None);B2,_,_,_=np.linalg.lstsq(X[:n],cv[:n],rcond=None)
e=np.sqrt(((cu[n:]-X[n:]@B1)**2+(cv[n:]-X[n:]@B2)**2).mean()); print('holdout rms kn',e.round(3),'holdout mean speed',np.hypot(cu[n:],cv[n:]).mean().round(3))
# compare with NOAA station predictions on race days
cur=json.load(open(S+'/currents.json')); byid={c['id']:c for c in cur}
def race_X():
    rows=[]
    for i in range(2,142):
        rows.append([1.0]+[ (lambda v,x: v[int(x)]) (byid[w]['v'],i+2*l) for w in REFS for l in LAGS])
    return np.array(rows)
XR=race_X(); FU=XR@Bu; FV=XR@Bv
print('race-day field: mean speed',np.hypot(FU,FV).mean().round(2),'max',np.hypot(FU,FV).max().round(2))
for c in cur:
    jx=int(round((c['lon']-LON0)/DLON));jy=int(round((c['lat']-LAT0)/DLAT)); k=pos.get(jy*NX+jx)
    if k is None: print(c['id'],c['name'],'no cell'); continue
    a=math.radians(c['fl']); m=FU[:,k]*math.sin(a)+FV[:,k]*math.cos(a)
    b=math.radians(c['eb']); me=-(FU[:,k]*math.sin(b)+FV[:,k]*math.cos(b))
    proj=np.where(m>=0,m,me)
    p=np.array(c['v'][2:142]); print(c['id'],c['name'][:32].ljust(32),'depth',c['depth'],'corr',np.corrcoef(m,p)[0,1].round(2),'noaa max fl/eb',p.max(),p.min(),'model',m.max().round(2),m.min().round(2))
out=dict(lon0=LON0,lat0=LAT0,dlon=DLON,dlat=DLAT,nx=NX,ny=NY,refs=REFS,lags=list(LAGS),cells=[int(c) for c in cells],u=np.round(Bu.T*1000).astype(int).tolist(),v=np.round(Bv.T*1000).astype(int).tolist())
s=json.dumps(out,separators=(',',':')); open(S+'/field.json','w').write(s); print('bytes',len(s))
