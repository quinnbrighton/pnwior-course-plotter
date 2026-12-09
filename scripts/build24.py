"""Stage 24: exact route cost map. Forces the route through a grid of points across the leg, one at a time, reusing the
forward search for the time to each point, and colours each by the exact time lost (progressive, coarse to fine)."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
s=open(F).read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
rep('<g id="gRc"><image id="rcImg" preserveAspectRatio="none" opacity="0.82"></image></g>', '<g id="gRc"><image id="rcImg" preserveAspectRatio="none" opacity="0.82"></image></g><g id="gRcx" opacity="0.85"></g>')
rep('''        <p class="note" style="margin-top:6px">Turn on, then click the chart''', '''        <div class="mcrow"><button type="button" id="rcxBtn">Exact route cost map</button><label for="rcxN">Points <select id="rcxN"><option>60</option><option selected>120</option><option>240</option></select></label><button type="button" id="rcxClear">Hide</button></div>
        <p class="note" id="rcxNote" style="margin-top:6px">Forces the route through a grid of points across the selected leg, one at a time, and colours each by the exact time lost against the fastest route (same colours as the route cost map). It fills in coarse first, then finer; point at a square for its numbers.</p>
        <p class="note" style="margin-top:6px">Turn on, then click the chart''')
rep("function renderIso(){renderCmp();", r'''/* ---------- exact route cost: forced via points on a grid ---------- */
let RCX=null,rcxT=null;
function rcxStart(){
  clearTimeout(rcxT);const c=byId(st.focus),ML=st.simLeg==='all'?null:markLegs(c)[st.simLeg];if(!ML){$('rcxNote').textContent='Choose a single leg under "Leg to sail" first.';return;}
  const N=nodes(c),lim=N.slice(ML.i+1,ML.j+1).some(n=>n.dl)?9:15;ISOX={shift:false,coarse:false};ISOW=wallsFor(N,ML.i,ML.j);CTXC.clear();
  const Fw=isoTree(ML.a,ML.b,0.04,lim,false,0);if(!Fw){$('rcxNote').textContent='No fastest route for this leg, so there is nothing to compare with.';return;}
  let best=null;if(ISO&&ISO.key===isoKey()&&!ISO.fail&&ISO.leg===st.simLeg)best=ISO.legs.reduce((a,l)=>a+l.T,0)*3600;
  if(!best){const R=isoRoute(c);if(R.fail){$('rcxNote').textContent='No fastest route for this leg.';return;}best=R.legs.reduce((a,l)=>a+l.T,0)*3600;}
  // leg-aligned lattice: along 4%..96% of the leg, across +-max(0.5 nm, 0.4 x leg)
  const L=legOf(ML.a,ML.b),KX=60*CK,ax=[(ML.b.lon-ML.a.lon)*KX/L.d,(ML.b.lat-ML.a.lat)*60/L.d],nx=[ax[1],-ax[0]],W=Math.max(0.5,0.4*L.d),want=+$('rcxN').value;
  const du=Math.sqrt(0.92*L.d*2*W/want),nu=Math.max(4,Math.round(0.92*L.d/du)),nv=Math.max(3,Math.round(2*W/du)),dU=0.92*L.d/nu,dV=2*W/nv,pts=[];
  for(let i=0;i<nu;i++)for(let j=0;j<nv;j++){const u=0.04*L.d+(i+0.5)*dU,v=-W+(j+0.5)*dV,E=ax[0]*u+nx[0]*v,Nn=ax[1]*u+nx[1]*v,p={lat:ML.a.lat+Nn/60,lon:ML.a.lon+E/KX};
    const z=DEMC?depthAt(p):99;if(z===null||z<lim)continue;pts.push({p,i,j,u,v});}
  // coarse-to-fine order: grid points with even indices at successively finer strides first
  const lvl=q=>{for(let s2=8;s2>=1;s2>>=1)if(q.i%s2===0&&q.j%s2===0)return 8/s2;return 16;};pts.sort((a,b)=>lvl(a)-lvl(b));
  RCX={key:isoKey(),leg:st.simLeg,focus:st.focus,best,Fw,ML,lim,pts,res:new Array(pts.length).fill(null),k:0,ax,nx,dU,dV,t0:performance.now()};rcxTick();}
function rcxTick(){
  const R=RCX;if(!R)return;if(R.key!==isoKey()){$('rcxNote').textContent='Settings changed: press Exact route cost map to recompute.';return;}
  const t0=performance.now(),F=R.Fw,KX=60*CK;ISOX={shift:false,coarse:false};ISOW=wallsFor(nodes(byId(R.focus)),R.ML.i,R.ML.j);
  while(R.k<R.pts.length&&performance.now()-t0<120){const q=R.pts[R.k],ix=Math.floor((q.p.lon-F.lon0)*KX/F.cs),iy=Math.floor((q.p.lat-F.lat0)*60/F.cs);let ta=1e12,tc=-1;
    if(ix>=0&&iy>=0&&ix<F.NX&&iy<F.NY)for(let t=0;t<2;t++){const n=F.cellN[(iy*F.NX+ix)*2+t];if(n>=0&&F.tcs[n]<ta){ta=F.tcs[n];tc=t;}}
    if(tc>=0){const r=isoSeg({p:q.p,t:ta,tack:tc===0?'P':'S'},R.ML.b,0.04,R.lim,null,0);R.res[R.k]=r.fail?{fail:1}:{T:r.t,ta,lost:r.t-R.best};}else R.res[R.k]={fail:1};
    R.k++;}
  rcxPaint();const done=R.k>=R.pts.length,sec=(performance.now()-R.t0)/1000;
  $('rcxNote').textContent=(done?'Done: ':'Working: ')+R.k+' of '+R.pts.length+' points in '+sec.toFixed(0)+' s. Fastest route '+Math.round(R.best/60)+' min. '+(done?rcxSummary():'');
  if(!done)rcxT=setTimeout(rcxTick,0);}
function rcxSummary(){const R=RCX,v=R.res.map((r,i)=>r&&!r.fail?{l:r.lost,p:R.pts[i]}:null).filter(Boolean);if(!v.length)return'';const ok=v.filter(x=>x.l/R.best<0.01).length;
  return Math.round(ok/v.length*100)+'% of the sampled water costs under 1% (about '+Math.round(R.best*0.01)+' s); worst sampled point costs '+Math.round(Math.max(...v.map(x=>x.l))/60)+' min.';}
function rcxPaint(){const R=RCX,g=$('gRcx');if(!R||R.leg!==st.simLeg||R.focus!==st.focus){g.innerHTML='';return;}const RP=[[27,63,143],[47,127,193],[53,176,168],[143,207,107],[242,216,75],[217,84,26]],ST=[0,0.5,1,2,5,10],KX=60*CK;
  // each sample paints a patch the size of its stride level, so the coarse pass covers the leg and finer passes refine it
  const lv=q=>{for(let s2=8;s2>=1;s2>>=1)if(q.i%s2===0&&q.j%s2===0)return s2;return 1;};let out='';const order=[];
  for(let k=0;k<R.k;k++)order.push(k);order.sort((a,b)=>lv(R.pts[b])-lv(R.pts[a]));
  for(const k of order){const r=R.res[k],q=R.pts[k];if(!r)continue;const sz=Math.min(lv(q),R.k<R.pts.length?lv(q):1),hu=R.dU*sz/2,hv=R.dV*sz/2;
    const corner=(a,b)=>{const E=R.ax[0]*(q.u+a)+R.nx[0]*(q.v+b),Nn=R.ax[1]*(q.u+a)+R.nx[1]*(q.v+b);const p=xy({lat:R.ML.a.lat+Nn/60,lon:R.ML.a.lon+E/KX});return p[0].toFixed(4)+' '+p[1].toFixed(4);};
    let col='#333';if(!r.fail){const v=Math.max(0,Math.min(9.999,r.lost/R.best*100));let m=0;while(m<4&&v>=ST[m+1])m++;const f=(v-ST[m])/(ST[m+1]-ST[m]),a=RP[m],b=RP[m+1];col='rgb('+[0,1,2].map(i=>Math.round(a[i]+(b[i]-a[i])*f)).join(',')+')';}
    out+='<path fill="'+col+'" d="M'+corner(-hu,-hv)+'L'+corner(hu,-hv)+'L'+corner(hu,hv)+'L'+corner(-hu,hv)+'Z"/>';}
  g.innerHTML=out;$('gRc').style.display='none';}
function rcxRead(p){const R=RCX;if(!R||R.leg!==st.simLeg||R.focus!==st.focus)return'';let bk=-1,bd=1e9;for(let k=0;k<R.k;k++){const d=legOf(p,R.pts[k].p).d;if(d<bd){bd=d;bk=k;}}
  if(bk<0||bd>Math.max(R.dU,R.dV))return'';const r=R.res[bk];if(!r)return'';return r.fail?'<br>Exact cost: <b>no route through here</b>':'<br>Exact cost through here: <b>'+(r.lost<=0?'none':'+'+Math.floor(r.lost/60)+' min '+Math.round(r.lost%60)+' s ('+(r.lost/R.best*100).toFixed(1)+'%)')+'</b> · arrive '+tLabel(st.t+r.ta/1800).slice(-5);}
function renderIso(){renderCmp();''')
rep("fdRead(p)+rcRead(p)+", "fdRead(p)+rcRead(p)+rcxRead(p)+", 2)
rep("$('viaClear').addEventListener('click',", "$('rcxBtn').addEventListener('click',()=>{if(st.map==='rc'){setMap('none');applyLayers();}rcxStart();});\n$('rcxClear').addEventListener('click',()=>{clearTimeout(rcxT);RCX=null;$('gRcx').innerHTML='';$('rcxNote').textContent='Hidden.';});\n$('viaClear').addEventListener('click',")
open(F,'w').write(s);print(len(s))
