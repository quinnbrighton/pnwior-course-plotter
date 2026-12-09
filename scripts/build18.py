"""Stage 18: time dots.  Mark where the boat is every 15 minutes on the fastest route and on the shifting-breeze
track, and tabulate how far apart the two are at each of those times."""
import os,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
# time stamps (seconds from the start of the leg) on every track point
i=body.index('function simTo(');j=body.index('function markLegs(');s,n=re.subn(r"pts\.push\(\[p\.lat,p\.lon,(\w+),(\d)\]\)",r"pts.push([p.lat,p.lon,\1,\2,t])",body[i:j]);assert n==7,n;body=body[:i]+s+body[j:]
rep("pts.push([la[n],lo[n],T2(tc),ch?1:0]);","pts.push([la[n],lo[n],T2(tc),ch?1:0,s.t+i*dt]);")
rep("pts.push([found.lat,found.lon,T2(found.tc),0]);","pts.push([found.lat,found.lon,T2(found.tc),0,s.t+(step-1)*dt+found.fr*dt]);")
rep("function schedSim(){","""function trkAt(pts,ts){ // where a time-stamped track is at ts seconds, or null past its end
  if(!pts||!pts.length||ts>pts[pts.length-1][4]+1)return null;for(let i=1;i<pts.length;i++){const a=pts[i-1],b=pts[i];if(ts<=b[4]){const f=b[4]>a[4]?Math.max(0,(ts-a[4])/(b[4]-a[4])):1;return{lat:a[0]+(b[0]-a[0])*f,lon:a[1]+(b[1]-a[1])*f};}}
  const e=pts[pts.length-1];return{lat:e[0],lon:e[1]};}
function cmpOk(){const i=st.lay.iso&&ISO&&ISO.key===isoKey()&&!ISO.fail&&ISO.pts.length>1,s=st.lay.trk&&SIM&&SIM.id===st.focus&&SIM.leg===st.simLeg&&!SIM.fail&&SIM.pts.length>1;return{i,s};}
function cmpTimes(){const k=cmpOk(),Ti=k.i?ISO.pts[ISO.pts.length-1][4]:0,Ts=k.s?SIM.pts[SIM.pts.length-1][4]:0,T=Math.max(Ti,Ts)/60,iv=T>=30?15:T>=12?5:2,out=[];for(let m=iv;m<T-0.5&&out.length<40;m+=iv)out.push(m);return{k,Ti,Ts,iv,out};}
function cmpSvg(){const C=cmpTimes();let s='';if(!C.k.i&&!C.k.s)return s;
  for(const m of C.out){const a=C.k.i?trkAt(ISO.pts,m*60):null,b=C.k.s?trkAt(SIM.pts,m*60):null;
    if(a&&b){const p=px(a),q=px(b);s+='<line class="cmpl" x1="'+p[0].toFixed(1)+'" y1="'+p[1].toFixed(1)+'" x2="'+q[0].toFixed(1)+'" y2="'+q[1].toFixed(1)+'"/>';}
    if(b){const q=px(b);s+='<circle class="cmpS" cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="6.5"/><text class="cmpT cmpTs" x="'+q[0].toFixed(1)+'" y="'+(q[1]+3.2).toFixed(1)+'">'+m+'</text>';}
    if(a){const p=px(a);s+='<circle class="cmpI" cx="'+p[0].toFixed(1)+'" cy="'+p[1].toFixed(1)+'" r="6.5"/><text class="cmpT cmpTi" x="'+p[0].toFixed(1)+'" y="'+(p[1]+3.2).toFixed(1)+'">'+m+'</text>';}}
  return s;}
function renderCmp(){const o=$('cmpOut');if(!o)return;const C=cmpTimes();if(!C.k.i||!C.k.s){o.innerHTML=st.lay.iso&&st.lay.trk?'':'<p class="note">Turn on both the fastest route and the shifting-breeze track under Chart layers to compare them at set times.</p>';return;}
  const end=ISO.pts[ISO.pts.length-1],E={lat:end[0],lon:end[1]},one=st.simLeg!=='all';let rows='';
  for(const m of C.out){const a=trkAt(ISO.pts,m*60),b=trkAt(SIM.pts,m*60);if(!a&&!b)continue;const da=a?legOf(a,E).d:0,db=b?legOf(b,E).d:0,sep=a&&b?legOf(a,b).d:null,g=db-da;
    rows+='<tr><td>'+m+' min</td><td>'+(a?(one?da.toFixed(2)+' nm':'sailing'):'finished')+'</td><td>'+(b?(one?db.toFixed(2)+' nm':'sailing'):'finished')+'</td><td>'+(sep===null?'–':sep.toFixed(2)+' nm')+'</td><td>'+(!a||!b?(a?'shifting-breeze boat is in':'fastest route is in'):!one?'–':Math.abs(g)<0.005?'level':(g>0?'fastest route':'shifting-breeze boat')+' by '+Math.abs(g).toFixed(2)+' nm ('+Math.round(Math.abs(g)*1852/10.5)+' lengths)')+'</td></tr>';}
  const dT=C.Ts-C.Ti,ms=x=>Math.floor(x/60)+' min '+String(Math.round(x%60)).padStart(2,'0')+' s';
  o.innerHTML='<div class="eyebrow" style="margin-top:14px">Fastest route against the shifting-breeze track · every '+C.iv+' minutes</div><div class="tw"><table style="min-width:520px"><thead><tr><th>After</th><th>Fastest route'+(one?', to go':'')+'</th><th>Shifting-breeze track'+(one?', to go':'')+'</th><th>Apart</th><th>Closer to the mark</th></tr></thead><tbody>'+rows+
    '</tbody><tfoot><tr><td>Finish</td><td>'+ms(C.Ti)+'</td><td>'+ms(C.Ts)+'</td><td></td><td>'+(Math.abs(dT)<1?'same time':(dT>0?'fastest route':'shifting-breeze boat')+' by '+ms(Math.abs(dT)))+'</td></tr></tfoot></table></div>'+
    '<p class="note">Filled dots on the chart are the fastest route at each time, ringed dots the shifting-breeze track, joined by a thin line. "To go" is the straight-line distance to the end of the leg, so on a leg that bends around land it understates what is left. The two boats sail in different winds: the fastest route uses the steady forecast, the other sails the same forecast with random shifts on top and tacks by rule, so the gap is what the shifts and a simple tacking rule cost or gain, not a prediction of a real boat.</p>';}
function schedSim(){""")
rep("  // marks\n","  s+=cmpSvg();\n  // marks\n")
rep('<div id="isoOut"></div>','<div id="isoOut"></div>\n    <div id="cmpOut"></div>')
rep(".trkd{fill:var(--panel)",".cmpI{fill:var(--ink);stroke:var(--panel);stroke-width:1.5}.cmpS{fill:var(--panel);stroke:var(--ink);stroke-width:2}.cmpl{stroke:var(--ink);stroke-width:1;stroke-dasharray:2 3;opacity:.7}\n.cmpT{font-size:8.5px;font-weight:700;text-anchor:middle;font-variant-numeric:tabular-nums;pointer-events:none}.cmpTi{fill:var(--panel)}.cmpTs{fill:var(--ink)}\n.trkd{fill:var(--panel)")
# refresh the table whenever either track is redrawn
rep("function renderSim(){\n  const o=$('simOut');","function renderSim(){renderCmp();\n  const o=$('simOut');")
rep("function renderIso(){\n  const o=$('isoOut');","function renderIso(){renderCmp();\n  const o=$('isoOut');")
# show the shifting-breeze track by default, once
rep("if(st.lay.trk===undefined)st.lay.trk=1;","if(st.lay.trk===undefined)st.lay.trk=1;if(st.cmpv!==1){st.lay.trk=1;st.lay.iso=1;st.cmpv=1;}")
open(F,'w').write(body);print(len(body))
