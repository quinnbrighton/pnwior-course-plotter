"""Seventh build stage: HRRR wind field and the simulated sailing track."""
import os,json
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html';P=R+'/data/processed'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
def splice(a,b,new):
    global body
    i=body.index(a); j=body.index(b,i); body=body[:i]+new+body[j:]
HR=json.load(open(P+'/hrrr.json'))
rep("const POLAR=","const HR="+json.dumps(HR,separators=(',',':'))+";\nconst POLAR=")
rep('.fld{stroke','''.wnd{stroke:var(--accent);fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;opacity:.9}
.wndt{fill:var(--accent);font-size:10.5px;font-weight:600;text-anchor:middle;font-variant-numeric:tabular-nums}
.trkh{stroke:var(--panel);stroke-width:5.5;fill:none;stroke-linecap:round;stroke-linejoin:round;opacity:.9}
.trkP{stroke:var(--port);stroke-width:2.6;fill:none;stroke-linecap:round;stroke-linejoin:round}
.trkS{stroke:var(--stbd);stroke-width:2.6;fill:none;stroke-linecap:round;stroke-linejoin:round}
.trkd{fill:var(--panel);stroke:var(--ink);stroke-width:1.3}
#simOut table{min-width:560px}
.fld{stroke''')
# ---- controls
rep('''      <section class="panel" aria-label="Conditions">''','''      <section class="panel" aria-label="Breeze and suggested track">
        <h2>Breeze and suggested track</h2>
        <div class="checks">
          <label><input type="checkbox" id="useHrrr">HRRR wind field</label>
          <label><input type="checkbox" id="lyTrk">Suggested track</label>
          <label><input type="checkbox" id="lyWnd">Wind arrows</label>
        </div>
        <div class="pair">
          <label for="oscA">Shifts, ± degrees<input class="num" type="number" id="oscA" min="0" max="25" step="1"></label>
          <label for="oscP">Shift period, min<input class="num" type="number" id="oscP" min="2" max="30" step="1"></label>
          <label for="tackLoss">Tack or gybe loss, s<input class="num" type="number" id="tackLoss" min="0" max="60" step="1"></label>
          <label style="justify-content:flex-end"><button type="button" id="reseed">New breeze</button></label>
        </div>
        <p class="note" id="hrNote"></p>
        <p class="note">The suggested track sails the focused course with the polar, the current field and a breeze that swings back and forth around the forecast. Red is port tack, green is starboard. It tacks or gybes when the other board makes clearly better speed toward the mark, and turns back before water under 15 ft. For each leg it also tries holding the opening board for one to twelve minutes on either tack and keeps the fastest result, so a short detour for current relief or more wind shows up when it pays. Each New breeze is a different sequence of shifts, so read the track as one plausible race, not a prescription.</p>
      </section>

      <section class="panel" aria-label="Conditions">''')
rep('<p class="note" id="legNote"></p>','<p class="note" id="legNote"></p>\n    <div id="simOut"></div>')
rep("lay:{depth:1,snd:1,aids:1,haz:1,tss:1,cur:1,stn:1,spd:1,frt:1},nudge:true,fthr:0.3};","lay:{depth:1,snd:1,aids:1,haz:1,tss:1,cur:1,stn:1,spd:1,frt:1,trk:1,wnd:1},nudge:true,fthr:0.3,hrrr:true,oscA:6,oscP:8,tackLoss:6,seed:1};")
rep("if(st.lay.stn===undefined)st.lay.stn=1;","if(st.lay.stn===undefined)st.lay.stn=1;\nif(st.lay.trk===undefined)st.lay.trk=1;if(st.lay.wnd===undefined)st.lay.wnd=1;")
rep("if(st.day0!==DAY0){st.day0=DAY0;","if(st.day0!==DAY0){st.hrrr=true;st.day0=DAY0;")
# ---- wind model
rep("function pos(id){\n  if(id==='A')return dest(MARKS.S,st.windT,st.wl);\n  if(id==='Z')return dest(MARKS.S,st.windT+180,st.wl);\n  if(id==='Q')return dest(MARKS.S,st.windT,2.0);",r'''const TEMPD={};
function hrAt(p,ti){ // HRRR wind at a place and time, or null outside its hours
  const T=HR.ti;if(!T||T.length<2||ti<T[0]||ti>T[T.length-1])return null;let i=0;while(i<T.length-2&&ti>T[i+1])i++;
  let f=(ti-T[i])/(T[i+1]-T[i]);if(T[i+1]-T[i]>2){if(ti===T[i])f=0;else if(ti===T[i+1])f=1;else return null;}
  const gx=Math.max(0,Math.min(HR.nx-1.001,(p.lon-HR.lon0)/HR.dlon)),gy=Math.max(0,Math.min(HR.ny-1.001,(p.lat-HR.lat0)/HR.dlat)),x0=Math.floor(gx),y0=Math.floor(gy),fx=gx-x0,fy=gy-y0,k=y0*HR.nx+x0;
  const bil=A=>(A[k]*(1-fx)+A[k+1]*fx)*(1-fy)+(A[k+HR.nx]*(1-fx)+A[k+HR.nx+1]*fx)*fy,mix=A=>(bil(A[i])*(1-f)+bil(A[i+1])*f)/10;
  const u=mix(HR.u),v=mix(HR.v),g=mix(HR.g),kn=Math.hypot(u,v);return{d:n360(deg(Math.atan2(-u,-v))),kn,gust:Math.max(g,kn),hr:1};}
function windAt(p,ti){const h=st.hrrr?hrAt(p,ti):null;return h||{d:st.windT,kn:st.kn,gust:st.gust};}
function pos(id){
  if(id==='A'||id==='Z'||id==='Q'){ // temporary marks: set from the wind, pulled in until they sit in 20 ft or more
    const w0=windAt(MARKS.S,st.t).d,b=id==='Z'?w0+180:w0;let d=id==='Q'?2.0:st.wl,q=dest(MARKS.S,b,d);
    if(DEMC)while(d>0.25){const z=depthAt(q),m=minDepth(MARKS.S,q);if((z===null||z>=20)&&(m===null||m>=15))break;d-=0.05;q=dest(MARKS.S,b,d);}
    TEMPD[id]=d;return q;}''')
splice("function sailWater(dist,brgT){","function solveLeg(a,b,t0){",r'''function polarV(P,twa){let V=P.pts[P.pts.length-1][1];if(twa<=P.pts[0][0])return P.pts[0][1];
  for(let i=1;i<P.pts.length;i++)if(twa<=P.pts[i][0]){const a=P.pts[i-1],b=P.pts[i],f=(twa-a[0])/(b[0]-a[0]);V=a[1]*(1-f)+b[1]*f;break;}return V;}
function sailWater(dist,brgT,w){ // time in hours to cover a through-the-water displacement in wind w
  const rel=n360(w.d-brgT),twa=rel>180?360-rel:rel,cw=rel>180; // cw: course lies clockwise of the wind, port tack favoured
  if(!st.usePolar||w.kn<=0)return{T:dist/st.bs,mode:'direct',hdg:brgT,bsp:st.bs,twa};
  const P=polar(w.kn);
  if(twa<P.ba||twa>P.ga){
    const up=twa<P.ba,ang=up?P.ba:P.ga,vmg=up?P.bv:P.rv,V=vmg/Math.abs(Math.cos(rad(ang)));
    const T=dist*Math.abs(Math.cos(rad(twa)))/vmg,fl=Math.min(1,(1+dist*Math.sin(rad(twa))/(V*Math.sin(rad(ang))*T))/2);
    return{T,mode:up?'beat':'run',bsp:V,twa:ang,hP:n360(w.d+ang),hS:n360(w.d-ang),fP:cw?fl:1-fl};
  }
  const V=polarV(P,twa);return{T:dist/V,mode:'direct',hdg:brgT,bsp:V,twa};
}
''')
splice("function solveLeg(a,b,t0){","function nodes(c){",r'''function solveLeg(a,b,t0){
  const L=legOf(a,b),ns=Math.max(5,Math.min(40,Math.ceil(L.d/0.2))),S=Array.from({length:ns},(_,j)=>(j+0.5)/ns).map(f=>({f,lat:a.lat+(b.lat-a.lat)*f,lon:a.lon+(b.lon-a.lon)*f}));
  const DE=L.d*Math.sin(rad(L.t)),DN=L.d*Math.cos(rad(L.t)),mid={lat:(a.lat+b.lat)/2,lon:(a.lon+b.lon)/2};
  let w=windAt(mid,t0),r=sailWater(L.d,L.t,w),c=[0,0];
  for(let i=0;i<10;i++){
    c=[0,0];S.forEach(p=>{const q=curAt(p,t0+r.T*2*p.f);c[0]+=q[0]/ns;c[1]+=q[1]/ns;});
    w=windAt(mid,t0+r.T);
    const WE=DE-c[0]*r.T,WN=DN-c[1]*r.T,wd=Math.hypot(WE,WN);
    const n=sailWater(Math.max(wd,1e-4),n360(deg(Math.atan2(WE,WN))),w);
    n.T=Math.min(n.T,48);const done=Math.abs(n.T-r.T)<1e-4;r=n;if(done)break;
  }
  return{d:L.d,t:L.t,T:r.T,sog:L.d/r.T,r,w,cs:Math.hypot(c[0],c[1]),cd:n360(deg(Math.atan2(c[0],c[1])))};
}
''')
rep("const rel=n360(st.windT-L.t),twa=rel>180?360-rel:rel;\n    out.push({from:a.k||'wp'","const rel=n360(L.w.d-L.t),twa=rel>180?360-rel:rel;\n    out.push({w:L.w,from:a.k||'wp'")
# ---- simulator
rep("const total=c=>{",r'''/* ---------- simulated track ---------- */
const CTXC=new Map();
function curQ(p,ti){if(!st.useCur||ti<0||ti>NT-1)return[0,0];const e=nearEl(p,0.3);if(e<0)return[0,0];const k=Math.round(ti*10);let c=CTXC.get(k);if(!c){c=fieldCtx(k/10);CTXC.set(k,c);}return uvAt(p,e,c);}
function breeze(p,ts){ // forecast wind plus the back-and-forth shifts, ts seconds after the start
  const w=windAt(p,st.t+ts/1800),P=Math.max(120,st.oscP*60),s=st.seed;
  return{d:w.d+st.oscA*(0.75*Math.sin(2*Math.PI*ts/P+s*1.7)+0.25*Math.sin(2*Math.PI*ts/(P*0.37)+s*4.1)),kn:Math.max(0,w.kn*(1+0.07*Math.sin(2*Math.PI*ts/(P*1.31)+s*2.3)))};}
function simTo(s0,tg,margin,first,hold=0){ // hold: seconds to stay on the first board before the tacking rule applies
  const DT=10,pts=[];let p={lat:s0.p.lat,lon:s0.p.lon},t=s0.t,tack=first,since=999,k=0,d=0,tacks=0,gybes=0,up=0,dn=0,steps=0,fail=false,last=null;
  const mv=(q,ve,vn,h)=>({lat:q.lat+vn*h/60,lon:q.lon+ve*h/(60*Math.cos(rad(q.lat)))});
  while(k<tg.length){
    if(++steps>4000){fail=true;break;}
    const T=tg[k],L=legOf(p,T.p),LIM=T.lim||15;
    if(L.d<T.r||(T.wp&&k<tg.length-1&&L.d<0.8&&steps%4===0&&DEMC&&minDepth(p,tg[k+1].p)>=LIM)){k++;continue;} // a waypoint is done once the next target is in clear sight
    const w=breeze(p,t),c=curQ(p,st.t+t/1800),ux=Math.sin(rad(L.t)),uy=Math.cos(rad(L.t));
    let h,V,mode='r';
    if(!st.usePolar||w.kn<=0.5){V=st.bs;const cp=c[0]*uy-c[1]*ux;h=L.t+deg(Math.asin(Math.max(-0.9,Math.min(0.9,-cp/V))));}
    else{
      const P=polar(w.kn),rel=n360(w.d-L.t),twa=rel>180?360-rel:rel;
      if(twa>=P.ba&&twa<=P.ga){ // the mark can be laid: steer to hold the line in the current
        V=polarV(P,twa);const cp=c[0]*uy-c[1]*ux;h=L.t+deg(Math.asin(Math.max(-0.9,Math.min(0.9,-cp/V))));
        const r2=n360(w.d-h),a2=r2>180?360-r2:r2;if(a2<P.ba)h=r2>180?w.d+P.ba:w.d-P.ba;else if(a2>P.ga)h=r2>180?w.d+P.ga:w.d-P.ga;
        const nt=n360(w.d-h)>180?'P':'S';if(nt!==tack&&steps>1){t+=st.tackLoss/2;since=0;if(twa<90)tacks++;else gybes++;pts.push([p.lat,p.lon,nt,1]);}tack=nt;   // turning onto the laying board still costs a tack
      }else{
        const isUp=twa<P.ba,ang=isUp?P.ba:P.ga;V=(isUp?P.bv:P.rv)/Math.abs(Math.cos(rad(ang)));mode=isUp?'u':'d';
        const hd={P:w.d+ang,S:w.d-ang},vmc=q=>(V*Math.sin(rad(hd[q]))+c[0])*ux+(V*Math.cos(rad(hd[q]))+c[1])*uy,o=tack==='P'?'S':'P';
        let sw=since>=45&&(t-s0.t)>=hold&&vmc(o)>vmc(tack)*(1+margin)+0.05;
        if(!sw&&since>=20&&DEMC){const a=rad(hd[tack]),q=mv(p,V*Math.sin(a)+c[0],V*Math.cos(a)+c[1],45/3600),dd=depthAt(q);
          if(dd!==null&&dd<LIM){const b=rad(hd[o]),q2=mv(p,V*Math.sin(b)+c[0],V*Math.cos(b)+c[1],45/3600),d2=depthAt(q2);if(d2===null||d2>dd)sw=true;}}
        if(sw){tack=o;since=0;t+=st.tackLoss/2;if(isUp)tacks++;else gybes++;pts.push([p.lat,p.lon,tack,1]);}
        h=hd[tack];
      }
    }
    if(DEMC){ // shoal guard: if this heading runs into water under 15 ft within a minute, take the best clear heading instead
      const clear=hh=>{const a=rad(hh),e=V*Math.sin(a)+c[0],n=V*Math.cos(a)+c[1];for(const s of [20,40,60]){const z=depthAt(mv(p,e,n,s/3600));if(z!==null&&z<LIM)return false;}return true;};
      if(!clear(h)){let bh=null,bv=-1e9;const P2=st.usePolar&&w.kn>0.5?polar(w.kn):null;
        for(let a=0;a<360;a+=10){const r3=n360(w.d-a),t3=r3>180?360-r3:r3;if(P2&&t3<P2.ba)continue;const V3=P2?polarV(P2,Math.min(t3,P2.ga)):st.bs,e=V3*Math.sin(rad(a))+c[0],n=V3*Math.cos(rad(a))+c[1];
          let ok=true;for(const s of [20,40,60]){const z=depthAt(mv(p,e,n,s/3600));if(z!==null&&z<LIM){ok=false;break;}}if(!ok)continue;const vm=e*ux+n*uy;if(vm>bv){bv=vm;bh=a;V=V3;}}
        if(bh!==null){h=bh;const nt=n360(w.d-h)>180?'P':'S';if(nt!==tack&&mode!=='r'){tack=nt;since=0;}else tack=nt;}}}
    const ve=V*Math.sin(rad(h))+c[0],vn=V*Math.cos(rad(h))+c[1],sog=Math.hypot(ve,vn);let dt=DT;
    if(sog*DT/3600>=L.d&&mode==='r')dt=Math.max(1,L.d/Math.max(sog,0.1)*3600);
    if(DEMC){const z=depthAt(mv(p,ve,vn,dt/3600));if(z!==null&&z<LIM){   // never step into water under the limit
      if(mode!=='r'){tack=tack==='P'?'S':'P';since=0;t+=DT;if(mode==='u')tacks++;else gybes++;pts.push([p.lat,p.lon,tack,1]);continue;}
      let fx=null;for(const da of [15,-15,30,-30,50,-50,75,-75,110,-110]){const a=rad(h+da),e2=V*Math.sin(a)+c[0],n2=V*Math.cos(a)+c[1],z2=depthAt(mv(p,e2,n2,dt/3600));if(z2===null||z2>=LIM){fx=[e2,n2];break;}}
      if(!fx){t+=DT;continue;}p=mv(p,fx[0],fx[1],dt/3600);t+=dt;since+=dt;d+=Math.hypot(fx[0],fx[1])*dt/3600;if(steps%6===0)pts.push([p.lat,p.lon,tack,0]);continue;}}
    if(!last||last!==tack+mode){pts.push([p.lat,p.lon,tack,0]);last=tack+mode;}
    p=mv(p,ve,vn,dt/3600);t+=dt;since+=dt;d+=sog*dt/3600;if(mode==='u')up+=dt;else if(mode==='d')dn+=dt;
    if(steps%6===0)pts.push([p.lat,p.lon,tack,0]);
  }
  pts.push([p.lat,p.lon,tack,0]);
  return{p,t,tack,pts,d,tacks,gybes,up,dn,fail};
}
function simulate(c){
  const N=nodes(c),out={id:c.id,legs:[],pts:[],fail:false};CTXC.clear();let s={p:N[0].p,t:0},i=0;
  while(i<N.length-1){
    let j=i+1;while(j<N.length-1&&N[j].wp)j++;
    const tg=N.slice(i+1,j+1).map(n=>({p:n.p,r:n.wp?(DEMC?0.03:0.12):0.04,wp:n.wp}));tg.forEach((q,x)=>{q.prev=x?tg[x-1].p:s.p;});
    {const lm=N.slice(i+1,j+1).some(n=>n.dl)?9:15;tg.forEach(q=>{q.lim=lm;});}   // a leg the router could only thread at a lower depth keeps that lower limit
    let best=null;const tryV=(m,f,hd)=>{const r=simTo(s,tg,m,f,hd);r.first=f;r.hold=hd;if(!best||(!r.fail&&(best.fail||r.t<best.t-1)))best=r;};
    for(const m of [0.06,0.15,0.3])for(const f of ['P','S'])tryV(m,f,0);
    for(const hd of [60,120,180,240,360,480,720])for(const f of ['P','S'])tryV(0.3,f,hd);   // also try holding the opening board, which is how a detour for current relief or pressure gets found
    out.legs.push({from:N[i].k,to:N[j].k,fin:j===N.length-1,T:(best.t-s.t)/3600,d:best.d,rh:legOf(s.p,N[j].p).d,tacks:best.tacks,gybes:best.gybes,up:best.up,dn:best.dn,first:best.first,hold:best.hold,eta:st.t+best.t/1800,fail:best.fail});
    if(best.fail)out.fail=true;out.pts.push(...best.pts);s={p:best.p,t:best.t};i=j;
  }
  return out;
}
let SIM=null,simT=null;
function schedSim(){clearTimeout(simT);if(playT||!st.lay.trk){SIM=null;renderSim();return;}
  simT=setTimeout(()=>{try{SIM=simulate(byId(st.focus));}catch(e){SIM=null;}draw();renderSim();},140);}
function renderSim(){
  const o=$('simOut');if(!st.lay.trk){o.innerHTML='';return;}
  if(!SIM||SIM.id!==st.focus){o.innerHTML='<p class="note">'+(playT?'The suggested track is paused while time is playing.':'Working out the suggested track…')+'</p>';return;}
  const tt=SIM.legs.reduce((a,l)=>a+l.T,0),sd=SIM.legs.reduce((a,l)=>a+l.d,0);
  o.innerHTML='<div class="eyebrow" style="margin-top:14px">Suggested track in a shifting breeze</div><div class="tw"><table><thead><tr><th>Leg</th><th>Point of sail</th><th>Tacks</th><th>Gybes</th><th>Sailed nm</th><th>Straight nm</th><th>Time</th><th>ETA</th></tr></thead><tbody>'+
    SIM.legs.map(l=>{const tot=l.T*3600,pt=l.up>tot*0.5?'beat':l.dn>tot*0.5?'run':l.up>tot*0.15?'reach and beat':l.dn>tot*0.15?'reach and run':'reach';
      return'<tr><td>'+l.from+' → '+(l.fin?'F':l.to)+'</td><td>'+pt+(l.hold&&(l.up>tot*0.15||l.dn>tot*0.15)?' · '+(l.first==='P'?'port':'starboard')+' first, held '+Math.round(l.hold/60)+' min':'')+(l.fail?' <span class="tag W">did not finish</span>':'')+'</td><td>'+l.tacks+'</td><td>'+l.gybes+'</td><td>'+l.d.toFixed(1)+'</td><td>'+l.rh.toFixed(1)+'</td><td>'+hm(l.T)+'</td><td>'+tLabel(l.eta).slice(-5)+'</td></tr>';}).join('')+
    '</tbody><tfoot><tr><td colspan="4">Total</td><td>'+sd.toFixed(1)+'</td><td></td><td>'+hm(tt)+'</td><td></td></tr></tfoot></table></div>'+
    '<p class="note">Shifts of ±'+st.oscA+'° about every '+st.oscP+' minutes around the '+(st.hrrr&&hrAt(MARKS.S,st.t)?'HRRR':'set')+' wind, '+st.tackLoss+' s lost per tack or gybe. The leg sheet above is the steady-wind estimate on the straight legs; this is one simulated race through the shifts'+(SIM.fail?'. A leg did not finish in the simulation, usually because the wind is too light or the mark sits in water the track will not enter.':'.')+'</p>';
}
const total=c=>{''')
# ---- draw: wind arrows and track
rep("  // marks\n",r'''  if(Ly.wnd&&st.hrrr&&hrAt(MARKS.S,st.t)){const stp=96;
    for(let gy=stp/2;gy<h;gy+=stp)for(let gx=stp/2;gx<w;gx+=stp){const q={lat:LAT0-(cy+(gy-h/2)/k)/60,lon:LON0+(cx+(gx-w/2)/k)/(60*CK)},W=hrAt(q,st.t);if(!W)continue;const dd=depthAt(q);if(dd!==null&&dd<0)continue;
      s+='<g transform="translate('+gx+' '+gy+') rotate('+(W.d+180).toFixed(0)+')"><path class="wnd" d="M0 11V-9M-4.5 -3L0 -11L4.5 -3"/></g><text class="wndt halo" x="'+gx+'" y="'+(gy+24)+'">'+Math.round(W.kn)+'</text>';}}
  if(Ly.trk&&SIM&&SIM.id===st.focus&&st.vis.includes(st.focus)){const D={P:'',S:''};let hl='',dots='',pr=null,prT=null;
    SIM.pts.forEach(q=>{const a=px({lat:q[0],lon:q[1]}),x=a[0].toFixed(1),y=a[1].toFixed(1);hl+=(pr?'L':'M')+x+' '+y;
      if(pr&&prT===q[2])D[q[2]]+='L'+x+' '+y;else D[q[2]]+=(pr?'M'+pr[0].toFixed(1)+' '+pr[1].toFixed(1)+'L':'M')+x+' '+y;
      if(q[3])dots+='<circle class="trkd" cx="'+x+'" cy="'+y+'" r="2.6"/>';pr=a;prT=q[2];});
    s+='<path class="trkh" d="'+hl+'"/><path class="trkP" d="'+D.P+'"/><path class="trkS" d="'+D.S+'"/>'+dots;}
  // marks
''')
# ---- wind readouts and listeners
rep("  $('kflag').hidden=!(st.kn>15||st.gust>20);\n  $('rose').innerHTML=arrow(st.windT,34,'var(--accent)')+'<span><b>'+b3(m)+'°M</b><br>'+st.kn+' kn'+(st.gust>st.kn?' G'+st.gust:'')+'</span>';",r'''  const W0=windAt(MARKS.S,st.t),wm=Math.round(n360(W0.d-st.varE))%360,wk=Math.round(W0.kn),wg=Math.round(W0.gust);
  $('kflag').hidden=!(W0.kn>15||W0.gust>20);
  $('rose').innerHTML=arrow(W0.d,34,'var(--accent)')+'<span><b>'+b3(wm)+'°M</b><br>'+wk+' kn'+(wg>wk?' G'+wg:'')+(W0.hr?'<br><small style="color:var(--muted)">HRRR at start</small>':'')+'</span>';
  $('useHrrr').checked=!!st.hrrr;$('lyTrk').checked=!!st.lay.trk;$('lyWnd').checked=!!st.lay.wnd;$('oscA').value=st.oscA;$('oscP').value=st.oscP;$('tackLoss').value=st.tackLoss;
  $('hrNote').textContent=!HR.ti||!HR.ti.length?'No HRRR forecast is loaded, so the wind is the single value set below.':st.hrrr?(W0.hr?'Wind comes from the HRRR 3 km forecast (run '+HR.run+'), which varies across the Sound and through the day. It covers '+tLabel(HR.ti[0])+' to '+tLabel(HR.ti[HR.ti.length-1])+'.':'The HRRR forecast does not reach '+tLabel(st.t)+' (it covers '+tLabel(HR.ti[0])+' to '+tLabel(HR.ti[HR.ti.length-1])+'), so the wind is the single value set below.'):'HRRR is off, so the wind is the single value set below. Changing the wind by hand switches it off.';''')
rep("function renderAll(){renderList();renderWind();renderLegs();draw();save();}","function renderAll(){renderList();renderWind();renderLegs();draw();save();schedSim();}")
rep("demColor();renderLegs();};im.src=DEM.png;","demColor();renderLegs();schedSim();};im.src=DEM.png;")
rep("$('wdir').addEventListener('input',e=>{st.windT=","$('wdir').addEventListener('input',e=>{st.hrrr=false;st.windT=")
rep("if(isFinite(v))st[key]=Math.max(lo,Math.min(hi,v));if(key==='kn'||key==='gust')st.fcSel=null;","if(isFinite(v))st[key]=Math.max(lo,Math.min(hi,v));if(key==='kn'||key==='gust'){st.fcSel=null;st.hrrr=false;}")
rep("st.windT=r.dir;st.kn=r.kn;st.gust=r.gust!==null?r.gust:r.kn;renderAll();renderFc();});","st.hrrr=false;st.windT=r.dir;st.kn=r.kn;st.gust=r.gust!==null?r.gust:r.kn;renderAll();renderFc();});")
rep("numIn('wkn','kn',0,60);","$('useHrrr').addEventListener('change',e=>{st.hrrr=e.target.checked;renderAll();});\n$('lyTrk').addEventListener('change',e=>{st.lay.trk=e.target.checked?1:0;renderAll();});\n$('lyWnd').addEventListener('change',e=>{st.lay.wnd=e.target.checked?1:0;renderAll();});\n$('reseed').onclick=()=>{st.seed=(st.seed%97)+1;renderAll();};\nnumIn('oscA','oscA',0,25);numIn('oscP','oscP',2,30);numIn('tackLoss','tackLoss',0,60);\nnumIn('wkn','kn',0,60);")
rep("at '+st.kn+' kn true; on beats","in the wind at each leg; on beats")
rep("  if(c.pts.some(p=>MARKS[p[0]].temp))n+=' Temporary marks are placed from the wind direction you set, so their legs move with it.';","  if(c.pts.some(p=>MARKS[p[0]].temp)){n+=' Temporary marks are placed from the wind at the start, so their legs move with it.';c.pts.forEach(p=>{const full=p[0]==='Q'?2.0:st.wl;if(MARKS[p[0]].temp&&TEMPD[p[0]]!==undefined&&TEMPD[p[0]]<full-0.01&&!n.includes('Mark '+p[0]))n+=' Mark '+p[0]+' would sit in under 20 ft at '+full.toFixed(1)+' nm, so it is drawn at '+TEMPD[p[0]].toFixed(2)+' nm from the start instead.';});}")
rep("Wind direction places the temporary marks: A and Z","The wind below is used when HRRR is off or does not reach the chosen time. Wind direction places the temporary marks: A and Z")
rep("National Weather Service gridded forecast;","National Weather Service gridded forecast; NOAA HRRR 3 km wind forecast"+(" (run "+HR['run']+")" if HR.get('run') else "")+";")
open(F,'w').write(body);print(len(body))
