"""Score wind sources against every station with wind in the chart area: HRRR at 1 h and 12 h lead, the
average of HRRR runs 12/14/16/18 h old valid at the same hour, GFS as is, and GFS with the shoreline/terrain
model on top.  Usage: source_eval.py <dir of GFS grib2> <dir of HRRR npz by lead> <obs.json>"""
import numpy as np,glob,sys,math,json,os,datetime as dt,eccodes as ec
from scipy.interpolate import griddata
sys.argv,ARGS=[sys.argv[0],'/dev/null',sys.argv[3]],sys.argv[1:]
_src=open(os.path.dirname(os.path.abspath(__file__))+'/downscale_eval.py').read().split("files=sorted(glob.glob")[0]
exec(_src)                                   # grid, land, fetchW, solver, hourly obs, station cells
GF,LG,_=ARGS;KN=1.94384
def gfs(f):
    Dd={}
    with open(f,'rb') as fh:
        while True:
            g=ec.codes_grib_new_from_file(fh)
            if g is None:break
            Dd[ec.codes_get(g,'shortName')]=ec.codes_get_values(g);Dd['lat']=ec.codes_get_array(g,'latitudes');Dd['lon']=ec.codes_get_array(g,'longitudes');ec.codes_release(g)
    lo=np.where(Dd['lon']>180,Dd['lon']-360,Dd['lon']);return lo,Dd['lat'],Dd['10u']*KN,Dd['10v']*KN,Dd.get('lsm',Dd.get('land'))
def lag(t,lead):
    f=f'{LG}/{t:%Y%m%d%H}_f{lead:02d}.npz'
    if not os.path.exists(f):return None
    d=np.load(f);a=0.622515*np.radians(d['lon']+97.5);return d['lon'],d['lat'],(np.cos(a)*d['u']+np.sin(a)*d['v'])*KN,(-np.sin(a)*d['u']+np.cos(a)*d['v'])*KN
sd=lambda u,v:(math.hypot(u,v),math.degrees(math.atan2(-u,-v))%360)
RLs=(0.5,0.62,0.75,0.9);LFs=(800.,1500.,3000.);Hs=(None,150.,250.,400.);adj={H:(solver(H) if H else None) for H in Hs}
rows={};rec={}
hours=sorted(dt.datetime.strptime(os.path.basename(f)[:10],'%Y%m%d%H') for f in glob.glob(GF+'/*.grib2'))
for t in hours:
    L={l:lag(t,l) for l in (1,12,14,16,18)}
    if any(v is None for v in L.values()):continue
    have=[s for s in ST if t in hourly[s]]
    if not have:continue
    pt=lambda lo,la,u,v:{s:(float(griddata((lo,la),u,(obs[s]['lon'],obs[s]['lat']),method='linear')),float(griddata((lo,la),v,(obs[s]['lon'],obs[s]['lat']),method='linear'))) for s in have}
    P={l:pt(*L[l]) for l in L};lo,la,ug,vg,lm=gfs(f'{GF}/{t:%Y%m%d%H}.grib2');PG=pt(lo,la,ug,vg)
    for s in have:
        o=(s,hourly[s][t][1],hourly[s][t][0]);add=lambda k,u,v:rows.setdefault(k,[]).append(o+sd(u,v))
        add('HRRR 1 h lead',*P[1][s]);add('HRRR 12 h lead',*P[12][s])
        mu=np.mean([P[l][s][0] for l in (12,14,16,18)]);mv=np.mean([P[l][s][1] for l in (12,14,16,18)]);add('HRRR mean of 12/14/16/18 h',mu,mv)
        ms=np.mean([math.hypot(*P[l][s]) for l in (12,14,16,18)]);k=ms/max(math.hypot(mu,mv),.1);add('  same, speeds averaged',mu*k,mv*k)
        add('GFS as is (3-8 h lead)',*PG[s]);add('GFS + HRRR mean, half each',(mu+PG[s][0])/2,(mv+PG[s][1])/2)
    for RL in RLs:
        fac=np.where(lm>0.5,1/RL,1.0);uw=np.nan_to_num(griddata((lo,la),ug*fac,(LON,LAT),method='linear'));vw=np.nan_to_num(griddata((lo,la),vg*fac,(LON,LAT),method='linear'))
        wd=math.degrees(math.atan2(-uw.mean(),-vw.mean()))%360
        for LF in LFs:
            ff=RL+(1-RL)*fetchW(wd,LF);ur,vr=uw*ff,vw*ff
            for H in Hs:
                ut,vt=(ur,vr) if H is None else adj[H](ur,vr);Lr=rec.setdefault((RL,LF,H),[])
                for s in have:Lr.append((s,hourly[s][t][1],hourly[s][t][0])+sd(ut[cell[s]],vt[cell[s]]))
dd=lambda a,b:np.abs((a-b+180)%360-180)
def score(L,sub=None):
    A=np.array([r[1:] for r in L if sub is None or r[0] in sub],float)
    if not len(A):return (float('nan'),)*3
    m=A[:,0]>=4;return float(np.sqrt(((A[:,2]-A[:,0])**2).mean())),float((A[:,2]-A[:,0]).mean()),float(dd(A[m,3],A[m,1]).mean()) if m.sum() else float('nan')
def vec(L,sub=None):
    A=np.array([r[1:] for r in L if sub is None or r[0] in sub],float);r=np.radians
    return float(np.sqrt(((A[:,2]*np.sin(r(A[:,3]))-A[:,0]*np.sin(r(A[:,1])))**2+(A[:,2]*np.cos(r(A[:,3]))-A[:,0]*np.cos(r(A[:,1])))**2).mean()))
MAR=['WPOW1','99S','BMTW1'];n=len(next(iter(rows.values())));print('\n%d station-hours, %d valid hours'%(n,len({1})) if 0 else '\n%d station-hours'%n)
best=min(rec,key=lambda k:score(rec[k])[0]);rows['GFS + land model (best fit)']=rec[best]
print('source'.ljust(30),'speed rmse  bias   dir err  vector rmse | shoreline 3: rmse  bias   dir')
for k,L in rows.items():print(k.ljust(30),'%7.2f  %+6.2f %7.1f %10.2f   |          %7.2f %+6.2f %6.1f'%(score(L)+(vec(L),)+score(L,MAR)))
print('best land-model setting on GFS:',best)
tot={k:0 for k in ('h1','h12','hm','g','gm')};nn=0
for s in ST:
    m=sum(1 for r in rows['GFS as is (3-8 h lead)'] if r[0]==s)
    if not m:continue
    others=[x for x in ST if x!=s];kk=min(rec,key=lambda q:score(rec[q],others)[0]);nn+=m
    for key,L in (('h1',rows['HRRR 1 h lead']),('h12',rows['HRRR 12 h lead']),('hm',rows['HRRR mean of 12/14/16/18 h']),('g',rows['GFS as is (3-8 h lead)']),('gm',rec[kk])):tot[key]+=score(L,[s])[0]**2*m
print('\nleave-one-station-out speed rmse (kn):',{k:round(math.sqrt(v/nn),2) for k,v in tot.items()})
print('\nper station speed rmse / bias:')
for s in ST:print(' ',s.ljust(6),' | '.join('%s %.2f %+.2f'%((k.strip()[:14],)+score(L,[s])[:2]) for k,L in rows.items() if k[0]!=' ' and 'half' not in k))
