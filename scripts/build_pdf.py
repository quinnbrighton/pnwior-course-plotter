"""One-page PDF: the twelve courses as small charts, with the GFS and HRRR forecast for the regatta days beneath.
Usage: build_pdf.py [first day YYYY-MM-DD] [days]   (runs pdf_data.py first unless --keep-data)"""
import json,math,os,sys,subprocess,io,base64,datetime as dt,time
import numpy as np,tifffile
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));args=[a for a in sys.argv[1:] if not a.startswith('--')]
if '--keep-data' not in sys.argv:subprocess.run([sys.executable,R+'/scripts/pdf_data.py']+args,check=True)
F=json.load(open(R+'/data/processed/pdf_forecast.json'));D0=dt.date.fromisoformat(F['day0']);ND=F['days']
WN=json.load(open(R+'/data/processed/window.json'));ti=((D0-dt.date.fromisoformat(WN['day0'])).days*48+20)
srv=subprocess.Popen([sys.executable,'-m','http.server','8799','--directory',R+'/docs'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1.2)
try:subprocess.run(['node',R+'/scripts/pdf_routes.js','8799',str(max(0,ti)),R+'/data/processed/pdf_routes.json'],check=True,cwd=R)
finally:srv.terminate()
RT=json.load(open(R+'/data/processed/pdf_routes.json'));C=json.load(open(R+'/data/processed/chart.json'))
LAT0,LAT1,LON0,LON1=47.365,48.015,-122.755,-122.205;CK=math.cos(math.radians(47.68));X=lambda lo:(lo-LON0)*60*CK;Y=lambda la:(LAT1-la)*60;W,H=X(LON1),Y(LAT0)
# land from the elevation model, coast from the chart
E=tifffile.imread(R+'/data/raw/ncei_dem_1arcsec.tif');r0,r1,c0,c1=int((48.02-LAT1)*3600),int((48.02-LAT0)*3600),int((LON0+122.76)*3600),int((LON1+122.76)*3600)
m=(E[r0:r1,c0:c1]>1.0);m=m[:m.shape[0]//2*2,:m.shape[1]//2*2].reshape(m.shape[0]//2,2,m.shape[1]//2,2).mean((1,3))
im=np.zeros(m.shape+(4,),'u1');im[...,0],im[...,1],im[...,2]=236,226,196;im[...,3]=(m*255).round();buf=io.BytesIO();Image.fromarray(im,'RGBA').save(buf,'PNG',optimize=True)
LAND='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
def ring(r):
    x,y=r[0],r[1];pts=[(x/1e5,y/1e5)]
    for i in range(2,len(r),2):x+=r[i];y+=r[i+1];pts.append((x/1e5,y/1e5))
    return pts
def pth(pts):
    o=[];last=None
    for lo,la in pts:
        p=(round(X(lo),2),round(Y(la),2))
        if last is None or abs(p[0]-last[0])+abs(p[1]-last[1])>=0.03:o.append(p);last=p
    return 'M'+'L'.join(f'{a} {b}' for a,b in o) if len(o)>1 else ''
coast=''.join(pth(ring(r)) for poly in C['land'] for r in poly if any(LON0<lo<LON1 and LAT0<la<LAT1 for lo,la in ring(r)))
COL=['#b3261e','#c2571c','#8a6d00','#3d7a1f','#0b7f74','#1f6fa8','#2f57b8','#5b3fb0','#8a3fa6','#b0267e','#6b4a2b','#37474f']
PW,PH=1.86,1.60   # panel drawing size in inches
def panel(c,i):
    pts=[(X(p['lon']),Y(p['lat'])) for p in c['pts']];xs=[p[0] for p in pts];ys=[p[1] for p in pts]
    cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2;w=max(max(xs)-min(xs),0.6);h=max(max(ys)-min(ys),0.6);k=max(w/PW,h/PH)*1.32;vw,vh=PW*k,PH*k;u=k/96   # u: chart miles per CSS pixel
    x0,y0=cx-vw/2,cy-vh/2;col=COL[i];s=f'<svg viewBox="{x0:.3f} {y0:.3f} {vw:.3f} {vh:.3f}" width="{PW}in" height="{PH}in"><rect x="{x0}" y="{y0}" width="{vw}" height="{vh}" fill="#eef0ee"/><rect x="0" y="0" width="{W:.3f}" height="{H:.3f}" fill="#e6eff3"/><use href="#land"/><use href="#coast" stroke-width="{0.6*u:.4f}"/>'
    s+=f'<path d="M'+'L'.join(f'{a:.3f} {b:.3f}' for a,b in pts)+f'" fill="none" stroke="{col}" stroke-width="{2.2*u:.4f}" stroke-linejoin="round" stroke-linecap="round"/>'
    # direction ticks along the route
    acc=0;nxt=0.5
    for (a,b),(c2,d) in zip(pts,pts[1:]):
        L=math.hypot(c2-a,d-b)
        while L>0 and acc+L>=nxt*sum(math.hypot(q[0]-p_[0],q[1]-p_[1]) for p_,q in zip(pts,pts[1:])) and nxt<1.6:
            tot=sum(math.hypot(q[0]-p_[0],q[1]-p_[1]) for p_,q in zip(pts,pts[1:]));f=(nxt*tot-acc)/L;px_,py_=a+(c2-a)*f,b+(d-b)*f;ang=math.degrees(math.atan2(d-b,c2-a))
            s+=f'<path transform="translate({px_:.3f} {py_:.3f}) rotate({ang:.1f}) scale({u:.5f})" d="M-5 -4L4 0L-5 4Z" fill="{col}"/>';nxt+=1.0
        acc+=L
    seen={}
    for p,(x,y) in zip(c['pts'],pts):
        if not p['k'] or p['k'] in seen:continue
        seen[p['k']]=1;st_=p['k']=='S';lab=('Start / Finish' if st_ else p['name']+(' (set on the day)' if p['temp'] else ''));right=x<cx
        s+=f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{(4.2 if st_ else 3.4)*u:.4f}" fill="{"#17262f" if st_ else "#fff"}" stroke="#17262f" stroke-width="{1.1*u:.4f}"/>'
        s+=f'<text x="{x+(7 if right else -7)*u:.3f}" y="{y+3*u:.3f}" font-size="{7.6*u:.4f}" text-anchor="{"start" if right else "end"}" font-weight="600" fill="#17262f" stroke="#e6eff3" stroke-width="{2.2*u:.4f}" paint-order="stroke">{lab}</text>'
    nm=next(v for v in (5,2,1,0.5) if v/u<=58);s+=f'<path d="M{x0+6*u:.3f} {y0+vh-7*u:.3f}h{nm:.3f}" stroke="#17262f" stroke-width="{1.4*u:.4f}"/><text x="{x0+6*u:.3f}" y="{y0+vh-10*u:.3f}" font-size="{6.6*u:.4f}" fill="#17262f">{nm:g} nm</text>'
    return f'<figure><figcaption><b style="color:{col}">{c["id"]}</b> {c["name"]}<span>{c["nm"]:.1f} nm</span></figcaption>{s}</svg></figure>'
panels=''.join(panel(c,i) for i,c in enumerate(RT['courses']))
# ---- forecast
G,Hh=F['gfs'],F['hrrr'];NH=24*ND;FW,FH=744,104;ml,mr,mt,mb=30,8,10,18;iw,ih=FW-ml-mr,FH-mt-mb
vmax=max([o[k] for o in G+Hh if o for k in ('kn','gust') if o.get(k) is not None]+[10]);vmax=math.ceil(vmax/5)*5
fx=lambda h:ml+h/NH*iw;fy=lambda v:mt+ih-(v/vmax)*ih
def line(S,key):
    d='';pen=False
    for h,o in enumerate(S):
        if o and o.get(key) is not None:d+=('L' if pen else 'M')+f'{fx(h):.1f} {fy(o[key]):.1f}';pen=True
        else:pen=False
    return d
days=[(D0+dt.timedelta(days=i)) for i in range(ND)];ch=f'<svg viewBox="0 0 {FW} {FH}" style="display:block;flex:none;width:7.74in;height:{7.74*FH/FW:.3f}in" role="img" aria-label="Wind speed forecast">'
for i in range(ND):ch+=f'<rect x="{fx(i*24+9):.1f}" y="{mt}" width="{fx(8)-fx(0):.1f}" height="{ih}" fill="#f3ecd2"/>'
for v in range(0,vmax+1,5):ch+=f'<line x1="{ml}" x2="{FW-mr}" y1="{fy(v):.1f}" y2="{fy(v):.1f}" stroke="#d3dde1" stroke-width="0.6"/><text x="{ml-4}" y="{fy(v)+3:.1f}" font-size="8" text-anchor="end" fill="#566a75">{v}</text>'
for h in range(0,NH+1,6):
    ch+=f'<line x1="{fx(h):.1f}" x2="{fx(h):.1f}" y1="{mt}" y2="{mt+ih}" stroke="{"#17262f" if h%24==0 else "#d3dde1"}" stroke-width="{0.9 if h%24==0 else 0.5}"/>'
    if h<NH:ch+=f'<text x="{fx(h)+2:.1f}" y="{FH-6}" font-size="8" fill="#566a75">{(days[h//24].strftime("%a %-d · ") if h%24==0 else "")}{h%24:02d}:00</text>'
ch+=f'<text x="4" y="{mt+4}" font-size="8" fill="#566a75">kn</text>'
ch+=f'<path d="{line(G,"gust")}" fill="none" stroke="#2f57b8" stroke-width="1.1" stroke-dasharray="3 2.5"/><path d="{line(G,"kn")}" fill="none" stroke="#2f57b8" stroke-width="2"/>'
ch+=f'<path d="{line(Hh,"gust")}" fill="none" stroke="#c2571c" stroke-width="1.1" stroke-dasharray="3 2.5"/><path d="{line(Hh,"kn")}" fill="none" stroke="#c2571c" stroke-width="2.2"/></svg>'
def mini(title,key,unit,conv=lambda x:x,bars=False,lo0=None,fmt='{:.0f}',hi0=None):
    MW,MH=182,74;l,r,t,b=24,4,13,11;w_,h_=MW-l-r,MH-t-b;vals=[conv(o[key]) for S in (G,Hh) for o in S if o and o.get(key) is not None]
    if not vals:return''
    lo,hi=(min(vals),max(vals));lo=lo0 if lo0 is not None else lo
    if hi-lo<1e-6:hi=lo+1
    pad=0 if lo0 is not None else (hi-lo)*0.08;lo-=pad;hi=hi0 if hi0 is not None else hi+(hi-lo)*0.08;xx=lambda h:l+h/NH*w_;yy=lambda v:t+h_-(v-lo)/(hi-lo)*h_
    o=f'<svg viewBox="0 0 {MW} {MH}" style="display:block;flex:none;width:1.9in;height:{1.9*MH/MW:.3f}in"><text x="0" y="8" font-size="8" font-weight="700" fill="#17262f">{title}</text><text x="{MW-r}" y="8" font-size="7" text-anchor="end" fill="#566a75">{unit}</text>'
    for i in range(ND):o+=f'<rect x="{xx(i*24+9):.1f}" y="{t}" width="{xx(8)-xx(0):.1f}" height="{h_}" fill="#f3ecd2"/>'
    for v in (lo,hi):o+=f'<line x1="{l}" x2="{MW-r}" y1="{yy(v):.1f}" y2="{yy(v):.1f}" stroke="#d3dde1" stroke-width="0.5"/><text x="{l-3}" y="{yy(v)+2.5:.1f}" font-size="6.5" text-anchor="end" fill="#566a75">{fmt.format(v)}</text>'
    for i in range(ND+1):o+=f'<line x1="{xx(i*24):.1f}" x2="{xx(i*24):.1f}" y1="{t}" y2="{t+h_}" stroke="#17262f" stroke-width="0.6"/>'+(f'<text x="{xx(i*24)+2:.1f}" y="{MH-2}" font-size="6.5" fill="#566a75">{days[i].strftime("%a")}</text>' if i<ND else '')
    def ln(S):
        d='';pen=False
        for h,q in enumerate(S):
            if q and q.get(key) is not None:d+=('L' if pen else 'M')+f'{xx(h):.1f} {yy(conv(q[key])):.1f}';pen=True
            else:pen=False
        return d
    if bars:
        for h,q in enumerate(G):
            if q and q.get(key) and conv(q[key])>0:o+=f'<rect x="{xx(h)-0.9:.1f}" y="{yy(conv(q[key])):.1f}" width="1.8" height="{t+h_-yy(conv(q[key])):.1f}" fill="#2f57b8"/>'
        o+=f'<path d="{ln(Hh)}" fill="none" stroke="#c2571c" stroke-width="1.4"/>'
    else:o+=f'<path d="{ln(G)}" fill="none" stroke="#2f57b8" stroke-width="1.5"/><path d="{ln(Hh)}" fill="none" stroke="#c2571c" stroke-width="1.6"/>'
    return o+'</svg>'
days=[(D0+dt.timedelta(days=i)) for i in range(ND)]
minis='<div class="minis">'+mini('Temperature','tc','°F',lambda c:c*9/5+32)+mini('Rain','rain','inches per hour',lambda m_:m_/25.4,bars=True,lo0=0,fmt='{:.2f}')+mini('Cloud cover','cloud','%',lo0=0,hi0=100)+mini('Pressure','hpa','mb')+'</div>'
comp=lambda d:['N','NNE','NE','ENE','E','ESE','SE','SSE','S','SSW','SW','WSW','W','WNW','NW','NNW'][int((d%360)/22.5+0.5)%16]
arrow=lambda d,col:f'<svg viewBox="-8 -8 16 16" width="11" height="11"><g transform="rotate({d+180})"><path d="M0 6V-4M-3.2 -1L0 -6.5L3.2 -1" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g></svg>'
cols=list(range(0,NH,3));th='<tr><th></th>'+''.join(f'<th class="{"d" if h%24==0 else ""}{" r" if 9<=h%24<=17 else ""}">{(days[h//24].strftime("%a")+" " if h%24==0 else "")}{h%24:02d}</th>' for h in cols)+'</tr>'
def row(lab,fn,cls=''):
    return f'<tr class="{cls}"><th>{lab}</th>'+''.join(f'<td class="{"d" if h%24==0 else ""}{" r" if 9<=h%24<=17 else ""}">{fn(h)}</td>' for h in cols)+'</tr>'
w=lambda S,col:(lambda h:(arrow(S[h]['dir'],col)+f'<br>{comp(S[h]["dir"])}<br><b>{S[h]["kn"]:.0f}</b>'+(f' g{S[h]["gust"]:.0f}' if S[h].get('gust') is not None else '')) if S[h] else '·')
val=lambda key,fmt,f=lambda x:x:(lambda h:fmt.format(f(G[h][key])) if G[h] and G[h].get(key) is not None else '·')
tbl='<table>'+th+row('GFS wind<br>kn, gust',w(G,'#2f57b8'),'g')+row('HRRR wind<br>kn, gust',w(Hh,'#c2571c'),'h')+row('Temp °F',val('tc','{:.0f}',lambda c:c*9/5+32))+row('Rain in/h',lambda h:(lambda v:'–' if v<0.005 else f'{v:.2f}')(G[h]['rain']/25.4) if G[h] and G[h].get('rain') is not None else '·')+row('Cloud %',val('cloud','{:.0f}'))+row('Pressure mb',val('hpa','{:.0f}'))+'</table>'
hlast=max([h for h,o in enumerate(Hh) if o] or [0]);hend=(dt.datetime.combine(D0,dt.time(0))+dt.timedelta(hours=hlast)).strftime('%a %H:%M') if any(Hh) else None
html=f'''<!doctype html><html><head><meta charset="utf-8"><title>PNWIOR courses and forecast</title><style>
@page{{size:Letter;margin:0}}*{{box-sizing:border-box}}body{{margin:0;font:9px/1.3 "Liberation Sans",Arial,Helvetica,sans-serif;color:#17262f}}
.page{{width:8.5in;height:11in;padding:.32in .38in .28in;display:flex;flex-direction:column;gap:6px}}
h1{{font-size:17px;margin:0;letter-spacing:.01em}}.sub{{color:#566a75;font-size:8.6px;margin:1px 0 0}}
.grid{{display:grid;grid-template-columns:repeat(4,{PW}in);gap:5px 6px;justify-content:space-between}}
figure{{margin:0}}figcaption{{font-size:8.6px;display:flex;gap:4px;align-items:baseline;white-space:nowrap;overflow:hidden;margin-bottom:1px}}figcaption b{{font-size:11px}}figcaption span{{margin-left:auto;color:#566a75;font-variant-numeric:tabular-nums;padding-left:4px}}
figure svg{{display:block;border:0.6px solid #9fb0b8}}
h2{{font-size:11px;margin:4px 0 0;border-top:1.4px solid #17262f;padding-top:4px}}.key{{display:flex;gap:12px;flex-wrap:wrap;color:#566a75;font-size:8.2px;align-items:center}}.key i{{display:inline-block;width:18px;height:0;border-top:2px solid;vertical-align:middle;margin-right:4px}}.key i.dash{{border-top-style:dashed;border-top-width:1.2px}}.key u{{display:inline-block;width:12px;height:8px;background:#f3ecd2;vertical-align:middle;margin-right:4px;text-decoration:none}}
table{{border-collapse:collapse;width:100%;font-size:7.4px;font-variant-numeric:tabular-nums;table-layout:fixed}}th,td{{padding:1.5px 0;text-align:center;border-bottom:0.5px solid #d3dde1;line-height:1.15}}tr>th:first-child{{width:54px;text-align:left;font-weight:600;color:#566a75}}thead th{{}}td.d,th.d{{border-left:0.9px solid #17262f}}td.r,th.r{{background:#f3ecd2}}tr.g b{{color:#2f57b8}}tr.h b{{color:#c2571c}}td b{{font-size:8.6px}}
.minis{{display:flex;justify-content:space-between;gap:6px}}
.note{{color:#566a75;font-size:7.9px;margin:0;line-height:1.35}}
</style></head><body><div class="page">
<svg width="0" height="0" style="position:absolute"><defs><image id="land" x="0" y="0" width="{W:.3f}" height="{H:.3f}" preserveAspectRatio="none" href="{LAND}"/><path id="coast" d="{coast}" fill="none" stroke="#8d8256"/></defs></svg>
<div><h1>PNWIOR courses and forecast · {days[0].strftime("%a %-d")} to {days[-1].strftime("%a %-d %b %Y")}</h1>
<p class="sub">Pacific Northwest Intercollegiate Offshore Regatta, Shilshole Bay. The twelve courses from Appendix A of the sailing instructions, routed to stay in 15 ft or more. Arrowheads show the direction sailed; distances follow the routed track. Each chart is zoomed to its course, so check the scale bar; grey is outside the chart data. Windward and leeward marks are set on the day; they are drawn here for the wind forecast at {RT["t"][-5:]} on the first day. A planning aid, not for navigation.</p></div>
<div class="grid">{panels}</div>
<h2>Forecast at the start area (47°41.25′N 122°25.0′W), local time</h2>
<div class="key"><span><i style="border-color:#2f57b8"></i>GFS 10 m wind</span><span><i class="dash" style="border-color:#2f57b8"></i>GFS gust</span><span><i style="border-color:#c2571c"></i>HRRR 10 m wind</span><span><i class="dash" style="border-color:#c2571c"></i>HRRR gust</span><span><u></u>09:00 to 17:00</span><span>Arrows point the way the wind blows; letters are where it comes from.</span></div>
{ch}{minis}{tbl}
<p class="note">GFS run {F["gfsRun"]} (0.25° grid, about 25 km; hourly, shown every 3 h in the table). HRRR run {F["hrrrRun"]} (3 km){"; it only reaches "+hend+" so far, because HRRR forecasts 48 hours at most. Later hours fill in with each new run" if hend else "; no hours in range yet"}. In the small charts blue is GFS and orange is HRRR (rain: blue bars GFS, orange line HRRR); the table’s temperature, rain, cloud and pressure rows are GFS. GFS's grid cell here is partly land, so its steady wind reads low; its gusts are the better guide to what is on the water. Over three days last week both models were off by about 3 kn and 35 to 45° against local stations. Made {F["made"]}.</p>
</div></body></html>'''
os.makedirs(R+'/pdf',exist_ok=True);open(R+'/pdf/pnwior-courses-forecast.html','w').write(html)
subprocess.run(['node',R+'/scripts/pdf_print.js',R+'/pdf/pnwior-courses-forecast.html',R+'/pdf/pnwior-courses-forecast.pdf',R+'/pdf/preview.png'],check=True,cwd=R)
print('pdf:',os.path.getsize(R+'/pdf/pnwior-courses-forecast.pdf'),'bytes')
