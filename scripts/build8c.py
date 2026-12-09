"""Stage 8c: isochrone routing for the selected leg, with a tack and gybe penalty."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep("t+=st.tackLoss/2","t+=st.tackLoss",0)      # charge the full loss the control promises
rep('.fld{stroke','''.isoF{stroke:var(--ink);stroke-width:2.2;fill:none;stroke-linecap:round;opacity:.55}
.isoT{fill:var(--ink);font-size:10.5px;font-weight:600;text-anchor:middle;font-variant-numeric:tabular-nums}
.isoh{stroke:var(--panel);stroke-width:7.5;fill:none;stroke-linecap:round;stroke-linejoin:round;opacity:.95}
.isoP{stroke:var(--port);stroke-width:4;fill:none;stroke-linecap:round;stroke-linejoin:round}
.isoS{stroke:var(--stbd);stroke-width:4;fill:none;stroke-linecap:round;stroke-linejoin:round}
.dim .trkh{opacity:.5;stroke-width:4}.dim .trkP,.dim .trkS{stroke-width:1.6;stroke-dasharray:5 4}
.fld{stroke''')
rep('<label><input type="checkbox" id="lyTrk">Suggested track</label>','<label><input type="checkbox" id="lyIso">Fastest route (isochrones)</label>\n          <label><input type="checkbox" id="isoShift">Route through the shifts</label>\n          <label><input type="checkbox" id="lyTrk">Shifting-breeze track</label>')
rep('<div id="simOut"></div>','<div id="isoOut"></div>\n    <div id="simOut"></div>')
rep("The suggested track sails the chosen leg,","The fastest route is found with isochrones: starting from the leg's first mark, the page works out everywhere the boat could be after each time step on every heading and either tack, keeps the furthest-advanced positions, and repeats until a front reaches the next mark; tracing back gives the route. Each tack or gybe costs the loss set above, so the route only tacks when it pays. The dotted lines are the fronts, labelled in minutes from the start of the leg. It uses the forecast wind and the current exactly as given, with no shifts. The shifting-breeze track is the separate what-if: it sails the chosen leg,")
rep("trk:1,wnd:1,vmc:1,vmh:1},","trk:1,wnd:1,vmc:1,vmh:1,iso:1},")
rep("if(st.lay.vmc===undefined)st.lay.vmc=1;","if(st.lay.vmc===undefined)st.lay.vmc=1;if(st.lay.iso===undefined){st.lay.iso=1;st.lay.trk=0;}if(st.tlv!==6){st.tackLoss=6;st.tlv=6;}   // 6 s per tack or gybe is the standing value; this resets an older saved setting once")
rep("let SIM=null,simT=null;",r'''/* ---------- isochrone routing ---------- */
let ISOX={shift:false,coarse:false};   // shift: sail through the random shifts (which the search then knows in advance); coarse: faster, for many runs
function isoSeg(s,tgt,r,lim,fronts,evMin){ // least-time search from s to within r nm of tgt; state is position cell plus tack
  const L=legOf(s.p,tgt);if(L.d<=r)return{pts:[],tacks:0,d:0,p:s.p,t:s.t,tack:s.tack};
  const loss=st.usePolar?st.tackLoss:0,need=Math.max(L.d/5.5*3600/(ISOX.coarse?65:110),loss*1.25+4),dt=[15,20,30,60].find(v=>v>=need)||60,pen0=Math.min(loss,dt-5);
  const cs=Math.max(0.006,Math.min(0.03,6.5*dt/3600/3.5)),pad=Math.max(0.8,L.d*0.45),KX=60*CK;
  const lat0=Math.min(s.p.lat,tgt.lat)-pad/60,lon0=Math.min(s.p.lon,tgt.lon)-pad/KX,NX=Math.ceil(((Math.max(s.p.lon,tgt.lon)+pad/KX)-lon0)*KX/cs)+1,NY=Math.ceil(((Math.max(s.p.lat,tgt.lat)+pad/60)-lat0)*60/cs)+1;
  if(NX*NY>1500000)return{fail:true};
  const seen=new Uint8Array(NX*NY*2),slot=new Int32Array(NX*NY*2),la=[s.p.lat],lo=[s.p.lon],par=[-1],tk=[s.tack==='P'?0:s.tack==='S'?1:-1],lim2=L.d*1.5+1.0,every=evMin?Math.max(1,Math.round(evMin*60/dt)):0;
  let front=[0],step=0,found=null;
  while(front.length&&!found&&step<900){
    step++;const tsec=s.t+(step-1)*dt,ti=st.t+tsec/1800,next=[],cK=[],cR=[],cLa=[],cLo=[],cPa=[],cT=[];
    for(const n of front){
      const p={lat:la[n],lon:lo[n]},cu=curQ(p,ti),w=waterWind(ISOX.shift?breeze(p,tsec):windAt(p,ti),cu),H=[];
      if(!st.usePolar||w.kn<=0.5){for(let a=0;a<360;a+=15)H.push(a,st.bs,tk[n]<0?0:tk[n]);}
      else{const P=polarC(w.kn),Vb=P.bv/Math.cos(rad(P.ba)),Vr=P.rv/Math.abs(Math.cos(rad(P.ga))),bt=legOf(p,tgt).t,rb=n360(w.d-bt),ab=rb>180?360-rb:rb;
        for(let tc=0;tc<2;tc++){const sg=tc===0?1:-1;H.push(w.d+sg*P.ba,Vb,tc);for(let a=Math.ceil((P.ba+4)/10)*10;a<P.ga-3;a+=10)H.push(w.d+sg*a,polarV(P,a),tc);H.push(w.d+sg*P.ga,Vr,tc);}
        if(ab>P.ba&&ab<P.ga)H.push(bt,polarV(P,ab),rb>180?0:1);}                      // straight at the mark when it can be laid
      for(let q=0;q<H.length;q+=3){
        const tc=H[q+2],pen=tk[n]>=0&&tc!==tk[n]?pen0:0,mt=dt-pen,a=rad(H[q]),ve=H[q+1]*Math.sin(a)+cu[0],vn=H[q+1]*Math.cos(a)+cu[1];
        const bx=ve*mt/3600,by=vn*mt/3600,ax=(tgt.lon-p.lon)*KX,ay=(tgt.lat-p.lat)*60,l2=bx*bx+by*by,f=l2?Math.max(0,Math.min(1,(ax*bx+ay*by)/l2)):0,dx=ax-f*bx,dy=ay-f*by;
        if(dx*dx+dy*dy<=r*r){const al=p.lat+f*by/60,ao=p.lon+f*bx/KX,za=DEMC?depthAt({lat:al,lon:ao}):99,zb=DEMC?depthAt({lat:(p.lat+al)/2,lon:(p.lon+ao)/2}):99;   // arriving only counts in water over the limit
          if(za!==null&&za>=lim&&zb!==null&&zb>=lim){const fr=(pen+f*mt)/dt;if(!found||fr<found.fr)found={n,tc,fr,lat:al,lon:ao};continue;}}
        const ql=p.lat+by/60,qo=p.lon+bx/KX;
        if(Math.hypot((qo-s.p.lon)*KX,(ql-s.p.lat)*60)+Math.hypot(ax-bx,ay-by)>lim2)continue;
        if(DEMC){const z=depthAt({lat:ql,lon:qo}),zm=depthAt({lat:p.lat+by/120,lon:p.lon+bx/(2*KX)});if(z===null||z<lim||zm===null||zm<lim)continue;}
        const ix=Math.floor((qo-lon0)*KX/cs),iy=Math.floor((ql-lat0)*60/cs);if(ix<0||iy<0||ix>=NX||iy>=NY)continue;
        const key=(iy*NX+ix)*2+tc;if(seen[key])continue;const rem=(ax-bx)*(ax-bx)+(ay-by)*(ay-by),sl=slot[key];   // within a step, each cell keeps the candidate closest to the mark
        if(sl){const j=sl-1;if(rem<cR[j]){cR[j]=rem;cLa[j]=ql;cLo[j]=qo;cPa[j]=n;}}else{cK.push(key);cR.push(rem);cLa.push(ql);cLo.push(qo);cPa.push(n);cT.push(tc);slot[key]=cK.length;}
      }
    }
    for(let j=0;j<cK.length;j++){seen[cK[j]]=1;slot[cK[j]]=0;la.push(cLa[j]);lo.push(cLo[j]);par.push(cPa[j]);tk.push(cT[j]);next.push(la.length-1);}
    if(found)break;front=next;
    if(fronts&&every&&step%every===0&&next.length){const sp=Math.max(1,Math.floor(next.length/350)),pts=[];for(let i=0;i<next.length;i+=sp)pts.push([la[next[i]],lo[next[i]]]);fronts.push({m:Math.round((s.t+step*dt)/60),pts});}
  }
  if(!found)return{fail:true};
  const chain=[];for(let n=found.n;n>=0;n=par[n])chain.push(n);chain.reverse();
  const pts=[],T2=c=>c===0?'P':'S';let tacks=0,d=0,pv=null,pt=tk[chain[0]];
  chain.forEach((n,i)=>{const tc=i+1<chain.length?tk[chain[i+1]]:found.tc,ch=pt>=0&&tc!==pt;if(ch)tacks++;pts.push([la[n],lo[n],T2(tc),ch?1:0]);if(pv)d+=legOf({lat:pv[0],lon:pv[1]},{lat:la[n],lon:lo[n]}).d;pv=[la[n],lo[n]];pt=tc;});
  d+=legOf({lat:pv[0],lon:pv[1]},{lat:found.lat,lon:found.lon}).d;pts.push([found.lat,found.lon,T2(found.tc),0]);
  return{pts,tacks,d,p:{lat:found.lat,lon:found.lon},t:s.t+(step-1)*dt+found.fr*dt,tack:T2(found.tc)};
}
function isoRoute(c,opt){
  ISOX=Object.assign({shift:!!st.isoShift,coarse:false},opt||{});const N=nodes(c),ML=markLegs(c),one=st.simLeg!=='all'&&ML[st.simLeg],i0=one?one.i:0,i1=one?one.j:N.length-1;CTXC.clear();
  const out={id:c.id,leg:st.simLeg,pts:[],fronts:[],legs:[],fail:false};let cur={p:N[i0].p,t:0,tack:null};
  const est=one?legOf(one.a,one.b).d/5.5*60:0,evMin=one?[1,2,5,10,15,20,30].find(v=>est/v<=9)||30:0;
  for(const m of ML){if(m.i<i0||m.j>i1)continue;const t0=cur.t;let tk=0,dd=0,fail=false;const lim=N.slice(m.i+1,m.j+1).some(n=>n.dl)?9:15;
    for(let k=m.i+1;k<=m.j;k++){const r=isoSeg(cur,N[k].p,N[k].wp?0.15:0.04,lim,one?out.fronts:null,evMin);if(r.fail){fail=true;break;}out.pts.push(...r.pts);tk+=r.tacks;dd+=r.d;cur={p:r.p,t:r.t,tack:r.tack};}
    out.legs.push({from:m.from,to:m.to,fin:m.fin,T:(cur.t-t0)/3600,tacks:tk,d:dd,rh:legOf(m.a,m.b).d,eta:st.t+cur.t/1800,fail});if(fail){out.fail=true;break;}}
  return out;
}
let ISO=null,isoT=null;
const isoKey=()=>[st.focus,st.simLeg,st.t,st.hrrr,st.windT,st.kn,st.useCur,st.usePolar,st.bs,st.nudge,st.tackLoss,FN,DEMC?1:0,st.wl,st.isoShift?[st.seed,st.oscA,st.oscP].join():0].join('|');
function schedIso(){clearTimeout(isoT);if(!st.lay.iso){ISO=null;renderIso();return;}if(playT){renderIso();return;}if(ISO&&ISO.key===isoKey()){renderIso();return;}renderIso();
  isoT=setTimeout(()=>{const k=isoKey();try{ISO=isoRoute(byId(st.focus));ISO.key=k;}catch(e){ISO=null;}draw();renderIso();renderSim();},160);}
function renderIso(){
  const o=$('isoOut');if(!st.lay.iso){o.innerHTML='';return;}
  if(!ISO||ISO.key!==isoKey()){o.innerHTML='<p class="note">'+(playT?'The fastest route is paused while time is playing.':'Working out the fastest route…')+'</p>';return;}
  const tt=ISO.legs.reduce((a,l)=>a+l.T,0),sd=ISO.legs.reduce((a,l)=>a+l.d,0),tk=ISO.legs.reduce((a,l)=>a+l.tacks,0);
  o.innerHTML='<div class="eyebrow" style="margin-top:14px">Fastest route '+(st.isoShift?'through this shifting breeze':'in the forecast wind')+' · isochrone search · '+(st.simLeg==='all'?'whole course from '+tLabel(st.t):'this leg, starting '+tLabel(st.t))+'</div><div class="tw"><table style="min-width:520px"><thead><tr><th>Leg</th><th>Result</th><th>Tacks and gybes</th><th>Sailed nm</th><th>Straight nm</th><th>Time</th><th>ETA</th></tr></thead><tbody>'+
    ISO.legs.map(l=>'<tr><td>'+l.from+' → '+(l.fin?'F':l.to)+'</td><td>'+(l.fail?'<span class="tag W">no route found</span>':'fastest found')+'</td><td>'+l.tacks+'</td><td>'+l.d.toFixed(1)+'</td><td>'+l.rh.toFixed(1)+'</td><td>'+hm(l.T)+' '+(Math.round(l.T*3600)%60)+' s</td><td>'+tLabel(l.eta).slice(-5)+'</td></tr>').join('')+
    '</tbody><tfoot><tr><td colspan="2">Total</td><td>'+tk+'</td><td>'+sd.toFixed(1)+'</td><td></td><td>'+hm(tt)+'</td><td></td></tr></tfoot></table></div>'+
    '<p class="note">'+st.tackLoss+' s charged per tack or gybe. '+(st.isoShift?'Forecast wind with the current sequence of random shifts, which the search knows in advance, so this is the best any boat could do in that breeze and not a plan you could follow. New breeze draws another sequence. ':'Steady forecast wind and current, no shifts, ')+'15 ft limit'+(ISO.fail?'. No route was found for a leg, usually because the mark sits in water under the limit or the wind is too light.':'.')+(ISO.fronts.length?' Dotted lines on the chart are where the boat could be after each interval, in minutes.':'')+'</p>';
}
let SIM=null,simT=null;''')
rep("function renderAll(){renderList();renderWind();renderLegs();draw();save();schedSim();}","function renderAll(){renderList();renderWind();renderLegs();draw();save();schedSim();schedIso();}")
rep("demColor();renderLegs();schedSim();vmhDraw();};im.src=DEM.png;","demColor();renderLegs();schedSim();schedIso();vmhDraw();};im.src=DEM.png;")
# draw fronts and route
rep("  if(Ly.trk&&SIM&&SIM.id===st.focus&&SIM.leg===st.simLeg&&st.vis.includes(st.focus)){",r'''  const isoOn=Ly.iso&&ISO&&ISO.key===isoKey()&&st.vis.includes(st.focus);
  if(isoOn){
    ISO.fronts.forEach(fr=>{let d='',bx=0,by=0,bd=1e9;const tg=markLegs(byId(st.focus))[st.simLeg];fr.pts.forEach(q=>{const a=px({lat:q[0],lon:q[1]});d+='M'+a[0].toFixed(1)+' '+a[1].toFixed(1)+'h0.01';if(tg){const dd=legOf({lat:q[0],lon:q[1]},tg.b).d;if(dd<bd){bd=dd;bx=a[0];by=a[1];}}});
      s+='<path class="isoF" d="'+d+'"/>'+(bd<1e8?'<text class="isoT halo" x="'+bx.toFixed(1)+'" y="'+(by-6).toFixed(1)+'">'+fr.m+' min</text>':'');});
    const D={P:'',S:''};let hl='',dots='',pr=null,prT=null;
    ISO.pts.forEach(q=>{const a=px({lat:q[0],lon:q[1]}),x=a[0].toFixed(1),y=a[1].toFixed(1);hl+=(pr?'L':'M')+x+' '+y;
      if(pr&&prT===q[2])D[q[2]]+='L'+x+' '+y;else D[q[2]]+=(pr?'M'+pr[0].toFixed(1)+' '+pr[1].toFixed(1)+'L':'M')+x+' '+y;
      if(q[3])dots+='<circle class="trkd" cx="'+x+'" cy="'+y+'" r="3.4"/>';pr=a;prT=q[2];});
    s+='<path class="isoh" d="'+hl+'"/><path class="isoP" d="'+D.P+'"/><path class="isoS" d="'+D.S+'"/>'+dots;}
  if(Ly.trk&&SIM&&SIM.id===st.focus&&SIM.leg===st.simLeg&&st.vis.includes(st.focus)){s+='<g'+(isoOn?' class="dim"':'')+'>';''')
rep("    s+='<path class=\"trkh\" d=\"'+hl+'\"/><path class=\"trkP\" d=\"'+D.P+'\"/><path class=\"trkS\" d=\"'+D.S+'\"/>'+dots;}\n  // marks","    s+='<path class=\"trkh\" d=\"'+hl+'\"/><path class=\"trkP\" d=\"'+D.P+'\"/><path class=\"trkS\" d=\"'+D.S+'\"/>'+dots+'</g>';}\n  // marks")
rep("$('lyTrk').checked=!!st.lay.trk;","$('lyTrk').checked=!!st.lay.trk;$('lyIso').checked=!!st.lay.iso;$('isoShift').checked=!!st.isoShift;")
rep("$('lyVmh').addEventListener(","$('lyIso').addEventListener('change',e=>{st.lay.iso=e.target.checked?1:0;renderAll();});\n$('isoShift').addEventListener('change',e=>{st.isoShift=e.target.checked;renderAll();});\n$('lyVmh').addEventListener(")
open(F,'w').write(body);print(len(body))
