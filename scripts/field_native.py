"""Tidal response of the SSCOFS surface current at native resolution, compressed into spatial modes."""
import numpy as np,json,math,datetime as dt,base64
R='/home/user/pnwior'
z=np.load(R+'/data/raw/sscofs/sscofs_surface_uv_20261025_20261109.npz')
T=z['time_s_since_2018'];U=z['u_ms'].astype('f4')*1.94384;V=z['v_ms'].astype('f4')*1.94384;lon=z['lonc'].astype('f8');lat=z['latc'].astype('f8')
T,iu=np.unique(T,return_index=True);U=U[iu];V=V[iu];N=U.shape[1]
t0=dt.datetime(2018,1,1);r0=dt.datetime(2026,10,25)
ref=json.load(open(R+'/data/processed/refpred.json'))
hrs=np.array([((t0+dt.timedelta(seconds=float(t)))-r0).total_seconds()/3600 for t in T])
STN=['PUG1515','PUG1606','PUG1502','PUG1517'];LAGS=[-2,-1,0,1,2]
def rv(w,lag):
    x=(hrs+lag)*2;i=np.floor(x).astype(int);f=x-i;v=np.array(ref[w]['v']);return v[i]*(1-f)+v[i+1]*f
def design(get):
    cols=[None]
    for w in STN:
        for l in LAGS: cols.append(get(w,l))
        a=get(w,0);cols.append(a*np.abs(a))
    cols[0]=np.ones(len(cols[1]));return np.array(cols).T
X=design(rv); Y=np.hstack([U,V])
B=np.linalg.lstsq(X,Y,rcond=None)[0]; Yh=X@B
tot=((Y-Y.mean(0))**2).sum(); print('full fit explained',round(1-((Y-Yh)**2).sum()/tot,3))
Uu,Sg,Vt=np.linalg.svd(Yh,full_matrices=False)
for K in (4,6,8,10,12,16):
    rec=(Uu[:,:K]*Sg[:K])@Vt[:K]; print('K',K,'explained',round(1-((Y-rec)**2).sum()/tot,3),'vs full fit rms diff kn',np.sqrt(((rec-Yh)**2).mean()).round(4))
K=12
Q=Vt[:K]                       # K x 2N spatial modes
C=np.linalg.lstsq(X,Uu[:,:K]*Sg[:K],rcond=None)[0]   # p x K: regressors -> mode amplitudes
sc=np.abs(Q).max(1)/127; Qi=np.round(Q/sc[:,None]).astype('i1')
rec=(X@C)@(Qi*sc[:,None]); print('quantised explained',round(1-((Y-rec)**2).sum()/tot,3))
# race days vs NOAA stations
cur=json.load(open(R+'/data/processed/currents.json'));byid={c['id']:c for c in cur}
idx=np.arange(4,140)
def rr(w,l): return np.array(byid[w]['v'])[idx+2*l]
XR=design(rr); F=(XR@C)@(Qi*sc[:,None])
for s in cur:
    d=np.hypot((lon-s['lon'])*math.cos(math.radians(47.7)),lat-s['lat'])*60;k=d.argmin()
    a=math.radians(s['fl']);m=F[:,k]*math.sin(a)+F[:,N+k]*math.cos(a);p=np.array(s['v'])[idx]
    print(s['id'],s['name'][:30].ljust(30),'corr',np.corrcoef(m,p)[0,1].round(2),'NOAA fl/eb',p.max(),p.min(),'field',m.max().round(2),m.min().round(2))
sp=np.hypot(F[:,:N],F[:,N:]); print('race-day field mean',sp.mean().round(2),'p99',np.percentile(sp,99).round(2),'max',sp.max().round(2))
LON0,LON1,LAT0,LAT1=lon.min(),lon.max(),lat.min(),lat.max()
pos=np.concatenate([np.round((lon-LON0)/(LON1-LON0)*65535),np.round((lat-LAT0)/(LAT1-LAT0)*65535)]).astype('<u2')
b64=lambda a:base64.b64encode(a.tobytes()).decode()
out=dict(n=int(N),k=K,stn=STN,lags=LAGS,lon0=LON0,lon1=LON1,lat0=LAT0,lat1=LAT1,c=np.round(C,5).tolist(),sc=[float(x) for x in sc],pos=b64(pos),q=b64(Qi))
s=json.dumps(out,separators=(',',':'));open(R+'/data/processed/field_modes.json','w').write(s);print('bytes',len(s))
