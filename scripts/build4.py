"""Fourth build stage: current lines (convergence and shear) and current speed shading."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
def splice(a,b,new):
    global body
    i=body.index(a); j=body.index(b,i); body=body[:i]+new+body[j:]
rep('--tss:#b0308a; --cur:#6b3fa0;','--tss:#b0308a; --cur:#6b3fa0; --cvg:#d2540f;')
rep('--tss:#e07cc4; --cur:#c9a3f5;','--tss:#e07cc4; --cur:#c9a3f5; --cvg:#ff9a4d;',2)
rep('.fld{stroke','''.frc{stroke:var(--cvg);stroke-width:2.8;fill:none;stroke-linecap:round}
.frs{stroke:var(--ink);stroke-width:2;fill:none;stroke-linecap:round;opacity:.8}
.sws i.ln{display:inline-block;width:16px;border-top:3px solid var(--cvg);vertical-align:middle;margin-right:4px}
.sws i.ln.sh{border-top-color:var(--ink)}
.checks select{padding:2px 4px;border:1px solid var(--line);border-radius:5px;background:var(--panel)}
.fld{stroke''')
rep('<path class="dep" id="dry" fill="var(--dry)" d=""></path></g>','<path class="dep" id="dry" fill="var(--dry)" d=""></path></g><g id="gSpd"><image id="spdImg" preserveAspectRatio="none"></image></g>')
rep('<label><input type="checkbox" id="lyStn" data-k="stn">NOAA current stations</label>','<label><input type="checkbox" id="lyStn" data-k="stn">NOAA current stations</label>\n          <label><input type="checkbox" id="lySpd" data-k="spd">Current speed shading</label>\n          <label><input type="checkbox" id="lyFrt" data-k="frt">Current lines</label>\n          <label for="fthr" style="grid-column:1/-1">Draw a line where the current jumps by <select id="fthr"><option value="0.2">0.2</option><option value="0.3">0.3</option><option value="0.5">0.5</option></select> kn or more</label>')
rep('<span><b style="background:var(--tss);opacity:.4"></b>separation zone</span></div>','<span><b style="background:var(--tss);opacity:.4"></b>separation zone</span><span><b style="background:var(--cur);opacity:.6"></b>faster current</span><span><i class="ln"></i>convergence line</span><span><i class="ln sh"></i>shear line</span></div>')
rep("Thin arrows are the modelled current at the model's own cells,","Current lines mark where the modelled surface current changes sharply between neighbouring cells: orange where two flows run into each other, which is where foam, weed and debris collect, and dark where speed or direction shears. Thin arrows are the modelled current at the model's own cells,")
rep("lay:{depth:1,snd:1,aids:1,haz:1,tss:1,cur:1,stn:1},nudge:true};","lay:{depth:1,snd:1,aids:1,haz:1,tss:1,cur:1,stn:1,spd:1,frt:1},nudge:true,fthr:0.3};")
rep("if(st.lay.stn===undefined)st.lay.stn=1;","if(st.lay.stn===undefined)st.lay.stn=1;\nif(st.lay.spd===undefined)st.lay.spd=1;if(st.lay.frt===undefined)st.lay.frt=1;if(![0.2,0.3,0.5].includes(st.fthr))st.fthr=0.3;")
# whole-field arrays, neighbour pairs, speed raster
rep("function curAt(p,ti,force){ // [east, north] in knots",r'''let FCACHE=null;
function fieldAll(){ // current at every model cell for the chart time
  const key=st.t+'|'+(st.nudge?1:0);if(FCACHE&&FCACHE.key===key)return FCACHE;
  const ctx=fieldCtx(st.t),u=new Float32Array(FN),v=new Float32Array(FN);
  for(let m=0;m<FM.k;m++){const a=ctx.a[m],o=m*2*FN;for(let e=0;e<FN;e++){u[e]+=a*FQ[o+e];v[e]+=a*FQ[o+FN+e];}}
  if(ctx.n.length)for(let e=0;e<FN;e++){let W=0,dx=0,dy=0;for(const q of ctx.n){const ex=(q[0]-FLON[e])*60*CK,ey=(q[1]-FLAT[e])*60,d2=ex*ex+ey*ey;if(d2>3)continue;const w=Math.exp(-d2/0.32);W+=w;dx+=w*q[2];dy+=w*q[3];}
    if(W>0){const g=Math.max(1,W);u[e]+=dx/g;v[e]+=dy/g;}}
  return FCACHE={key,u,v};}
let PAIRS=null;
function pairs(){ // each cell joined to its three nearest neighbours
  if(PAIRS)return PAIRS;const out=[],seen=new Set();
  for(let i=0;i<FN;i++){const bx=Math.floor((FLON[i]-FM.lon0)/HBX),by=Math.floor((FLAT[i]-FM.lat0)/HBY),bd=[9,9,9],be=[-1,-1,-1];
    for(let y=by-1;y<=by+1;y++){if(y<0||y>=HNY)continue;for(let x=bx-1;x<=bx+1;x++){if(x<0||x>=HNX)continue;const c=y*HNX+x;
      for(let j=HST[c];j<HST[c+1];j++){const e=HEL[j];if(e===i)continue;const dx=(FLON[e]-FLON[i])*60*CK,dy=(FLAT[e]-FLAT[i])*60,d=dx*dx+dy*dy;
        if(d<bd[2]){let k=2;while(k>0&&d<bd[k-1]){bd[k]=bd[k-1];be[k]=be[k-1];k--;}bd[k]=d;be[k]=e;}}}}
    for(let k=0;k<3;k++){if(be[k]<0||bd[k]>0.1225)continue;const a=Math.min(i,be[k]),c=Math.max(i,be[k]),key=a*FN+c;if(!seen.has(key)){seen.add(key);out.push(a,c);}}}
  return PAIRS=Int32Array.from(out);}
let SPD=null;
function spdDraw(){ // current speed as a raster in chart coordinates, one model cell per patch
  if(!st.lay.spd)return;
  if(!SPD){const dx=0.0008,dy=0.00054,w=Math.ceil((FM.lon1-FM.lon0)/dx),h=Math.ceil((FM.lat1-FM.lat0)/dy),map=new Int32Array(w*h);
    for(let y=0;y<h;y++)for(let x=0;x<w;x++)map[y*w+x]=nearEl({lon:FM.lon0+(x+0.5)*dx,lat:FM.lat1-(y+0.5)*dy},0.3);
    const cv=document.createElement('canvas');cv.width=w;cv.height=h;const g=cv.getContext('2d');SPD={w,h,map,cv,g,img:g.createImageData(w,h),key:null};
    const a=xy({lon:FM.lon0,lat:FM.lat1}),b=xy({lon:FM.lon0+w*dx,lat:FM.lat1-h*dy}),im=$('spdImg');im.setAttribute('x',a[0]);im.setAttribute('y',a[1]);im.setAttribute('width',b[0]-a[0]);im.setAttribute('height',b[1]-a[1]);}
  const F=fieldAll(),col=getComputedStyle(document.documentElement).getPropertyValue('--cur').trim(),key=F.key+col;if(SPD.key===key)return;SPD.key=key;
  const r=parseInt(col.slice(1,3),16),gg=parseInt(col.slice(3,5),16),b=parseInt(col.slice(5,7),16),d=SPD.img.data,m=SPD.map;
  for(let i=0;i<m.length;i++){const e=m[i],q=i*4;if(e<0){d[q+3]=0;continue;}const sp=Math.hypot(F.u[e],F.v[e]);d[q]=r;d[q+1]=gg;d[q+2]=b;d[q+3]=Math.max(0,Math.min(1,(sp-0.15)/1.45))*190;}
  SPD.g.putImageData(SPD.img,0,0);$('spdImg').setAttribute('href',SPD.cv.toDataURL('image/png'));}
function curAt(p,ti,force){ // [east, north] in knots''')
# arrows from the cached whole field, plus current lines
splice("  if(Ly.cur){const ctx=fieldCtx(st.t),step=30","  if(Ly.stn)CUR.forEach(",r'''  if(Ly.frt){const F=fieldAll(),P=pairs(),thr=st.fthr;let dc='',ds='';
    for(let q=0;q<P.length;q+=2){const i=P[q],j=P[q+1],du=F.u[j]-F.u[i],dv=F.v[j]-F.v[i],jp=Math.hypot(du,dv);if(jp<thr)continue;
      if(!inV((FLON[i]+FLON[j])/2,(FLAT[i]+FLAT[j])/2))continue;
      const a=px({lon:FLON[i],lat:FLAT[i]}),b=px({lon:FLON[j],lat:FLAT[j]}),rx=b[0]-a[0],ry=b[1]-a[1],rl=Math.hypot(rx,ry)||1,hl=Math.max(2.5,rl*0.62),nx=-ry/rl*hl,ny=rx/rl*hl,mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2;
      const seg='M'+(mx-nx).toFixed(1)+' '+(my-ny).toFixed(1)+'L'+(mx+nx).toFixed(1)+' '+(my+ny).toFixed(1);
      if((du*rx-dv*ry)/rl<-0.5*jp)dc+=seg;else ds+=seg;}   // closing speed along the line between the cells
    if(ds)s+='<path class="frs" d="'+ds+'"/>';if(dc)s+='<path class="frc" d="'+dc+'"/>';}
  if(Ly.cur){const F=fieldAll(),step=30,seen=new Set(),reach=Math.min(0.4,step*0.6/k);let d='';
    for(let gy=step/2;gy<h;gy+=step)for(let gx=step/2;gx<w;gx+=step){
      const e=nearEl({lat:LAT0-(cy+(gy-h/2)/k)/60,lon:LON0+(cx+(gx-w/2)/k)/(60*CK)},reach);if(e<0||seen.has(e))continue;seen.add(e);
      const u=F.u[e],v=F.v[e],sp=Math.hypot(u,v);if(sp<0.05)continue;
      const p=px({lon:FLON[e],lat:FLAT[e]}),len=Math.min(34,4+sp*18),hx=u/sp,hy=-v/sp,ex=p[0]+hx*len/2,ey=p[1]+hy*len/2;
      d+='M'+(p[0]-hx*len/2).toFixed(1)+' '+(p[1]-hy*len/2).toFixed(1)+'L'+ex.toFixed(1)+' '+ey.toFixed(1)+'M'+(ex-hx*4-hy*2.5).toFixed(1)+' '+(ey-hy*4+hx*2.5).toFixed(1)+'L'+ex.toFixed(1)+' '+ey.toFixed(1)+'L'+(ex-hx*4+hy*2.5).toFixed(1)+' '+(ey-hy*4-hx*2.5).toFixed(1);}
    if(d)s+='<path class="fld" d="'+d+'"/>';}
''')
rep("function applyLayers(){$('readout').hidden=false;","function applyLayers(){$('readout').hidden=false;$('gSpd').style.display=st.lay.spd?'':'none';$('fthr').value=String(st.fthr);if(st.lay.spd)setTimeout(spdDraw,0);")
rep("$('nudge').addEventListener('change',e=>{st.nudge=e.target.checked;renderAll();});","$('nudge').addEventListener('change',e=>{st.nudge=e.target.checked;renderAll();});\n$('fthr').addEventListener('change',e=>{st.fthr=+e.target.value;renderAll();});")
rep("try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',demColor);new MutationObserver(demColor).observe(","const reTheme=()=>{demColor();spdDraw();};\ntry{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',reTheme);new MutationObserver(reTheme).observe(")
rep("In held-out tests it reproduces about 70% of the model's variation; the rest is wind and river flow that only a live forecast captures;","The model's surface layer is the top 3% of the water column, about 3 ft deep in 100 ft of water and 19 ft in 600 ft. In held-out tests the fit reproduces about 70% of the model's variation and about half of its sharp current lines, and four in five of the lines it draws are in the model at that hour; the rest is wind and river flow that only a live forecast captures;")
open(F,'w').write(body);print(len(body))
