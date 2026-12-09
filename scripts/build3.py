"""Third build stage: swap the gridded current field for the native-resolution one."""
import json
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
def splice(a,b,new):
    global body
    i=body.index(a); j=body.index(b,i); body=body[:i]+new+body[j:]
splice('const FIELD=','const ROUTES=','const FM='+open(R+'/data/processed/field_modes.json').read()+';\n')
splice('const stnV=','/* ---------- depth model',r'''const stnV=(s,ti)=>{const t=Math.max(0,Math.min(NT-1,ti)),i0=Math.floor(t),i1=Math.min(i0+1,NT-1),f=t-i0;return s.v[i0]*(1-f)+s.v[i1]*f;};
// Current field: NOAA's Salish Sea model at its own resolution, as spatial modes driven by station predictions
const b64=s=>{const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a;};
const FN=FM.n,FQ=new Int8Array(b64(FM.q).buffer),FLON=new Float32Array(FN),FLAT=new Float32Array(FN);
{const p=new Uint16Array(b64(FM.pos).buffer);for(let i=0;i<FN;i++){FLON[i]=FM.lon0+p[i]/65535*(FM.lon1-FM.lon0);FLAT[i]=FM.lat0+p[FN+i]/65535*(FM.lat1-FM.lat0);}}
const HBX=0.004,HBY=0.0027,HNX=Math.ceil((FM.lon1-FM.lon0)/HBX)+1,HNY=Math.ceil((FM.lat1-FM.lat0)/HBY)+1,HST=new Int32Array(HNX*HNY+1),HEL=new Int32Array(FN);
{const cell=i=>Math.floor((FLAT[i]-FM.lat0)/HBY)*HNX+Math.floor((FLON[i]-FM.lon0)/HBX);for(let i=0;i<FN;i++)HST[cell(i)+1]++;for(let c=0;c<HNX*HNY;c++)HST[c+1]+=HST[c];const fill=HST.slice(0,HNX*HNY);for(let i=0;i<FN;i++)HEL[fill[cell(i)]++]=i;}
function nearEl(p,maxNm){ // nearest model cell within maxNm, or -1
  const bx=Math.floor((p.lon-FM.lon0)/HBX),by=Math.floor((p.lat-FM.lat0)/HBY),R=Math.max(1,Math.ceil(maxNm/0.16));let best=-1,bd=maxNm*maxNm;
  for(let y=by-R;y<=by+R;y++){if(y<0||y>=HNY)continue;for(let x=bx-R;x<=bx+R;x++){if(x<0||x>=HNX)continue;const c=y*HNX+x;
    for(let j=HST[c];j<HST[c+1];j++){const e=HEL[j],dx=(FLON[e]-p.lon)*60*CK,dy=(FLAT[e]-p.lat)*60,d=dx*dx+dy*dy;if(d<bd){bd=d;best=e;}}}}
  return best;}
const FST=FM.stn.map(id=>CUR.find(c=>c.id===id));
function elUV(e,a){let u=0,v=0;for(let m=0;m<FM.k;m++){const o=m*2*FN;u+=a[m]*FQ[o+e];v+=a[m]*FQ[o+FN+e];}return[u,v];}
const NUD=CUR.filter(c=>c.depth<=40).map(c=>({s:c,e:nearEl(c,0.3)})).filter(q=>q.e>=0);   // near-surface stations only
function fieldCtx(ti){
  const x=[1];FST.forEach(s=>{FM.lags.forEach(l=>x.push(stnV(s,ti+2*l)));const a=stnV(s,ti);x.push(a*Math.abs(a));});
  const a=new Float64Array(FM.k);for(let m=0;m<FM.k;m++){let v=0;for(let j=0;j<x.length;j++)v+=x[j]*FM.c[j][m];a[m]=v*FM.sc[m];}
  const n=st.nudge?NUD.map(q=>{const k=stnCur(q.s,ti),f=elUV(q.e,a);return[q.s.lon,q.s.lat,k.sp*Math.sin(rad(k.dir))-f[0],k.sp*Math.cos(rad(k.dir))-f[1]];}):[];
  return{a,n};}
function uvAt(p,e,ctx){ // model current at a cell, pulled toward nearby NOAA stations (0.4 nm falloff)
  const f=elUV(e,ctx.a);let W=0,dx=0,dy=0;
  ctx.n.forEach(q=>{const ex=(q[0]-p.lon)*60*CK,ey=(q[1]-p.lat)*60,w=Math.exp(-(ex*ex+ey*ey)/0.32);W+=w;dx+=w*q[2];dy+=w*q[3];});
  const g=Math.max(1,W);return[f[0]+dx/g,f[1]+dy/g];}
function curAt(p,ti,force){ // [east, north] in knots
  if((!st.useCur&&!force)||ti<0||ti>NT-1)return[0,0];
  const e=nearEl(p,0.3);return e<0?[0,0]:uvAt(p,e,fieldCtx(ti));
}
''')
rep("const L=legOf(a,b),S=[0.1,0.3,0.5,0.7,0.9].map(f=>({lat:a.lat+(b.lat-a.lat)*f,lon:a.lon+(b.lon-a.lon)*f}));","const L=legOf(a,b),ns=Math.max(5,Math.min(40,Math.ceil(L.d/0.2))),S=Array.from({length:ns},(_,j)=>(j+0.5)/ns).map(f=>({f,lat:a.lat+(b.lat-a.lat)*f,lon:a.lon+(b.lon-a.lon)*f}));")
rep("c=[0,0];S.forEach((p,j)=>{const q=curAt(p,t0+r.T*2*(0.1+0.2*j));c[0]+=q[0]/5;c[1]+=q[1]/5;});","c=[0,0];S.forEach(p=>{const q=curAt(p,t0+r.T*2*p.f);c[0]+=q[0]/ns;c[1]+=q[1]/ns;});")
splice("  if(Ly.cur){const x=fieldX(st.t)","  if(Ly.stn)CUR.forEach(",r'''  if(Ly.cur){const ctx=fieldCtx(st.t),step=30,seen=new Set(),reach=Math.min(0.4,step*0.6/k);let d='';
    for(let gy=step/2;gy<h;gy+=step)for(let gx=step/2;gx<w;gx+=step){
      const e=nearEl({lat:LAT0-(cy+(gy-h/2)/k)/60,lon:LON0+(cx+(gx-w/2)/k)/(60*CK)},reach);if(e<0||seen.has(e))continue;seen.add(e);
      const q={lon:FLON[e],lat:FLAT[e]},uv=uvAt(q,e,ctx),sp=Math.hypot(uv[0],uv[1]);if(sp<0.05)continue;
      const p=px(q),len=Math.min(34,4+sp*18),hx=uv[0]/sp,hy=-uv[1]/sp,ex=p[0]+hx*len/2,ey=p[1]+hy*len/2;
      d+='M'+(p[0]-hx*len/2).toFixed(1)+' '+(p[1]-hy*len/2).toFixed(1)+'L'+ex.toFixed(1)+' '+ey.toFixed(1)+'M'+(ex-hx*4-hy*2.5).toFixed(1)+' '+(ey-hy*4+hx*2.5).toFixed(1)+'L'+ex.toFixed(1)+' '+ey.toFixed(1)+'L'+(ex-hx*4+hy*2.5).toFixed(1)+' '+(ey-hy*4-hx*2.5).toFixed(1);}
    if(d)s+='<path class="fld" d="'+d+'"/>';}
''')
rep("lay:{depth:1,snd:1,aids:1,haz:1,tss:1,cur:1,stn:1}};","lay:{depth:1,snd:1,aids:1,haz:1,tss:1,cur:1,stn:1},nudge:true};")
rep('<label><input type="checkbox" id="useCur">Apply current</label>','<label><input type="checkbox" id="useCur">Apply current</label>\n          <label><input type="checkbox" id="nudge">Match NOAA stations</label>')
rep("$('useCur').checked=!!st.useCur;","$('useCur').checked=!!st.useCur;$('nudge').checked=!!st.nudge;")
rep("$('useCur').addEventListener('change',e=>{st.useCur=e.target.checked;renderAll();});","$('useCur').addEventListener('change',e=>{st.useCur=e.target.checked;renderAll();});\n$('nudge').addEventListener('change',e=>{st.nudge=e.target.checked;renderAll();});")
rep("Thin arrows are the modelled current field; bold arrows with numbers are NOAA station predictions.","Thin arrows are the modelled current at the model's own cells, about 100 to 200 m apart near shore, so zooming in shows the eddies and slack water in the shallows. Bold arrows with numbers are NOAA station predictions. With Match NOAA stations on, the field is pulled toward the eight near-surface stations within about half a mile of each.")
rep("Steer is the heading that holds the leg in the modelled current averaged along it;","Steer is the heading that holds the leg in the modelled current, sampled every 0.2 nm along it;")
rep("a current field fitted to 15 days of surface currents from NOAA\\'s Salish Sea forecast model (26 Oct to 9 Nov) and driven by the West Point and Point No Point predictions, which reproduces about three quarters of the model\\'s variation and smooths the strongest flow close to points;","a current field fitted to 15 days of surface currents from NOAA\\'s Salish Sea forecast model (26 Oct to 9 Nov) on its own 43,500 cells, driven by the predictions at four stations. In held-out tests it reproduces about 70% of the model\\'s variation; the rest is wind and river flow that only a live forecast captures;") if "NOAA\\'s Salish" in body else rep("a current field fitted to 15 days of surface currents from NOAA's Salish Sea forecast model (26 Oct to 9 Nov) and driven by the West Point and Point No Point predictions, which reproduces about three quarters of the model's variation and smooths the strongest flow close to points;","a current field fitted to 15 days of surface currents from NOAA's Salish Sea forecast model (26 Oct to 9 Nov) on its own 43,500 cells, driven by the predictions at four stations. In held-out tests it reproduces about 70% of the model's variation; the rest is wind and river flow that only a live forecast captures;")
open(F,'w').write(body);print(len(body))
