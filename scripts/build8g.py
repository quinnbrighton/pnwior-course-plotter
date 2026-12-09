"""Stage 8g: match the forecast wind to an observed wind (turn and scale the HRRR field)."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep('        <label class="legsel" for="simLeg">Leg to sail<select id="simLeg"></select></label>','''        <label class="legsel" for="simLeg">Leg to sail<select id="simLeg"></select></label>
        <div class="pair">
          <label for="obsDir">Observed wind from, °M<input class="num" type="number" id="obsDir" min="0" max="359" step="1" placeholder="e.g. 150"></label>
          <label for="obsKn">Observed speed, kn<input class="num" type="number" id="obsKn" min="0" max="60" step="0.5" placeholder="e.g. 12"></label>
        </div>
        <div class="mcrow" style="margin-top:8px"><button type="button" id="obsSet">Match forecast to this</button><button type="button" id="obsClear">Back to forecast</button></div>
        <p class="note" id="obsNote" style="margin-top:6px"></p>''')
rep("function windAt(p,ti){const w=windAt0(p,ti);return WP?",r'''const adjK=()=>st.adj?st.adj.dd+'/'+st.adj.sf:'0';
function windAdj(p,ti){const w=windAt0(p,ti),a=st.adj;return a&&w.hr?{d:n360(w.d+a.dd),kn:w.kn*a.sf,gust:w.gust*a.sf,hr:w.hr,adj:1}:w;}   // the forecast turned and scaled to match an observation
function windAt(p,ti){const w=windAdj(p,ti);return WP?''')
rep("const w0=windAt0(MARKS.S,st.t).d,b=id==='Z'?w0+180:w0;","const w0=windAdj(MARKS.S,st.t).d,b=id==='Z'?w0+180:w0;")
rep("st.hrrr,st.windT","st.hrrr,adjK(),st.windT",0)
rep("(W0.hr?'<br><small style=\"color:var(--muted)\">HRRR at start</small>':'')","(W0.hr?'<br><small style=\"color:var(--muted)\">'+(W0.adj?'HRRR, matched to observed':'HRRR at start')+'</small>':'')")
rep("  $('useHrrr').checked=!!st.hrrr;",r'''  {const a=st.adj,ML=st.simLeg==='all'?null:markLegs(byId(st.focus))[st.simLeg],where=ML?(MARKS[ML.from]?MARKS[ML.from].short:'the leg start'):'the start';
    $('obsNote').textContent=a?'The HRRR forecast is turned '+Math.abs(Math.round(a.dd))+'° '+(a.dd>=0?'right':'left')+' and scaled to '+Math.round(a.sf*100)+'% everywhere, to match '+b3(a.oM)+'°M at '+a.oK+' kn observed at '+a.at+' at '+a.when+'. Its pattern across the Sound and through the day is kept. Every route and map uses it.':'Enter the wind you measure and press Match: the forecast is turned and scaled to agree with it at '+where+' at the chart time, keeping its pattern across the Sound. Use it on the water, leg by leg.';}
  $('useHrrr').checked=!!st.hrrr;''')
rep("$('lyIso').addEventListener(",r'''$('obsSet').onclick=()=>{const dM=parseFloat($('obsDir').value),kn=parseFloat($('obsKn').value),ML=st.simLeg==='all'?null:markLegs(byId(st.focus))[st.simLeg],p=ML?ML.a:MARKS.S,h=hrAt(p,st.t),n=$('obsNote');
  if(!isFinite(dM)||!isFinite(kn)||kn<=0){n.textContent='Enter both the direction in degrees magnetic and the speed in knots.';return;}
  if(!h||h.kn<1){n.textContent='The HRRR forecast does not cover '+tLabel(st.t)+' or is near calm there, so there is nothing to match. Set the wind by hand in the panel below instead.';return;}
  st.adj={dd:Math.round(((n360(dM+st.varE)-h.d+540)%360-180)*10)/10,sf:Math.max(0.3,Math.min(3,Math.round(kn/h.kn*100)/100)),oM:Math.round(dM),oK:kn,at:ML&&MARKS[ML.from]?MARKS[ML.from].short:'the start',when:tLabel(st.t)};st.hrrr=true;renderAll();};
$('obsClear').onclick=()=>{st.adj=null;$('obsDir').value='';$('obsKn').value='';renderAll();};
$('lyIso').addEventListener(''')
rep("if(st.day0!==DAY0){st.hrrr=true;","if(st.day0!==DAY0){st.hrrr=true;st.adj=null;")
open(F,'w').write(body);print(len(body))
