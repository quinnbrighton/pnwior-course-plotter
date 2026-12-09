"""Eighth build stage: water-relative wind, single-leg simulation, best-heading field."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep('.fld{stroke','''.vhP{stroke:var(--port);stroke-width:1.6;fill:none;stroke-linecap:round;opacity:.75}
.vhS{stroke:var(--stbd);stroke-width:1.6;fill:none;stroke-linecap:round;opacity:.75}
.vhR{stroke:var(--ink);stroke-width:1.6;fill:none;stroke-linecap:round;opacity:.6}
.vht{fill:var(--muted);font-size:9.5px;text-anchor:middle;font-variant-numeric:tabular-nums}
.legsel{display:flex;flex-direction:column;gap:4px;font-weight:500;margin-top:12px}
.legsel select{padding:5px 6px;border:1px solid var(--line);border-radius:5px;background:var(--panel);width:100%}
.fld{stroke''')
rep('''          <label><input type="checkbox" id="lyWnd">Wind arrows</label>
        </div>''','''          <label><input type="checkbox" id="lyWnd">Wind arrows</label>
          <label><input type="checkbox" id="lyVmc">Best heading field</label>
        </div>
        <label class="legsel" for="simLeg">Leg to sail<select id="simLeg"></select></label>''')
rep("The suggested track sails the focused course with the polar, the current field and a breeze that swings back and forth around the forecast.","The suggested track sails the chosen leg, starting at the chart time, with the polar, the current field and a breeze that swings back and forth around the forecast. The boat is sailed in the wind it feels over the moving water (the wind minus the current), and the current is then added to get its speed over the ground and toward the mark. The best heading field shows, at each point, the heading that makes the most speed toward the leg's mark right now, coloured by tack, with that speed in knots.")
rep("trk:1,wnd:1},nudge:true,","trk:1,wnd:1,vmc:1},nudge:true,simLeg:0,simCourse:null,")
rep("if(st.lay.trk===undefined)st.lay.trk=1;","if(st.lay.vmc===undefined)st.lay.vmc=1;if(st.simLeg!=='all'&&!(Number.isInteger(st.simLeg)&&st.simLeg>=0))st.simLeg=0;\nif(st.lay.trk===undefined)st.lay.trk=1;")
# water-relative wind
rep("function windAt(p,ti){",r'''function waterWind(w,c){ // the wind felt over moving water: ground wind minus the current
  const e=-w.kn*Math.sin(rad(w.d))-c[0],n=-w.kn*Math.cos(rad(w.d))-c[1];return{d:n360(deg(Math.atan2(-e,-n))),kn:Math.hypot(e,n),gust:w.gust,hr:w.hr};}
function windAt(p,ti){''')
rep("const n=sailWater(Math.max(wd,1e-4),n360(deg(Math.atan2(WE,WN))),w);","const n=sailWater(Math.max(wd,1e-4),n360(deg(Math.atan2(WE,WN))),waterWind(w,c));")
rep("const w=breeze(p,t),c=curQ(p,st.t+t/1800),ux=","const c=curQ(p,st.t+t/1800),w=waterWind(breeze(p,t),c),ux=")
# mark-to-mark legs, single-leg simulation, best heading at a point
rep("function simulate(c){\n  const N=nodes(c),out={id:c.id,legs:[],pts:[],fail:false};CTXC.clear();let s={p:N[0].p,t:0},i=0;\n  while(i<N.length-1){",r'''function markLegs(c){const N=nodes(c),out=[];let i=0;while(i<N.length-1){let j=i+1;while(j<N.length-1&&N[j].wp)j++;out.push({i,j,from:N[i].k,to:N[j].k,fin:j===N.length-1,a:N[i].p,b:N[j].p});i=j;}return out;}
function bestHead(p,ti,brg){ // heading making the most speed toward a bearing, in the water-relative wind, no shifts
  const c=curQ(p,ti),w=waterWind(windAt(p,ti),c);if(w.kn<=0.5)return null;
  const P=polar(w.kn),ux=Math.sin(rad(brg)),uy=Math.cos(rad(brg)),rel=n360(w.d-brg),twa=rel>180?360-rel:rel;
  if(twa>=P.ba&&twa<=P.ga){const V=polarV(P,twa),cp=c[0]*uy-c[1]*ux,h=brg+deg(Math.asin(Math.max(-0.9,Math.min(0.9,-cp/V))));
    return{h,mode:'r',tack:rel>180?'P':'S',vmc:(V*Math.sin(rad(h))+c[0])*ux+(V*Math.cos(rad(h))+c[1])*uy};}
  const up=twa<P.ba,ang=up?P.ba:P.ga,V=(up?P.bv:P.rv)/Math.abs(Math.cos(rad(ang))),hd={P:w.d+ang,S:w.d-ang},vm=q=>(V*Math.sin(rad(hd[q]))+c[0])*ux+(V*Math.cos(rad(hd[q]))+c[1])*uy,vp=vm('P'),vs=vm('S');
  return vp>=vs?{h:hd.P,mode:up?'u':'d',tack:'P',vmc:vp,other:vs}:{h:hd.S,mode:up?'u':'d',tack:'S',vmc:vs,other:vp};}
function simulate(c){
  const N=nodes(c),out={id:c.id,leg:st.simLeg,legs:[],pts:[],fail:false};CTXC.clear();const ML=markLegs(c),one=st.simLeg!=='all'&&ML[st.simLeg];
  let s={p:one?N[one.i].p:N[0].p,t:0},i=one?one.i:0;const end=one?one.j:N.length-1;
  while(i<end){''')
rep("if(!SIM||SIM.id!==st.focus){o.innerHTML=","if(!SIM||SIM.id!==st.focus||SIM.leg!==st.simLeg){o.innerHTML=")
rep("'<div class=\"eyebrow\" style=\"margin-top:14px\">Suggested track in a shifting breeze</div>","'<div class=\"eyebrow\" style=\"margin-top:14px\">Suggested track in a shifting breeze · '+(st.simLeg==='all'?'whole course from '+tLabel(st.t):'this leg, starting '+tLabel(st.t))+'</div>")
rep("if(Ly.trk&&SIM&&SIM.id===st.focus&&st.vis.includes(st.focus)){",r'''if(Ly.vmc&&st.simLeg!=='all'&&st.usePolar&&st.vis.includes(st.focus)){const ML=markLegs(byId(st.focus))[st.simLeg];if(ML){const stp=62,D={P:'',S:'',R:''},NN=nodes(byId(st.focus));let tx='';
    for(let gy=stp/2;gy<h;gy+=stp)for(let gx=stp/2+stp/2*(Math.round(gy/stp)%2);gx<w;gx+=stp){const q={lat:LAT0-(cy+(gy-h/2)/k)/60,lon:LON0+(cx+(gx-w/2)/k)/(60*CK)},dd=depthAt(q);if(dd===null||dd<15)continue;
      let tg=ML.b;for(let n2=ML.j;n2>ML.i;n2--){if(n2===ML.i+1||minDepth(q,NN[n2].p)>=15){tg=NN[n2].p;break;}}   // aim at the furthest point of the route in clear sight
      const L=legOf(q,tg);if(L.d<0.06)continue;const o=bestHead(q,st.t,L.t);if(!o||o.vmc<=0)continue;const a=rad(o.h),len=Math.min(26,7+o.vmc*2.6),ex=gx+Math.sin(a)*len,ey=gy-Math.cos(a)*len;
      D[o.mode==='r'?'R':o.tack]+='M'+gx.toFixed(1)+' '+gy.toFixed(1)+'L'+ex.toFixed(1)+' '+ey.toFixed(1)+'M'+(ex-Math.sin(a-0.5)*5).toFixed(1)+' '+(ey+Math.cos(a-0.5)*5).toFixed(1)+'L'+ex.toFixed(1)+' '+ey.toFixed(1)+'L'+(ex-Math.sin(a+0.5)*5).toFixed(1)+' '+(ey+Math.cos(a+0.5)*5).toFixed(1);
      tx+='<text class="vht halo" x="'+gx.toFixed(1)+'" y="'+(gy+12).toFixed(1)+'">'+o.vmc.toFixed(1)+'</text>';}
    s+='<path class="vhP" d="'+D.P+'"/><path class="vhS" d="'+D.S+'"/><path class="vhR" d="'+D.R+'"/>'+tx;}}
  if(Ly.trk&&SIM&&SIM.id===st.focus&&SIM.leg===st.simLeg&&st.vis.includes(st.focus)){''')
# leg selector plumbing
rep("  $('useHrrr').checked=!!st.hrrr;",r'''  {if(st.simCourse!==st.focus){st.simCourse=st.focus;st.simLeg=0;}const ML=markLegs(byId(st.focus));if(st.simLeg!=='all'&&st.simLeg>=ML.length)st.simLeg=0;
    $('simLeg').innerHTML=ML.map((l,i)=>'<option value="'+i+'">'+l.from+' → '+(l.fin?'Finish':l.to)+' · '+(l.fin?'finish':MARKS[l.to].short)+'</option>').join('')+'<option value="all">Whole course</option>';$('simLeg').value=String(st.simLeg);$('lyVmc').checked=!!st.lay.vmc;}
  $('useHrrr').checked=!!st.hrrr;''')
rep("$('lyWnd').addEventListener(","$('lyVmc').addEventListener('change',e=>{st.lay.vmc=e.target.checked?1:0;renderAll();});\n$('simLeg').addEventListener('change',e=>{st.simLeg=e.target.value==='all'?'all':+e.target.value;renderAll();fit();});\n$('lyWnd').addEventListener(")
rep("ids.forEach(id=>nodes(byId(id)).forEach(n=>{const q=xy(n.p);","const one=st.mode==='swap'&&st.simLeg!=='all'&&st.simCourse===st.focus&&st.vis.length===1?markLegs(byId(st.focus))[st.simLeg]:null;\n  ids.forEach(id=>nodes(byId(id)).forEach((n,ni)=>{if(one&&(ni<one.i||ni>one.j))return;const q=xy(n.p);")
rep("  if(Ly.wnd&&st.hrrr&&hrAt(MARKS.S,st.t)){const stp=96;","  if(Ly.wnd&&st.hrrr&&hrAt(MARKS.S,st.t)&&!(Ly.vmc&&st.simLeg!=='all'&&st.usePolar&&st.vis.includes(st.focus))){const stp=96;")
rep("The best heading field shows, at each point,","While the best heading field is showing, the wind arrows are hidden to keep the chart readable. The best heading field shows, at each point,")
open(F,'w').write(body);print(len(body))
