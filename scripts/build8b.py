"""Stage 8b: VMG heatmap for the selected leg."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep('.fld{stroke','''.vmleg{display:flex;gap:18px;align-items:flex-start;flex-wrap:wrap;margin-top:12px;padding:12px 14px;border:1px solid var(--line);border-radius:6px;background:var(--panel)}
.vmsq{position:relative;padding:0 0 18px 18px;flex:none}
.vmsq canvas{display:block;width:84px;height:84px;border:1px solid var(--line)}
.vmx,.vmy{position:absolute;font-size:10.5px;color:var(--muted);white-space:nowrap}
.vmx{left:18px;bottom:0}
.vmy{left:0;bottom:18px;transform-origin:left bottom;transform:rotate(-90deg) translateY(100%)}
.vmtx{flex:1 1 260px;min-width:0}
.vmtx ul{list-style:none;margin:6px 0 0;padding:0;display:flex;flex-direction:column;gap:4px;font-size:13px}
.sw2{display:inline-block;width:12px;height:12px;border-radius:2px;border:1px solid var(--line);vertical-align:-1px;margin-right:7px}
.fld{stroke''')
rep('<g id="gSpd"><image id="spdImg" preserveAspectRatio="none"></image></g>','<g id="gSpd"><image id="spdImg" preserveAspectRatio="none"></image></g><g id="gVmh"><image id="vmhImg" preserveAspectRatio="none" opacity="0.78"></image></g>')
rep('      <div class="legend">','''      <div class="vmleg" id="vmLegend" hidden>
        <div class="vmsq"><canvas id="vmSq" width="84" height="84" role="img" aria-label="Colour key: red rises with port-tack speed toward the waypoint, green with starboard-tack speed"></canvas><span class="vmx">port tack faster →</span><span class="vmy">starboard faster →</span></div>
        <div class="vmtx">
          <div class="eyebrow">Tack heatmap · speed made good toward the next waypoint</div>
          <ul>
            <li><b class="sw2" style="background:rgb(235,45,40)"></b><b>Red</b>: port tack is taking you toward the waypoint fast; starboard is not.</li>
            <li><b class="sw2" style="background:rgb(45,235,40)"></b><b>Green</b>: starboard tack is the fast one here.</li>
            <li><b class="sw2" style="background:rgb(235,235,40)"></b><b>Yellow</b>: both tacks are fast, so the choice costs little.</li>
            <li><b class="sw2" style="background:rgb(40,40,40)"></b><b>Dark</b>: neither tack makes much toward the waypoint.</li>
          </ul>
          <p class="note" style="margin-top:6px">Brightness runs from <span id="vmLo"></span> kn or less (dark) to <span id="vmHi"></span> kn or more (full colour), for the wind and current at the chart time. Point at the chart for both numbers and the headings.</p>
        </div>
      </div>
      <div class="legend">''')
rep('<label><input type="checkbox" id="lyVmc">Best heading field</label>','<label><input type="checkbox" id="lyVmh">Tack heatmap</label>\n          <label><input type="checkbox" id="lyVmc">Best heading arrows</label>')
rep("While the best heading field is showing, the wind arrows are hidden to keep the chart readable. The best heading field shows, at each point, the heading that makes the most speed toward the leg's mark right now, coloured by tack, with that speed in knots.","The tack heatmap colours every sailable point on the chosen leg with two channels: red for the speed port tack makes toward the next waypoint there, green for the speed starboard tack makes, from the forecast wind and the current at the chart time. Red water favours port, green favours starboard, yellow means either tack is fast and dark means neither is; the key under the chart gives the scale. It covers the water alongside the leg, not beyond its ends. It is a snapshot of speed toward the mark right now, so use it to see which tack is paying where and how sharply that changes, not as a route. Arrows show the heading that achieves it, red for port tack and green for starboard. Point at the chart to read the value. Wind arrows and current speed shading are hidden while the heatmap is up.")
rep("trk:1,wnd:1,vmc:1},","trk:1,wnd:1,vmc:1,vmh:1},")
rep("if(st.lay.vmc===undefined)st.lay.vmc=1;","if(st.lay.vmc===undefined)st.lay.vmc=1;if(st.lay.vmh===undefined)st.lay.vmh=1;")
# cached polar and bestHead with a supplied current
rep("function bestHead(p,ti,brg){ // heading making the most speed toward a bearing, in the water-relative wind, no shifts\n  const c=curQ(p,ti),w=waterWind(windAt(p,ti),c);if(w.kn<=0.5)return null;\n  const P=polar(w.kn),",r'''const PCACHE=new Map();function polarC(kn){const k=Math.round(kn*5);let P=PCACHE.get(k);if(!P){P=polar(k/5);PCACHE.set(k,P);}return P;}
function legTarget(q,NN,ML,info){ // the waypoint at the end of the nearest stretch of the routed leg
  let best=ML.j,bd=1e9,br=0;for(let s=ML.i;s<ML.j;s++){const a=NN[s].p,b=NN[s+1].p,ax=(a.lon-q.lon)*CK,ay=a.lat-q.lat,bx=(b.lon-q.lon)*CK,by=b.lat-q.lat,dx=bx-ax,dy=by-ay,l2=dx*dx+dy*dy||1e-12,raw=-(ax*dx+ay*dy)/l2,t=Math.max(0,Math.min(1,raw)),ex=ax+t*dx,ey=ay+t*dy,d=ex*ex+ey*ey;if(d<bd){bd=d;best=s+1;br=raw;}}
  if(info)info.out=(best===ML.j&&br>1.03)||(best===ML.i+1&&br<-0.12);   // beyond either end of the leg
  return NN[best].p;}
function tackVmc(p,ti,brg,c0){ // best speed toward a bearing on each tack: laying it if that tack can, else close-hauled or at the gybe angle
  const c=c0||curQ(p,ti),w=waterWind(windAt(p,ti),c);if(w.kn<=0.5)return null;
  const P=polarC(w.kn),ux=Math.sin(rad(brg)),uy=Math.cos(rad(brg)),rel=n360(w.d-brg),twa=rel>180?360-rel:rel,side=rel>180?'P':'S',o={};
  const vm=(h,V)=>(V*Math.sin(rad(h))+c[0])*ux+(V*Math.cos(rad(h))+c[1])*uy,Vb=P.bv/Math.cos(rad(P.ba)),Vr=P.rv/Math.abs(Math.cos(rad(P.ga)));
  for(const t of ['P','S']){const s=t==='P'?1:-1;let h=w.d+s*P.ba,v=vm(h,Vb);const v2=vm(w.d+s*P.ga,Vr);if(v2>v){v=v2;h=w.d+s*P.ga;}
    if(t===side&&twa>=P.ba&&twa<=P.ga){const V=polarV(P,twa),cp=c[0]*uy-c[1]*ux,hd=brg+deg(Math.asin(Math.max(-0.9,Math.min(0.9,-cp/V)))),v3=vm(hd,V);if(v3>v){v=v3;h=hd;}}
    o[t]=v;o['h'+t]=h;}
  return o;}
const vmhOn=()=>!!st.lay.vmh&&st.simLeg!=='all'&&st.usePolar&&st.vis.includes(st.focus);
let VMH=null;
function vmhDraw(){ // best speed toward the next waypoint, as a raster over the chosen leg
  const on=vmhOn();$('gVmh').style.display=on?'':'none';$('vmLegend').hidden=!on;if(!on)return;
  const c=byId(st.focus),ML=markLegs(c)[st.simLeg];if(!ML)return;const NN=nodes(c),seg=NN.slice(ML.i,ML.j+1);
  const key0=[st.focus,st.simLeg,FN,DEMC?1:0].join('|')+seg.map(n=>n.p.lat.toFixed(4)+n.p.lon.toFixed(4)).join();
  if(!VMH||VMH.key0!==key0){
    const dx=0.0012,dy=0.0008,lo0=Math.min(...seg.map(n=>n.p.lon))-0.05,lo1=Math.max(...seg.map(n=>n.p.lon))+0.05,la0=Math.min(...seg.map(n=>n.p.lat))-0.035,la1=Math.max(...seg.map(n=>n.p.lat))+0.035;
    const w=Math.ceil((lo1-lo0)/dx),h=Math.ceil((la1-la0)/dy),el=new Int32Array(w*h),tl=new Float32Array(w*h*2),ok=new Uint8Array(w*h);
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x,q={lon:lo0+(x+0.5)*dx,lat:la1-(y+0.5)*dy},d=depthAt(q);el[i]=nearEl(q,0.3);
      ok[i]=DEMC?(d!==null&&d>=15?1:0):(el[i]>=0?1:0);if(ok[i]){const inf={},t=legTarget(q,NN,ML,inf);if(inf.out)ok[i]=0;else{tl[i*2]=t.lon;tl[i*2+1]=t.lat;}}}
    const cv=document.createElement('canvas');cv.width=w;cv.height=h;const g=cv.getContext('2d');VMH={key0,w,h,dx,dy,lo0,la1,el,tl,ok,cv,g,img:g.createImageData(w,h),vp:new Float32Array(w*h),vs:new Float32Array(w*h),key:null};
    const a=xy({lon:lo0,lat:la1}),b=xy({lon:lo0+w*dx,lat:la1-h*dy}),im=$('vmhImg');im.setAttribute('x',a[0]);im.setAttribute('y',a[1]);im.setAttribute('width',b[0]-a[0]);im.setAttribute('height',b[1]-a[1]);}
  const key=[key0,st.t,st.nudge,st.hrrr,st.windT,st.kn,st.useCur].join('|');if(VMH.key===key)return;VMH.key=key;
  const Fd=fieldAll(),V=VMH,vals=[];
  for(let i=0;i<V.vp.length;i++){if(!V.ok[i]){V.vp[i]=NaN;continue;}const q={lon:V.lo0+(i%V.w+0.5)*V.dx,lat:V.la1-(Math.floor(i/V.w)+0.5)*V.dy},e=V.el[i],cc=st.useCur&&e>=0?[Fd.u[e],Fd.v[e]]:[0,0];
    const L=legOf(q,{lon:V.tl[i*2],lat:V.tl[i*2+1]}),o=tackVmc(q,st.t,L.t,cc);if(!o){V.vp[i]=NaN;continue;}V.vp[i]=o.P;V.vs[i]=o.S;if(i%3===0)vals.push(Math.max(o.P,o.S),Math.max(0,Math.min(o.P,o.S)));}
  vals.sort((a,b)=>a-b);const lo=Math.max(0,vals.length?vals[Math.floor(vals.length*0.25)]:0),hi=vals.length?vals[Math.floor(vals.length*0.97)]:1,d=V.img.data,nz=v=>Math.max(0,Math.min(1,(v-lo)/Math.max(hi-lo,0.05)));
  for(let i=0;i<V.vp.length;i++){const q=i*4;if(V.vp[i]!==V.vp[i]){d[q+3]=0;continue;}d[q]=40+195*nz(V.vp[i]);d[q+1]=40+195*nz(V.vs[i]);d[q+2]=40;d[q+3]=255;}
  V.g.putImageData(V.img,0,0);$('vmhImg').setAttribute('href',V.cv.toDataURL('image/png'));$('vmLo').textContent=lo.toFixed(1);$('vmHi').textContent=hi.toFixed(1);
  const sq=$('vmSq');if(!sq.dataset.done){sq.dataset.done=1;const g2=sq.getContext('2d'),im2=g2.createImageData(84,84);for(let y=0;y<84;y++)for(let x=0;x<84;x++){const k=(y*84+x)*4;im2.data[k]=40+195*x/83;im2.data[k+1]=40+195*(83-y)/83;im2.data[k+2]=40;im2.data[k+3]=255;}g2.putImageData(im2,0,0);}}
function bestHead(p,ti,brg,c0){ // heading making the most speed toward a bearing, in the water-relative wind, no shifts
  const c=c0||curQ(p,ti),w=waterWind(windAt(p,ti),c);if(w.kn<=0.5)return null;
  const P=polarC(w.kn),''')
# arrows: sparser and unlabelled while the heatmap is up
rep("if(ML){const stp=62,D={P:'',S:'',R:''},NN=nodes(byId(st.focus));let tx='';","if(ML){const hm2=vmhOn(),stp=hm2?88:62,D={P:'',S:'',R:''},NN=nodes(byId(st.focus));let tx='';")
rep("let tg=ML.b;for(let n2=ML.j;n2>ML.i;n2--){if(n2===ML.i+1||minDepth(q,NN[n2].p)>=15){tg=NN[n2].p;break;}}   // aim at the furthest point of the route in clear sight","const tg=legTarget(q,NN,ML);")
rep("      tx+='<text class=\"vht halo\"","      if(!hm2)tx+='<text class=\"vht halo\"")
rep("$('gSpd').style.display=st.lay.spd?'':'none';","$('gSpd').style.display=st.lay.spd&&!vmhOn()?'':'none';setTimeout(vmhDraw,0);")
rep("demColor();renderLegs();schedSim();};im.src=DEM.png;","demColor();renderLegs();schedSim();vmhDraw();};im.src=DEM.png;")
rep("const reTheme=()=>{demColor();spdDraw();};","const reTheme=()=>{demColor();spdDraw();};")
rep("$('lyVmc').checked=!!st.lay.vmc;","$('lyVmc').checked=!!st.lay.vmc;$('lyVmh').checked=!!st.lay.vmh;")
rep("$('lyVmc').addEventListener(","$('lyVmh').addEventListener('change',e=>{st.lay.vmh=e.target.checked?1:0;renderAll();});\n$('lyVmc').addEventListener(")
# readout: best speed toward the waypoint at the pointer
rep("+(sp>=0.05?' · current '+sp.toFixed(1)+' kn → '+b3(n360(deg(Math.atan2(c[0],c[1]))))+'°T':'');}","+(sp>=0.05?' · current '+sp.toFixed(1)+' kn → '+b3(n360(deg(Math.atan2(c[0],c[1]))))+'°T':'')+vmRead(p);}")
rep("function readAt(e){","function vmRead(p){if(st.simLeg==='all'||!st.usePolar||!st.vis.includes(st.focus))return'';const c=byId(st.focus),ML=markLegs(c)[st.simLeg];if(!ML)return'';const o=tackVmc(p,st.t,legOf(p,legTarget(p,nodes(c),ML)).t);\n  return o?'<br>Toward the waypoint: port <b>'+o.P.toFixed(1)+' kn</b> steering '+b3(n360(o.hP-st.varE))+'°M · starboard <b>'+o.S.toFixed(1)+' kn</b> steering '+b3(n360(o.hS-st.varE))+'°M':'';}\nfunction readAt(e){")
rep("  if(Ly.wnd&&st.hrrr&&hrAt(MARKS.S,st.t)&&!(Ly.vmc&&st.simLeg!=='all'&&st.usePolar&&st.vis.includes(st.focus))){const stp=96;","  if(Ly.wnd&&st.hrrr&&hrAt(MARKS.S,st.t)&&!vmhOn()&&!(Ly.vmc&&st.simLeg!=='all'&&st.usePolar&&st.vis.includes(st.focus))){const stp=96;")
open(F,'w').write(body);print(len(body))
