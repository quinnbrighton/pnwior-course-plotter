import json,sys
S=sys.argv[1]
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a)
    assert n>=1 and (count==0 or n==count),(a[:70],n)
    body=body.replace(a,b)
def splice(a,b,new):
    global body
    i=body.index(a); j=body.index(b,i); body=body[:i]+new+body[j:]
dem=open(S+'/dem.json').read(); field=open(S+'/field.json').read(); routes=open(S+'/routes.json').read()
rep('const POLAR=','const DEM='+dem+';\nconst FIELD='+field+';\nconst ROUTES='+routes+';\nconst POLAR=')
# tokens
rep('--d10:#d2e7f0; --d5:#bcdbeb; --d2:#9dcae2; --dry:#c5d2a4;','--z1:#6fa9cf; --z2:#93c3de; --z3:#b7d8e9; --z4:#cbe2ee; --z5:#d8eaf2; --dry:#c5d2a4;')
rep('--d10:#123240; --d5:#184053; --d2:#1f5169; --dry:#3b4b36;','--z1:#2f6f90; --z2:#235a76; --z3:#1a465c; --z4:#153a4c; --z5:#11303f; --dry:#3b4b36;',2)
rep('.snd{fill','''.fld{stroke:var(--cur);fill:none;stroke-width:1.2;opacity:.8;stroke-linecap:round;stroke-linejoin:round}
.wpd{fill:var(--panel);stroke-width:1.5}
.readout{position:absolute;right:10px;bottom:26px;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:5px 8px;font-size:12px;font-variant-numeric:tabular-nums;pointer-events:none;max-width:calc(100% - 20px)}
.readout b{font-weight:600}
td.shoal{color:var(--port);font-weight:600}
.tag.W{color:var(--warn)}
.snd{fill''')
rep('<g id="gDepth"><path class="dep" id="d10" fill="var(--d10)" d=""></path><path class="dep" id="d5" fill="var(--d5)" d=""></path><path class="dep" id="d2" fill="var(--d2)" d=""></path><path class="dep" id="dry" fill="var(--dry)" d=""></path></g>','<g id="gDepth"><image id="demImg" preserveAspectRatio="none"></image><path class="dep" id="dry" fill="var(--dry)" d=""></path></g>')
rep('<div class="rose" id="rose"></div>','<div class="rose" id="rose"></div>\n        <div class="readout" id="readout">Point at the chart for depth and current</div>')
rep('<label><input type="checkbox" id="lyDepth" data-k="depth">Depth areas</label>','<label><input type="checkbox" id="lyDepth" data-k="depth">Depth shading</label>')
rep('<label><input type="checkbox" id="lyCur" data-k="cur">Current arrows</label>','<label><input type="checkbox" id="lyCur" data-k="cur">Current field</label>\n          <label><input type="checkbox" id="lyStn" data-k="stn">NOAA current stations</label>')
rep('<div class="sws"><span><b style="background:var(--dry)"></b>dries</span><span><b style="background:var(--d2)"></b>may be under 12 ft</span><span><b style="background:var(--d5)"></b>under 30 ft</span><span><b style="background:var(--d10)"></b>under 60 ft</span><span><b style="background:var(--tss);opacity:.4"></b>separation zone</span></div>','<div class="sws"><span><b style="background:var(--dry)"></b>dries</span><span><b style="background:var(--z1)"></b>under 6 ft</span><span><b style="background:var(--z2)"></b>6–15 ft</span><span><b style="background:var(--z3)"></b>15–30</span><span><b style="background:var(--z4)"></b>30–60</span><span><b style="background:var(--z5)"></b>60–120</span><span><b style="background:var(--tss);opacity:.4"></b>separation zone</span></div>')
rep('<p class="note">Soundings, buoy names and hazards appear as you zoom in. A J/105 draws 6.5 ft.</p>','<p class="note">Depth shading comes from NOAA\'s 30 m bathymetry model, adjusted to match the chart soundings (MLLW). Thin arrows are the modelled current field; bold arrows with numbers are NOAA station predictions. Soundings, buoy names and hazards appear as you zoom in.</p>')
rep('<p class="note" style="margin-top:2px">Sets the current arrows','<div class="row" style="margin-top:6px"><button type="button" id="play">Play tide</button></div>\n        <p class="note" style="margin-top:6px">Sets the current arrows')
rep('<p class="note">Distances are computed from the mark positions. Swap','<p class="note">Distances follow the routed track, which keeps off land and out of water under 15 ft. Swap')
rep('<th>Current</th>','<th>Min depth</th><th>Current</th>')
rep("lay:{depth:1,snd:1,aids:1,haz:1,tss:1,cur:1}};","lay:{depth:1,snd:1,aids:1,haz:1,tss:1,cur:1,stn:1}};")
rep("st.t=Math.max(0,Math.min(143,Math.round(+st.t||0)));","st.t=Math.max(0,Math.min(143,Math.round(+st.t||0)));\nif(st.lay.stn===undefined)st.lay.stn=1;")
# ---- currents + legs
splice('function curAt(p,ti){','function lerpT(',r'''const stnV=(s,ti)=>{const t=Math.max(0,Math.min(NT-1,ti)),i0=Math.floor(t),i1=Math.min(i0+1,NT-1),f=t-i0;return s.v[i0]*(1-f)+s.v[i1]*f;};
const FREF=FIELD.refs.map(id=>CUR.find(c=>c.id===id)),FIDX=new Map(FIELD.cells.map((c,i)=>[c,i]));
function fieldX(ti){const x=[1];FREF.forEach(s=>FIELD.lags.forEach(l=>x.push(stnV(s,ti+2*l))));return x;}
function fieldCell(p){const fx=Math.round((p.lon-FIELD.lon0)/FIELD.dlon),fy=Math.round((p.lat-FIELD.lat0)/FIELD.dlat);
  for(let r=0;r<=2;r++)for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){const x=fx+dx,y=fy+dy;if(x<0||y<0||x>=FIELD.nx||y>=FIELD.ny)continue;const q=FIDX.get(y*FIELD.nx+x);if(q!==undefined)return q;}
  return -1;}
function fieldUV(k,x){let u=0,v=0;const a=FIELD.u[k],b=FIELD.v[k];for(let j=0;j<x.length;j++){u+=a[j]*x[j];v+=b[j]*x[j];}return[u/1000,v/1000];}
function curAt(p,ti,force){ // [east, north] in knots from the modelled field
  if((!st.useCur&&!force)||ti<0||ti>NT-1)return[0,0];
  const k=fieldCell(p);return k<0?[0,0]:fieldUV(k,fieldX(ti));
}
/* ---------- depth model ---------- */
let DEMC=null;
function depthAt(p){ // feet at MLLW; -1 for land, null outside the model
  if(!DEMC)return null;const c=Math.floor((p.lon-DEM.x0)/(DEM.x1-DEM.x0)*DEM.w),r=Math.floor((DEM.y1-p.lat)/(DEM.y1-DEM.y0)*DEM.h);
  if(c<0||r<0||c>=DEM.w||r>=DEM.h)return null;const v=DEMC[r*DEM.w+c];return v===255?-1:v===0?0:Math.pow((v-1)/8,2);}
function minDepth(a,b){if(!DEMC)return null;const n=Math.max(2,Math.ceil(legOf(a,b).d/0.012));let m=1e9;for(let i=0;i<=n;i++){const f=i/n,d=depthAt({lat:a.lat+(b.lat-a.lat)*f,lon:a.lon+(b.lon-a.lon)*f});if(d!==null&&d<m)m=d;}return m>1e8?null:m;}
function demColor(){
  if(!DEMC)return;const cs=getComputedStyle(document.documentElement),hex=n=>{const v=cs.getPropertyValue(n).trim();return[parseInt(v.slice(1,3),16),parseInt(v.slice(3,5),16),parseInt(v.slice(5,7),16)];};
  const bands=[[0,hex('--dry')],[6,hex('--z1')],[15,hex('--z2')],[30,hex('--z3')],[60,hex('--z4')],[120,hex('--z5')]],lut=new Uint8Array(1024);
  for(let v=0;v<255;v++){const ft=v===0?-1:Math.pow((v-1)/8,2),b=bands.find(q=>ft<q[0]);if(b){lut[v*4]=b[1][0];lut[v*4+1]=b[1][1];lut[v*4+2]=b[1][2];lut[v*4+3]=255;}}
  const cv=document.createElement('canvas');cv.width=DEM.w;cv.height=DEM.h;const g=cv.getContext('2d'),im=g.createImageData(DEM.w,DEM.h),d=im.data;
  for(let i=0;i<DEMC.length;i++){const o=DEMC[i]*4,q=i*4;d[q]=lut[o];d[q+1]=lut[o+1];d[q+2]=lut[o+2];d[q+3]=lut[o+3];}
  g.putImageData(im,0,0);$('demImg').setAttribute('href',cv.toDataURL('image/png'));
}
''')
splice('function solveLeg(a,b,t0){','const total=c=>',r'''function solveLeg(a,b,t0){
  const L=legOf(a,b),S=[0.1,0.3,0.5,0.7,0.9].map(f=>({lat:a.lat+(b.lat-a.lat)*f,lon:a.lon+(b.lon-a.lon)*f}));
  const DE=L.d*Math.sin(rad(L.t)),DN=L.d*Math.cos(rad(L.t));
  let r=sailWater(L.d,L.t),c=[0,0];
  for(let i=0;i<10;i++){
    c=[0,0];S.forEach((p,j)=>{const q=curAt(p,t0+r.T*2*(0.1+0.2*j));c[0]+=q[0]/5;c[1]+=q[1]/5;});
    const WE=DE-c[0]*r.T,WN=DN-c[1]*r.T,wd=Math.hypot(WE,WN);
    const n=sailWater(Math.max(wd,1e-4),n360(deg(Math.atan2(WE,WN))));
    n.T=Math.min(n.T,48);const done=Math.abs(n.T-r.T)<1e-4;r=n;if(done)break;
  }
  return{d:L.d,t:L.t,T:r.T,sog:L.d/r.T,r,cs:Math.hypot(c[0],c[1]),cd:n360(deg(Math.atan2(c[0],c[1])))};
}
function nodes(c){ // marks and routed waypoints, in sailing order
  const R=ROUTES[c.id];
  if(!R)return c.pts.map(p=>({k:p[0],p:pos(p[0]),side:p[1],siB:p[2],siD:p[3]}));
  let out=[],j=0;
  if(R[0].m!==c.pts[0][0]){out.push({k:c.pts[0][0],p:pos(c.pts[0][0])});j=1;}
  R.forEach(n=>{
    if(n.p){out.push({k:null,p:{lat:n.p[0],lon:n.p[1]},wp:1});return;}
    const q=c.pts[j++]||[];
    out.push({k:n.m,p:n.g&&!MARKS[n.m].temp?{lat:n.g[0],lon:n.g[1]}:pos(n.m),side:q[1],siB:q[2],siD:q[3],x:n.x,dl:n.d});
  });
  // drop waypoints that sit within 0.05 nm of the node before or after them
  out=out.filter((n,q)=>!(n.wp&&((q>0&&legOf(out[q-1].p,n.p).d<0.05&&!out[q-1].wp)||(q<out.length-1&&legOf(n.p,out[q+1].p).d<0.05))));
  // after a temporary mark, drop waypoints that lead away from the next mark
  for(let i=0;i<out.length;i++)if(out[i].k&&MARKS[out[i].k].temp){let e=i+1;while(e<out.length&&out[e].wp)e++;if(e<out.length){const d0=legOf(out[i].p,out[e].p).d;out=out.filter((n,q)=>!(q>i&&q<e&&legOf(n.p,out[e].p).d>d0));}}
  return out;
}
function legs(c){
  const N=nodes(c),out=[];let run=0,tt=st.t;
  for(let i=1;i<N.length;i++){
    const a=N[i-1],b=N[i],L=solveLeg(a.p,b.p,tt);run+=L.d;tt+=L.T*2;
    const rel=n360(st.windT-L.t),twa=rel>180?360-rel:rel;
    out.push({from:a.k||'wp',to:b.k||'wp',wp:b.wp,fin:i===N.length-1,side:b.side,siB:b.siB,siD:b.siD,x:b.x,dl:b.dl,a:a.p,b:b.p,d:L.d,t:L.t,m:n360(L.t-st.varE),run,twa,tack:rel<180?'stbd':'port',T:L.T,sog:L.sog,r:L.r,cs:L.cs,cd:L.cd,eta:tt});
  }
  return out;
}
''')
rep("const total=c=>{let s=0;for(let i=1;i<c.pts.length;i++)s+=legOf(pos(c.pts[i-1][0]),pos(c.pts[i][0])).d;return s;};","const total=c=>{const N=nodes(c);let s=0;for(let i=1;i<N.length;i++)s+=legOf(N[i-1].p,N[i].p).d;return s;};")
rep("ids.forEach(id=>byId(id).pts.forEach(p=>{const q=xy(pos(p[0]));","ids.forEach(id=>nodes(byId(id)).forEach(n=>{const q=xy(n.p);")
rep("['d10','d5','d2','dry','sep','prec'].forEach","{const a=xy({lon:DEM.x0,lat:DEM.y1}),b=xy({lon:DEM.x1,lat:DEM.y0}),im=$('demImg');im.setAttribute('x',a[0]);im.setAttribute('y',a[1]);im.setAttribute('width',b[0]-a[0]);im.setAttribute('height',b[1]-a[1]);}\n['dry','sep','prec'].forEach")
rep("const c=byId(id),f=id===st.focus,col='var(--c'+id+')',P=c.pts.map(p=>px(pos(p[0])));","const c=byId(id),f=id===st.focus,col='var(--c'+id+')',N=nodes(c),P=N.map(n=>px(n.p));")
rep("      if(f&&len>70){","      if(f&&N[i].wp)s+='<circle class=\"wpd\" stroke=\"'+col+'\" cx=\"'+b[0].toFixed(1)+'\" cy=\"'+b[1].toFixed(1)+'\" r=\"3.5\"/>';\n      if(f&&len>70){")
# the leg-label loop skips short segments before reaching the waypoint dot; move the skip
rep("const a=P[i-1],b=P[i],dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy);if(len<26)continue;","const a=P[i-1],b=P[i],dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy);if(len<26){if(f&&N[i].wp)s+='<circle class=\"wpd\" stroke=\"'+col+'\" cx=\"'+b[0].toFixed(1)+'\" cy=\"'+b[1].toFixed(1)+'\" r=\"3.5\"/>';continue;}")
# field arrows + stations toggle
rep("  if(Ly.cur)CUR.forEach(c=>{const q=px(c),u=stnCur(c,st.t)",r'''  if(Ly.cur){const x=fieldX(st.t),sd=Math.max(1,Math.ceil(26/(FIELD.dlat*60*k)));let d='';
    for(let i=0;i<FIELD.cells.length;i++){const c=FIELD.cells[i],ix=c%FIELD.nx,iy=(c-ix)/FIELD.nx;if(ix%sd||iy%sd)continue;const lon=FIELD.lon0+ix*FIELD.dlon,lat=FIELD.lat0+iy*FIELD.dlat;if(!inV(lon,lat))continue;
      const uv=fieldUV(i,x),sp=Math.hypot(uv[0],uv[1]);if(sp<0.05)continue;
      const p=px({lon,lat}),len=Math.min(30,5+sp*17),hx=uv[0]/sp,hy=-uv[1]/sp,ex=p[0]+hx*len/2,ey=p[1]+hy*len/2;
      d+='M'+(p[0]-hx*len/2).toFixed(1)+' '+(p[1]-hy*len/2).toFixed(1)+'L'+ex.toFixed(1)+' '+ey.toFixed(1)+'M'+(ex-hx*4-hy*2.5).toFixed(1)+' '+(ey-hy*4+hx*2.5).toFixed(1)+'L'+ex.toFixed(1)+' '+ey.toFixed(1)+'L'+(ex-hx*4+hy*2.5).toFixed(1)+' '+(ey-hy*4-hx*2.5).toFixed(1);}
    if(d)s+='<path class="fld" d="'+d+'"/>';}
  if(Ly.stn)CUR.forEach(c=>{const q=px(c),u=stnCur(c,st.t)''')
# leg table rows
rep("    const nm=l.fin?'Finish':MARKS[l.to].name;","    const nm=l.wp?'<span style=\"color:var(--muted)\">Waypoint</span>':l.fin?'Finish':MARKS[l.to].name;const md=minDepth(l.a,l.b);if(md!==null&&md<15)shoal=Math.min(shoal,md);if(l.x)noside=1;")
rep("return '<tr><td>'+l.from+' → '+(l.fin?'F':l.to)+'</td><td>'+nm+(l.side?'<span class=\"tag '+l.side+'\">'+(l.side==='P'?'Port':'Stbd')+'</span>':'')+'</td>","return '<tr><td>'+l.from+' → '+(l.fin?'F':l.to)+'</td><td>'+nm+(l.side?'<span class=\"tag '+l.side+'\">'+(l.side==='P'?'Port':'Stbd')+'</span>':'')+(l.x?'<span class=\"tag W\">side not possible</span>':'')+'</td>")
rep("'</td><td class=\"si\">'+(l.siB===V?V:b3(l.siB)+'°')+'</td><td class=\"si\">'+(typeof l.siD==='number'?l.siD.toFixed(1):l.siD)+'</td>","'</td><td class=\"si\">'+(l.siB===undefined?'':l.siB===V?V:b3(l.siB)+'°')+'</td><td class=\"si\">'+(l.siD===undefined?'':typeof l.siD==='number'?l.siD.toFixed(1):l.siD)+'</td>")
rep("'</td><td>'+l.r.bsp.toFixed(1)+'</td><td>'+(l.cs<0.05","'</td><td>'+l.r.bsp.toFixed(1)+'</td><td'+(md!==null&&md<15?' class=\"shoal\"':'')+'>'+(md===null?'…':md<0?'land':md<1?'dries':Math.round(md)+' ft')+'</td><td>'+(l.cs<0.05")
rep("  $('legBody').innerHTML=L.map(l=>{","  let shoal=1e9,noside=0;\n  $('legBody').innerHTML=L.map(l=>{")
rep('<td colspan="5"></td><td>\'+hm(TT)','<td colspan="6"></td><td>\'+hm(TT)')
rep("n+=st.useCur?' Steer is the heading that holds the course line in the predicted current at mid-leg, blended from the three nearest NOAA stations; SOG and times include it. Leeway is not included.'","n+=' The track is routed to stay off land and in at least 15 ft by the depth model, with the charted shoal areas, rocks and the SI obstruction lines kept clear; waypoints mark where it bends.';\n  if(shoal<1e8)n+=' Warning: this track reaches '+(shoal<0?'land':Math.round(shoal)+' ft')+' by the depth model, under your 15 ft limit.'+(c.pts.some(p=>MARKS[p[0]].temp)?' The temporary marks are placed by rule of thumb from the wind you set and can land in shoal water or ashore; the race committee will set them in clear water, so treat those legs as a sketch.':'');\n  if(L.some(l=>l.dl))n+=' Leaving Duwamish Head Light to port from Blakely Rock means passing between the light and the shore, and no track there holds 15 ft; the one drawn is the deepest the model allows. Check the SI for the intended side and the chart before using it.';\n  if(noside)n+=' West Point buoy cannot be left to port on the way from the north to the finish without crossing the buoy-to-shore obstruction line, so the track passes west of the buoy. Check the SI for the intended rounding.';\n  n+=st.useCur?' Steer is the heading that holds the leg in the modelled current averaged along it; SOG and times include it. Leeway is not included.'")
rep("  if(c.id===12)n+=' Blake Island is rounded as an island; the leg is drawn to the SI reference point, and the real track goes around the shore.';\n","  if(c.id===12)n+=' Blake Island is left to port: down the west side, around the south end and back up the east side.';\n")
rep("function applyLayers(){","function applyLayers(){$('readout').hidden=false;")
# listeners
rep("numIn('wkn','kn',0,60);",r'''let playT=null;$('play').onclick=()=>{if(playT){clearInterval(playT);playT=null;}else playT=setInterval(()=>{st.t=(st.t+1)%144;st.fcSel=null;renderAll();renderFc();},350);$('play').textContent=playT?'Pause':'Play tide';};
function readAt(e){if(ptr.size>1)return;const r=svg.getBoundingClientRect(),X=view.cx+(e.clientX-r.left-view.w/2)/view.k,Y=view.cy+(e.clientY-r.top-view.h/2)/view.k,p={lat:LAT0-Y/60,lon:LON0+X/(60*CK)};
  const d=depthAt(p),c=curAt(p,st.t,1),sp=Math.hypot(c[0],c[1]),la=p.lat,lo=-p.lon;
  $('readout').innerHTML=Math.floor(la)+'°'+((la%1)*60).toFixed(2)+'′N '+Math.floor(lo)+'°'+((lo%1)*60).toFixed(2)+'′W · <b>'+(d===null?'no depth data':d<0?'land':d<1?'dries':Math.round(d)+' ft')+'</b>'+(sp>=0.05?' · current '+sp.toFixed(1)+' kn → '+b3(n360(deg(Math.atan2(c[0],c[1]))))+'°T':'');}
svg.addEventListener('pointermove',readAt);svg.addEventListener('pointerdown',readAt);
{const im=new Image();im.onload=()=>{const cv=document.createElement('canvas');cv.width=DEM.w;cv.height=DEM.h;const g=cv.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);const d=g.getImageData(0,0,DEM.w,DEM.h).data;DEMC=new Uint8Array(DEM.w*DEM.h);for(let i=0;i<DEMC.length;i++)DEMC[i]=d[i*4];demColor();renderLegs();};im.src=DEM.png;}
try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',demColor);new MutationObserver(demColor).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});}catch(e){}
numIn('wkn','kn',0,60);''')
rep('NOAA current predictions for 15 Puget Sound stations, 13–15 Nov, at the shallowest predicted depth (9 to 76 ft, so surface flow can differ);','NOAA current predictions for 15 Puget Sound stations, 13–15 Nov, at the shallowest predicted depth (9 to 76 ft, so surface flow can differ); a current field fitted to 15 days of surface currents from NOAA\'s Salish Sea forecast model (26 Oct to 9 Nov) and driven by the West Point and Point No Point predictions, which reproduces about three quarters of the model\'s variation and smooths the strongest flow close to points; NOAA NCEI coastal elevation model for depth shading and routing;')
rep(' Depth shading uses the shallowest value of each charted depth band.</p>','</p>')
open(F,'w').write(body); print(len(body))
