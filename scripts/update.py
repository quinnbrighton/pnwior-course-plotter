#!/usr/bin/env python3
"""Refresh the time-dependent data and rebuild the page.

    python3 scripts/update.py --day0 2026-11-13 --days 3
    python3 scripts/update.py --next18        # only the hours the newest hourly HRRR run reaches, wind every 15 minutes

Pulls NOAA station current predictions and the NWS wind forecast for the window,
downloads the newest NOAA Salish Sea model (SSCOFS) forecast run for the daytime
hours it reaches, stores the forecast as a correction to the tidal fit, and
rebuilds pnwior-course-plotter.html. Publishing the page is a separate step.
"""
import argparse,base64,datetime as dt,json,math,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));P=ROOT+'/data/processed';RAW=ROOT+'/data/raw'
TZ=ZoneInfo('America/Los_Angeles');UTC=dt.timezone.utc
ap=argparse.ArgumentParser();ap.add_argument('--day0');ap.add_argument('--next18',action='store_true',help='window = now to the end of the newest hourly HRRR run, 15-minute wind');ap.add_argument('--days',type=int,default=3)
ap.add_argument('--hours',default='7-18',help='local hours to take from the model forecast');ap.add_argument('--skip-build',action='store_true')
A=ap.parse_args();NOWL=dt.datetime.now(TZ)
if A.next18:A.day0=NOWL.date().isoformat();A.days=2 if (NOWL+dt.timedelta(hours=19)).date()>NOWL.date() else 1
elif not A.day0:sys.exit('give --day0 or --next18')
DAY0=dt.date.fromisoformat(A.day0);MID0=dt.datetime.combine(DAY0,dt.time(0),TZ);WIN=None
tiOf=lambda t:round((t-MID0).total_seconds()/900)/2          # chart time index (30 min units, to the quarter hour)
H0,H1=[int(x) for x in A.hours.split('-')]
LAST=DAY0+dt.timedelta(days=A.days-1)
def curl(u,binary=False,t=120):
    r=subprocess.run(['curl','-sS','-m',str(t),'-A','course-plotter',u],capture_output=True)
    return r.stdout if binary else r.stdout.decode('utf-8','replace')
# ---- 1. station predictions, local time, half-hourly
stn=json.load(open(RAW+'/noaa_current_stations.json'));old=json.load(open(P+'/currents.json'));cur=[]
for c in old:
    s=min([x for x in stn['stations'] if x['id']==c['id'] and x.get('depth') is not None],key=lambda x:x['depth'])
    u=f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?begin_date={DAY0:%Y%m%d}&end_date={LAST:%Y%m%d}&station={c['id']}&bin={s['currbin']}&product=currents_predictions&time_zone=lst_ldt&interval=30&units=english&format=json"
    cp=json.loads(curl(u))['current_predictions']['cp'];v=[round(x['Velocity_Major'],2) for x in cp]
    assert len(v)==48*A.days,(c['id'],len(v))
    cur.append(dict(id=c['id'],name=c['name'],lat=c['lat'],lon=c['lon'],depth=c['depth'],fl=cp[0]['meanFloodDir'],eb=cp[0]['meanEbbDir'],t0=cp[0]['Time'],n=len(v),v=v))
json.dump(cur,open(P+'/currents.json','w'),separators=(',',':'));print('currents:',len(cur),'stations,',cur[0]['t0'],'x',cur[0]['n'])
# ---- 2. wind forecast (NWS grid for the start area)
g=json.loads(curl('https://api.weather.gov/gridpoints/SEW/123,72'))['properties']
def expand(key):
    out={}
    for v in g[key]['values']:
        t,dur=v['validTime'].split('/');t0=dt.datetime.fromisoformat(t);m=re.match(r'P(?:(\d+)D)?(?:T(\d+)H)?',dur);h=int(m.group(1) or 0)*24+int(m.group(2) or 0)
        for i in range(h):out[t0+dt.timedelta(hours=i)]=v['value']
    return out
ws,wd,wg=expand('windSpeed'),expand('windDirection'),expand('windGust');rows=[]
for t in sorted(ws):
    lt=t.astimezone(TZ)
    if t in wd and ws[t] is not None and DAY0<=lt.date()<=LAST:
        gq=wg.get(t);rows.append(dict(t=lt.strftime('%Y-%m-%dT%H:%M'),kn=round(ws[t]/1.852),dir=round(wd[t])%360,gust=None if gq is None else round(gq/1.852)))
json.dump(dict(updated=g['updateTime'],rows=rows),open(P+'/wx.json','w'),separators=(',',':'));print('wind:',len(rows),'hours, issued',g['updateTime'])
# ---- 2b. HRRR 3 km wind field (NOMADS subset), hourly, earth-relative
hr=dict(run=None,ti=[],nx=0,ny=0)
try:
    import eccodes as ec
    from scipy.interpolate import griddata
    NOM='https://nomads.ncep.noaa.gov/cgi-bin/filter_hrrr_2d.pl?dir=%2Fhrrr.{d}%2Fconus&file=hrrr.t{h:02d}z.wrfsfcf{f:02d}.grib2&var_UGRD=on&var_VGRD=on&var_GUST=on&lev_10_m_above_ground=on&lev_80_m_above_ground=on&lev_surface=on&subregion=&toplat=48.15&leftlon=-122.95&rightlon=-122.05&bottomlat=47.2'
    nowu=dt.datetime.now(UTC).replace(minute=0,second=0,microsecond=0);hc=nowu.replace(hour=nowu.hour//6*6);hrun=None
    for _ in range(6):
        if len(curl(NOM.format(d=hc.strftime('%Y%m%d'),h=hc.hour,f=48),True,60))>2000:hrun=hc;break
        hc-=dt.timedelta(hours=6)
    def decode(buf):
        import tempfile
        D={}
        with tempfile.NamedTemporaryFile(suffix='.grib2') as tf:
            tf.write(buf);tf.flush()
            with open(tf.name,'rb') as fh:
                while True:
                    g=ec.codes_grib_new_from_file(fh)
                    if g is None:break
                    D[ec.codes_get(g,'shortName')]=ec.codes_get_values(g);D['lat']=ec.codes_get_array(g,'latitudes');D['lon']=ec.codes_get_array(g,'longitudes');ec.codes_release(g)
        return D
    LON0,LAT0,DLON,DLAT,NX,NY=-122.72,47.34,0.03,0.02,17,34
    gx,gy=np.meshgrid(LON0+DLON*np.arange(NX),LAT0+DLAT*np.arange(NY))
    def frame(w):
        ti,lead=w
        for _ in range(3):
            buf=curl(NOM.format(d=hrun.strftime('%Y%m%d'),h=hrun.hour,f=lead),True,90)
            if len(buf)<2000:continue
            try:
                D=decode(buf);lo=np.where(D['lon']>180,D['lon']-360,D['lon']);a=0.622515*np.radians(lo+97.5)   # Lambert grid to true north
                ue=np.cos(a)*D['10u']+np.sin(a)*D['10v'];ve=-np.sin(a)*D['10u']+np.cos(a)*D['10v']
                f=lambda z:np.round(griddata((lo,D['lat']),z*1.94384,(gx,gy),method='linear')*10).astype(int).ravel().tolist()
                u8=np.cos(a)*D['u']+np.sin(a)*D['v'];v8=-np.sin(a)*D['u']+np.cos(a)*D['v']   # 80 m wind, for the shear map
                return ti,f(ue),f(ve),f(D['gust']),f(u8),f(v8)
            except Exception as e:err=e
        return ti,None,None,None,None,None
    SUB=NOM.replace('filter_hrrr_2d.pl','filter_hrrr_sub.pl').replace('wrfsfcf','wrfsubhf');hc=nowu;srun=None
    for _ in range(8):
        if len(curl(SUB.format(d=hc.strftime('%Y%m%d'),h=hc.hour,f=18),True,60))>2000:srun=hc;break
        hc-=dt.timedelta(hours=1)
    def sub(lead):
        import tempfile
        for _ in range(3):
            buf=curl(SUB.format(d=srun.strftime('%Y%m%d'),h=srun.hour,f=lead),True,90)
            if len(buf)<2000:continue
            try:
                S={}
                with tempfile.NamedTemporaryFile(suffix='.grib2') as tf:
                    tf.write(buf);tf.flush()
                    with open(tf.name,'rb') as fh:
                        while True:
                            g=ec.codes_grib_new_from_file(fh)
                            if g is None:break
                            ec.codes_set(g,'stepUnits','m');es=str(ec.codes_get(g,'endStep'));D=S.setdefault(int(es[:-1]) if es.endswith('m') else int(es[:-1])*60 if es.endswith('h') else int(es),{})
                            if ec.codes_get(g,'stepType')=='instant':D[ec.codes_get(g,'shortName')]=ec.codes_get_values(g);D['lat']=ec.codes_get_array(g,'latitudes');D['lon']=ec.codes_get_array(g,'longitudes')
                            ec.codes_release(g)
                out=[]
                for m,D in sorted(S.items()):
                    lo=np.where(D['lon']>180,D['lon']-360,D['lon']);a=0.622515*np.radians(lo+97.5);f=lambda z:np.round(griddata((lo,D['lat']),z*1.94384,(gx,gy),method='linear')*10).astype(int).ravel().tolist()
                    rot=lambda u,v:(f(np.cos(a)*u+np.sin(a)*v),f(-np.sin(a)*u+np.cos(a)*v));u1,v1=rot(D['10u'],D['10v']);u8,v8=rot(D['u'],D['v'])
                    out.append((tiOf(srun+dt.timedelta(minutes=m)),u1,v1,f(D['gust']),u8,v8))
                return out
            except Exception as e:print('  hrrr sub',lead,repr(e)[:150])
        return []
    if A.next18:
        if srun is not None:
            with ThreadPoolExecutor(3) as ex:fr=[x for L in ex.map(sub,range(1,19)) for x in L]
            fr.sort(key=lambda f:f[0]);t0=max(fr[0][0],math.floor(tiOf(NOWL)));fr=[f for f in fr if f[0]>=t0-0.5]
            WIN=[float(t0),float(fr[-1][0])]
            hr=dict(run=f'{srun:%Y-%m-%d %H}:00 UTC',lon0=LON0,lat0=LAT0,dlon=DLON,dlat=DLAT,nx=NX,ny=NY,ti=[f[0] for f in fr],u=[f[1] for f in fr],v=[f[2] for f in fr],g=[f[3] for f in fr],u8=[f[4] for f in fr],v8=[f[5] for f in fr])
            print(f'hrrr: hourly run {srun:%Y-%m-%d %Hz}, {len(fr)} frames at 15 minutes, chart window {WIN}')
        else:print('hrrr: no hourly run found')
    elif hrun is not None:
        want=[]
        for d in range(A.days):
            for h in range(24):
                lt=dt.datetime.combine(DAY0+dt.timedelta(days=d),dt.time(h),TZ);lead=round((lt.astimezone(UTC)-hrun).total_seconds()/3600)
                if 1<=lead<=48:want.append((d*48+h*2,lead))
        with ThreadPoolExecutor(3) as ex:fr=[f for f in ex.map(frame,want) if f[1] is not None]
        fr.sort(key=lambda f:f[0]);note=''
        if srun is not None and srun>=hrun:      # the hours the newest hourly run reaches: replace with its 15-minute frames
            with ThreadPoolExecutor(3) as ex:sf=[x for L in ex.map(sub,range(1,19)) for x in L if 0<=x[0]<=48*A.days-1]
            if sf:
                a0,a1=min(x[0] for x in sf),max(x[0] for x in sf);fr=sorted([f for f in fr if f[0]<a0 or f[0]>a1]+sf,key=lambda f:f[0])
                note=f'; first hours from the {srun:%H}:00 UTC hourly run at 15 minutes';print(f'hrrr: {len(sf)} frames at 15 minutes from the {srun:%Y-%m-%d %Hz} run, chart times {a0} to {a1}')
        hr=dict(run=f'{hrun:%Y-%m-%d %H}:00 UTC'+note,lon0=LON0,lat0=LAT0,dlon=DLON,dlat=DLAT,nx=NX,ny=NY,ti=[f[0] for f in fr],u=[f[1] for f in fr],v=[f[2] for f in fr],g=[f[3] for f in fr],u8=[f[4] for f in fr],v8=[f[5] for f in fr])
        print(f'hrrr: run {hrun:%Y-%m-%d %Hz}, {len(fr)} of {len(want)} hourly frames')
    else:print('hrrr: no 48-hour run found; page will use the manual wind')
except Exception as e:print('hrrr: skipped,',repr(e)[:200])
json.dump(hr,open(P+'/hrrr.json','w'),separators=(',',':'))
# ---- 3. newest model run and the frames it offers for the window
sel=np.load(RAW+'/sscofs/sel_index.npz');i0,i1,rel=int(sel['i0']),int(sel['i1']),sel['rel']
BASE='https://opendap.co-ops.nos.noaa.gov/thredds/dodsC/NOAA/SSCOFS/MODELS'
def url(run,kind,n):return f"{BASE}/{run:%Y/%m/%d}/sscofs.t{run:%H}z.{run:%Y%m%d}.fields.{kind}{n:03d}.nc"
now=dt.datetime.now(UTC).replace(minute=0,second=0,microsecond=0);run=None
c=now.replace(hour=(now.hour-3)//6*6+3) if now.hour>=3 else (now-dt.timedelta(days=1)).replace(hour=21)
for _ in range(8):
    if 'Dataset' in curl(url(c,'f',72)+'.dds',t=40):run=c;break
    c-=dt.timedelta(hours=6)
fm=json.load(open(P+'/field_modes.json'));N=fm['n'];frames=[]
if run is None:print('model: no complete forecast run found; page will use the tidal fit only')
else:
    want=[]
    for d in range(A.days):
        for h in (range(24) if WIN else range(H0,H1+1)):
            lt=dt.datetime.combine(DAY0+dt.timedelta(days=d),dt.time(h),TZ);lead=round((lt.astimezone(UTC)-run).total_seconds()/3600)
            if 1<=lead<=72 and (not WIN or WIN[0]-2<=d*48+h*2<=WIN[1]+2):want.append((d*48+h*2,lead))
    def get(w):
        ti,lead=w;u=url(run,'f',lead)+f".dods?time,u%5B0%5D%5B0%5D%5B{i0}:{i1}%5D,v%5B0%5D%5B0%5D%5B{i0}:{i1}%5D"
        for _ in range(3):
            b=curl(u,True,240);k=b.find(b'Data:\n')
            if k<0:continue
            try:
                o=k+6;n=int.from_bytes(b[o:o+4],'big');o+=8+8*n
                n=int.from_bytes(b[o:o+4],'big');U=np.frombuffer(b,'>f4',n,o+8);o+=8+4*n
                n=int.from_bytes(b[o:o+4],'big');V=np.frombuffer(b,'>f4',n,o+8)
                if len(U)==i1-i0+1==len(V):return ti,np.concatenate([U[rel],V[rel]]).astype('f4')*1.94384
            except Exception:pass
        return ti,None
    with ThreadPoolExecutor(6) as ex:frames=[f for f in ex.map(get,want) if f[1] is not None]
    print(f'model: run {run:%Y-%m-%d %Hz}, {len(frames)} of {len(want)} frames downloaded')
# ---- 4. forecast minus tidal fit, compressed into spatial modes
out=dict(run=None,ti=[],k=0,sc=[],coef=[],q='')
if frames:
    frames.sort(key=lambda f:f[0]);ti=[f[0] for f in frames];Y=np.array([f[1] for f in frames])
    Q=np.frombuffer(base64.b64decode(fm['q']),'i1').reshape(fm['k'],2*N).astype('f4');C=np.array(fm['c']);sc=np.array(fm['sc']);byid={c['id']:c for c in cur};NT=cur[0]['n']
    def sv(w,t):t=min(max(t,0),NT-1);return byid[w]['v'][int(t)]      # same clamping as the page
    def amp(t):
        x=[1.0]
        for w in fm['stn']:
            x+=[sv(w,t+2*l) for l in fm['lags']];a=sv(w,t);x.append(a*abs(a))
        return (np.array(x)@C)*sc
    Rz=Y-np.array([amp(t) for t in ti])@Q
    Uu,Sg,Vt=np.linalg.svd(Rz,full_matrices=False);K=len(ti)                  # keep every mode: exact up to rounding
    s2=np.abs(Vt[:K]).max(1)/127;Qi=np.round(Vt[:K]/s2[:,None]).astype('i1');coef=Uu[:,:K]*Sg[:K]
    rec=np.array([amp(t) for t in ti])@Q+coef@(Qi*s2[:,None])
    print('model: tidal fit alone explains',round(1-(Rz**2).sum()/((Y-Y.mean(0))**2).sum(),2),'of these frames; stored forecast rms error kn',float(np.sqrt(((rec-Y)**2).mean()).round(3)))
    out=dict(run=f'{run:%Y-%m-%d %H}:00 UTC',ti=ti,k=K,sc=[float(x) for x in s2],coef=np.round(coef,4).tolist(),q=base64.b64encode(Qi.tobytes()).decode())
    lab=lambda t:(DAY0+dt.timedelta(days=t//48)).strftime('%a %d')+f' {t%48//2:02d}:00'
    print('model: live forecast covers',lab(ti[0]),'to',lab(ti[-1]))
json.dump(out,open(P+'/forecast_modes.json','w'),separators=(',',':'))
json.dump(dict(day0=A.day0,days=A.days,win=WIN,hrun=hr.get('run'),built=dt.datetime.now(TZ).strftime('%a %d %b %H:%M %Z')),open(P+'/window.json','w'))
# ---- 5. rebuild
if not A.skip_build:
    for s,a in (('build.py',[P]),('build2.py',[P]),('build3.py',[]),('build4.py',[]),('build5.py',[]),('build6.py',[]),('build7.py',[]),('build8.py',[]),('build8b.py',[]),('build8c.py',[]),('build8d.py',[]),('build8e.py',[]),('build8f.py',[]),('build8g.py',[]),('build8h.py',[]),('build8i.py',[]),('build9.py',[]),('build10.py',[]),('build11.py',[]),('build12.py',[]),('build13.py',[]),('build14.py',[]),('build15.py',[]),('build16.py',[]),('build17.py',[]),('build18.py',[]),('build19.py',[]),('build20.py',[]),('build21.py',[]),('build22.py',[]),('build23.py',[]),('build24.py',[]),('build_site.py',[]),('build_lore.py',[])):
        r=subprocess.run([sys.executable,'-I',ROOT+'/scripts/'+s]+a,capture_output=True,text=True)
        if r.returncode:sys.exit(s+' failed:\n'+r.stderr[-2000:])
    print('page rebuilt:',os.path.getsize(ROOT+'/pnwior-course-plotter.html'),'bytes')
