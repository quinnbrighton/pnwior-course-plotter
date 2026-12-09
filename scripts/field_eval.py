"""Compare ways of predicting the SSCOFS surface current at native resolution."""
import numpy as np,json,math,datetime as dt,tifffile
R='/home/user/pnwior'
z=np.load(R+'/data/raw/sscofs/sscofs_surface_uv_20261025_20261109.npz')
T=z['time_s_since_2018'];U=z['u_ms'].astype('f4')*1.94384;V=z['v_ms'].astype('f4')*1.94384;lon=z['lonc'];lat=z['latc']
T,iu=np.unique(T,return_index=True);U=U[iu];V=V[iu]
e=tifffile.imread(R+'/data/raw/ncei_dem_1arcsec.tif'); H,W=e.shape
r=np.clip(((48.02-lat)*3600).astype(int),0,H-1);c=np.clip(((lon+122.76)*3600).astype(int),0,W-1)
dep=(-e[r,c]-1.1)*3.28084
t0=dt.datetime(2018,1,1);r0=dt.datetime(2026,10,25)
ref=json.load(open(R+'/data/processed/refpred.json'))
hrs=np.array([((t0+dt.timedelta(seconds=float(t)))-r0).total_seconds()/3600 for t in T])
def rv(w,lag): 
    x=(hrs+lag)*2; i=np.floor(x).astype(int); f=x-i; v=np.array(ref[w]['v']); return v[i]*(1-f)+v[i+1]*f
def Xst(stns,lags,nl=False):
    cols=[np.ones(len(T))]
    for w in stns:
        for l in lags: cols.append(rv(w,l))
        if nl: a=rv(w,0); cols.append(a*np.abs(a))
    return np.array(cols).T
PER=dict(M2=12.4206012,S2=12.0,N2=12.65834751,K1=23.93447213,O1=25.81933871,M4=6.2103006,MS4=6.103339275,M6=4.1402004,Q1=26.868350,K2=11.96723606)
def Xh(names):
    cols=[np.ones(len(T))]
    for n in names: w=2*math.pi/PER[n]; cols+= [np.cos(w*hrs),np.sin(w*hrs)]
    return np.array(cols).T
def cv(X,name):
    n=len(T);k=5;err=np.zeros((n,U.shape[1]),'f4')
    for b in range(k):
        te=np.zeros(n,bool);te[b*n//k:(b+1)*n//k]=True
        Bu=np.linalg.lstsq(X[~te],U[~te],rcond=None)[0];Bv=np.linalg.lstsq(X[~te],V[~te],rcond=None)[0]
        err[te]=(U[te]-X[te]@Bu)**2+(V[te]-X[te]@Bv)**2
    tot=((U-U.mean(0))**2+(V-V.mean(0))**2)
    out=[]
    for lab,m in (('all',np.ones(len(dep),bool)),('<30ft',dep<30),('30-120',(dep>=30)&(dep<120)),('>120ft',dep>=120)):
        out.append(f"{lab}: rms {np.sqrt(err[:,m].mean()):.3f} skill {1-err[:,m].sum()/tot[:,m].sum():.2f}")
    print(name.ljust(44),X.shape[1],' | '.join(out))
print('elements',len(dep),'<30ft',(dep<30).sum(),'mean speed all/shallow/deep',np.hypot(U,V).mean().round(2),np.hypot(U,V)[:,dep<30].mean().round(2),np.hypot(U,V)[:,dep>=120].mean().round(2))
S2=['PUG1515','PUG1606'];S4=['PUG1515','PUG1606','PUG1502','PUG1517'];S6=S4+['PUG1509','PUG1610']
cv(Xst(S2,(-1,0,1)),'2 stations, lags ±1h (current page)')
cv(Xst(S4,(-2,-1,0,1,2)),'4 stations, lags ±2h')
cv(Xst(S4,(-2,-1,0,1,2),True),'4 stations, lags ±2h + r|r|')
cv(Xst(S6,(-3,-2,-1,0,1,2,3),True),'6 stations, lags ±3h + r|r|')
cv(Xh(['M2','S2','K1','O1']),'harmonic M2 S2 K1 O1')
cv(Xh(['M2','S2','K1','O1','M4','MS4','M6']),'harmonic + overtides')
cv(np.hstack([Xst(S4,(-2,-1,0,1,2),True),Xh(['M4','MS4','M6'])[:,1:]]),'4 stn ±2h r|r| + overtide harmonics')
# raw model skill at the NOAA stations (nearest element), model period
cur=json.load(open(R+'/data/processed/currents.json'))
for s in cur:
    d=np.hypot((lon-s['lon'])*math.cos(math.radians(47.7)),lat-s['lat'])*60; k=d.argmin()
    a=math.radians(s['fl']); m=U[:,k]*math.sin(a)+V[:,k]*math.cos(a); p=rv(s['id'],0)
    print(s['id'],s['name'][:30].ljust(30),'bin ft',s['depth'],'model depth ft',round(float(dep[k])),'nearest nm',d[k].round(2),'corr',np.corrcoef(m,p)[0,1].round(2),'NOAA fl/eb',p.max().round(2),p.min().round(2),'model',m.max().round(2),m.min().round(2))
