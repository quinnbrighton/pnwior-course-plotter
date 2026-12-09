"""Stage 8h: one row of map buttons; current, wind (pressure) and upwind/downwind SOG index maps."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep('.fld{stroke','''.mapsel{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px;align-items:center}
.mapsel .eyebrow{margin-right:4px}
.mapsel button{padding:6px 11px}
.mapsel button[aria-pressed="true"]{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.fdbar{display:block;width:100%;max-width:300px;height:12px;border:1px solid var(--line);background:linear-gradient(90deg,#440154,#3b528b,#21918c,#5ec962,#fde725)}
.fld{stroke''')
rep('<g id="gRc">','<g id="gFd"><image id="fdImg" preserveAspectRatio="none" opacity="0.85"></image></g><g id="gRc">')
rep('      <div class="vmleg" id="rcLegend" hidden>','''      <div class="mapsel" role="group" aria-label="Map layer" id="mapsel">
        <span class="eyebrow">Map</span>
        <button type="button" data-m="rc">Route cost</button>
        <button type="button" data-m="cur">Current</button>
        <button type="button" data-m="wind">Wind</button>
        <button type="button" data-m="up">Upwind SOG index</button>
        <button type="button" data-m="dn">Downwind SOG index</button>
        <button type="button" data-m="exg">Excursion gain</button>
        <button type="button" data-m="vmh">Tack heatmap</button>
        <button type="button" data-m="none">None</button>
      </div>
      <div class="vmleg" id="fdLegend" hidden>
        <div class="vmtx">
          <div class="eyebrow" id="fdTitle"></div>
          <div class="fdbar" role="img" aria-label="Colour scale from dark purple for the lowest value to yellow for the highest"></div>
          <div class="exends"><span id="fdLo"></span><span id="fdMid"></span><span id="fdHi"></span></div>
          <p class="note" style="margin-top:6px" id="fdNote"></p>
        </div>
      </div>
      <div class="vmleg" id="rcLegend" hidden>''')
# the three old map checkboxes stay in the page for their wiring but are hidden; the buttons drive them
rep('<label><input type="checkbox" id="lyRc" data-k="rc">Route cost map</label>' if '<label><input type="checkbox" id="lyRc" data-k="rc">Route cost map</label>' in body else '<label><input type="checkbox" id="lyRc">Route cost map</label>','<label hidden><input type="checkbox" id="lyRc">Route cost map</label>')
rep('<label><input type="checkbox" id="lyExg">Excursion gain map</label>','<label hidden><input type="checkbox" id="lyExg">Excursion gain map</label>')
rep('<label><input type="checkbox" id="lyVmh">Tack heatmap</label>','<label hidden><input type="checkbox" id="lyVmh">Tack heatmap</label>')
rep("if(st.lay.stn===undefined)st.lay.stn=1;","if(st.lay.stn===undefined)st.lay.stn=1;\nif(!['rc','cur','wind','up','dn','exg','vmh','none'].includes(st.map))st.map=st.lay&&st.lay.exg?'exg':st.lay&&st.lay.vmh?'vmh':'rc';")
rep("function applyLayers(){","function setMap(m){st.map=m;st.lay.rc=m==='rc'?1:0;st.lay.exg=m==='exg'?1:0;st.lay.vmh=m==='vmh'?1:0;}\nfunction applyLayers(){setMap(st.map);document.querySelectorAll('#mapsel button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===st.map));setTimeout(fdDraw,0);")
rep("$('gSpd').style.display=st.lay.spd&&!vmhOn()&&!exgOn()&&!rcOn()?'':'none';","$('gSpd').style.display=st.lay.spd&&st.map==='none'?'':'none';")
rep("if(Ly.cur){const F=fieldAll(),step=30","if(Ly.cur||st.map==='cur'){const F=fieldAll(),step=30")
rep("  if(Ly.wnd&&st.hrrr&&hrAt(MARKS.S,st.t)&&!rcOn()&&!exgOn()&&!vmhOn()&&!(Ly.vmc&&st.simLeg!=='all'&&st.usePolar&&st.vis.includes(st.focus))){const stp=96;","  if(st.hrrr&&hrAt(MARKS.S,st.t)&&(['wind','up','dn'].includes(st.map)||(Ly.wnd&&st.map==='none'))){const stp=['wind','up','dn'].includes(st.map)?78:96;")
rep("    for(let gy=stp/2;gy<h;gy+=stp)for(let gx=stp/2;gx<w;gx+=stp){const q={lat:LAT0-(cy+(gy-h/2)/k)/60,lon:LON0+(cx+(gx-w/2)/k)/(60*CK)},W=hrAt(q,st.t);","    for(let gy=stp/2;gy<h;gy+=stp)for(let gx=stp/2;gx<w;gx+=stp){const q={lat:LAT0-(cy+(gy-h/2)/k)/60,lon:LON0+(cx+(gx-w/2)/k)/(60*CK)},W=windAt(q,st.t);")
rep("let EXG=null;",r'''/* ---------- field maps: current, wind, SOG index ---------- */
let FD=null;
function fdDraw(){
  const kind=st.map,on=['cur','wind','up','dn'].includes(kind);$('gFd').style.display=on?'':'none';$('fdLegend').hidden=!on;if(!on||!FN)return;
  if(!FD||FD.fn!==FN||FD.dem!==(DEMC?1:0)){const dx=0.0016,dy=0.00108,w=Math.ceil((FM.lon1-FM.lon0)/dx),h=Math.ceil((FM.lat1-FM.lat0)/dy),el=new Int32Array(w*h),ok=new Uint8Array(w*h);
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x,p={lon:FM.lon0+(x+0.5)*dx,lat:FM.lat1-(y+0.5)*dy},dz=depthAt(p);el[i]=nearEl(p,0.3);ok[i]=DEMC?(dz!==null&&dz>0?1:0):(el[i]>=0?1:0);}
    const cv=document.createElement('canvas');cv.width=w;cv.height=h;const g=cv.getContext('2d');FD={fn:FN,dem:DEMC?1:0,w,h,dx,dy,el,ok,cv,g,img:g.createImageData(w,h),val:new Float32Array(w*h),key:null};
    const a=xy({lon:FM.lon0,lat:FM.lat1}),b=xy({lon:FM.lon0+w*dx,lat:FM.lat1-h*dy}),im=$('fdImg');im.setAttribute('x',a[0]);im.setAttribute('y',a[1]);im.setAttribute('width',b[0]-a[0]);im.setAttribute('height',b[1]-a[1]);}
  const key=[kind,st.t,st.nudge,st.hrrr,adjK(),st.windT,st.kn,st.useCur,st.usePolar].join('|');if(FD.key===key)return;FD.key=key;
  const Fd=fieldAll(),V=FD,vals=[];
  for(let i=0;i<V.val.length;i++){V.val[i]=NaN;if(!V.ok[i])continue;const e=V.el[i],c=e>=0?[Fd.u[e],Fd.v[e]]:[0,0];let v;
    if(kind==='cur'){if(e<0)continue;v=Math.hypot(c[0],c[1]);}
    else{const p={lon:FM.lon0+(i%V.w+0.5)*V.dx,lat:FM.lat1-(Math.floor(i/V.w)+0.5)*V.dy},wg=windAt(p,st.t);
      if(kind==='wind')v=wg.kn;
      else{const cc=st.useCur?c:[0,0],ww=waterWind(wg,cc);if(ww.kn<=0.5)continue;const P=polarC(ww.kn),ux=Math.sin(rad(wg.d)),uy=Math.cos(rad(wg.d)),wx=Math.sin(rad(ww.d)),wy=Math.cos(rad(ww.d));
        v=kind==='up'?(P.bv*wx+cc[0])*ux+(P.bv*wy+cc[1])*uy:-(-P.rv*wx+cc[0])*ux-(-P.rv*wy+cc[1])*uy;}}
    V.val[i]=v;if(i%5===0)vals.push(v);}
  vals.sort((a,b)=>a-b);let lo=vals.length?vals[Math.floor(vals.length*0.02)]:0,hi=vals.length?vals[Math.floor(vals.length*0.98)]:1;if(kind==='cur')lo=0;if(hi-lo<0.3){const m=(hi+lo)/2;lo=m-0.15;hi=m+0.15;}
  const RP=[[68,1,84],[59,82,139],[33,145,140],[94,201,98],[253,231,37]],d=V.img.data;
  for(let i=0;i<V.val.length;i++){const q=i*4,v=V.val[i];if(v!==v){d[q+3]=0;continue;}const t=Math.max(0,Math.min(0.9999,(v-lo)/(hi-lo)))*4,k=Math.floor(t),f=t-k,a=RP[k],b=RP[k+1];d[q]=a[0]+(b[0]-a[0])*f;d[q+1]=a[1]+(b[1]-a[1])*f;d[q+2]=a[2]+(b[2]-a[2])*f;d[q+3]=255;}
  V.g.putImageData(V.img,0,0);$('fdImg').setAttribute('href',V.cv.toDataURL('image/png'));
  $('fdLo').textContent=lo.toFixed(1)+' kn';$('fdMid').textContent=((lo+hi)/2).toFixed(1);$('fdHi').textContent=hi.toFixed(1)+' kn';
  $('fdTitle').textContent={cur:'Current · speed of the surface current',wind:'Wind · pressure across the Sound',up:'Upwind SOG index · speed made good straight upwind, over the ground',dn:'Downwind SOG index · speed made good straight downwind, over the ground'}[kind];
  $('fdNote').textContent={cur:'Colour is the speed of the modelled surface current at the chart time; the thin arrows show which way it sets. Yellow is the strongest current on the chart, dark purple is slack.',
    wind:'Colour is the forecast wind speed at the chart time'+(st.adj?', after matching to your observed wind':'')+': yellow is the most pressure on the chart, dark purple the least. The arrows point the way the wind is blowing, with the speed in knots beside each. The scale stretches to whatever range is on the chart, so check the numbers: a full sweep of colour can be only a knot or two.',
    up:'For each point: take the wind over the water there (the wind minus the current), look up the best upwind VMG in the polar, then add the part of the current that carries you up or down the wind line. The result is how fast you close on a mark dead upwind from that spot, in knots over the ground. Yellow is the fastest water for a beat, dark purple the slowest. It combines pressure and current into one number'+(st.useCur?'':' (current is switched off, so this is pressure alone)')+'.',
    dn:'For each point: take the wind over the water there (the wind minus the current), look up the best downwind VMG in the polar, then add the part of the current that carries you down or up the wind line. The result is how fast you close on a mark dead downwind from that spot, in knots over the ground. Yellow is the fastest water for a run, dark purple the slowest'+(st.useCur?'':' (current is switched off, so this is pressure alone)')+'. The polar assumes the spinnaker is up.'}[kind]+' The colour scale runs from the 2nd to the 98th percentile of the values on the chart.';
}
function fdRead(p){if(!FD||!['cur','wind','up','dn'].includes(st.map))return'';const x=Math.floor((p.lon-FM.lon0)/FD.dx),y=Math.floor((FM.lat1-p.lat)/FD.dy);if(x<0||y<0||x>=FD.w||y>=FD.h)return'';const v=FD.val[y*FD.w+x];
  return v!==v?'':'<br>'+{cur:'Current',wind:'Wind',up:'Upwind SOG index',dn:'Downwind SOG index'}[st.map]+': <b>'+v.toFixed(1)+' kn</b>';}
let EXG=null;''')
rep("+rcRead(p)+exRead(p)+vmRead(p);}","+fdRead(p)+rcRead(p)+exRead(p)+vmRead(p);}")
rep("$('lyIso').addEventListener(","$('mapsel').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;setMap(b.dataset.m);renderAll();});\n$('lyIso').addEventListener(")
rep("lay:{depth:1,snd:1,aids:1,haz:1,tss:1,cur:1,stn:1,spd:1,frt:1","map:'rc',lay:{depth:1,snd:1,aids:1,haz:1,tss:1,cur:1,stn:1,spd:1,frt:1")
open(F,'w').write(body);print(len(body))
