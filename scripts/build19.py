"""Stage 19: a tacking rule by stochastic dynamic programming.  For the selected leg, work backward from the mark
over position x tack x shift state (how far the breeze has swung and which way it is going) to the choice, hold
or tack, with the least expected time to finish.  The boat knows the wind and current maps and the statistics
of the shifts, not the shifts to come.  Shown as a map layer and raced as an extra boat in the Monte Carlo panel."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
JS=r'''/* ---------- tacking rule by stochastic dynamic programming ---------- */
let POL=null,polT=null;
const polKey=()=>[st.focus,st.simLeg,st.t,st.hrrr,adjK(),st.windT,st.kn,st.useCur,st.usePolar,st.bs,st.nudge,st.tackLoss,st.oscA,st.oscP,FN,DEMC?1:0,st.wl].join('|');
function brzOff(ts){const k=st.seed+'|'+st.oscA+'|'+st.oscP;if(!BRZ||BRZ.k!==k){BRZ=mkBreeze(st.seed,st.oscA,st.oscP);BRZ.k=k;}const o=MCB||BRZ,x=Math.max(0,Math.min(o.n-1.001,ts/o.DT)),i=Math.floor(x),f=x-i;return o.dir[i]*(1-f)+o.dir[i+1]*f;}
function polChain(lag){
  /* shift states (7 sizes of swing x 3 trends) and the odds of moving between them in one decision step, counted from a long run of the page's own shift model */
  const DT=30,Pm=Math.max(120,st.oscP*60),w=6.2832*DT/Pm,rr=Math.exp(-DT/(Pm*1.5)),a1=2*rr*Math.cos(w),a2=-rr*rr,sx=Math.max(0.05,st.oscA)/1.645,se=sx*Math.sqrt((1+a2)*((1-a2)*(1-a2)-a1*a1)/(1-a2));
  let sd=987654321;const u=()=>{sd=(sd+0x6D2B79F5)>>>0;let t=sd;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;},g=()=>Math.sqrt(-2*Math.log(u()+1e-12))*Math.cos(6.2832*u());
  const M=160000,X=new Float32Array(M);let x1=0,x2=0;for(let i=-300;i<M;i++){const x=a1*x1+a2*x2+se*g();x2=x1;x1=x;if(i>=0)X[i]=x;}
  let sdl=0;for(let i=lag;i<M;i++)sdl+=(X[i]-X[i-lag])*(X[i]-X[i-lag]);sdl=Math.sqrt(sdl/(M-lag))||1e-6;
  const E=[-1.7,-1.0,-0.4,0.4,1.0,1.7].map(v=>v*sx),tb=x=>{let b=0;while(b<6&&x>E[b])b++;return b;},db=d=>d<-0.4*sdl?0:d>0.4*sdl?2:1,NS=21;
  const T=new Float64Array(NS*NS),cnt=new Float64Array(NS),sum=new Float64Array(7),n7=new Float64Array(7);
  for(let i=lag;i<M-lag;i++){const b=tb(X[i]),s=b*3+db(X[i]-X[i-lag]),s2=tb(X[i+lag])*3+db(X[i+lag]-X[i]);T[s*NS+s2]++;cnt[s]++;sum[b]+=X[i];n7[b]++;}
  for(let s=0;s<NS;s++)for(let q=0;q<NS;q++)T[s*NS+q]=cnt[s]?T[s*NS+q]/cnt[s]:(q===s?1:0);
  const tot=cnt.reduce((a,b)=>a+b,0);return{T,th:Array.from(sum,(v,i)=>n7[i]?v/n7[i]:0),pi:Array.from(cnt,c=>c/tot),E,tb,db,NS,lag};
}
function polStage(ML,N,src,qn,toff){
  const dst=N[qn].p,lim=N.slice(ML.i+1,ML.j+1).some(n=>n.dl)?9:15,L=legOf(src,dst),loss=st.tackLoss;
  const dt=L.d<3?30:L.d<7?60:120,cs=6.5*dt/3600/1.3,pad=Math.max(0.6,L.d*0.4),KX=60*CK,rA=Math.max(0.05,cs*0.8);
  const lat0=Math.min(src.lat,dst.lat)-pad/60,lon0=Math.min(src.lon,dst.lon)-pad/KX,NX=Math.ceil(((Math.max(src.lon,dst.lon)+pad/KX)-lon0)*KX/cs)+1,NY=Math.ceil(((Math.max(src.lat,dst.lat)+pad/60)-lat0)*60/cs)+1,nc=NX*NY;
  if(nc>60000)return{fail:1,msg:'This leg is too long for the rule to be worked out here.'};
  const CH=polChain(dt/30),NS=CH.NS,Tm=CH.T,BIG=1e6;
  const Test=L.d/5*3600;
  const ok=new Uint8Array(nc),zero=new Uint8Array(nc),dist=new Float32Array(nc),ARR=new Float32Array(nc*42).fill(-1),GX=new Float32Array(nc*42).fill(-1),GY=new Float32Array(nc*42).fill(-1);
  const cen=k=>({lat:lat0+(Math.floor(k/NX)+0.5)*cs/60,lon:lon0+(k%NX+0.5)*cs/KX});
  for(let k=0;k<nc;k++){const p=cen(k);dist[k]=legOf(p,dst).d;if(dist[k]<=rA){ok[k]=1;zero[k]=1;continue;}if(DEMC){const z=depthAt(p);ok[k]=z!==null&&z>=lim?1:0;}else ok[k]=1;}
  const land=(p,e,n)=>{const ql=p.lat+n*dt/3600/60,qo=p.lon+e*dt/3600/KX;if(wallHit(p.lat,p.lon,ql,qo))return null;
    if(DEMC){const z=depthAt({lat:ql,lon:qo}),zm=depthAt({lat:(p.lat+ql)/2,lon:(p.lon+qo)/2});if(z===null||z<lim||zm===null||zm<lim)return null;}
    const gx=(qo-lon0)*KX/cs,gy=(ql-lat0)*60/cs;if(gx<0||gy<0||gx>=NX||gy>=NY)return null;return[gx,gy];};
  const hit=(p,e,n)=>{const bx=e*dt/3600,by=n*dt/3600,ax=(dst.lon-p.lon)*KX,ay=(dst.lat-p.lat)*60,l2=bx*bx+by*by,f=l2?Math.max(0,Math.min(1,(ax*bx+ay*by)/l2)):0,dx=ax-f*bx,dy=ay-f*by;return dx*dx+dy*dy<=rA*rA?Math.max(1,f*dt):-1;};
  for(let k=0;k<nc;k++){if(!ok[k]||zero[k])continue;const p=cen(k),ti=st.t+(toff+Test*Math.max(0,Math.min(1,1-dist[k]/Math.max(L.d,0.01))))/1800,w0=windAt(p,ti),cu=curQ(p,ti),Lc=legOf(p,dst),ux=Math.sin(rad(Lc.t)),uy=Math.cos(rad(Lc.t));
    for(let b=0;b<7;b++){const w=waterWind({d:w0.d+CH.th[b],kn:w0.kn,gust:w0.gust},cu),kk=k*7+b;if(w.kn<=0.5)continue;
      const P=polarC(w.kn),rel=n360(w.d-Lc.t),twa=rel>180?360-rel:rel;
      const up=twa<90,ang=up?P.ba:P.ga,Ve=(up?P.bv:P.rv)/Math.abs(Math.cos(rad(ang))),lay=twa>=P.ba&&twa<=P.ga,lt=rel>180?0:1;
      const put=(ix,e,n,direct)=>{if(direct){const sog=Math.hypot(e,n);if(sog*dt/3600>=Lc.d-rA){ARR[ix]=Math.max(1,Lc.d/Math.max(sog,0.1)*3600);return;}}else{const ha=hit(p,e,n);if(ha>=0){ARR[ix]=ha;return;}}const q=land(p,e,n);if(q){GX[ix]=q[0];GY[ix]=q[1];}};
      for(let tc=0;tc<2;tc++){const he=w.d+(tc===0?ang:-ang),ix=(kk*2+tc)*3,hr=w.d+(tc===0?90:-90),Vx=polarV(P,90);put(ix+2,Vx*Math.sin(rad(hr))+cu[0],Vx*Math.cos(rad(hr))+cu[1],false);
        if(lay&&tc===lt){const V=polarV(P,twa),cp=cu[0]*uy-cu[1]*ux,h=Lc.t+deg(Math.asin(Math.max(-0.9,Math.min(0.9,-cp/V))));put(ix,V*Math.sin(rad(h))+cu[0],V*Math.cos(rad(h))+cu[1],true);put(ix+1,Ve*Math.sin(rad(he))+cu[0],Ve*Math.cos(rad(he))+cu[1],false);}
        else put(ix,Ve*Math.sin(rad(he))+cu[0],Ve*Math.cos(rad(he))+cu[1],false);}}}
  const V=new Float32Array(nc*2*NS),A=new Uint8Array(nc*2*NS),order=[];
  for(let k=0;k<nc;k++){const v0=zero[k]?0:ok[k]?dist[k]/6.5*3600:BIG;V.fill(v0,k*2*NS,(k+1)*2*NS);if(ok[k]&&!zero[k])order.push(k);}
  order.sort((a,b)=>dist[a]-dist[b]);
  const VH=new Float64Array(NS),Q=new Float64Array(6),QJ=new Uint8Array(6);
  const itp=(gx,gy,tc,out)=>{if(gx<0){out.fill(BIG);return;}const fx=gx-0.5,fy=gy-0.5,x0=Math.floor(fx),y0=Math.floor(fy),c00=y0*NX+x0;
    if(x0<0||y0<0||x0>=NX-1||y0>=NY-1||!ok[c00]||!ok[c00+1]||!ok[c00+NX]||!ok[c00+NX+1]){const cc=Math.min(NY-1,Math.floor(gy))*NX+Math.min(NX-1,Math.floor(gx));if(!ok[cc]){out.fill(BIG);return;}const o=(cc*2+tc)*NS;for(let s=0;s<NS;s++)out[s]=V[o+s];return;}
    const ax=fx-x0,ay=fy-y0,w00=(1-ax)*(1-ay),w10=ax*(1-ay),w01=(1-ax)*ay,w11=ax*ay,o00=(c00*2+tc)*NS,o10=((c00+1)*2+tc)*NS,o01=((c00+NX)*2+tc)*NS,o11=((c00+NX+1)*2+tc)*NS;
    for(let s=0;s<NS;s++)out[s]=w00*V[o00+s]+w10*V[o10+s]+w01*V[o01+s]+w11*V[o11+s];};
  const dot=(s,v)=>{let a=0;const o=s*NS;for(let q=0;q<NS;q++){const t=Tm[o+q];if(t)a+=t*v[q];}return a;};
  let sweeps=0;
  for(;sweeps<30;sweeps++){let mx=0;
    for(const k of order)for(let b=0;b<7;b++){const kk=k*7+b;Q.fill(BIG);
      for(let tc=0;tc<2;tc++)for(let j=0;j<3;j++){const ix=(kk*2+tc)*3+j,ar=ARR[ix];if(ar<0){if(GX[ix]<0)continue;itp(GX[ix],GY[ix],tc,VH);}
        for(let tr=0;tr<3;tr++){const v=ar>=0?ar:dt+dot(b*3+tr,VH);if(v<Q[tc*3+tr]){Q[tc*3+tr]=v;QJ[tc*3+tr]=j;}}}
      for(let tc=0;tc<2;tc++)for(let tr=0;tr<3;tr++){const s=b*3+tr,qh=Q[tc*3+tr],qt=loss+Q[(1-tc)*3+tr],ix=(k*2+tc)*NS+s,val=Math.min(BIG,qh,qt);if(val<BIG*0.5){const d=Math.abs(val-V[ix]);if(d>mx)mx=d;}V[ix]=val;A[ix]=(qt<qh?1:0)|(QJ[tc*3+tr]<<1)|(QJ[(1-tc)*3+tr]<<3);}}
    if(mx<1)break;}
  /* the tacking rule at each cell and tack, in a breeze that is neither swinging left nor right */
  const rule=(k,tc)=>{let n1=0;const a=[];for(let b=0;b<7;b++){const v=A[(k*2+tc)*NS+b*3+1]&1;a.push(v);n1+=v;}if(V[(k*2+tc)*NS+10]>=BIG*0.5)return{t:'x'};if(!n1)return{t:'hold'};if(n1===7)return{t:'now'};
    let pre=0;while(pre<7&&a[pre])pre++;let suf=0;while(suf<7&&a[6-suf])suf++;if(pre===n1)return{t:'left',v:CH.E[pre-1]};if(suf===n1)return{t:'right',v:CH.E[6-suf]};return{t:'mixed'};};
  const w00=windAt(src,st.t+toff/1800),r00=n360(w00.d-L.t),up00=(r00>180?360-r00:r00)<90,verb=up00?'tack':'gybe',nounT=up00?'tack':'gybe';const zones=[];{const bx=Math.sin(rad(L.t)),by=Math.cos(rad(L.t)),wz=Math.max(0.15,L.d*0.12),Z={};
    for(const k of order){const p=cen(k),ex=(p.lon-src.lon)*KX,ny=(p.lat-src.lat)*60,al=(ex*bx+ny*by)/L.d,xt=ex*by-ny*bx;if(al<0.05||al>0.95||Math.abs(xt)>L.d*0.5)continue;
      const zi=(al<0.5?0:1)*3+(xt<-wz?0:xt>wz?2:1);for(let tc=0;tc<2;tc++){const r=rule(k,tc);if(r.t==='x')continue;const z=Z[zi+'|'+tc]=Z[zi+'|'+tc]||{n:0,hold:0,now:0,left:[],right:[]};z.n++;if(r.t==='hold')z.hold++;else if(r.t==='now')z.now++;else if(r.t==='left')z.left.push(r.v);else if(r.t==='right')z.right.push(r.v);}}
    const txt=z=>{if(!z||!z.n)return'–';if(z.hold>z.n*0.6)return'hold this '+nounT;if(z.now>z.n*0.6)return verb+' straight away';const lf=z.left.length>=z.right.length,m=lf?z.left:z.right;if(!m.length)return z.hold>=z.now?'mostly hold':'mostly '+verb;
      m.sort((a,b)=>a-b);const v=m[Math.floor(m.length/2)],n=Math.round(Math.abs(v));return(lf?(v<-0.5?verb+' once the wind is '+n+'° left of forecast':verb+' unless the wind is more than '+n+'° right'):(v>0.5?verb+' once the wind is '+n+'° right of forecast':verb+' unless the wind is more than '+n+'° left'))+(z.hold>z.n*0.25?' (hold in '+Math.round(z.hold/z.n*100)+'% of this zone)':'');};
    ['First half','Second half'].forEach((an,ai)=>['left of the line','middle','right of the line'].forEach((xn,xi)=>zones.push({name:an+', '+xn,P:txt(Z[(ai*3+xi)+'|0']),S:txt(Z[(ai*3+xi)+'|1'])})));}
  const kS=Math.min(NY-1,Math.max(0,Math.floor((src.lat-lat0)*60/cs)))*NX+Math.min(NX-1,Math.max(0,Math.floor((src.lon-lon0)*KX/cs)));
  return{verb,NX,NY,lat0,lon0,cs,KX,dt,CH,NS,V,A,ok,zero,src,dst,L,sweeps,zones,rule,kS,BIG,name:(N[qn].k?MARKS[N[qn].k].short:'the next turning point'),E0:[V[(kS*2)*NS+10],V[(kS*2+1)*NS+10]]};
}
function polBuild(){
  const c=byId(st.focus),ML=st.simLeg==='all'?null:markLegs(c)[st.simLeg];
  if(!ML)return{fail:1,msg:'Pick a single leg under Leg to sail to work out its tacking rule.'};
  if(!st.usePolar)return{fail:1,msg:'The tacking rule needs the polars switched on.'};
  const N=nodes(c),T=[],lim=N.slice(ML.i+1,ML.j+1).some(n=>n.dl)?9:15;ISOW=wallsFor(N,ML.i,ML.j);CTXC.clear();
  for(let q=ML.i+1;q<=ML.j;q++){const n=N[q];if(q===ML.j||n.pass||(n.wp&&legOf(n.p,N[ML.i].p).d>0.5&&legOf(n.p,N[ML.j].p).d>0.5))T.push(q);}
  const stages=[];let src=N[ML.i].p,toff=0;
  let skipped=0;for(const q of T){if(N[q].wp){stages.push(null);skipped++;toff+=legOf(src,N[q].p).d/5*3600;src=N[q].p;continue;}   /* short stretches between turning points around land keep the simple rule */
    const sg=polStage(ML,N,src,q,toff);if(sg.fail)return sg;stages.push(sg);const e=Math.min(sg.E0[0],sg.E0[1]);toff+=e<sg.BIG*0.5?e:sg.L.d/4.5*3600;src=N[q].p;}
  if(!stages.some(x=>x))return{fail:1,msg:'This leg is all short stretches around land, which the rule does not cover.'};
  const tg=T.map(q=>({p:N[q].p,r:N[q].wp?(DEMC?0.03:0.12):0.04,wp:N[q].wp,lim}));tg.forEach((q,x)=>{q.prev=x?tg[x-1].p:N[ML.i].p;});
  return{stages,tg,walls:ISOW,total:toff,part:skipped>0,leg:ML.from+' → '+(ML.fin?'Finish':MARKS[ML.to]?MARKS[ML.to].short:ML.to)};
}
function polEnsure(){if(!POL||POL.key!==polKey()){const k=polKey();try{POL=polBuild();}catch(e){POL={fail:1,msg:'The rule could not be worked out ('+e.message+').'};}POL.key=k;}return POL;}
function polCell(o,p){if(!o)return-1;const x=Math.floor((p.lon-o.lon0)*o.KX/o.cs),y=Math.floor((p.lat-o.lat0)*60/o.cs);if(x<0||y<0||x>=o.NX||y>=o.NY)return-1;const k=y*o.NX+x;return o.ok[k]&&!o.zero[k]?k:-1;}
function polAct(p,tc,ts,sg){const o=POL&&POL.stages&&POL.stages[sg],k=polCell(o,p);if(k<0)return null;const th=brzOff(ts),s=o.CH.tb(th)*3+o.CH.db(th-brzOff(Math.max(0,ts-o.dt))),ix=(k*2+tc)*o.NS+s;if(o.V[ix]>=o.BIG*0.5)return null;const a=o.A[ix];return{sw:(a&1)===1,jh:(a>>1)&3,jt:(a>>3)&3};}
function polSim(s){if(!POL||POL.fail)return{fail:true,t:Infinity,pts:[],tacks:0,gybes:0};const o=POL.stages[0],th=brzOff(0),sx=o?o.CH.tb(th)*3+1:0,f=!o||o.V[(o.kS*2)*o.NS+sx]<=o.V[(o.kS*2+1)*o.NS+sx]?'P':'S';ISOW=POL.walls;return simTo(s,POL.tg,0.3,f,0,true);}
function polStageAt(p){if(!POL||POL.fail)return null;for(const o of POL.stages){if(!o)continue;const ex=(p.lon-o.src.lon)*o.KX,ny=(p.lat-o.src.lat)*60,al=(ex*Math.sin(rad(o.L.t))+ny*Math.cos(rad(o.L.t)))/Math.max(o.L.d,0.01);if(al<=1.02&&polCell(o,p)>=0)return o;}return null;}
function polPaint(){const P=POL,gp=$('gPol'),nt=$('polNote');if(!P||P.fail){gp.innerHTML='';$('polTab').innerHTML='';nt.textContent=P&&P.msg?P.msg:'';return;}
  let svgs='',tabs='';const ms=s=>Math.floor(s/60)+' min '+String(Math.round(s%60)).padStart(2,'0')+' s';
  const nst=P.stages.filter(x=>x).length;P.stages.forEach((o,si)=>{if(!o)return;const cv=document.createElement('canvas');cv.width=o.NX;cv.height=o.NY;const g=cv.getContext('2d'),img=g.createImageData(o.NX,o.NY),d=img.data,pi=o.CH.pi,bx=Math.sin(rad(o.L.t)),by=Math.cos(rad(o.L.t));
    for(let k=0;k<o.NX*o.NY;k++){const x=k%o.NX,yy=Math.floor(k/o.NX),q=((o.NY-1-yy)*o.NX+x)*4;if(!o.ok[k]||o.zero[k]||o.V[(k*2)*o.NS+10]>=o.BIG*0.5){d[q+3]=0;continue;}
      if(nst>1||P.part){const ex=(x+0.5)*o.cs-(o.src.lon-o.lon0)*o.KX,ny=(yy+0.5)*o.cs-(o.src.lat-o.lat0)*60,al=(ex*bx+ny*by)/Math.max(o.L.d,0.01);if(al>1.02||(si>0&&al<-0.02)){d[q+3]=0;continue;}}
      let hp=0,hs=0;for(let s=0;s<o.NS;s++){hp+=pi[s]*(1-(o.A[(k*2)*o.NS+s]&1));hs+=pi[s]*(1-(o.A[(k*2+1)*o.NS+s]&1));}d[q]=35+220*hp;d[q+1]=35+220*hs;d[q+2]=40;d[q+3]=255;}
    g.putImageData(img,0,0);const a=xy({lon:o.lon0,lat:o.lat0+o.NY*o.cs/60}),b=xy({lon:o.lon0+o.NX*o.cs/o.KX,lat:o.lat0});
    svgs+='<image preserveAspectRatio="none" opacity="0.8" x="'+a[0]+'" y="'+a[1]+'" width="'+(b[0]-a[0])+'" height="'+(b[1]-a[1])+'" href="'+cv.toDataURL('image/png')+'"></image>';
    const e=Math.min(o.E0[0],o.E0[1]);
    tabs+='<div class="tw" style="margin-top:8px"><table style="min-width:520px"><thead><tr><th>'+(nst>1||P.part?'Stretch to '+o.name:'Where on the leg')+' · '+(e<o.BIG*0.5?ms(e)+' expected':'no clear way through')+'</th><th>On port</th><th>On starboard</th></tr></thead><tbody>'+o.zones.map(z=>'<tr><td>'+z.name+'</td><td>'+z.P+'</td><td>'+z.S+'</td></tr>').join('')+'</tbody></table></div>';});
  gp.innerHTML=svgs;$('polTab').innerHTML=tabs;const o0=P.stages.find(x=>x);
  nt.textContent=P.leg+': expected time following the rule '+ms(P.total)+', opening on '+(o0.E0[0]<=o0.E0[1]?'port':'starboard')+'. Shifts of ±'+st.oscA+'° about every '+st.oscP+' minutes, '+st.tackLoss+' s per tack or gybe, a decision every '+o0.dt+' s.'+(nst>1?' A leg with buoys to pass is worked out one stretch at a time, each to the next buoy.':'')+(P.part?' The short stretches between turning points around land are not covered by the rule; there the time is a rough estimate and the Monte Carlo boat falls back to tacking on big headers.':'')+' "Left" and "right" are which way the wind has swung from the forecast direction. The table describes a breeze that is steady at that moment; the rule also acts earlier when the wind is still swinging the wrong way and later when it is coming back, which the map colours and the Monte Carlo boat include.';}
function polDraw(){const on=st.map==='pol';$('gPol').style.display=on?'':'none';$('polLegend').hidden=!on;if(!on)return;
  if(playT){$('polNote').textContent='Paused while time is playing.';return;}if(POL&&POL.key===polKey()){polPaint();return;}
  $('polNote').textContent='Working out the rule…';clearTimeout(polT);polT=setTimeout(()=>{polEnsure();polPaint();},80);}
function polRead(p){if(st.map!=='pol'||!POL||POL.fail||POL.key!==polKey())return'';const o=polStageAt(p);if(!o)return'';const k=polCell(o,p),ms=s=>Math.floor(s/60)+':'+String(Math.round(s%60)).padStart(2,'0');
  const tx=tc=>{const r=o.rule(k,tc),v=o.V[(k*2+tc)*o.NS+10];return(r.t==='hold'?'hold':r.t==='now'?'<b>'+o.verb+' now</b>':r.t==='left'?(r.v<-0.5?o.verb+' once the wind is '+Math.round(-r.v)+'° left':o.verb+' unless the wind is more than '+Math.round(r.v)+'° right'):r.t==='right'?(r.v>0.5?o.verb+' once the wind is '+Math.round(r.v)+'° right':o.verb+' unless the wind is more than '+Math.round(-r.v)+'° left'):r.t==='mixed'?'depends on the swing':'no way through')+(v<o.BIG*0.5?' · '+ms(v)+' to '+o.name:'');};
  return'<br>Rule on port: '+tx(0)+'<br>Rule on starboard: '+tx(1);}
'''
rep("/* ---------- Monte Carlo races ---------- */",JS+"/* ---------- Monte Carlo races ---------- */")
# the simulator can follow the rule while it is heading for the rule's mark
rep("function simTo(s0,tg,margin,first,hold=0){","function simTo(s0,tg,margin,first,hold=0,pol=false){")
rep("      if(twa>=P.ba&&twa<=P.ga){ // the mark can be laid: steer to hold the line in the current","""      let PD=false;
      if(pol&&POL&&POL.stages&&k<POL.stages.length){const pa=polAct(p,tack==='P'?0:1,t,k);if(pa){PD=true;const up2=twa<90;let j=pa.jh;
          if(pa.sw&&since>=30){tack=tack==='P'?'S':'P';since=0;t+=st.tackLoss;if(up2)tacks++;else gybes++;pts.push([p.lat,p.lon,tack,1,t]);j=pa.jt;}
          const sg=tack==='P'?1:-1,ang=up2?P.ba:P.ga,layT=twa>=P.ba&&twa<=P.ga&&(rel>180?'P':'S')===tack;
          if(j===2){h=w.d+sg*90;V=polarV(P,90);mode=up2?'u':'d';}
          else if(j===0&&layT){V=polarV(P,twa);const cp=c[0]*uy-c[1]*ux;h=L.t+deg(Math.asin(Math.max(-0.9,Math.min(0.9,-cp/V))));}
          else{h=w.d+sg*ang;V=(up2?P.bv:P.rv)/Math.abs(Math.cos(rad(ang)));mode=up2?'u':'d';}}}
      if(PD){}else if(twa>=P.ba&&twa<=P.ga){ // the mark can be laid: steer to hold the line in the current""")
rep("if(DEMC){const z=depthAt(mv(p,ve,vn,dt/3600));if(z!==null&&z<LIM){   // never step into water under the limit","if(DEMC){const q9=mv(p,ve,vn,dt/3600),z=depthAt(q9);if((z!==null&&z<LIM)||(pol&&wallHit(p.lat,p.lon,q9.lat,q9.lon))){   // never step into water under the limit")
# race it in the Monte Carlo panel
rep("for(const h of [120,300,600])MCV.push({f,h,m:0.3});}","for(const h of [120,300,600])MCV.push({f,h,m:0.3});}MCV.push({f:'P',h:0,m:0.3,pol:1});")
rep("const mcName=v=>(v.f==='P'?'Port':'Starboard')","const mcName=v=>v.pol?'Tacking rule from the map (dynamic programming)':(v.f==='P'?'Port':'Starboard')")
rep("const q=simTo(s,tg,v.m,v.f,v.h);if(!q.fail&&q.t<bp)bp=q.t;","const q=v.pol?polSim(s):simTo(s,tg,v.m,v.f,v.h);if(!q.fail&&q.t<bp)bp=q.t;")
rep("const r=simTo(s,tg,v.m,v.f,v.h);if(r.fail)return Infinity;","const r=v.pol?polSim(s):simTo(s,tg,v.m,v.f,v.h);if(r.fail)return Infinity;")
rep("MC.wins.filter(w=>MCV[w.v].f==='P')","MC.wins.filter(w=>w.pts[0][2]==='P')")
rep("  if(MC.kind==='winds'){for(const dd of [-20,-15,-10,-5,0,5,10,15,20])","  if(MC.kind!=='winds')polEnsure();\n  if(MC.kind==='winds'){for(const dd of [-20,-15,-10,-5,0,5,10,15,20])")
# map layer
rep("'shear','veer','exg','vmh','none'].includes(st.map)","'shear','veer','exg','vmh','pol','none'].includes(st.map)")
rep('<button type="button" data-m="vmh">Tack heatmap</button>','<button type="button" data-m="vmh">Tack heatmap</button>\n            <button type="button" data-m="pol">Tack rule</button>')
rep('<g id="gVmh"><image id="vmhImg" preserveAspectRatio="none" opacity="0.78"></image></g>','<g id="gVmh"><image id="vmhImg" preserveAspectRatio="none" opacity="0.78"></image></g><g id="gPol"></g>')
rep('      <div class="vmleg" id="fdLegend" hidden>','''      <div class="vmleg" id="polLegend" hidden>
        <div class="vmtx">
          <div class="eyebrow">Tack rule · the choice with the least expected time to finish, not knowing the shifts to come</div>
          <ul>
            <li><b class="sw2" style="background:rgb(255,35,40)"></b><b>Red</b>: stay on port here in nearly any shift; on starboard, tack.</li>
            <li><b class="sw2" style="background:rgb(35,255,40)"></b><b>Green</b>: stay on starboard here; on port, tack.</li>
            <li><b class="sw2" style="background:rgb(150,150,40)"></b><b>Olive</b>: either tack is fine; tack on the headers. The paler it is, the bigger the header you should wait for.</li>
            <li><b class="sw2" style="background:rgb(35,35,40)"></b><b>Dark</b>: no way through on either tack without going back.</li>
          </ul>
          <div id="polTab" style="margin-top:8px"></div>
          <p class="note" style="margin-top:6px" id="polNote"></p>
        </div>
      </div>
      <div class="vmleg" id="fdLegend" hidden>''')
rep("setTimeout(fdDraw,0);$('readout').hidden=false;","setTimeout(fdDraw,0);setTimeout(polDraw,0);$('readout').hidden=false;")
rep("+exRead(p)+vmRead(p)","+exRead(p)+vmRead(p)+polRead(p)",0)
open(F,'w').write(body);print(len(body))
