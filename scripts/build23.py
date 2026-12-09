"""Stage 23: forced via points. Click the chart to make the fastest-route search pass within ~100 yd of chosen points;
the leg sheet reports time lost against the fastest route, in total and for each point alone."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
s=open(F).read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
# CSS
rep(".isoF{", ".viaL{stroke:#7b2cbf;stroke-width:3.2;stroke-dasharray:8 4;fill:none;stroke-linecap:round;stroke-linejoin:round}.viaH{stroke:var(--panel);stroke-width:6.5;fill:none;opacity:.85;stroke-linecap:round;stroke-linejoin:round}.viaD{fill:#7b2cbf;stroke:var(--panel);stroke-width:2}.viaT{fill:#fff;font-size:10px;font-weight:700;text-anchor:middle;pointer-events:none}#svg.via{cursor:crosshair}#viaBtn[aria-pressed=\"true\"]{background:#7b2cbf;color:#fff;border-color:#7b2cbf}.viaok{color:var(--stbd)}.viabad{color:var(--port)}\n.isoF{")
# UI
rep('''        <label class="legsel" for="simLeg">Leg to sail<select id="simLeg"></select></label>''', '''        <label class="legsel" for="simLeg">Leg to sail<select id="simLeg"></select></label>
        <div class="mcrow"><button type="button" id="viaBtn" aria-pressed="false">Place via points</button><button type="button" id="viaClear">Clear via points</button></div>
        <p class="note" style="margin-top:6px">Turn on, then click the chart to make the route go through that spot (within about 100 yd); click a point again to remove it. Up to four per leg, put in the order that adds the least distance. The leg sheet shows the time lost against the fastest route, in total and for each point on its own.</p>''')
rep('''    <div id="isoOut"></div>''', '''    <div id="isoOut"></div>
    <div id="viaOut"></div>''')
# state
rep("const save=()=>{", "if(!st.via||typeof st.via!=='object')st.via={};st.viaMode=false;\nconst save=()=>{")
# engine (placed before renderIso)
rep("function renderIso(){renderCmp();", r'''/* ---------- forced via points ---------- */
const viaK=()=>st.focus+'|'+st.simLeg,viaPts=()=>(st.simLeg==='all'?[]:(st.via[viaK()]||[]));
let VIA=null,viaT=null;
const viaKey=()=>isoKey()+'|'+JSON.stringify(viaPts());
function viaChain(c,ML,list){ // route from the leg start through the listed points, then the leg's own waypoints to the mark
  ISOX={shift:!!st.isoShift,coarse:false};const N=nodes(c),lim=N.slice(ML.i+1,ML.j+1).some(n=>n.dl)?9:15;ISOW=wallsFor(N,ML.i,ML.j);
  let cur={p:N[ML.i].p,t:0,tack:null};const pts=[],arr=[];let tacks=0,d=0;
  const tg=list.map(q=>({p:{lat:q[0],lon:q[1]},r:0.05,via:1}));for(let k=ML.i+1;k<=ML.j;k++){if(!N[k].pass)tg.push({p:N[k].p,r:N[k].wp?0.15:0.04});}
  for(let i=0;i<tg.length;i++){const r=isoSeg(cur,tg[i].p,tg[i].r,lim,null,0);if(r.fail)return{fail:true,at:tg[i].via?i+1:0};pts.push(...r.pts);tacks+=r.tacks;d+=r.d;cur={p:r.p,t:r.t,tack:r.tack};if(tg[i].via)arr.push(r.t);}
  return{pts,T:cur.t,tacks,d,arr};}
function viaRun(){
  const c=byId(st.focus),ML=markLegs(c)[st.simLeg],V=viaPts();if(!ML||!V.length)return null;CTXC.clear();
  let best=null;if(ISO&&ISO.key===isoKey()&&!ISO.fail&&ISO.leg===st.simLeg)best={T:ISO.legs.reduce((a,l)=>a+l.T,0)*3600,tacks:ISO.legs.reduce((a,l)=>a+l.tacks,0),d:ISO.legs.reduce((a,l)=>a+l.d,0)};
  if(!best){const R=isoRoute(c);if(!R.fail)best={T:R.legs.reduce((a,l)=>a+l.T,0)*3600,tacks:R.legs.reduce((a,l)=>a+l.tacks,0),d:R.legs.reduce((a,l)=>a+l.d,0)};}
  const all=viaChain(c,ML,V),each=V.length>1?V.map(q=>viaChain(c,ML,[q])):null;
  return{best,all,each,n:V.length,leg:ML};}
function schedVia(){clearTimeout(viaT);if(!viaPts().length){VIA=null;renderVia();return;}if(VIA&&VIA.key===viaKey()){renderVia();return;}if(playT){renderVia();return;}renderVia();
  viaT=setTimeout(()=>{const k=viaKey();try{VIA=viaRun();if(VIA)VIA.key=k;}catch(e){VIA={fail:1,msg:e.message,key:k};}draw();renderVia();},260);}
function viaSvg(){const V=viaPts();if(!V.length||!st.vis.includes(st.focus))return'';let s='';
  if(VIA&&VIA.key===viaKey()&&VIA.all&&!VIA.all.fail){let d='';VIA.all.pts.forEach((q,i)=>{const a=px({lat:q[0],lon:q[1]});d+=(i?'L':'M')+a[0].toFixed(1)+' '+a[1].toFixed(1);});s+='<path class="viaH" d="'+d+'"/><path class="viaL" d="'+d+'"/>';}
  V.forEach((q,i)=>{const a=px({lat:q[0],lon:q[1]});s+='<circle class="viaD" cx="'+a[0].toFixed(1)+'" cy="'+a[1].toFixed(1)+'" r="8"/><text class="viaT" x="'+a[0].toFixed(1)+'" y="'+(a[1]+3.5).toFixed(1)+'">'+(i+1)+'</text>';});
  return s;}
function renderVia(){const o=$('viaOut');if(!o)return;const V=viaPts();
  if(st.simLeg==='all'){o.innerHTML=st.viaMode?'<p class="note">Choose a single leg under "Leg to sail" to place via points.</p>':'';return;}
  if(!V.length){o.innerHTML=st.viaMode?'<p class="note">Click the chart to add a via point on this leg.</p>':'';return;}
  if(!VIA||VIA.key!==viaKey()){o.innerHTML='<p class="note">'+(playT?'Via-point routing is paused while time is playing.':'Routing through your points…')+'</p>';return;}
  if(VIA.fail){o.innerHTML='<p class="note viabad">Could not route through the points ('+(VIA.msg||'')+').</p>';return;}
  const B=VIA.best,A=VIA.all,f=x=>{const m=Math.floor(x/60),s=Math.round(x%60);return m+' min '+String(s).padStart(2,'0')+' s';},lost=(T)=>{const L=T-B.T,pc=L/B.T*100;return Math.abs(pc)<1?'<span class="viaok">about the same (within the search\'s ~1% accuracy)</span>':L<0?'<span class="viaok">'+f(-L)+' faster ('+(-pc).toFixed(1)+'%): the search missed this line</span>':'<span class="viabad">+'+f(L)+' ('+pc.toFixed(1)+'%)</span>';};
  if(!B){o.innerHTML='<p class="note viabad">No fastest route to compare with for this leg.</p>';return;}
  let rows='<tr><td>Fastest route</td><td>'+f(B.T)+'</td><td>—</td><td>'+B.tacks+'</td><td>'+B.d.toFixed(2)+'</td></tr>';
  rows+=A.fail?'<tr><td>Through all your points</td><td colspan="4" class="viabad">'+(A.at?'Point '+A.at+' cannot be reached (land, under the depth limit, or behind an obstruction)':'No route found')+'</td></tr>':'<tr><td><b>Through all your points</b></td><td><b>'+f(A.T)+'</b></td><td><b>'+lost(A.T)+'</b></td><td>'+A.tacks+'</td><td>'+A.d.toFixed(2)+'</td></tr>';
  if(VIA.each)VIA.each.forEach((e,i)=>{rows+='<tr><td>Point '+(i+1)+' only</td><td>'+(e.fail?'—':f(e.T))+'</td><td>'+(e.fail?'<span class="viabad">unreachable</span>':lost(e.T))+'</td><td>'+(e.fail?'':e.tacks)+'</td><td>'+(e.fail?'':e.d.toFixed(2))+'</td></tr>';});
  const arr=!A.fail&&A.arr.length?' Arrival at '+A.arr.map((t,i)=>'point '+(i+1)+' '+tLabel(st.t+t/1800).slice(-5)).join(', ')+'.':'';
  o.innerHTML='<div class="eyebrow" style="margin-top:14px">Forced through your via points · this leg from '+tLabel(st.t)+'</div><div class="tw"><table style="min-width:560px"><thead><tr><th>Route</th><th>Time</th><th>Time lost</th><th>Tacks</th><th>Sailed nm</th></tr></thead><tbody>'+rows+'</tbody></table></div><p class="note">Same isochrone search, wind, current, polar and '+st.tackLoss+' s tack loss as the fastest route, but it has to pass within about 100 yd of each point in order. "Only" rows force one point at a time, so you can see which choice costs the time.'+arr+'</p>';}
function renderIso(){renderCmp();''')
# draw + render hooks
rep("  dyn.innerHTML=s;", "  s+=viaSvg();dyn.innerHTML=s;")
rep("function renderAll(){renderList();renderWind();renderLegs();draw();save();schedSim();schedIso();", "function renderAll(){renderList();renderWind();renderLegs();draw();save();schedSim();schedIso();schedVia();")
# click handling + buttons
rep("svg.addEventListener('pointermove',readAt);svg.addEventListener('pointerdown',readAt);", r'''svg.addEventListener('pointermove',readAt);svg.addEventListener('pointerdown',readAt);
let VD=null;svg.addEventListener('pointerdown',e=>{VD=ptr.size<=1?[e.clientX,e.clientY]:null;});
svg.addEventListener('pointerup',e=>{const d=VD;VD=null;if(!st.viaMode||!d||Math.hypot(e.clientX-d[0],e.clientY-d[1])>5||st.simLeg==='all')return;
  const r=svg.getBoundingClientRect(),X=view.cx+(e.clientX-r.left-view.w/2)/view.k,Y=view.cy+(e.clientY-r.top-view.h/2)/view.k,p=[LAT0-Y/60,LON0+X/(60*CK)],V=viaPts().slice();
  const hit=V.findIndex(q=>{const a=px({lat:q[0],lon:q[1]});return Math.hypot(a[0]-(e.clientX-r.left),a[1]-(e.clientY-r.top))<14;});
  if(hit>=0)V.splice(hit,1);else{if(V.length>=4)return;const ML=markLegs(byId(st.focus))[st.simLeg],seq=[[ML.a.lat,ML.a.lon],...V,[ML.b.lat,ML.b.lon]],D=(a,b)=>legOf({lat:a[0],lon:a[1]},{lat:b[0],lon:b[1]}).d;
    let bi=0,bc=1e9;for(let i=0;i<seq.length-1;i++){const c=D(seq[i],p)+D(p,seq[i+1])-D(seq[i],seq[i+1]);if(c<bc){bc=c;bi=i;}}V.splice(bi,0,p);}
  st.via[viaK()]=V;renderAll();});
$('viaBtn').addEventListener('click',()=>{st.viaMode=!st.viaMode;$('viaBtn').setAttribute('aria-pressed',st.viaMode);$('viaBtn').textContent=st.viaMode?'Placing via points: on':'Place via points';svg.classList.toggle('via',st.viaMode);renderVia();});
$('viaClear').addEventListener('click',()=>{delete st.via[viaK()];VIA=null;renderAll();});''')
open(F,'w').write(s);print(len(s))
