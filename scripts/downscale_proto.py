"""Prototype: downscale HRRR 10 m wind with shoreline roughness and a single-layer
mass-consistent terrain adjustment, and score it against West Point observations."""
import numpy as np,glob,sys,math,datetime as dt,tempfile,tifffile,eccodes as ec
from scipy.interpolate import griddata
from scipy import ndimage as ndi, sparse
from scipy.sparse.linalg import splu
R='/home/user/pnwior';HV=sys.argv[1];OBS=sys.argv[2]
e=tifffile.imread(R+'/data/raw/ncei_dem_1arcsec.tif').astype('f4');X0,Y1,D=-122.76,48.02,1/3600
BY,BX=6,9;ny,nx=e.shape[0]//BY,e.shape[1]//BX
z=e[:ny*BY,:nx*BX].reshape(ny,BY,nx,BX).mean((1,3));land=(e[:ny*BY,:nx*BX]>1.0).reshape(ny,BY,nx,BX).mean((1,3))>0.5
lat=Y1-(np.arange(ny)+0.5)*BY*D;lon=X0+(np.arange(nx)+0.5)*BX*D;LON,LAT=np.meshgrid(lon,lat)
dy=BY*D*60*1852;dx=BX*D*60*1852*math.cos(math.radians(47.7));print('grid',ny,nx,'cell m',round(dy),round(dx),'land frac',land.mean().round(2))
RL=0.62;LF=1500.0                       # land/water speed ratio, fetch e-folding length (m)
def fetch_factor(wd):                    # weight of open water upwind, exponentially weighted by distance
    a=math.radians(wd);sx,sy=math.sin(a),math.cos(a);W=np.zeros((ny,nx));S=0;wat=(~land).astype('f4')
    for k in range(0,40):
        d=k*150.0;w=math.exp(-d/LF);W+=w*ndi.shift(wat,(sy*d/dy*-1*-1 if False else -(-sy*d/dy),-(sx*d/dx)),order=0,mode='nearest');S+=w   # sample toward the wind
    return RL+(1-RL)*W/S
def solver(H):
    zs=ndi.gaussian_filter(np.maximum(z,0),1.0);h=np.maximum(H-zs,0.25*H);N=ny*nx;idx=np.arange(N).reshape(ny,nx)
    hx=0.5*(h[:,1:]+h[:,:-1])/dx**2;hy=0.5*(h[1:,:]+h[:-1,:])/dy**2
    A=sparse.lil_matrix((N,N));diag=np.zeros((ny,nx))
    i,j=idx[:,:-1].ravel(),idx[:,1:].ravel();A[i,j]=hx.ravel();A[j,i]=hx.ravel();diag[:,:-1]+=hx;diag[:,1:]+=hx
    i,j=idx[:-1,:].ravel(),idx[1:,:].ravel();A[i,j]=hy.ravel();A[j,i]=hy.ravel();diag[:-1,:]+=hy;diag[1:,:]+=hy
    edge=np.zeros((ny,nx));edge[0,:]+=h[0,:]/dy**2;edge[-1,:]+=h[-1,:]/dy**2;edge[:,0]+=h[:,0]/dx**2;edge[:,-1]+=h[:,-1]/dx**2   # phi=0 outside
    A.setdiag(-(diag+edge).ravel());lu=splu(A.tocsc())
    def adjust(u,v):                     # u east, v north on rows that run north to south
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
# observations: West Point, hourly mean of the 10-minute reports within +-20 min
obs={}
for ln in open(OBS+'/WPOW1.txt'):
    p=ln.split()
    if p[0].startswith('#') or p[5]=='MM' or p[6]=='MM':continue
    t=dt.datetime(*map(int,p[:5]));h=(t+dt.timedelta(minutes=30)).replace(minute=0)
    if abs((t-h).total_seconds())<=1200:obs.setdefault(h,[]).append((float(p[5]),float(p[6])*1.94384))
SP=(47.662,-122.435);si=int((Y1-SP[0])/(BY*D));sj=int((SP[1]-X0)/(BX*D));print('West Point cell: land',bool(land[si,sj]),'elev',round(float(z[si,sj]),1))
adj=solver(float(sys.argv[3]) if len(sys.argv)>3 else 250.0);rows=[]
for f in sorted(glob.glob(HV+'/*.grib2')):
    t=dt.datetime.strptime(f[-16:-6],'%Y%m%d%H')
    if t not in obs:continue
    lo,la,ue,ve,lm=hrrr(f);o=np.array(obs[t]);od=math.degrees(math.atan2(np.sin(np.radians(o[:,0])).mean(),np.cos(np.radians(o[:,0])).mean()))%360;ok=o[:,1].mean()
    u0=griddata((lo,la),ue,(LON,LAT),method='linear');v0=griddata((lo,la),ve,(LON,LAT),method='linear')
    fac=np.where(lm>0.5,1/RL,1.0);uw=griddata((lo,la),ue*fac,(LON,LAT),method='linear');vw=griddata((lo,la),ve*fac,(LON,LAT),method='linear')   # open-water-equivalent wind
    wd=math.degrees(math.atan2(-np.nanmean(uw),-np.nanmean(vw)))%360;ff=fetch_factor(wd);ur,vr=uw*ff,vw*ff
    ut,vt=adj(np.nan_to_num(ur),np.nan_to_num(vr))
    def sd(u,v):return math.hypot(u,v),math.degrees(math.atan2(-u,-v))%360
    rows.append((t,ok,od)+sd(u0[si,sj],v0[si,sj])+sd(ur[si,sj],vr[si,sj])+sd(ut[si,sj],vt[si,sj]))
A=np.array([r[1:] for r in rows],float);print('hours compared',len(A),'| observed mean kn',A[:,0].mean().round(1),'max',A[:,0].max().round(1))
dd=lambda a,b:np.abs((a-b+180)%360-180)
for name,c in (('HRRR as is',2),('+ shoreline roughness',4),('+ roughness and terrain',6)):
    m=A[:,0]>=4      # direction only when there is wind to speak of
    print(name.ljust(26),'speed bias',(A[:,c]-A[:,0]).mean().round(2),'rmse',np.sqrt(((A[:,c]-A[:,0])**2).mean()).round(2),'kn | direction mean abs err',dd(A[m,c+1],A[m,1]).mean().round(1),'deg over',int(m.sum()),'h')
for r in rows[-12:]:print(r[0].strftime('%d %HZ'),'obs %4.1f kn %3.0f | hrrr %4.1f %3.0f | rough %4.1f %3.0f | terrain %4.1f %3.0f'%tuple(r[1:]))
