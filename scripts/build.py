import json,sys,re
S=sys.argv[1]
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=open(ROOT+'/source/plotter-v1-published.html').read().split('\n')
assert src[0].startswith('<!doctype') and src[-1].startswith('</body>') or src[-2].startswith('</body>')
body='\n'.join(src[1:])
body=body[:body.rindex('</body>')].rstrip()+'\n'
def rep(a,b,count=1):
    global body
    n=body.count(a)
    assert n>=1 and (count==0 or n==count),(a[:60],n)
    body=body.replace(a,b)
chart=open(S+'/chart.json').read(); cur=open(S+'/currents.json').read(); polar=open(S+'/polar.json').read(); wx=open(S+'/wx.json').read()
# data
i=body.index('const COAST='); j=body.index('\n',i)
body=body[:i]+'const CHART='+chart+';\nconst CUR='+cur+';\nconst POLAR='+polar+';\nconst WX='+wx+';'+body[j:]
# tokens
rep('--accent:#0b5c7a;','--d10:#d2e7f0; --d5:#bcdbeb; --d2:#9dcae2; --dry:#c5d2a4; --tss:#b0308a; --cur:#6b3fa0;\n  --accent:#0b5c7a;')
rep('--accent:#5cc0e0;','--d10:#123240; --d5:#184053; --d2:#1f5169; --dry:#3b4b36; --tss:#e07cc4; --cur:#c9a3f5;\n  --accent:#5cc0e0;',2)
rep('.grat{stroke','''.dep{stroke:none;fill-rule:evenodd}
#sep{fill:var(--tss);fill-opacity:.16;stroke:none;fill-rule:evenodd}
#prec,#lanes{fill:none;stroke:var(--tss);stroke-width:1;stroke-dasharray:6 4;vector-effect:non-scaling-stroke;opacity:.7}
#ferry{fill:none;stroke:var(--muted);stroke-width:1;stroke-dasharray:2 4;vector-effect:non-scaling-stroke;opacity:.7}
.snd{fill:var(--muted);font-size:9.5px;text-anchor:middle;font-variant-numeric:tabular-nums;opacity:.85}
.hz{stroke:var(--port);stroke-width:1.2;fill:none;opacity:.75}
.aid{stroke:var(--ink);stroke-width:1}
.aidn{fill:var(--ink);font-size:10px;opacity:.85}
.tssa{stroke:var(--tss);fill:none;stroke-width:1.6;opacity:.8}
.cura{stroke:var(--cur);fill:none;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.curd{fill:var(--cur)}
.curt{fill:var(--cur);font-size:11px;font-weight:600;font-variant-numeric:tabular-nums}
.checks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 10px;margin-top:10px}
.checks label,.chk{display:flex;align-items:center;gap:7px}
.checks input,.chk input{accent-color:var(--accent);width:16px;height:16px;margin:0}
.sws{display:flex;flex-wrap:wrap;gap:4px 12px;margin-top:10px;font-size:12px;color:var(--muted)}
.sws b{display:inline-block;width:14px;height:10px;border:1px solid var(--line);vertical-align:middle;margin-right:4px}
td small{color:var(--muted);font-size:11.5px}
.grat{stroke''')
rep('table{border-collapse:collapse;width:100%;min-width:720px;','table{border-collapse:collapse;width:100%;min-width:1180px;')
# geo layers
rep('<g id="geo"><path id="coast" d=""></path></g>','<g id="geo"><g id="gDepth"><path class="dep" id="d10" fill="var(--d10)" d=""></path><path class="dep" id="d5" fill="var(--d5)" d=""></path><path class="dep" id="d2" fill="var(--d2)" d=""></path><path class="dep" id="dry" fill="var(--dry)" d=""></path></g><g id="gTss"><path id="sep" d=""></path><path id="prec" d=""></path><path id="lanes" d=""></path><path id="ferry" d=""></path></g><path id="coast" fill-rule="evenodd" d=""></path></g>')
rep('<p class="sub">All twelve courses from SI Appendix A, drawn from the listed mark positions. Not for navigation.</p>','<p class="sub">All twelve courses from SI Appendix A on NOAA chart data, with predicted currents, a wind forecast and J/105 polars. A planning aid, not for navigation.</p>')
rep('<span><i></i>Obstruction lines from Appendix A notes 3–5 (shore ends approximate)</span>','<span><i></i>Obstruction lines from Appendix A notes 3–5 (shore ends approximate)</span>\n        <span>Soundings in feet at MLLW</span>')
# layers + time panels
rep('''      <section class="panel" aria-label="Conditions">
        <h2>Wind and settings</h2>''','''      <section class="panel" aria-label="Chart layers">
        <h2>Chart layers</h2>
        <div class="checks" id="layers">
          <label><input type="checkbox" id="lyDepth" data-k="depth">Depth areas</label>
          <label><input type="checkbox" id="lySnd" data-k="snd">Soundings</label>
          <label><input type="checkbox" id="lyAids" data-k="aids">Buoys and lights</label>
          <label><input type="checkbox" id="lyHaz" data-k="haz">Rocks and wrecks</label>
          <label><input type="checkbox" id="lyTss" data-k="tss">Traffic lanes</label>
          <label><input type="checkbox" id="lyCur" data-k="cur">Current arrows</label>
        </div>
        <div class="sws"><span><b style="background:var(--dry)"></b>dries</span><span><b style="background:var(--d2)"></b>may be under 12 ft</span><span><b style="background:var(--d5)"></b>under 30 ft</span><span><b style="background:var(--d10)"></b>under 60 ft</span><span><b style="background:var(--tss);opacity:.4"></b>separation zone</span></div>
        <p class="note">Soundings, buoy names and hazards appear as you zoom in. A J/105 draws 6.5 ft.</p>
      </section>

      <section class="panel" aria-label="Conditions">
        <h2>Start time, wind and settings</h2>
        <div class="field">
          <label for="tm">Race start</label><output id="tmOut" for="tm"></output>
          <input type="range" id="tm" min="0" max="143" step="1">
        </div>
        <p class="note" style="margin-top:2px">Sets the current arrows on the chart and the start of the leg sheet clock. Local time (PST).</p>''')
rep('<label for="bs">Boat speed, kn<input','<label for="bs">Boat speed, kn (polar off)<input')
rep('''        <div class="flag" id="kflag" hidden>''','''        <div class="checks">
          <label><input type="checkbox" id="usePolar">J/105 polar speeds</label>
          <label><input type="checkbox" id="useCur">Apply current</label>
        </div>
        <div class="flag" id="kflag" hidden>''')
rep('The RC may fly flag K: no spinnakers.','The RC may fly flag K: no spinnakers. The polar assumes the asymmetric is up, so reaching and running speeds would be optimistic.')
rep('<thead><tr><th>Leg</th><th>To mark</th><th>Bearing °M</th><th>°T</th><th>Dist nm</th><th>Run nm</th><th>SI °M</th><th>SI nm</th><th>Wind angle</th></tr></thead>','<thead><tr><th>Leg</th><th>To mark</th><th>Course °M</th><th>°T</th><th>Dist nm</th><th>Run nm</th><th>SI °M</th><th>SI nm</th><th>Wind angle</th><th>Steer °M</th><th>Boat kn</th><th>Current</th><th>SOG kn</th><th>Leg time</th><th>ETA</th></tr></thead>')
# forecast copy
rep('<h2>Load an hourly wind forecast</h2>','<h2>Hourly wind forecast for the start area</h2>\n    <p class="note" id="fcSrc"></p>')
rep('<p class="note">This page cannot fetch data itself, so the forecast comes in by paste. Open-Meteo blends in the 3 km HRRR model only for the next two days or so; pull it again Thursday night and each race morning for the high-resolution run.</p>','<p class="note">The forecast shown below was built into the page when it was last updated. The page cannot fetch data itself, so to refresh it, paste newer data here or ask for the page to be rebuilt. Open-Meteo blends in the 3 km HRRR model only for the next two days or so; pull it Thursday night and each race morning for the high-resolution run.</p>')
rep('<ol class="steps">','<div class="eyebrow" style="margin-bottom:6px">Replace it with a newer one</div>\n        <ol class="steps">')
# OBS wing point: charted buoy
rep('{lat:dm(47,37.0),lon:-dm(122,29.15)}]','{lat:47.61224,lon:-122.48573}]')
# state
rep("const st={mode:'swap',vis:[5],focus:5,windT:0,kn:10,gust:14,wl:1.0,bs:6,varE:15,fc:null,fcSel:null};","const st={mode:'swap',vis:[5],focus:5,windT:0,kn:10,gust:14,wl:1.0,bs:6,varE:15,fc:null,fcSel:null,fcOwn:false,t:20,usePolar:true,useCur:true,lay:{depth:1,snd:1,aids:1,haz:1,tss:1,cur:1}};")
rep("if(!Array.isArray(st.vis))st.vis=[5];","if(!Array.isArray(st.vis))st.vis=[5];\nif(!st.lay||typeof st.lay!=='object')st.lay={depth:1,snd:1,aids:1,haz:1,tss:1,cur:1};\nif(!st.fcOwn||!Array.isArray(st.fc)){st.fc=WX.rows;st.fcOwn=false;}\nst.t=Math.max(0,Math.min(143,Math.round(+st.t||0)));\nif(!hadSaved){const r0=WX.rows.findIndex(r=>r.t==='2026-11-13T10:00');if(r0>=0){const r=WX.rows[r0];st.windT=r.dir;st.kn=r.kn;st.gust=r.gust!==null?r.gust:r.kn;st.fcSel=r0;}}")
rep("try{const s=JSON.parse(localStorage.getItem('pnwior-plotter')||'null');if(s&&typeof s==='object')Object.assign(st,s);}catch(e){}","let hadSaved=false;\ntry{const s=JSON.parse(localStorage.getItem('pnwior-plotter')||'null');if(s&&typeof s==='object'){Object.assign(st,s);hadSaved='usePolar' in s;}}catch(e){}")
# legs with polar + current
i=body.index('function legs(c){'); j=body.index('const total=c=>')
body=body[:i]+r'''/* ---------- currents, polar, leg solver ---------- */
const NT=CUR[0].n;                      // half-hour steps from 00:00 Fri 13 Nov
const DAYS=['Fri 13','Sat 14','Sun 15','Mon 16','Tue 17'];
function tLabel(ti){const m=Math.round(ti*30),d=Math.floor(m/1440),r=m-d*1440;return(DAYS[d]||'+'+d+'d')+' '+String(Math.floor(r/60)).padStart(2,'0')+':'+String(r%60).padStart(2,'0');}
function stnCur(s,ti){const t=Math.max(0,Math.min(NT-1,ti)),i0=Math.floor(t),i1=Math.min(i0+1,NT-1),f=t-i0,v=s.v[i0]*(1-f)+s.v[i1]*f;return{sp:Math.abs(v),dir:v>=0?s.fl:s.eb};}
function curAt(p,ti){ // [east, north] in knots, nearest three stations weighted by 1/d²
  if(!st.useCur||ti<0||ti>NT-1)return[0,0];
  const c=CUR.map(s=>[legOf(p,s).d,s]).sort((a,b)=>a[0]-b[0]).slice(0,3);
  let E=0,N=0,W=0;
  c.forEach(([d,s])=>{const k=stnCur(s,ti),w=1/Math.pow(Math.max(d,0.15),2);E+=w*k.sp*Math.sin(rad(k.dir));N+=w*k.sp*Math.cos(rad(k.dir));W+=w;});
  return[E/W,N/W];
}
function lerpT(arr,tws){const T=POLAR.tws,w=Math.max(T[0],Math.min(T[T.length-1],tws));let i=0;while(i<T.length-2&&w>T[i+1])i++;const f=(w-T[i])/(T[i+1]-T[i]);return arr[i]*(1-f)+arr[i+1]*f;}
function polar(tws){
  const sc=tws<POLAR.tws[0]?tws/POLAR.tws[0]:1;
  const ba=lerpT(POLAR.ba,tws),ga=lerpT(POLAR.ga,tws),bv=lerpT(POLAR.bv,tws)*sc,rv=lerpT(POLAR.rv,tws)*sc;
  const pts=[[ba,bv/Math.cos(rad(ba))]];
  POLAR.twa.forEach((a,i)=>{if(a>ba+1&&a<ga-1)pts.push([a,lerpT(POLAR.v[i],tws)*sc]);});
  pts.push([ga,rv/Math.cos(rad(180-ga))]);
  return{ba,ga,bv,rv,pts};
}
function sailWater(dist,brgT){ // time in hours to cover a through-the-water displacement
  const rel=n360(st.windT-brgT),twa=rel>180?360-rel:rel,cw=rel>180; // cw: course lies clockwise of the wind, port tack favoured
  if(!st.usePolar||st.kn<=0)return{T:dist/st.bs,mode:'direct',hdg:brgT,bsp:st.bs,twa};
  const P=polar(st.kn);
  if(twa<P.ba||twa>P.ga){
    const up=twa<P.ba,ang=up?P.ba:P.ga,vmg=up?P.bv:P.rv,V=vmg/Math.abs(Math.cos(rad(ang)));
    const T=dist*Math.abs(Math.cos(rad(twa)))/vmg,fl=Math.min(1,(1+dist*Math.sin(rad(twa))/(V*Math.sin(rad(ang))*T))/2);
    return{T,mode:up?'beat':'run',bsp:V,twa:ang,hP:n360(st.windT+ang),hS:n360(st.windT-ang),fP:cw?fl:1-fl};
  }
  let V=P.pts[P.pts.length-1][1];
  for(let i=1;i<P.pts.length;i++)if(twa<=P.pts[i][0]){const a=P.pts[i-1],b=P.pts[i],f=(twa-a[0])/(b[0]-a[0]);V=a[1]*(1-f)+b[1]*f;break;}
  return{T:dist/V,mode:'direct',hdg:brgT,bsp:V,twa};
}
function solveLeg(a,b,t0){
  const L=legOf(a,b),mid={lat:(a.lat+b.lat)/2,lon:(a.lon+b.lon)/2};
  const DE=L.d*Math.sin(rad(L.t)),DN=L.d*Math.cos(rad(L.t));
  let r=sailWater(L.d,L.t),c=[0,0];
  for(let i=0;i<10;i++){
    c=curAt(mid,t0+r.T);                       // t0 is in half-hours, so mid-leg is t0 + T/2 h * 2
    const WE=DE-c[0]*r.T,WN=DN-c[1]*r.T,wd=Math.hypot(WE,WN);
    const n=sailWater(Math.max(wd,1e-4),n360(deg(Math.atan2(WE,WN))));
    n.T=Math.min(n.T,48);const done=Math.abs(n.T-r.T)<1e-4;r=n;if(done)break;
  }
  return{d:L.d,t:L.t,T:r.T,sog:L.d/r.T,r,cs:Math.hypot(c[0],c[1]),cd:n360(deg(Math.atan2(c[0],c[1])))};
}
function legs(c){
  const out=[];let run=0,tt=st.t;
  for(let i=1;i<c.pts.length;i++){
    const a=c.pts[i-1],b=c.pts[i],L=solveLeg(pos(a[0]),pos(b[0]),tt);run+=L.d;tt+=L.T*2;
    const rel=n360(st.windT-L.t),twa=rel>180?360-rel:rel;
    out.push({from:a[0],to:b[0],fin:i===c.pts.length-1,side:b[1],siB:b[2],siD:b[3],d:L.d,t:L.t,m:n360(L.t-st.varE),run,twa,tack:rel<180?'stbd':'port',T:L.T,sog:L.sog,r:L.r,cs:L.cs,cd:L.cd,eta:tt});
  }
  return out;
}
'''+body[j:]
rep("const total=c=>legs(c).reduce((s,l)=>s+l.d,0);","const total=c=>{let s=0;for(let i=1;i<c.pts.length;i++)s+=legOf(pos(c.pts[i-1][0]),pos(c.pts[i][0])).d;return s;};")
# chart paths
rep("$('coast').setAttribute('d',COAST.map(r=>'M'+r.map(q=>{const p=xy({lon:q[0],lat:q[1]});return p[0].toFixed(3)+' '+p[1].toFixed(3);}).join('L')+'Z').join(''));",r'''function ringD(a,close){let x=0,y=0,s='';for(let i=0;i<a.length;i+=2){x+=a[i];y+=a[i+1];const p=xy({lon:x/1e5,lat:y/1e5});s+=(i?'L':'M')+p[0].toFixed(3)+' '+p[1].toFixed(3);}return s+(close?'Z':'');}
const polyD=ps=>ps.map(rs=>rs.map(r=>ringD(r,1)).join('')).join('');
$('coast').setAttribute('d',polyD(CHART.land));
['d10','d5','d2','dry','sep','prec'].forEach(k=>$(k).setAttribute('d',polyD(CHART[k])));
$('lanes').setAttribute('d',CHART.lanes.map(l=>l.r.map(r=>ringD(r,1)).join('')).join(''));
$('ferry').setAttribute('d',CHART.ferry.map(r=>ringD(r,0)).join(''));
function applyLayers(){$('gDepth').style.display=st.lay.depth?'':'none';$('gTss').style.display=st.lay.tss?'':'none';}
const AIDCOL={r:'var(--port)',g:'var(--stbd)',y:'var(--warn)',w:'var(--panel)',o:'var(--muted)'};
const aidName=n=>n.replace('Lighted ','').replace('Puget Sound ','').replace('Traffic Lane Separation','TSS').replace('Traffic Separation Lane','TSS');''')
# draw additions
rep("  PLACES.forEach(p=>{const q=px({lat:p[1],lon:p[2]});",r'''  const inV=(lon,lat)=>lon>lonL&&lon<lonR&&lat>latBot&&lat<latTop,Ly=st.lay;
  if(Ly.snd&&k>=180)CHART.snd.forEach(q=>{if(!inV(q[0],q[1]))return;const p=px({lon:q[0],lat:q[1]});s+='<text class="snd" x="'+p[0].toFixed(1)+'" y="'+(p[1]+3).toFixed(1)+'">'+Math.round(q[2]*3.28084)+'</text>';});
  if(Ly.haz&&k>=70){let d='';CHART.haz.forEach(q=>{if(!inV(q[0],q[1]))return;const p=px({lon:q[0],lat:q[1]}),x=p[0].toFixed(1),y=p[1].toFixed(1);d+='M'+(p[0]-3).toFixed(1)+' '+y+'h6M'+x+' '+(p[1]-3).toFixed(1)+'v6';});if(d)s+='<path class="hz" d="'+d+'"/>';}
  if(Ly.tss&&k>=14)CHART.lanes.forEach(l=>{if(l.o==null||!inV(l.c[0],l.c[1]))return;const p=px({lon:l.c[0],lat:l.c[1]});s+='<g transform="translate('+p[0].toFixed(1)+' '+p[1].toFixed(1)+') rotate('+l.o+')"><path class="tssa" d="M0 12V-12M-5 -5L0 -12L5 -5"/></g>';});
  if(Ly.aids&&k>=45)CHART.aids.forEach(a=>{if(!inV(a.p[0],a.p[1]))return;const p=px({lon:a.p[0],lat:a.p[1]}),x=p[0],y=p[1],f=AIDCOL[a.c]||AIDCOL.o;
    s+=a.k==='b'?'<circle class="aid" cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="3.5" fill="'+f+'"/>':a.k==='n'?'<rect class="aid" x="'+(x-3).toFixed(1)+'" y="'+(y-3).toFixed(1)+'" width="6" height="6" fill="'+f+'"/>':'<path class="aid" fill="'+f+'" d="M'+x.toFixed(1)+' '+(y-5).toFixed(1)+'l4.5 8h-9z"/>';
    if(k>=230)s+='<text class="aidn halo" x="'+(x+7).toFixed(1)+'" y="'+(y+3.5).toFixed(1)+'">'+aidName(a.n)+(a.l?' · '+a.l:'')+'</text>';});
  PLACES.forEach(p=>{const q=px({lat:p[1],lon:p[2]});''')
rep("  // marks\n",r'''  // predicted current at the chosen time
  if(Ly.cur)CUR.forEach(c=>{const q=px(c),u=stnCur(c,st.t),len=8+u.sp*30,a=rad(u.dir),ex=q[0]+Math.sin(a)*len,ey=q[1]-Math.cos(a)*len;
    if(u.sp<0.05){s+='<circle class="curd" cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="3"/><text class="curt halo" x="'+(q[0]+6).toFixed(1)+'" y="'+(q[1]+4).toFixed(1)+'">slack</text>';return;}
    const hx=Math.sin(a),hy=-Math.cos(a);
    s+='<circle class="curd" cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="2.5"/><path class="cura" d="M'+q[0].toFixed(1)+' '+q[1].toFixed(1)+'L'+ex.toFixed(1)+' '+ey.toFixed(1)+'M'+(ex-hx*7-hy*4).toFixed(1)+' '+(ey-hy*7+hx*4).toFixed(1)+'L'+ex.toFixed(1)+' '+ey.toFixed(1)+'L'+(ex-hx*7+hy*4).toFixed(1)+' '+(ey-hy*7-hx*4).toFixed(1)+'"/><text class="curt halo" x="'+(ex+hx*8-8).toFixed(1)+'" y="'+(ey+hy*8+4).toFixed(1)+'">'+u.sp.toFixed(1)+'</text>';});
  // marks
''')
# leg table
rep("'</td><td>'+Math.round(l.twa)+'° '+l.tack+' · '+sail(l.twa)+'</td></tr>';","'</td><td>'+Math.round(l.twa)+'° '+l.tack+' · '+sail(l.twa)+'</td><td>'+steer(l)+'</td><td>'+l.r.bsp.toFixed(1)+'</td><td>'+(l.cs<0.05?'—':l.cs.toFixed(1)+' kn → '+b3(l.cd)+'°T')+'</td><td><b>'+l.sog.toFixed(1)+'</b></td><td>'+hm(l.T)+'</td><td>'+tLabel(l.eta).slice(-5)+'</td></tr>';")
rep("function renderLegs(){","function steer(l){const M=h=>b3(n360(h-st.varE))+'°';if(l.r.mode==='direct')return'<b>'+M(l.r.hdg)+'</b>';const p=Math.round(l.r.fP*100);return'<b>'+M(l.r.hS)+'</b> stbd · <b>'+M(l.r.hP)+'</b> port<br><small>'+(l.r.mode==='beat'?'tacking':'gybing')+', '+(p>=50?p+'% on port':(100-p)+'% on starboard')+'</small>';}\nfunction renderLegs(){")
rep("$('legFoot').innerHTML='<tr><td colspan=\"4\">Total · about '+hm(t/st.bs)+' at '+st.bs+' kn on the straight-line course</td><td>'+t.toFixed(1)+'</td><td></td><td></td><td class=\"si\">'+(c.si?(c.est?'≈':'')+c.si.toFixed(1):V)+'</td><td></td></tr>';","const TT=L.reduce((s,l)=>s+l.T,0);$('legFoot').innerHTML='<tr><td colspan=\"4\">Total · start '+tLabel(st.t)+', finish about '+(L.length?tLabel(L[L.length-1].eta):'')+'</td><td>'+t.toFixed(1)+'</td><td></td><td></td><td class=\"si\">'+(c.si?(c.est?'≈':'')+c.si.toFixed(1):V)+'</td><td colspan=\"5\"></td><td>'+hm(TT)+'</td><td></td></tr>';")
rep("Wind angle is the true wind angle on the straight leg, so a beat or a run will sail longer than shown.';","Wind angle is the true wind angle on the straight leg.';\n  n+=st.usePolar?' Boat speed comes from an ORC velocity prediction for a standard J/105 with asymmetric spinnaker at '+st.kn+' kn true; on beats and runs it gives the two headings at the best VMG angle and the share of time on each.':' Boat speed is the fixed '+st.bs+' kn you set; tacking and gybing angles are not worked out with the polar off.';\n  n+=st.useCur?' Steer is the heading that holds the course line in the predicted current at mid-leg, blended from the three nearest NOAA stations; SOG and times include it. Leeway is not included.':' Current is off, so Steer equals the course and SOG equals boat speed.';\n  if(st.t+TT*2>NT-1)n+=' The race runs past the end of the loaded current predictions (Sunday midnight), so later legs use no current.';")
# renderWind additions
rep("  $('kflag').hidden=","  $('tm').value=st.t;$('tmOut').textContent=tLabel(st.t);$('usePolar').checked=!!st.usePolar;$('useCur').checked=!!st.useCur;\n  document.querySelectorAll('#layers input').forEach(i=>{i.checked=!!st.lay[i.dataset.k];});applyLayers();\n  $('kflag').hidden=")
rep("numIn('wkn','kn',0,60);","$('tm').addEventListener('input',e=>{st.t=+e.target.value;st.fcSel=null;renderAll();renderFc();});\n$('usePolar').addEventListener('change',e=>{st.usePolar=e.target.checked;renderAll();});\n$('useCur').addEventListener('change',e=>{st.useCur=e.target.checked;renderAll();});\n$('layers').addEventListener('change',e=>{const k=e.target.dataset.k;if(k){st.lay[k]=e.target.checked?1:0;renderAll();}});\nnumIn('wkn','kn',0,60);")
# forecast
rep("st.fcSel=+b.dataset.i;st.windT=r.dir;","st.fcSel=+b.dataset.i;{const d=Math.round((Date.parse(r.t.slice(0,10)+'T00:00:00Z')-Date.parse('2026-11-13T00:00:00Z'))/864e5),ti=d*48+(+r.t.slice(11,13))*2+(+r.t.slice(14,16)>=30?1:0);if(ti>=0&&ti<=143)st.t=ti;}st.windT=r.dir;")
rep("try{st.fc=parseFc($('fcText').value.trim());st.fcSel=null;","try{st.fc=parseFc($('fcText').value.trim());st.fcOwn=true;st.fcSel=null;")
rep("$('fcClear').onclick=()=>{st.fc=null;st.fcSel=null;$('fcMsg').className='msg';$('fcMsg').textContent='Forecast removed.';save();renderFc();};","$('fcClear').onclick=()=>{st.fc=WX.rows;st.fcOwn=false;st.fcSel=null;$('fcMsg').className='msg';$('fcMsg').textContent='Back to the built-in forecast.';save();renderFc();};")
rep('<button type="button" id="fcClear">Remove forecast</button>','<button type="button" id="fcClear">Use built-in forecast</button>')
rep("  const out=$('fcOut');if(!st.fc||!st.fc.length){out.innerHTML='';return;}","  $('fcSrc').textContent=st.fcOwn?'Showing the forecast you pasted. Tap an hour to set the wind and the start time.':'National Weather Service forecast for the Shilshole start area, issued '+new Date(WX.updated).toLocaleString('en-US',{weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit',timeZone:'America/Los_Angeles'})+' PST. Tap an hour to set the wind and the start time.';\n  const out=$('fcOut');if(!st.fc||!st.fc.length){out.innerHTML='';return;}")
# sources footer
rep('''</div>

<script>''','''  <p class="note" style="max-width:none">Sources: NOAA electronic charts US4WA1GJ, GK, HJ, HK and the 1:12,000 Seattle-area cells for buoys and hazards (downloaded 9 Nov 2026); NOAA current predictions for 15 Puget Sound stations, 13–15 Nov, at the shallowest predicted depth (9 to 76 ft, so surface flow can differ); National Weather Service gridded forecast; ORC 2026 certificate for the J/105 Kinship (USA 295) for the polar. Depth shading uses the shallowest value of each charted depth band.</p>
</div>

<script>''')
open(ROOT+'/pnwior-course-plotter.html','w').write(body)
print(len(body))
