"""Sixth build stage: a time bar under the chart."""
import os,json
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
W=json.load(open(R+'/data/processed/window.json'));NT=48*W['days']
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep('.fld{stroke','''.tbar{display:grid;grid-template-columns:auto auto minmax(0,1fr) auto auto;gap:8px;align-items:start;margin-top:10px}
.tbar button{width:36px;height:34px;padding:0;font-size:15px}
.tbtrack{position:relative;min-width:0;padding-top:7px}
.tbtrack input{display:block;width:100%;margin:0;accent-color:var(--accent)}
.tbcov{position:relative;height:5px;margin-top:5px;border-radius:3px;background:var(--line)}
.tbcov span{position:absolute;top:0;bottom:0;border-radius:3px;background:var(--cur)}
.tbdays{position:relative;height:16px;margin-top:3px;font-size:11px;color:var(--muted)}
.tbdays span{position:absolute;top:0;white-space:nowrap;border-left:1px solid var(--line);padding-left:4px}
.tbar output{font-variant-numeric:tabular-nums;font-weight:600;min-width:13ch;text-align:right;padding-top:8px}
.tbar output small{display:block;font-weight:400;color:var(--muted);font-size:11.5px}
@media (max-width:560px){.tbar{grid-template-columns:auto auto minmax(0,1fr) auto}.tbar output{grid-column:1/-1;text-align:left;padding-top:0}.tbar output small{display:inline;margin-left:6px}}
.fld{stroke''')
rep('      <div class="legend">','''      <div class="tbar" role="group" aria-label="Chart time">
        <button type="button" id="tbPlay" aria-label="Play through time">▶</button>
        <button type="button" id="tbPrev" aria-label="Back 30 minutes">‹</button>
        <div class="tbtrack"><input type="range" id="tb" min="0" max="%d" step="1" aria-label="Chart time"><div class="tbcov" id="tbCov" title="Hours covered by the live model forecast"></div><div class="tbdays" id="tbDays"></div></div>
        <button type="button" id="tbNext" aria-label="Forward 30 minutes">›</button>
        <output id="tbOut" for="tb"></output>
      </div>
      <div class="legend">'''%(NT-1))
rep("<span>Soundings in feet at MLLW</span>","<span>Soundings in feet at MLLW</span>\n        <span>Purple strip under the time bar: hours covered by the live model forecast</span>")
i=body.index("let playT=null;");j=body.index("function readAt",i)
body=body[:i]+r'''let playT=null;
function setT(t){st.t=((Math.round(t)%NT)+NT)%NT;st.fcSel=null;renderAll();renderFc();}
function togglePlay(){if(playT){clearInterval(playT);playT=null;}else playT=setInterval(()=>setT(st.t+1),350);$('play').textContent=playT?'Pause':'Play tide';$('tbPlay').textContent=playT?'❚❚':'▶';$('tbPlay').setAttribute('aria-label',playT?'Pause':'Play through time');}
$('play').onclick=togglePlay;$('tbPlay').onclick=togglePlay;
$('tb').addEventListener('input',e=>setT(+e.target.value));
$('tbPrev').onclick=()=>setT(Math.max(0,st.t-1));$('tbNext').onclick=()=>setT(Math.min(NT-1,st.t+1));
{const pc=t=>(t/(NT-1)*100).toFixed(2)+'%';let h='';
  for(let d=0;d*48<NT;d++)h+='<span style="left:'+pc(d*48)+'">'+DAYS[d]+'</span>';$('tbDays').innerHTML=h;
  let c='';if(FX.k){let a=FX.ti[0],p=a;FX.ti.concat([1e9]).slice(1).forEach(t=>{if(t-p>2){c+='<span style="left:'+pc(a)+';width:'+pc(Math.max(p-a,0.5))+'"></span>';a=t;}p=t;});}$('tbCov').innerHTML=c;}
'''+body[j:]
rep("$('tmOut').textContent=tLabel(st.t)+(fxCoef(st.t)?' · live forecast':' · tidal estimate');","$('tmOut').textContent=tLabel(st.t)+(fxCoef(st.t)?' · live forecast':' · tidal estimate');$('tb').value=st.t;$('tbOut').innerHTML=tLabel(st.t)+'<small>'+(fxCoef(st.t)?'live forecast':'tidal estimate')+'</small>';")
open(F,'w').write(body);print(len(body))
