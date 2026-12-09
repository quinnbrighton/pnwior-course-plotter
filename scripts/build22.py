"""Stage 22: model and local-effects switches. Current model: NOAA Salish Sea fit (default) or the 50 m tidal model
(harmonics of a GPU shallow-water model nested in SSCOFS, from pnwior-routing); hyper-local current adds that model's
features under ~600 m; wind model: HRRR, UW WRF 1.33 km (digitised), point forecast or manual; bluff and land wind shadow
with a strength slider. Data: pnwior-local.json (built by pnwior-routing/build_local.py), served beside the page."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
s=open(F).read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:80], n); s = s.replace(old, new)
# ---------- UI panel ----------
rep('''      <section class="panel" aria-label="Chart layers">''', '''      <section class="panel" aria-label="Models and local effects">
        <h2>Models and local effects</h2>
        <div class="pair">
          <label for="curModel">Current model<select id="curModel" class="num" style="text-align:left">
            <option value="fit">NOAA fit (default)</option>
            <option value="h50">50 m tidal model</option></select></label>
          <label for="windModel">Wind model<select id="windModel" class="num" style="text-align:left">
            <option value="hrrr">HRRR 3 km</option>
            <option value="uw">UW WRF 1.33 km</option>
            <option value="nws">Point forecast</option>
            <option value="manual">Manual</option></select></label>
        </div>
        <div class="checks">
          <label><input type="checkbox" id="hyperCur">Hyper-local current (50 m eddies)</label>
          <label><input type="checkbox" id="hyperWind">Bluff and land wind shadow</label>
        </div>
        <div class="field" id="shField">
          <label for="shStr">Shadow strength</label><output id="shOut" for="shStr"></output>
          <input type="range" id="shStr" min="0" max="100" step="5">
        </div>
        <p class="note" id="modNote"></p>
        <p class="note">Your choices are remembered on this device and become your defaults. The 50 m tidal model is a GPU shallow-water model of central Puget Sound, nested in NOAA's model, calibrated to 32 NOAA current stations and turned into tidal harmonics plus the month's mean surface outflow; it covers any date but has no wind- or river-driven events. Hyper-local current adds only its features smaller than about 600 m (back-eddies off points, flow around Blake Island) on top of the chosen model. The wind shadow is estimated from NOAA terrain heights (plus 15 m for trees) looking upwind for 4 km: a bluff starts to shade at a 1:100 slope and reaches the full reduction (45%) at 1:10, and wind that has just crossed land is up to 15% slower. Strength scales that; 50% is a deliberately weak default because the shadow's real size depends on stability and is unverified here.</p>
      </section>

      <section class="panel" aria-label="Chart layers">''')
# ---------- state defaults ----------
rep("const save=()=>{", '''if(!['fit','h50'].includes(st.curM))st.curM='fit';if(!['hrrr','uw','nws'].includes(st.windM))st.windM='hrrr';
if(typeof st.hyperCur!=='boolean')st.hyperCur=false;if(typeof st.hyperWind!=='boolean')st.hyperWind=false;if(!(st.shStr>=0&&st.shStr<=100))st.shStr=50;
const save=()=>{''')
# ---------- cache key folds in the model choices ----------
rep("const adjK=()=>st.adj?st.adj.dd+'/'+st.adj.sf:'0';",
    "const adjK=()=>(st.adj?st.adj.dd+'/'+st.adj.sf:'0')+'|'+st.curM+(st.hyperCur?'+':'')+'|'+st.windM+(st.hyperWind?'+'+st.shStr:'');")
# ---------- local data: decode + samplers ----------
rep("function windAt0(p,ti){const h=st.hrrr?(hrAt(p,ti)||nwsAt(ti)):null;return h||{d:st.windT,kn:st.kn,gust:st.gust};}", '''let LOC=null;   // pnwior-local.json: 50 m harmonics, UW WRF wind, shelter table
function locInit(d){const i8=s=>new Int8Array(b64(s).buffer),u8=s=>new Uint8Array(b64(s).buffer),H=d.H50;
  LOC={H:{n:H.n,ok:u8(H.ok),f:H.freqs,tref:H.tref,fu:i8(H.fu),fv:i8(H.fv),du:i8(H.du),dv:i8(H.dv),fus:H.fus,fvs:H.fvs,dus:H.dus,dvs:H.dvs,nc:H.fus.length},
    UW:Object.assign({},d.UW,{u:i8(d.UW.u),v:i8(d.UW.v)}),SH:Object.assign({},d.SH,{q:u8(d.SH.q)})};}
const T2018=(Date.UTC(2026,10,10,8)-Date.UTC(2018,0,1))/1000;   // chart time 0 = 00:00 PST Tue 10 Nov
function h50Vec(ti){if(!LOC)return null;const H=LOC.H,h=(T2018+ti*1800-H.tref)/3600,x=new Float64Array(H.nc);x[0]=1;H.f.forEach((f,k)=>{x[1+2*k]=Math.cos(2*Math.PI*f*h);x[2+2*k]=Math.sin(2*Math.PI*f*h);});return x;}
function h50UV(e,x,det){const H=LOC.H,n=H.n;let u=0,v=0;const A=det?H.du:H.fu,B=det?H.dv:H.fv,as=det?H.dus:H.fus,bs=det?H.dvs:H.fvs;for(let c=0;c<H.nc;c++){u+=x[c]*A[c*n+e]*as[c];v+=x[c]*B[c*n+e]*bs[c];}return[u,v];}
const h50Ok=e=>LOC&&LOC.H.n===FN&&LOC.H.ok[e];
function uwAt(p,ti){ // UW WRF 1.33 km (digitised) between its hours, or null outside them
  if(!LOC)return null;const U=LOC.UW,k=(ti-U.ti0)/U.dti;if(k<0||k>U.nt-1)return null;const k0=Math.min(U.nt-2,Math.floor(k)),f=k-k0;
  const gx=(p.lon-U.lon0)/U.dlon,gy=(p.lat-U.lat0)/U.dlat;if(gx<0||gy<0||gx>U.nx-1||gy>U.ny-1)return null;const x0=Math.min(U.nx-2,Math.floor(gx)),y0=Math.min(U.ny-2,Math.floor(gy)),fx=gx-x0,fy=gy-y0;
  const at=(A,t)=>{const o=t*U.nx*U.ny,i=o+y0*U.nx+x0;return((A[i]*(1-fx)+A[i+1]*fx)*(1-fy)+(A[i+U.nx]*(1-fx)+A[i+U.nx+1]*fx)*fy)*U.sc;};
  const u=at(U.u,k0)*(1-f)+at(U.u,k0+1)*f,v=at(U.v,k0)*(1-f)+at(U.v,k0+1)*f,kn=Math.hypot(u,v);return{d:n360(deg(Math.atan2(-u,-v))),kn,gust:kn*1.35,hr:1,uw:1};}
function shelterR(p,dFrom){ // fractional speed loss behind bluffs and just off land, at full strength
  if(!LOC)return 0;const S=LOC.SH,gx=(p.lon-S.lon0)/S.dlon,gy=(p.lat-S.lat0)/S.dlat;if(gx<0||gy<0||gx>S.nx-1||gy>S.ny-1)return 0;
  const x0=Math.min(S.nx-2,Math.floor(gx)),y0=Math.min(S.ny-2,Math.floor(gy)),fx=gx-x0,fy=gy-y0,kd=n360(dFrom)/360*S.nd,k0=Math.floor(kd)%S.nd,k1=(k0+1)%S.nd,fk=kd-Math.floor(kd);
  const at=k=>{const o=k*S.nx*S.ny,i=o+y0*S.nx+x0,q=S.q;return(q[i]*(1-fx)+q[i+1]*fx)*(1-fy)+(q[i+S.nx]*(1-fx)+q[i+S.nx+1]*fx)*fy;};
  return(at(k0)*(1-fk)+at(k1)*fk)/255*0.6;}
function windAt0(p,ti){let w=null;
  if(st.hrrr){const m=st.windM;w=m==='uw'?(uwAt(p,ti)||hrAt(p,ti)||nwsAt(ti)):m==='nws'?nwsAt(ti):(hrAt(p,ti)||nwsAt(ti));}
  w=w||{d:st.windT,kn:st.kn,gust:st.gust};
  if(st.hyperWind){const r=shelterR(p,w.d)*st.shStr/100;if(r>0)w=Object.assign({},w,{kn:w.kn*(1-r),gust:w.gust*(1-0.6*r),sh:r});}
  return w;}''')
# ---------- current: base model + detail ----------
rep('''  const r=fxCoef(ti);
  const n=st.nudge?NUD.map(q=>{const k=stnCur(q.s,ti),f=elUV(q.e,a,r);''', '''  const r=fxCoef(ti),h=(st.curM==='h50'||st.hyperCur)?h50Vec(ti):null,cx={a,r,h};
  const n=st.nudge?NUD.map(q=>{const k=stnCur(q.s,ti),f=baseUV(q.e,cx);''')
rep("  return{a,r,n};}", "  return{a,r,h,n};}")
rep('''function uvAt(p,e,ctx){ // model current at a cell, pulled toward nearby NOAA stations (0.4 nm falloff)
  const f=elUV(e,ctx.a,ctx.r);''', '''function baseUV(e,ctx){ // the chosen current model at a cell, plus 50 m detail when hyper-local is on
  if(ctx.h&&h50Ok(e)){if(st.curM==='h50')return h50UV(e,ctx.h,0);const f=elUV(e,ctx.a,ctx.r);if(st.hyperCur){const d=h50UV(e,ctx.h,1);f[0]+=d[0];f[1]+=d[1];}return f;}
  return elUV(e,ctx.a,ctx.r);}
function uvAt(p,e,ctx){ // model current at a cell, pulled toward nearby NOAA stations (0.4 nm falloff)
  const f=baseUV(e,ctx);''')
rep("  const key=st.t+'|'+(st.nudge?1:0);if(FCACHE&&FCACHE.key===key)return FCACHE;",
    "  const key=st.t+'|'+(st.nudge?1:0)+'|'+st.curM+(st.hyperCur?'+':'')+(LOC?'L':'');if(FCACHE&&FCACHE.key===key)return FCACHE;")
rep('''  if(ctx.r)for(let m=0;m<FX.k;m++){const a=ctx.r[m],o=m*2*FN;for(let e=0;e<FN;e++){u[e]+=a*FXQ[o+e];v[e]+=a*FXQ[o+FN+e];}}
  if(ctx.n.length)''', '''  if(ctx.r)for(let m=0;m<FX.k;m++){const a=ctx.r[m],o=m*2*FN;for(let e=0;e<FN;e++){u[e]+=a*FXQ[o+e];v[e]+=a*FXQ[o+FN+e];}}
  if(ctx.h&&LOC&&LOC.H.n===FN)for(let e=0;e<FN;e++){if(!LOC.H.ok[e])continue;if(st.curM==='h50'){const q=h50UV(e,ctx.h,0);u[e]=q[0];v[e]=q[1];}else if(st.hyperCur){const q=h50UV(e,ctx.h,1);u[e]+=q[0];v[e]+=q[1];}}
  if(ctx.n.length)''')
# ---------- wind arrows also for UW and the shadow ----------
rep("  if(st.hrrr&&hrAt(MARKS.S,st.t)&&(['wind','wind80','up','dn','shear','veer'].includes(st.map)",
    "  if((st.hrrr&&windAt0(MARKS.S,st.t).hr||st.hyperWind)&&(['wind','wind80','up','dn','shear','veer'].includes(st.map)")
# ---------- rose label ----------
rep("(W0.hr?'<br><small style=\"color:var(--muted)\">'+(W0.adj?'HRRR, matched to observed':'HRRR at start')",
    "(W0.hr?'<br><small style=\"color:var(--muted)\">'+(W0.uw?'UW WRF':'HRRR')+(W0.adj?', matched to observed':' at start')+(W0.sh>0.02?', '+Math.round(W0.sh*100)+'% shadow':'')")
# ---------- render sync ----------
rep("  $('useHrrr').checked=!!st.hrrr;", '''  $('curModel').value=st.curM;$('windModel').value=st.hrrr?st.windM:'manual';$('hyperCur').checked=st.hyperCur;$('hyperWind').checked=st.hyperWind;$('shStr').value=st.shStr;$('shOut').textContent=st.shStr+'%';$('shField').hidden=!st.hyperWind;
  {const U=LOC&&LOC.UW,uwr=U?tLabel(Math.max(0,U.ti0))+' to '+tLabel(U.ti0+(U.nt-1)*U.dti):'',mm=[];
    if(!LOC)mm.push('Loading the 50 m model, UW wind and shadow data…');
    else{if(st.curM==='h50')mm.push('Current: 50 m tidal model'+(st.nudge?', pulled toward NOAA stations':'')+'.');else mm.push('Current: NOAA Salish Sea fit'+(fxCoef(st.t)?' with the live forecast':'')+(st.hyperCur?', plus 50 m eddy detail':'')+'.');
      if(st.hrrr&&st.windM==='uw')mm.push(uwAt(MARKS.S,st.t)?'Wind: UW WRF 1.33 km, run '+U.run+', digitised from the published maps (speed within ±2.5 kn, direction ±10°).':'Wind: UW WRF covers '+uwr+' only; using HRRR or the point forecast at this time.');
      if(st.hyperWind){const w=windAt0(MARKS.S,st.t);mm.push('Wind shadow on at '+st.shStr+'%: at the start buoy it takes '+Math.round((w.sh||0)*100)+'% off the wind at this hour.');}}
    $('modNote').textContent=mm.join(' ');}
  $('useHrrr').checked=!!st.hrrr;''')
# ---------- handlers + data load ----------
rep("$('useHrrr').addEventListener('change',e=>{st.hrrr=e.target.checked;renderAll();});", '''$('useHrrr').addEventListener('change',e=>{st.hrrr=e.target.checked;renderAll();});
const modChange=()=>{FCACHE=null;CTXC.clear();SPD&&(SPD.key=null);renderAll();applyLayers();};
$('curModel').addEventListener('change',e=>{st.curM=e.target.value;modChange();});
$('windModel').addEventListener('change',e=>{const v=e.target.value;if(v==='manual')st.hrrr=false;else{st.windM=v;st.hrrr=true;}modChange();});
$('hyperCur').addEventListener('change',e=>{st.hyperCur=e.target.checked;modChange();});
$('hyperWind').addEventListener('change',e=>{st.hyperWind=e.target.checked;modChange();});
$('shStr').addEventListener('change',e=>{st.shStr=+e.target.value;modChange();});
$('shStr').addEventListener('input',e=>{$('shOut').textContent=e.target.value+'%';});''')
rep("fetch('pnwior-field.json')", "fetch('pnwior-local.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json();}).then(d=>{locInit(d);FCACHE=null;CTXC.clear();if(typeof modChange==='function')modChange();}).catch(()=>{const n=$('modNote');if(n)n.textContent='The 50 m model, UW wind and shadow data could not be loaded.';});\nfetch('pnwior-field.json')")
open(F,'w').write(s);print(len(s))
