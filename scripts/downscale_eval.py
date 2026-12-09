"""Score HRRR and the shoreline/terrain downscaling against every station with wind in the chart area,
over a grid of settings.  Usage: downscale_eval.py <dir of hourly HRRR grib2> <obs.json>"""
import numpy as np,glob,sys,math,json,datetime as dt,tifffile,eccodes as ec,itertools
from scipy.interpolate import griddata
from scipy import ndimage as ndi, sparse
from scipy.sparse.linalg import splu
R='/home/user/pnwior';HV,OBS=sys.argv[1],sys.argv[2]
e=tifffile.imread(R+'/data/raw/ncei_dem_1arcsec.tif').astype('f4');X0,Y1,D=-122.76,48.02,1/3600
BY,BX=6,9;ny,nx=e.shape[0]//BY,e.shape[1]//BX
z=e[:ny*BY,:nx*BX].reshape(ny,BY,nx,BX).mean((1,3));landf=(e[:ny*BY,:nx*BX]>1.0).reshape(ny,BY,nx,BX).mean((1,3));land=landf>0.5
lat=Y1-(np.arange(ny)+0.5)*BY*D;lon=X0+(np.arange(nx)+0.5)*BX*D;LON,LAT=np.meshgrid(lon,lat)
dy=BY*D*60*1852;dx=BX*D*60*1852*math.cos(math.radians(47.7));wat=(~land).astype('f4')
def fetchW(wd,LF):
    a=math.radians(wd);sx,sy=math.sin(a),math.cos(a);W=np.zeros((ny,nx));S=0
    for k in range(0,40):
        d=k*150.0;w=math.exp(-d/LF);W+=w*ndi.shift(wat,(sy*d/dy,-(sx*d/dx)),order=0,mode='nearest');S+=w
    return W/S
def solver(H):
    zs=ndi.gaussian_filter(np.maximum(z,0),1.0);h=np.maximum(H-zs,0.25*H);N=ny*nx;idx=np.arange(N).reshape(ny,nx)
    hx=0.5*(h[:,1:]+h[:,:-1])/dx**2;hy=0.5*(h[1:,:]+h[:-1,:])/dy**2;A=sparse.lil_matrix((N,N));diag=np.zeros((ny,nx))
    i,j=idx[:,:-1].ravel(),idx[:,1:].ravel();A[i,j]=hx.ravel();A[j,i]=hx.ravel();diag[:,:-1]+=hx;diag[:,1:]+=hx
    i,j=idx[:-1,:].ravel(),idx[1:,:].ravel();A[i,j]=hy.ravel();A[j,i]=hy.ravel();diag[:-1,:]+=hy;diag[1:,:]+=hy
    edge=np.zeros((ny,nx));edge[0,:]+=h[0,:]/dy**2;edge[-1,:]+=h[-1,:]/dy**2;edge[:,0]+=h[:,0]/dx**2;edge[:,-1]+=h[:,-1]/dx**2
    A.setdiag(-(diag+edge).ravel());lu=splu(A.tocsc())
    def adjust(u,v):
        fu=h*u;fv=h*v;div=np.zeros((ny,nx));div[:,1:-1]+=(fu[:,2:]-fu[:,:-2])/(2*dx);div[1:-1,:]+=-(fv[2:,:]-fv[:-2,:])/(2*dy)
        phi=lu.solve((-div).ravel()).reshape(ny,nx);gx=np.zeros_like(phi);gy=np.zeros_like(phi)
        gx[:,1:-1]=(phi[:,2:]-phi[:,:-2])/(2*dx);gy[1:-1,:]=-(phi[2:,:]-phi[:-2,:])/(2*dy);return u+gx,v+gy
    return adjust
def hrrr(f):
    Dd={}
    with open(f,'rb') as fh:
        while True:
            g=ec.codes_grib_new_from_file(fh)
            if g is None:break
            Dd[ec.codes_get(g,'shortName')]=ec.codes_get_values(g);Dd['lat']=ec.codes_get_array(g,'latitudes');Dd['lon']=ec.codes_get_array(g,'longitudes');ec.codes_release(g)
    lo=np.where(Dd['lon']>180,Dd['lon']-360,Dd['lon']);a=0.622515*np.radians(lo+97.5)
    return lo,Dd['lat'],(np.cos(a)*Dd['10u']+np.sin(a)*Dd['10v'])*1.94384,(-np.sin(a)*Dd['10u']+np.cos(a)*Dd['10v'])*1.94384,Dd.get('lsm',Dd.get('land'))
obs=json.load(open(OBS));ST=sorted(obs);hourly={}
for s in ST:
    by={}
    for t,wd,kn in obs[s]['obs']:
        tt=dt.datetime.strptime(t,'%Y-%m-%dT%H:%M');h=(tt+dt.timedelta(minutes=30)).replace(minute=0)
        if abs((tt-h).total_seconds())<=1500:by.setdefault(h,[]).append((wd,kn))
    hourly[s]={h:(math.degrees(math.atan2(np.mean([math.sin(math.radians(a)) for a,_ in v]),np.mean([math.cos(math.radians(a)) for a,_ in v])))%360,float(np.mean([k for _,k in v]))) for h,v in by.items()}
cell={s:(int((Y1-obs[s]['lat'])/(BY*D)),int((obs[s]['lon']-X0)/(BX*D))) for s in ST}
for s in ST:print(s.ljust(6),obs[s]['name'][:34].ljust(34),'cell land',bool(land[cell[s]]),'land share within 1 km',round(float(ndi.uniform_filter(landf,11)[cell[s]]),2),'hours',len(hourly[s]))
files=sorted(glob.glob(HV+'/*.grib2'));print(len(files),'HRRR hours')
RLs=(0.5,0.62,0.75);LFs=(800.,1500.,3000.);Hs=(None,150.,250.,400.)
adj={H:(solver(H) if H else None) for H in Hs}
rec={};base=[]            # rec[(RL,LF,H)] -> list of (station, obs kn, obs dir, mod kn, mod dir)
sd=lambda u,v:(math.hypot(u,v),math.degrees(math.atan2(-u,-v))%360)
for f in files:
    t=dt.datetime.strptime(f[-16:-6],'%Y%m%d%H');lo,la,ue,ve,lm=hrrr(f)
    u0=griddata((lo,la),ue,(LON,LAT),method='linear');v0=griddata((lo,la),ve,(LON,LAT),method='linear')
    have=[s for s in ST if t in hourly[s]]
    for s in have:base.append((s,hourly[s][t][1],hourly[s][t][0])+sd(u0[cell[s]],v0[cell[s]]))
    for RL in RLs:
        fac=np.where(lm>0.5,1/RL,1.0);uw=np.nan_to_num(griddata((lo,la),ue*fac,(LON,LAT),method='linear'));vw=np.nan_to_num(griddata((lo,la),ve*fac,(LON,LAT),method='linear'))
        wd=math.degrees(math.atan2(-uw.mean(),-vw.mean()))%360
        for LF in LFs:
            ff=RL+(1-RL)*fetchW(wd,LF);ur,vr=uw*ff,vw*ff
            for H in Hs:
                ut,vt=(ur,vr) if H is None else adj[H](ur,vr)
                L=rec.setdefault((RL,LF,H),[])
                for s in have:L.append((s,hourly[s][t][1],hourly[s][t][0])+sd(ut[cell[s]],vt[cell[s]]))
dd=lambda a,b:np.abs((a-b+180)%360-180)
def score(L,sub=None):
    A=np.array([r[1:] for r in L if sub is None or r[0] in sub],float)
    if not len(A):return (float('nan'),)*3
    m=A[:,0]>=4;return float(np.sqrt(((A[:,2]-A[:,0])**2).mean())),float((A[:,2]-A[:,0]).mean()),float(dd(A[m,3],A[m,1]).mean()) if m.sum() else float('nan')
MAR=['WPOW1','99S','BMTW1'];print('\nall-station pooled, then the three shoreline stations (West Point, Point Robinson, Bremerton):')
b=score(base);bm=score(base,MAR);print('HRRR as is'.ljust(30),'rmse %.2f bias %+.2f dir %.1f | shore rmse %.2f bias %+.2f dir %.1f'%(b+bm))
best=sorted(rec,key=lambda k:score(rec[k])[0]);bestm=sorted(rec,key=lambda k:score(rec[k],MAR)[0])
for k in best[:4]+[x for x in bestm[:3] if x not in best[:4]]:print(('RL %.2f fetch %4.0f m layer %s'%(k[0],k[1],'none' if k[2] is None else '%.0f m'%k[2])).ljust(30),'rmse %.2f bias %+.2f dir %.1f | shore rmse %.2f bias %+.2f dir %.1f'%(score(rec[k])+score(rec[k],MAR)))
k=best[0];print('\nper station with the best pooled setting',k)
for s in ST:print(' ',s.ljust(6),'HRRR rmse %.2f bias %+.2f dir %.1f'%score(base,[s]),'| downscaled rmse %.2f bias %+.2f dir %.1f'%score(rec[k],[s]))
# leave one station out: choose settings on the others, score on the held-out one
tot_b=tot_m=n=0
for s in ST:
    others=[x for x in ST if x!=s];kk=min(rec,key=lambda q:score(rec[q],others)[0]);a=score(base,[s])[0];c=score(rec[kk],[s])[0]
    if a==a and c==c:
        m=sum(1 for r in base if r[0]==s);tot_b+=a*a*m;tot_m+=c*c*m;n+=m
print('\nleave-one-station-out speed rmse: HRRR %.2f kn, downscaled %.2f kn'%(math.sqrt(tot_b/n),math.sqrt(tot_m/n)))
json.dump(dict(best=k),open(R+'/data/processed/downscale_fit.json','w'))
