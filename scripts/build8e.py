"""Stage 8e: excursion gain map. For each point, the time saved by leaving the tack-indifferent
centreline, sailing out to that point on one tack and tacking back, against a boat that stays on the line."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep('.fld{stroke','''.exl{stroke:var(--ink);stroke-width:3;stroke-dasharray:9 6;fill:none;stroke-linecap:round}
.exlh{stroke:var(--panel);stroke-width:6.5;fill:none;stroke-linecap:round;opacity:.9}
.exlt{fill:var(--ink);font-size:11.5px;font-weight:600;text-anchor:middle}\n.exo{stroke:var(--ink);stroke-width:2;fill:none;stroke-linecap:square}
.exbar{display:block;width:100%;max-width:300px;height:12px;border:1px solid var(--line);background:linear-gradient(90deg,#c8501a,#eeb07a,#efefef,#7fb6dc,#16669c)}
.exends{display:flex;justify-content:space-between;max-width:300px;font-size:11.5px;color:var(--muted);font-variant-numeric:tabular-nums}
.fld{stroke''')
rep('<g id="gVmh">','<g id="gExg"><image id="exgImg" preserveAspectRatio="none" opacity="0.82"></image></g><g id="gVmh">')
rep('      <div class="vmleg" id="vmLegend" hidden>','''      <div class="vmleg" id="exLegend" hidden>
        <div class="vmtx">
          <div class="eyebrow">Excursion gain · time saved by the out-and-back, divided by the time on the centreline for the same stretch</div>
          <div class="exbar" role="img" aria-label="Colour scale from time lost in orange through no difference in grey to time saved in blue"></div>
          <div class="exends"><span id="exLo"></span><span>0%</span><span id="exHi"></span></div>
          <ul>
            <li><b class="sw2" style="background:#16669c"></b><b>Blue</b>: sailing out to this point and tacking back is faster than staying on the centreline.</li>
            <li><b class="sw2" style="background:#efefef"></b><b>Grey</b>: no real difference. In even wind and current the whole map would be grey.</li>
            <li><b class="sw2" style="background:#c8501a"></b><b>Orange</b>: going out to this point costs time.</li>
            <li><b class="sw2" style="background:repeating-linear-gradient(135deg,#232323 0 2px,#bfd3e0 2px 5px)"></b><b>Dark stripes</b>: water under 15 ft. It is coloured so you can see what it would be worth, but it is shallow.</li>
          </ul>
          <p class="note" style="margin-top:6px" id="exNote"></p>
        </div>
      </div>
      <div class="vmleg" id="vmLegend" hidden>''')
rep('<label><input type="checkbox" id="lyVmh">Tack heatmap</label>','<label><input type="checkbox" id="lyCln">VMG centreline</label>\n          <label><input type="checkbox" id="lyExg">Excursion gain map</label>\n          <label><input type="checkbox" id="lyVmh">Tack heatmap</label>')
rep("vmh:1,iso:1},","vmh:1,iso:1,exg:1,cln:1},")
rep("if(st.lay.vmc===undefined)st.lay.vmc=1;","if(st.lay.exg===undefined){st.lay.exg=1;st.lay.vmh=0;}if(st.lay.cln===undefined)st.lay.cln=1;if(st.lay.vmc===undefined)st.lay.vmc=1;")
rep("const vmhOn=()=>!!st.lay.vmh&&","const exgOn=()=>!!st.lay.exg&&st.simLeg!=='all'&&st.usePolar&&st.vis.includes(st.focus);\nconst clnOn=()=>!!st.lay.cln&&st.simLeg!=='all'&&st.usePolar&&st.vis.includes(st.focus);\nconst vmhOn=()=>!exgOn()&&!!st.lay.vmh&&")
rep("let VMH=null;",r'''let EXG=null;
function exgDraw(){
  const on=exgOn();$('gExg').style.display=on?'':'none';$('exLegend').hidden=!on;if(!on&&!clnOn())return;
  const c=byId(st.focus),ML=markLegs(c)[st.simLeg];if(!ML)return;
  const key=[on?1:0,st.focus,st.simLeg,st.t,st.nudge,st.hrrr,st.windT,st.kn,st.useCur,FN,DEMC?1:0,ML.a.lat.toFixed(4),ML.b.lat.toFixed(4)].join('|');if(EXG&&EXG.key===key)return;
  const A=ML.a,M=ML.b,L=legOf(A,M),KX=60*CK,pad=Math.max(1.2,L.d*0.5),g=Math.max(0.02,Math.min(0.06,L.d/160));
  const lon0=Math.min(A.lon,M.lon)-pad/KX,lat0=Math.min(A.lat,M.lat)-pad/60,NX=Math.ceil(((Math.max(A.lon,M.lon)+pad/KX)-lon0)*KX/g)+1,NY=Math.ceil(((Math.max(A.lat,M.lat)+pad/60)-lat0)*60/g)+1,N=NX*NY;
  const mx=(M.lon-lon0)*KX,my=(M.lat-lat0)*60,Fd=fieldAll(),mid={lat:(A.lat+M.lat)/2,lon:(A.lon+M.lon)/2},wm=windAt(mid,st.t),rm=n360(wm.d-L.t),up=(rm>180?360-rm:rm)<90;
  const PX=new Float32Array(N),PY=new Float32Array(N),SX=new Float32Array(N),SY=new Float32Array(N),FF=new Float32Array(N),OK=new Uint8Array(N),SH=new Uint8Array(N);
  for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const k=j*NX+i,p={lon:lon0+i*g/KX,lat:lat0+j*g/60},e=nearEl(p,0.3),cu=st.useCur&&e>=0?[Fd.u[e],Fd.v[e]]:[0,0],w=waterWind(windAt(p,st.t),cu),dz=depthAt(p);
    OK[k]=DEMC?(dz!==null&&dz>0?1:0):(e>=0?1:0);SH[k]=DEMC&&dz!==null&&dz>0&&dz<15?1:0;if(w.kn<=0.5)continue;const P=polarC(w.kn),ang=up?P.ba:P.ga,V=(up?P.bv:P.rv)/Math.abs(Math.cos(rad(ang))),hp=rad(w.d+ang),hs=rad(w.d-ang);
    PX[k]=V*Math.sin(hp)+cu[0];PY[k]=V*Math.cos(hp)+cu[1];SX[k]=V*Math.sin(hs)+cu[0];SY[k]=V*Math.cos(hs)+cu[1];
    const dx=mx-i*g,dy=my-j*g,dl=Math.hypot(dx,dy)||1e-9;FF[k]=((PX[k]-SX[k])*dx+(PY[k]-SY[k])*dy)/dl;}   // port minus starboard speed toward the mark
  const sm=(x,y)=>{const gx=Math.max(0,Math.min(NX-1.001,x/g)),gy=Math.max(0,Math.min(NY-1.001,y/g)),i=Math.floor(gx),j=Math.floor(gy),fx=gx-i,fy=gy-j,k=j*NX+i,b=T=>(T[k]*(1-fx)+T[k+1]*fx)*(1-fy)+(T[k+NX]*(1-fx)+T[k+NX+1]*fx)*fy;
    return[b(PX),b(PY),b(SX),b(SY),0];};
  const ff=(x,y)=>{const v=sm(x,y),dx=mx-x,dy=my-y,dl=Math.hypot(dx,dy)||1e-9;return((v[0]-v[2])*dx+(v[1]-v[3])*dy)/dl;};
  const okAt=(x,y)=>{const i=Math.round(x/g),j=Math.round(y/g);return i>=0&&j>=0&&i<NX&&j<NY&&OK[j*NX+i]===1;},inb=(x,y)=>x>=0&&y>=0&&x<=(NX-1)*g&&y<=(NY-1)*g;
  // the centreline: where both tacks close on the mark equally fast, traced back from the mark
  const CL=[],TAU=[],CV=[];{let v=sm(mx,my),tx=(v[0]+v[2])/2,ty=(v[1]+v[3])/2,tl=Math.hypot(tx,ty)||1;let x=mx-tx/tl*0.04,y=my-ty/tl*0.04;CL.push([mx,my]);TAU.push(0);CV.push(1);
    for(let n=0;n<1500&&inb(x,y);n++){v=sm(x,y);tx=(v[0]+v[2])/2;ty=(v[1]+v[3])/2;tl=Math.hypot(tx,ty)||1;tx/=tl;ty/=tl;const nx=-ty,ny=tx;
      for(let it=0;it<6;it++){const f0=ff(x,y),e=g*0.6,d=(ff(x+nx*e,y+ny*e)-ff(x-nx*e,y-ny*e))/(2*e);if(Math.abs(d)<1e-6)break;const s=Math.max(-g*2,Math.min(g*2,-f0/d));x+=nx*s;y+=ny*s;if(Math.abs(s)<g*0.02)break;}
      if(!inb(x,y))break;const p=CL[CL.length-1],sx=p[0]-x,sy=p[1]-y,sl=Math.hypot(sx,sy);if(sl<1e-6)break;const dxh=sx/sl,dyh=sy/sl,vm=sm((x+p[0])/2,(y+p[1])/2);
      const den=(vm[2]-vm[0])*dyh-(vm[3]-vm[1])*dxh,al=Math.abs(den)<1e-6?0.5:Math.max(0,Math.min(1,(vm[2]*dyh-vm[3]*dxh)/den)),sp=Math.max(0.3,(al*vm[0]+(1-al)*vm[2])*dxh+(al*vm[1]+(1-al)*vm[3])*dyh);
      CL.push([x,y]);TAU.push(TAU[TAU.length-1]+sl/sp);CV.push(okAt(x,y)?1:0);x-=tx*g;y-=ty*g;}}   // CV: is this stretch of the line in sailable water
  {const Wn=Math.max(2,Math.round(0.3/g)),sx=CL.map(q=>q[0]),sy=CL.map(q=>q[1]);for(let k=1;k<CL.length;k++){const w=Math.min(Wn,k,CL.length-1-k);if(w<1)continue;let ax=0,ay=0;for(let m=k-w;m<=k+w;m++){ax+=sx[m];ay+=sy[m];}CL[k]=[ax/(2*w+1),ay/(2*w+1)];}}   // running average over about 0.3 nm either way
  const chord=(x0,y0,x1,y1)=>{ // time for a boat short-tacking at no cost straight from one point to another
    const dx=x1-x0,dy=y1-y0,len=Math.hypot(dx,dy);if(len<1e-6)return 0;const ux=dx/len,uy=dy/len,n=Math.max(4,Math.ceil(len/g));let T=0;
    for(let m=0;m<n;m++){const f=(m+0.5)/n,v=sm(x0+dx*f,y0+dy*f),den=(v[2]-v[0])*uy-(v[3]-v[1])*ux,al=Math.abs(den)<1e-6?0.5:Math.max(0,Math.min(1,(v[2]*uy-v[3]*ux)/den));T+=(len/n)/Math.max(0.3,(al*v[0]+(1-al)*v[2])*ux+(al*v[1]+(1-al)*v[3])*uy);}return T;};
  const tauAt=(x,y)=>{let bd=1e9,bt=0;for(let k=0;k<CL.length-1;k++){const a=CL[k],b=CL[k+1],dx=b[0]-a[0],dy=b[1]-a[1],l2=dx*dx+dy*dy||1e-12,t=Math.max(0,Math.min(1,((x-a[0])*dx+(y-a[1])*dy)/l2)),ex=a[0]+t*dx-x,ey=a[1]+t*dy-y,d=ex*ex+ey*ey;if(d<bd){bd=d;bt=CV[k]&&CV[k+1]?TAU[k]+t*(TAU[k+1]-TAU[k]):NaN;}}return bd<(g*8)*(g*8)?bt:NaN;};
  const dt=g/6.5;
  const march=(x,y,port,sgn)=>{ // sail one tack (sgn +1) or trace it backward (sgn -1) until the centreline is crossed; returns [time, tau there]
    const f0=ff(x,y);let t=0;for(let n=0;n<500;n++){const v=sm(x,y),vx=port?v[0]:v[2],vy=port?v[1]:v[3],x2=x+sgn*vx*dt,y2=y+sgn*vy*dt;if(!inb(x2,y2)||!okAt(x2,y2))return null;
      const f2=ff(x2,y2);if((f2>0)!==(f0>0)){const fr=Math.abs(ff(x,y))/(Math.abs(ff(x,y))+Math.abs(f2)+1e-9),xc=x+(x2-x)*fr,yc=y+(y2-y)*fr,ta=tauAt(xc,yc);return ta===ta?[t+fr*dt,xc,yc]:null;}x=x2;y=y2;t+=dt;}return null;};
  let TOT=TAU[TAU.length-1]||1;for(let k=0;k<CL.length;k++){if(Math.hypot(CL[k][0]-mx,CL[k][1]-my)>=L.d){TOT=TAU[k];break;}}   // the reference boat's time for the whole leg: from as far out as the leg is long, down the centreline to the mark
  const val=new Float32Array(N),secs=new Float32Array(N),vals=[];
  for(let k=0;k<N;k++){val[k]=NaN;if(!on||!OK[k]||CL.length<3)continue;const x=(k%NX)*g,y=Math.floor(k/NX)*g,back=FF[k]>0;   // the tack closing faster on the mark is the one that leads back to the line
    {const dxm=mx-x,dym=my-y,c1=PX[k]*dym-PY[k]*dxm,c2=SX[k]*dym-SY[k]*dxm;if(c1*c2>=0||(PX[k]+SX[k])*dxm+(PY[k]+SY[k])*dym<=0)continue;}   // past a layline: one tack already fetches the mark, so there is no choice left to map
    const q=march(x,y,back,1);if(!q)continue;const a=march(x,y,!back,-1);if(!a)continue;const ref=chord(a[1],a[2],q[1],q[2]),exc=a[0]+q[0];if(ref!==ref||exc!==exc||ref<dt*3){if(ref===ref&&exc===exc&&ref>=0){val[k]=0;secs[k]=0;}continue;}   // right beside the line there is nothing to compare
    if(Math.abs(ref-exc)/ref>0.8)continue;const gain=(ref-exc)/ref*100;val[k]=gain;secs[k]=(ref-exc)*3600;vals.push(Math.abs(gain));}   // time saved divided by the centreline boat's time over the same stretch   // percent of the reference boat's time saved; the tack back is not charged
  const edge=[],okv=(i,j)=>i>=0&&j>=0&&i<NX&&j<NY&&val[j*NX+i]===val[j*NX+i],LL=(x,y)=>[lon0+x/KX,lat0+y/60];   // outline of the coloured area: cell edges that face uncoloured cells
  for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){if(!okv(i,j))continue;const x0=(i-0.5)*g,x1=(i+0.5)*g,y0=(j-0.5)*g,y1=(j+0.5)*g;
    if(!okv(i-1,j))edge.push(LL(x0,y0),LL(x0,y1));if(!okv(i+1,j))edge.push(LL(x1,y0),LL(x1,y1));if(!okv(i,j-1))edge.push(LL(x0,y0),LL(x1,y0));if(!okv(i,j+1))edge.push(LL(x0,y1),LL(x1,y1));}
  vals.sort((p,q)=>p-q);const sc=Math.max(2,vals.length?vals[Math.floor(vals.length*0.9)]:2),cv=document.createElement('canvas');cv.width=NX;cv.height=NY;const g2=cv.getContext('2d'),im=g2.createImageData(NX,NY),d=im.data;
  const RP=[[200,80,26],[238,176,122],[239,239,239],[127,182,220],[22,102,156]];
  for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const v=val[j*NX+i],q=((NY-1-j)*NX+i)*4;if(v!==v){d[q+3]=0;continue;}const t=Math.max(0,Math.min(0.9999,(v/sc+1)/2))*4,k=Math.floor(t),f=t-k,a=RP[k],b=RP[k+1];d[q]=a[0]+(b[0]-a[0])*f;d[q+1]=a[1]+(b[1]-a[1])*f;d[q+2]=a[2]+(b[2]-a[2])*f;d[q+3]=255;
    if(SH[j*NX+i]&&(i+j)%3===0){d[q]=35;d[q+1]=35;d[q+2]=35;}}   // dark diagonal stripes over water under 15 ft
  g2.putImageData(im,0,0);const ie=$('exgImg'),a=xy({lon:lon0-g/2/KX,lat:lat0+(NY-0.5)*g/60}),b=xy({lon:lon0+(NX-0.5)*g/KX,lat:lat0-g/2/60});ie.setAttribute('x',a[0]);ie.setAttribute('y',a[1]);ie.setAttribute('width',b[0]-a[0]);ie.setAttribute('height',b[1]-a[1]);ie.setAttribute('href',cv.toDataURL('image/png'));
  EXG={key,g,NX,NY,lon0,lat0,val,secs,tot:TOT*60,up,edge,cl:CL.map((p,i)=>({lon:lon0+p[0]/KX,lat:lat0+p[1]/60,ok:CV[i]})),sc};
  const pc=v=>v<10?v.toFixed(1):String(Math.round(v));$('exLo').textContent='loses '+pc(sc)+'%+';$('exHi').textContent='saves '+pc(sc)+'%+';
  $('exNote').textContent=CL.length<3?'No centreline could be traced for this leg at this time.':'The dashed line is the centreline for this '+(up?'beat':'run')+': the points from which both '+(up?'tacks':'gybes')+' close on the mark equally fast. The reference boat works straight up the middle, tacking as often as it likes at no cost. Each coloured point is a boat that leaves the line on one '+(up?'tack':'gybe')+', sails out to that point, and comes back on the other, with no charge for the turn; the colour is the time it saves or loses, divided by the time the reference boat takes to sail straight from where the out-and-back leaves the centreline to where it rejoins it, at its VMG. So 5% means the out-and-back gets between those two points in 95% of the reference boat\'s time. The drawn centreline is smoothed over about a third of a mile. Wind and current are taken as they are at the chart time. The black outline is the edge of the options: it stops at the laylines, beyond which one '+(up?'tack':'gybe')+' already fetches the mark and going further is overstanding. The map covers all water, including water under 15 ft, which is striped so you can tell it apart; the routes and tracks elsewhere on the page still keep to 15 ft. Inside the outline, uncoloured patches are where the way out or back runs ashore or leaves the map, or where the matching stretch of centreline is on land.';
}
let VMH=null;''')
rep("  const isoOn=Ly.iso&&ISO&&ISO.key===isoKey()&&st.vis.includes(st.focus);","  if((exgOn()||clnOn())&&EXG&&EXG.cl.length>2){let d='';EXG.cl.forEach((q,i)=>{const a=px(q);d+=(i?'L':'M')+a[0].toFixed(1)+' '+a[1].toFixed(1);});const m=px(EXG.cl[Math.floor(EXG.cl.length*0.45)]);if(exgOn()&&EXG.edge&&EXG.edge.length){let o='';for(let n=0;n<EXG.edge.length;n+=2){const a=px({lon:EXG.edge[n][0],lat:EXG.edge[n][1]}),b2=px({lon:EXG.edge[n+1][0],lat:EXG.edge[n+1][1]});o+='M'+a[0].toFixed(1)+' '+a[1].toFixed(1)+'L'+b2[0].toFixed(1)+' '+b2[1].toFixed(1);}s+='<path class=\"exo\" d=\"'+o+'\"/>';}s+='<path class=\"exlh\" d=\"'+d+'\"/><path class=\"exl\" d=\"'+d+'\"/><text class=\"exlt halo\" x=\"'+m[0].toFixed(1)+'\" y=\"'+(m[1]-9).toFixed(1)+'\">VMG centreline</text>';}\n  const isoOn=Ly.iso&&ISO&&ISO.key===isoKey()&&st.vis.includes(st.focus);")
rep("setTimeout(vmhDraw,0);","setTimeout(vmhDraw,0);setTimeout(()=>{const k=EXG&&EXG.key;exgDraw();if(EXG&&EXG.key!==k)draw();},0);")
rep("$('gSpd').style.display=st.lay.spd&&!vmhOn()?'':'none';","$('gSpd').style.display=st.lay.spd&&!vmhOn()&&!exgOn()?'':'none';")
rep("$('lyVmc').checked=!!st.lay.vmc;","$('lyVmc').checked=!!st.lay.vmc;$('lyExg').checked=!!st.lay.exg;$('lyCln').checked=!!st.lay.cln;")
rep("$('lyVmh').addEventListener('change',","$('lyExg').addEventListener('change',e=>{st.lay.exg=e.target.checked?1:0;renderAll();});\n$('lyCln').addEventListener('change',e=>{st.lay.cln=e.target.checked?1:0;renderAll();});\n$('lyVmh').addEventListener('change',")
rep("function vmRead(p){","function exRead(p){if(!exgOn()||!EXG)return'';const i=Math.round((p.lon-EXG.lon0)*60*CK/EXG.g),j=Math.round((p.lat-EXG.lat0)*60/EXG.g);if(i<0||j<0||i>=EXG.NX||j>=EXG.NY)return'';const v=EXG.val[j*EXG.NX+i];\n  const sv=EXG.secs[j*EXG.NX+i];return v!==v?'':'<br>Out to here and back: <b>'+(Math.abs(sv)<1?'no difference':(v>0?'saves ':'loses ')+Math.abs(v).toFixed(1)+'% ('+Math.round(Math.abs(sv))+' s) of the time on the centreline for the same stretch')+'</b>';}\nfunction vmRead(p){")
rep("+vmRead(p);}","+exRead(p)+vmRead(p);}")
rep("  if(Ly.wnd&&st.hrrr&&hrAt(MARKS.S,st.t)&&!vmhOn()&&","  if(Ly.wnd&&st.hrrr&&hrAt(MARKS.S,st.t)&&!exgOn()&&!vmhOn()&&")
rep("The tack heatmap colours every sailable point","The VMG centreline is the dashed line running back from the mark through the points where both tacks close on it equally fast: to one side port is the paying tack, to the other starboard. It moves with the wind and current as you change the time. The excursion gain map answers whether it pays to leave that line: it colours each point by the time a boat saves by sailing out to it on one tack and tacking back, divided by the time a boat on the line takes to cover the same stretch at its VMG, with no charge for the tack. In even conditions it is grey everywhere, so colour means a real difference in current or wind. The tack heatmap, shown when the gain map is off, colours every sailable point")
open(F,'w').write(body);print(len(body))
