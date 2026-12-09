"""Forecast at the start area for the regatta days from the newest complete GFS run (hourly, 0.25 degree) and the
newest 48-hour HRRR run (3 km), plus the twelve routed courses read from the built plotter.
Writes data/processed/pdf_data.json.   Usage: pdf_data.py [first day YYYY-MM-DD] [days]"""
import subprocess,datetime as dt,sys,os,json,math,tempfile,numpy as np,eccodes as ec
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
from scipy.interpolate import griddata
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));TZ=ZoneInfo('America/Los_Angeles');UTC=dt.timezone.utc
D0=dt.date.fromisoformat(sys.argv[1]) if len(sys.argv)>1 else dt.date(2026,11,13);ND=int(sys.argv[2]) if len(sys.argv)>2 else 3
LAT,LON=47.6875,-122.4167
T0=dt.datetime.combine(D0,dt.time(0),TZ).astimezone(UTC);HOURS=[T0+dt.timedelta(hours=h) for h in range(24*ND+1)]
def curl(u,t=90):return subprocess.run(['curl','-sS','-m',str(t),'-A','course-plotter',u],capture_output=True).stdout
G='https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25_1hr.pl?dir=%2Fgfs.{d}%2F{h:02d}%2Fatmos&file=gfs.t{h:02d}z.pgrb2.0p25.f{f:03d}&var_UGRD=on&var_VGRD=on&var_GUST=on&var_TMP=on&var_PRATE=on&var_TCDC=on&var_PRMSL=on&lev_10_m_above_ground=on&lev_surface=on&lev_2_m_above_ground=on&lev_entire_atmosphere=on&lev_mean_sea_level=on&subregion=&toplat=48.5&leftlon=-123.5&rightlon=-121.5&bottomlat=46.75'
H='https://nomads.ncep.noaa.gov/cgi-bin/filter_hrrr_2d.pl?dir=%2Fhrrr.{d}%2Fconus&file=hrrr.t{h:02d}z.wrfsfcf{f:02d}.grib2&var_UGRD=on&var_VGRD=on&var_GUST=on&var_TMP=on&var_PRATE=on&var_TCDC=on&var_MSLMA=on&lev_10_m_above_ground=on&lev_surface=on&lev_2_m_above_ground=on&lev_entire_atmosphere=on&lev_mean_sea_level=on&subregion=&toplat=47.95&leftlon=-122.75&rightlon=-122.1&bottomlat=47.4'
def newest(tpl,step,last):
    now=dt.datetime.now(UTC).replace(minute=0,second=0,microsecond=0);c=now.replace(hour=now.hour//step*step)
    for _ in range(8):
        if curl(tpl.format(d=c.strftime('%Y%m%d'),h=c.hour,f=last),60)[:4]==b'GRIB':return c
        c-=dt.timedelta(hours=step)
def decode(buf):
    D={}
    with tempfile.NamedTemporaryFile(suffix='.grib2') as tf:
        tf.write(buf);tf.flush()
        with open(tf.name,'rb') as fh:
            while True:
                g=ec.codes_grib_new_from_file(fh)
                if g is None:break
                k=ec.codes_get(g,'shortName')+'@'+ec.codes_get(g,'typeOfLevel');D[k]=ec.codes_get_values(g);D['lat']=ec.codes_get_array(g,'latitudes');D['lon']=ec.codes_get_array(g,'longitudes');ec.codes_release(g)
    return D
def point(D,rot):
    lo=np.where(D['lon']>180,D['lon']-360,D['lon']);la=D['lat'];at=lambda z:float(griddata((lo,la),z,(LON,LAT),method='linear'))
    pick=lambda *names:next((D[k] for n in names for k in D if k.startswith(n+'@')),None)
    u,v=pick('10u'),pick('10v')
    if rot:a=0.622515*np.radians(lo+97.5);u,v=np.cos(a)*u+np.sin(a)*v,-np.sin(a)*u+np.cos(a)*v
    ue,ve=at(u),at(v);o=dict(kn=round(math.hypot(ue,ve)*1.94384,1),dir=round(math.degrees(math.atan2(-ue,-ve))%360))
    for key,names,f in (('gust',('gust',),lambda x:x*1.94384),('tc',('2t',),lambda x:x-273.15),('rain',('prate',),lambda x:x*3600),('cloud',('tcc',),lambda x:x),('hpa',('prmsl','mslma'),lambda x:x/100)):
        z=pick(*names);o[key]=None if z is None else round(f(at(z)),1)
    return o
def series(tpl,run,rot,maxlead):
    jobs=[(i,int((t-run).total_seconds()//3600)) for i,t in enumerate(HOURS) if 1<=(t-run).total_seconds()/3600<=maxlead]
    def one(j):
        i,lead=j
        for _ in range(3):
            b=curl(tpl.format(d=run.strftime('%Y%m%d'),h=run.hour,f=lead))
            if b[:4]==b'GRIB':
                try:return i,point(decode(b),rot)
                except Exception as e:err=e
        return i,None
    with ThreadPoolExecutor(4) as ex:return {i:o for i,o in ex.map(one,jobs) if o}
grun=newest(G,6,120);hrun=newest(H,6,48)
gfs=series(G,grun,False,120);hrrr=series(H,hrun,True,48)
print('gfs run',grun,len(gfs),'hours | hrrr run',hrun,len(hrrr),'hours')
out=dict(day0=D0.isoformat(),days=ND,lat=LAT,lon=LON,gfsRun=grun.strftime('%a %d %b %H:%M UTC'),hrrrRun=hrun.strftime('%a %d %b %H:%M UTC'),made=dt.datetime.now(TZ).strftime('%a %d %b %H:%M %Z'),
 gfs=[gfs.get(i) for i in range(len(HOURS))],hrrr=[hrrr.get(i) for i in range(len(HOURS))])
json.dump(out,open(R+'/data/processed/pdf_forecast.json','w'),separators=(',',':'))
for i in (10,34,58):
    print(HOURS[i].astimezone(TZ).strftime('%a %H:%M'),'GFS',gfs.get(i),'| HRRR',hrrr.get(i))
