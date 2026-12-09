"""Stage 8d: Monte Carlo races through random shifts, plotting each race's winning track."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
def splice(a,b,new):
    global body
    i=body.index(a); j=body.index(b,i); body=body[:i]+new+body[j:]
rep('.fld{stroke','''.mcP{stroke:var(--port);stroke-width:1.5;fill:none;stroke-linecap:round;stroke-linejoin:round;opacity:.14}
.mcS{stroke:var(--stbd);stroke-width:1.5;fill:none;stroke-linecap:round;stroke-linejoin:round;opacity:.14}
.mcd{fill:var(--ink);opacity:.22}
.mcw .mcP,.mcw .mcS{opacity:.38;stroke-width:1.9}
#mcOut td.L{color:var(--port)}#mcOut td.Rt{color:var(--stbd)}
.mcrow{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:12px}
.mcrow select{padding:5px 6px;border:1px solid var(--line);border-radius:5px;background:var(--panel)}
.fld{stroke''')
rep('        <p class="note" id="hrNote"></p>','''        <div class="mcrow"><button type="button" id="mcRun">Run races</button><label for="mcN">Races <select id="mcN"><option>20</option><option>50</option><option selected>100</option><option>200</option><option>400</option></select></label><label for="mcMode">Method <select id="mcMode"><option value="plans">Opening plans (fast)</option><option value="iso">Isochrones through the shifts (slow)</option><option value="winds">Different winds, isochrones (27 routes)</option></select></label><button type="button" id="mcClear">Clear</button></div>
        <p class="note" style="margin-top:6px">Runs the chosen leg many times, each with a different random sequence of shifts. With Opening plans, ten simple plans compete in every race and the fastest one's track is drawn. With Isochrones through the shifts, each race gets the fastest possible route through its own shifts, found with full knowledge of them; allow about a second per race, more on long legs. With Different winds, the forecast wind is turned by -20° to +20° and scaled to 80%, 100% and 120%, steady with no shifts, and the fastest route is found for each of the 27 combinations, to show how the answer changes if the forecast is off.</p>
        <p class="note" id="hrNote"></p>''')
rep('<div id="isoOut"></div>','<div id="isoOut"></div>\n    <div id="mcOut"></div>')
splice("function breeze(p,ts){","function simTo(",r'''let MCB=null;   // a Monte Carlo race's own shift pattern, when one is running
function mkBreeze(seed,A,Pmin){ // wind-direction and speed wobble as a random series, one value every 30 s
  // Direction: a noise-driven, lightly damped oscillator, so it swings around the forecast with a typical period
  // but irregular timing and size, with Gaussian steps. A is the swing it stays inside about 90% of the time.
  let sd=(seed*2654435761)>>>0;const u=()=>{sd=(sd+0x6D2B79F5)>>>0;let t=sd;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;},g=()=>Math.sqrt(-2*Math.log(u()+1e-12))*Math.cos(6.2832*u());
  const DT=30,n=900,w=6.2832*DT/Math.max(120,Pmin*60),rr=Math.exp(-DT/(Math.max(120,Pmin*60)*1.5)),a1=2*rr*Math.cos(w),a2=-rr*rr,sx=A/1.645,se=sx*Math.sqrt((1+a2)*((1-a2)*(1-a2)-a1*a1)/(1-a2));
  const dir=new Float32Array(n),spd=new Float32Array(n);let x1=0,x2=0,s=0;
  for(let i=-240;i<n;i++){const x=a1*x1+a2*x2+se*g();x2=x1;x1=x;s=0.92*s+0.02*g();if(i>=0){dir[i]=x;spd[i]=1+Math.max(-0.2,Math.min(0.2,s));}}
  return{dir,spd,DT,n};}
let BRZ=null;
function breeze(p,ts){ // forecast wind plus the shifts, ts seconds after the start
  const w=windAt(p,st.t+ts/1800),k=st.seed+'|'+st.oscA+'|'+st.oscP;if(!BRZ||BRZ.k!==k){BRZ=mkBreeze(st.seed,st.oscA,st.oscP);BRZ.k=k;}
  const o=MCB||BRZ,x=Math.max(0,Math.min(o.n-1.001,ts/o.DT)),i=Math.floor(x),f=x-i;
  return{d:w.d+o.dir[i]*(1-f)+o.dir[i+1]*f,kn:Math.max(0,w.kn*(o.spd[i]*(1-f)+o.spd[i+1]*f))};}
''')
rep("let SIM=null,simT=null;",r'''/* ---------- Monte Carlo races ---------- */
const MCV=[];for(const f of ['P','S']){MCV.push({f,h:0,m:0.06},{f,h:0,m:0.3});for(const h of [120,300,600])MCV.push({f,h,m:0.3});}
const mcName=v=>(v.f==='P'?'Port':'Starboard')+' first, '+(v.h?'held '+v.h/60+' min':v.m<0.1?'tacking on small headers':'tacking on big headers only');
const mcKey=()=>[st.focus,st.simLeg,st.t,st.hrrr,st.windT,st.kn,st.useCur,st.usePolar,st.nudge,st.tackLoss,st.oscA,st.oscP,FN,DEMC?1:0].join('|');
let MC=null,mcTimer=null;
function mcRun(n,mode){
  clearTimeout(mcTimer);const c=byId(st.focus),ML=st.simLeg==='all'?null:markLegs(c)[st.simLeg];
  if(!ML){MC={msg:'Pick a single leg under Leg to sail, then run the races.'};renderMc();return;}
  const N=nodes(c),s={p:N[ML.i].p,t:0},tg=N.slice(ML.i+1,ML.j+1).map(q=>({p:q.p,r:q.wp?(DEMC?0.03:0.12):0.04,wp:q.wp})),lm=N.slice(ML.i+1,ML.j+1).some(q=>q.dl)?9:15;
  tg.forEach((q,x)=>{q.prev=x?tg[x-1].p:s.p;q.lim=lm;});
  let sd=(st.seed*2654435761)>>>0;const rnd=()=>{sd=(sd+0x6D2B79F5)>>>0;let t=sd;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};
  MC={kind:mode==='iso'?'iso':mode==='winds'?'winds':'plans',grid:[],res:[],a:ML.a,b:ML.b,key:mcKey(),leg:ML.from+' → '+(ML.fin?'Finish':ML.to),n,done:0,gap:0,gapN:0,right:0,fail:0,wins:[],T:[],win:MCV.map(()=>0),tot:MCV.map(()=>0),reg:MCV.map(()=>0),cnt:MCV.map(()=>0),running:true};
  if(MC.kind==='winds'){for(const dd of [-20,-15,-10,-5,0,5,10,15,20])for(const sf of [0.8,1,1.2])MC.grid.push({dd,sf});n=MC.n=MC.grid.length;}
  const step=()=>{
    if(!MC||!MC.running)return;const t0=performance.now();
    while(MC.done<n&&performance.now()-t0<70){
      if(MC.kind==='winds'){   // one steady wind per turn: the forecast turned and scaled, no shifts
        const gq=MC.grid[MC.done];WP=gq;let r=null;try{r=isoRoute(c,{shift:false,coarse:true});}catch(e){}WP=null;
        if(r&&!r.fail&&r.pts.length){const T=r.legs.reduce((q,l)=>q+l.T,0)*3600,bx=(MC.b.lon-MC.a.lon)*CK,by=MC.b.lat-MC.a.lat;let cr=0;r.pts.forEach(q=>{cr+=((q[1]-MC.a.lon)*CK)*by-(q[0]-MC.a.lat)*bx;});
          MC.T.push(T);MC.wins.push({pts:r.pts,v:0,tk:0});MC.res.push({dd:gq.dd,sf:gq.sf,T,tk:r.legs.reduce((q,l)=>q+l.tacks,0),first:r.pts[0][2],right:cr>0});}else{MC.fail++;MC.res.push({dd:gq.dd,sf:gq.sf,T:NaN});}
        MC.done++;break;}
      if(MC.kind==='iso'){   // one race per turn: the fastest route through this race's shifts, then the best simple plan in the same breeze for comparison
        MCB=mkBreeze(1+Math.floor(rnd()*1e9),st.oscA*(0.7+0.6*rnd()),st.oscP*(0.7+0.6*rnd()));let r=null;try{r=isoRoute(c,{shift:true,coarse:true});}catch(e){}
        if(r&&!r.fail&&r.pts.length){const T=r.legs.reduce((q,l)=>q+l.T,0)*3600;MC.T.push(T);MC.wins.push({pts:r.pts,v:r.pts[0][2]==='P'?0:5,tk:r.legs.reduce((q,l)=>q+l.tacks,0)});
          const bx=(MC.b.lon-MC.a.lon)*CK,by=MC.b.lat-MC.a.lat;let cr=0;r.pts.forEach(q=>{cr+=((q[1]-MC.a.lon)*CK)*by-(q[0]-MC.a.lat)*bx;});if(cr>0)MC.right++;
          let bp=Infinity;MCV.forEach(v=>{const q=simTo(s,tg,v.m,v.f,v.h);if(!q.fail&&q.t<bp)bp=q.t;});if(isFinite(bp)){MC.gap+=bp-T;MC.gapN++;}}else MC.fail++;
        MC.done++;break;}
      MCB=mkBreeze(1+Math.floor(rnd()*1e9),st.oscA*(0.7+0.6*rnd()),st.oscP*(0.7+0.6*rnd()));
      let best=null,bi=-1;const ts=MCV.map((v,i)=>{const r=simTo(s,tg,v.m,v.f,v.h);if(r.fail)return Infinity;if(!best||r.t<best.t){best=r;bi=i;}return r.t;});
      if(best){MC.win[bi]++;MC.T.push(best.t);MC.wins.push({pts:best.pts,v:bi,tk:best.tacks+best.gybes});ts.forEach((t,i)=>{if(isFinite(t)){MC.tot[i]+=t;MC.reg[i]+=t-best.t;MC.cnt[i]++;}});}else MC.fail++;
      MC.done++;}
    MCB=null;draw();if(MC.done<n){renderMc();mcTimer=setTimeout(step,0);}else{MC.running=false;renderMc();}};
  step();
}
function renderMc(){
  const o=$('mcOut');if(!MC){o.innerHTML='';return;}if(MC.msg){o.innerHTML='<p class="note" style="margin-top:14px">'+MC.msg+'</p>';return;}
  const k=MC.wins.length,stale=MC.key!==mcKey(),ms=s=>{s=Math.round(s);return Math.floor(s/60)+' m '+String(s%60).padStart(2,'0')+' s';};
  let h='<div class="eyebrow" style="margin-top:14px">Monte Carlo · '+MC.leg+' · '+MC.done+' of '+MC.n+' races'+(MC.running?' (running)':'')+'</div>';
  if(stale)h+='<p class="note">The leg, time or settings have changed since these races were run. Run them again for the current conditions.</p>';
  if(MC.kind==='winds'&&MC.res.length){const cell=(dd,sf)=>{const q=MC.res.find(x=>x.dd===dd&&x.sf===sf);if(!q)return'<td>…</td>';if(q.T!==q.T)return'<td>no route</td>';return'<td class="'+(q.right?'Rt':'L')+'">'+ms(q.T)+' · '+(q.right?'right':'left')+' · '+(q.first==='P'?'port':'stbd')+' first · '+q.tk+'</td>';};
    const ok=MC.res.filter(q=>q.T===q.T),rt=ok.filter(q=>q.right).length,pf=ok.filter(q=>q.first==='P').length;
    h+='<p class="note" style="max-width:none"><b style="color:var(--ink)">Across '+ok.length+' winds, the fastest route ran right of the straight line in '+rt+' and left in '+(ok.length-rt)+', and opened on port in '+pf+' and on starboard in '+(ok.length-pf)+'.</b></p>'+
      '<div class="tw"><table style="min-width:640px"><thead><tr><th>Wind direction against the forecast</th><th></th><th>80% strength</th><th>Forecast strength</th><th>120% strength</th></tr></thead><tbody>'+
      [-20,-15,-10,-5,0,5,10,15,20].map(dd=>'<tr><td>'+(dd===0?'<b>As forecast</b>':Math.abs(dd)+'° '+(dd<0?'left (backed)':'right (veered)'))+'</td><td></td>'+cell(dd,0.8)+cell(dd,1)+cell(dd,1.2)+'</tr>').join('')+'</tbody></table></div>'+
      '<p class="note">Each cell is the fastest route for one steady wind: time for the leg, which side of the straight line the route mostly ran (looking from the first mark toward the next), the opening board, and the number of tacks and gybes. Left and right for the wind are looking upwind. The current is the same in every run. The tracks on the chart are all 27 routes, red on port and green on starboard. A side or opening that holds across the table is safe to commit to; where it flips, the answer depends on which wind you get.'+(MC.fail?' '+MC.fail+' winds found no route.':'')+'</p>';}
  else if(k&&MC.kind==='iso'){const T=MC.T.slice().sort((a,b)=>a-b),q=f=>T[Math.min(k-1,Math.floor(k*f))],pf=MC.wins.filter(w=>w.v===0).length,tk=MC.wins.reduce((a,w)=>a+w.tk,0)/k;
    h+='<p class="note" style="max-width:none"><b style="color:var(--ink)">The fastest route opened on port in '+Math.round(pf/k*100)+'% of races and on starboard in '+Math.round((k-pf)/k*100)+'%, and ran mostly to the right of the straight line in '+Math.round(MC.right/k*100)+'% and to the left in '+Math.round((k-MC.right)/k*100)+'%.</b> Time: middle '+ms(q(0.5))+', usually between '+ms(q(0.1))+' and '+ms(q(0.9))+'. Average '+tk.toFixed(1)+' tacks and gybes.'+(MC.gapN?' The best simple opening plan in the same breeze was '+Math.round(MC.gap/MC.gapN)+' s slower on average.':'')+'</p>'+
      '<p class="note">Each race draws its own random shifts (within about ±'+st.oscA+'°, turning over roughly every '+st.oscP+' minutes, both varied by up to 30%) around the same forecast wind and current, and the isochrone search finds the fastest route through them. The search knows every shift before it happens, so these are the best tracks any boat could have sailed, not ones a crew could have chosen in advance. Read the bundle for what the winning routes have in common: which side, which opening board, and how far they go before tacking. Tracks are red on port and green on starboard, with dots at tacks.'+(MC.fail?' '+MC.fail+' races found no route.':'')+'</p>';}
  else if(k){const T=MC.T.slice().sort((a,b)=>a-b),q=f=>T[Math.min(k-1,Math.floor(k*f))],pf=MC.wins.filter(w=>MCV[w.v].f==='P').length,tk=MC.wins.reduce((a,w)=>a+w.tk,0)/k;
    const rows=MCV.map((v,i)=>({v,i,w:MC.win[i],avg:MC.cnt[i]?MC.tot[i]/MC.cnt[i]:Infinity,rg:MC.cnt[i]?MC.reg[i]/MC.cnt[i]:Infinity})).sort((a,b)=>a.rg-b.rg);
    h+='<p class="note" style="max-width:none"><b style="color:var(--ink)">Winners opened on port in '+Math.round(pf/k*100)+'% of races and on starboard in '+Math.round((k-pf)/k*100)+'%.</b> Winning time: middle '+ms(q(0.5))+', usually between '+ms(q(0.1))+' and '+ms(q(0.9))+'. Winners averaged '+tk.toFixed(1)+' tacks and gybes.</p>'+
      '<div class="tw"><table style="min-width:560px"><thead><tr><th>Opening plan</th><th></th><th>Races won</th><th>Average time</th><th>Average behind the winner</th></tr></thead><tbody>'+
      rows.map((r,x)=>'<tr><td>'+(x===0?'<b>':'')+mcName(r.v)+(x===0?'</b>':'')+'</td><td>'+(x===0?'<span class="tag S">steadiest</span>':'')+'</td><td>'+Math.round(r.w/k*100)+'%</td><td>'+(isFinite(r.avg)?ms(r.avg):'did not finish')+'</td><td>'+(isFinite(r.rg)?Math.round(r.rg)+' s':'')+'</td></tr>').join('')+'</tbody></table></div>'+
      '<p class="note">Each race draws its own random shifts around the same forecast wind and current: an irregular swing that stays within about ±'+st.oscA+'° most of the time and turns over roughly every '+st.oscP+' minutes, with both varied by up to 30% from race to race. The faint tracks on the chart are the winners, red on port and green on starboard, with dots where they tacked. Where the tracks pile up is where winning boats went. The plan marked steadiest loses the least on average across all the races, which is not always the one that wins most often.'+(MC.fail?' '+MC.fail+' races had no finisher.':'')+'</p>';}
  o.innerHTML=h;
}
let SIM=null,simT=null;''')
rep("  const isoOn=Ly.iso&&ISO&&ISO.key===isoKey()&&st.vis.includes(st.focus);",r'''  if(MC&&MC.wins&&MC.wins.length&&MC.key===mcKey()&&st.vis.includes(st.focus)){let dots='';s+='<g'+(MC.kind==='winds'?' class="mcw"':'')+'>';
    MC.wins.forEach(wn=>{const D={P:'',S:''};let pr=null,prT=null;wn.pts.forEach(q=>{const a=px({lat:q[0],lon:q[1]}),x=a[0].toFixed(1),y=a[1].toFixed(1);
        if(pr&&prT===q[2])D[q[2]]+='L'+x+' '+y;else D[q[2]]+=(pr?'M'+pr[0].toFixed(1)+' '+pr[1].toFixed(1)+'L':'M')+x+' '+y;if(q[3])dots+='M'+x+' '+y+'m-1.6 0a1.6 1.6 0 1 0 3.2 0a1.6 1.6 0 1 0 -3.2 0';pr=a;prT=q[2];});
      s+='<path class="mcP" d="'+D.P+'"/><path class="mcS" d="'+D.S+'"/>';});
    s+='<path class="mcd" d="'+dots+'"/></g>';}
  const isoOn=Ly.iso&&ISO&&ISO.key===isoKey()&&st.vis.includes(st.focus);''')
rep("$('lyIso').addEventListener(","$('mcRun').onclick=()=>mcRun(+$('mcN').value,$('mcMode').value);$('mcClear').onclick=()=>{clearTimeout(mcTimer);MC=null;renderMc();draw();};\n$('lyIso').addEventListener(")
rep("function renderAll(){renderList();renderWind();renderLegs();draw();save();schedSim();schedIso();}","function renderAll(){renderList();renderWind();renderLegs();draw();save();schedSim();schedIso();if(MC&&!MC.running)renderMc();}")
rep("if(st.tlv!==6){st.tackLoss=6;st.tlv=6;}","if(st.tlv!==6){st.tackLoss=6;st.tlv=6;}if(st.oav!==6){st.oscA=6;st.oav=6;}")
rep('<label for="oscA">Shifts, ± degrees<input','<label for="oscA">Shifts, within ± degrees<input')
rep("Shifts of ±'+st.oscA+'° about every '+st.oscP+' minutes around the","Random shifts within about ±'+st.oscA+'°, turning over roughly every '+st.oscP+' minutes, around the")
rep("and a breeze that swings back and forth around the forecast.","and a breeze that wanders around the forecast: an irregular swing with a typical period, built from small random steps, as wind-shift studies model it. Set the size to what you expect; ±5 to ±10° suits a steady breeze.")
rep("function windAt(p,ti){","let WP=null;   // a what-if wind: the forecast turned by dd degrees and scaled by sf\nfunction windAt(p,ti){const w=windAt0(p,ti);return WP?{d:w.d+WP.dd,kn:w.kn*WP.sf,gust:w.gust*WP.sf,hr:w.hr}:w;}\nfunction windAt0(p,ti){")
rep("const w0=windAt(MARKS.S,st.t).d,b=id==='Z'?w0+180:w0;","const w0=windAt0(MARKS.S,st.t).d,b=id==='Z'?w0+180:w0;")
open(F,'w').write(body);print(len(body))
