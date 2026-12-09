"""Stage 8f: route cost map. For every point, the time lost by sailing through it instead of
along the fastest route, as a percentage of the route's time over the stretch spent off it."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep('.fld{stroke','''.rcbar{display:block;width:100%;max-width:300px;height:12px;border:1px solid var(--line);background:linear-gradient(90deg,#1b3f8f,#2f7fc1,#35b0a8,#8fcf6b,#f2d84b,#d9541a)}
.rcticks{display:flex;justify-content:space-between;max-width:300px;font-size:11.5px;color:var(--muted);font-variant-numeric:tabular-nums}
.fld{stroke''')
rep('<g id="gExg">','<g id="gRc"><image id="rcImg" preserveAspectRatio="none" opacity="0.82"></image></g><g id="gExg">')
rep('      <div class="vmleg" id="exLegend" hidden>','''      <div class="vmleg" id="rcLegend" hidden>
        <div class="vmtx">
          <div class="eyebrow">Route cost · time lost by sailing through each point, against the fastest route</div>
          <div class="rcbar" role="img" aria-label="Colour scale from blue for no time lost through grey to orange for the most time lost"></div>
          <div class="rcticks"><span>0%</span><span>0.5</span><span>1</span><span>2</span><span>5</span><span>10%+</span></div><span id="rcHi" hidden></span>
          <ul>
            <li><b class="sw2" style="background:#1b3f8f"></b><b>Dark blue</b>: on the fastest route, or within about half a percent of it.</li>
            <li><b class="sw2" style="background:#35b0a8"></b><b>Teal</b>: about 1% slower.</li>
            <li><b class="sw2" style="background:#8fcf6b"></b><b>Green</b>: about 2% slower.</li>
            <li><b class="sw2" style="background:#f2d84b"></b><b>Yellow</b>: about 5% slower.</li>
            <li><b class="sw2" style="background:#d9541a"></b><b>Orange</b>: 10% slower or worse.</li>
          </ul>
          <p class="note" style="margin-top:6px" id="rcNote"></p>
        </div>
      </div>
      <div class="vmleg" id="exLegend" hidden>''')
rep('<label><input type="checkbox" id="lyExg">Excursion gain map</label>','<label><input type="checkbox" id="lyRc">Route cost map</label>\n          <label><input type="checkbox" id="lyExg">Excursion gain map</label>')
rep("if(st.lay.exg===undefined){st.lay.exg=1;st.lay.vmh=0;}","if(st.lay.exg===undefined){st.lay.exg=1;st.lay.vmh=0;}if(st.lay.rc===undefined){st.lay.rc=1;st.lay.exg=0;st.lay.vmh=0;}")
rep("vmh:1,iso:1,exg:1,cln:1},","vmh:0,iso:1,exg:0,cln:1,rc:1},")
rep("const exgOn=()=>!!st.lay.exg&&","const rcOn=()=>!!st.lay.rc&&st.simLeg!=='all'&&st.vis.includes(st.focus);\nconst exgOn=()=>!rcOn()&&!!st.lay.exg&&")
rep("$('gSpd').style.display=st.lay.spd&&!vmhOn()&&!exgOn()?'':'none';","$('gSpd').style.display=st.lay.spd&&!vmhOn()&&!exgOn()&&!rcOn()?'':'none';schedRc();")
rep("  if(Ly.wnd&&st.hrrr&&hrAt(MARKS.S,st.t)&&!exgOn()&&","  if(Ly.wnd&&st.hrrr&&hrAt(MARKS.S,st.t)&&!rcOn()&&!exgOn()&&")
rep("let EXG=null;",r'''/* ---------- route cost map ---------- */
function isoTree(src,dst,r,lim,rev,Ttot){ // least-time search keeping every node; rev runs it backward from the mark, giving time-to-go
  const L=legOf(src,dst),loss=st.usePolar?st.tackLoss:0,need=Math.max(L.d/5.5*3600/110,loss*1.25+4),dt=[15,20,30,60].find(v=>v>=need)||60,pen0=Math.min(loss,dt-5);
  const cs=Math.max(0.006,Math.min(0.03,6.5*dt/3600/3.5)),pad=Math.max(0.8,L.d*0.45),KX=60*CK,sg=rev?-1:1;
  const lat0=Math.min(src.lat,dst.lat)-pad/60,lon0=Math.min(src.lon,dst.lon)-pad/KX,NX=Math.ceil(((Math.max(src.lon,dst.lon)+pad/KX)-lon0)*KX/cs)+1,NY=Math.ceil(((Math.max(src.lat,dst.lat)+pad/60)-lat0)*60/cs)+1;
  if(NX*NY>1500000)return null;
  const seen=new Uint8Array(NX*NY*2),slot=new Int32Array(NX*NY*2),cellN=new Int32Array(NX*NY*2).fill(-1),la=[src.lat],lo=[src.lon],par=[-1],tk=[-1],stp=[0],tcs=[0],lim2=L.d*1.5+1.0;
  let front=[0],step=0,found=null;
  while(front.length&&!found&&step<900){
    step++;const tsec=rev?Math.max(0,Ttot-(step-1)*dt):(step-1)*dt,ti=st.t+tsec/1800,next=[],cK=[],cR=[],cLa=[],cLo=[],cPa=[],cT=[],cC=[];
    for(const n of front){
      const p={lat:la[n],lon:lo[n]},cu=curQ(p,ti),w=waterWind(windAt(p,ti),cu),H=[];
      if(!st.usePolar||w.kn<=0.5){for(let a=0;a<360;a+=15)H.push(a,st.bs,tk[n]<0?0:tk[n]);}
      else{const P=polarC(w.kn),Vb=P.bv/Math.cos(rad(P.ba)),Vr=P.rv/Math.abs(Math.cos(rad(P.ga))),bt=rev?legOf(dst,p).t:legOf(p,dst).t,rb=n360(w.d-bt),ab=rb>180?360-rb:rb;
        for(let tc=0;tc<2;tc++){const s2=tc===0?1:-1;H.push(w.d+s2*P.ba,Vb,tc);for(let a=Math.ceil((P.ba+4)/10)*10;a<P.ga-3;a+=10)H.push(w.d+s2*a,polarV(P,a),tc);H.push(w.d+s2*P.ga,Vr,tc);}
        if(ab>P.ba&&ab<P.ga)H.push(bt,polarV(P,ab),rb>180?0:1);}
      for(let q=0;q<H.length;q+=3){
        const tc=H[q+2],pen=tk[n]>=0&&tc!==tk[n]?pen0:0,mt=dt-pen,a=rad(H[q]),ve=H[q+1]*Math.sin(a)+cu[0],vn=H[q+1]*Math.cos(a)+cu[1];
        const bx=sg*ve*mt/3600,by=sg*vn*mt/3600,ax=(dst.lon-p.lon)*KX,ay=(dst.lat-p.lat)*60,l2=bx*bx+by*by,f=l2?Math.max(0,Math.min(1,(ax*bx+ay*by)/l2)):0,dx=ax-f*bx,dy=ay-f*by;
        if(dx*dx+dy*dy<=r*r){const fr=(pen+f*mt)/dt;if(!found||fr<found.fr)found={n,tc,fr};continue;}
        const ql=p.lat+by/60,qo=p.lon+bx/KX;
        if(Math.hypot((qo-src.lon)*KX,(ql-src.lat)*60)+Math.hypot(ax-bx,ay-by)>lim2)continue;
        if(DEMC){const z=depthAt({lat:ql,lon:qo}),zm=depthAt({lat:p.lat+by/120,lon:p.lon+bx/(2*KX)});if(z===null||z<lim||zm===null||zm<lim)continue;}
        const ix=Math.floor((qo-lon0)*KX/cs),iy=Math.floor((ql-lat0)*60/cs);if(ix<0||iy<0||ix>=NX||iy>=NY)continue;
        const key=(iy*NX+ix)*2+tc;if(seen[key])continue;const rem=(ax-bx)*(ax-bx)+(ay-by)*(ay-by),sl=slot[key];
        const cor=Math.max(-dt,Math.min(dt,((((lon0+(ix+0.5)*cs/KX)-qo)*KX)*bx+(((lat0+(iy+0.5)*cs/60)-ql)*60)*by)/(l2||1e-9)*mt));   // seconds to carry this sample on to the centre of its cell
        if(sl){const j=sl-1;if(rem<cR[j]){cR[j]=rem;cLa[j]=ql;cLo[j]=qo;cPa[j]=n;cC[j]=cor;}}else{cK.push(key);cR.push(rem);cLa.push(ql);cLo.push(qo);cPa.push(n);cT.push(tc);cC.push(cor);slot[key]=cK.length;}
      }
    }
    for(let j=0;j<cK.length;j++){seen[cK[j]]=1;slot[cK[j]]=0;la.push(cLa[j]);lo.push(cLo[j]);par.push(cPa[j]);tk.push(cT[j]);stp.push(step);tcs.push(step*dt+cC[j]);cellN[cK[j]]=la.length-1;next.push(la.length-1);}
    front=next;   // unlike the route search, finish this step even when the mark is reached so the whole front is kept
  }
  if(!found)return null;
  const on=new Uint8Array(la.length);for(let n=found.n;n>=0;n=par[n])on[n]=1;
  const br=new Float32Array(la.length);for(let n=0;n<br.length;n++)br[n]=on[n]||par[n]<0?stp[n]*dt:br[par[n]];   // when the path to this node left the best route
  return{la,lo,par,tk,stp,tcs,br,dt,cs,lat0,lon0,NX,NY,cellN,pen0,T:(step-1)*dt+found.fr*dt};
}
let RC=null,rcT=null;
const rcKey=()=>[st.focus,st.simLeg,st.t,st.hrrr,st.windT,st.kn,st.useCur,st.usePolar,st.bs,st.nudge,st.tackLoss,FN,DEMC?1:0,st.wl].join('|');
function rcBuild(){
  const c=byId(st.focus),ML=markLegs(c)[st.simLeg];if(!ML)return null;const N=nodes(c),lim=N.slice(ML.i+1,ML.j+1).some(n=>n.dl)?9:15;CTXC.clear();
  const Fw=isoTree(ML.a,ML.b,0.04,lim,false,0);if(!Fw)return{fail:1};const Bw=isoTree(ML.b,ML.a,0.04,lim,true,Fw.T);if(!Bw||Bw.NX!==Fw.NX||Bw.NY!==Fw.NY)return{fail:1};
  const NX=Fw.NX,NY=Fw.NY,BK=3,bx=Math.ceil(NX/BK),by=Math.ceil(NY/BK),loss=new Float32Array(bx*by).fill(NaN),str=new Float32Array(bx*by);let best=1e12;
  const tot=new Float32Array(NX*NY).fill(NaN),sf=new Float32Array(NX*NY).fill(NaN);
  for(let k=0;k<NX*NY;k++){let t=1e12,a=0,b=0;for(let tf=0;tf<2;tf++){const nf=Fw.cellN[k*2+tf];if(nf<0)continue;for(let tb=0;tb<2;tb++){const nb=Bw.cellN[k*2+tb];if(nb<0)continue;
        const v=Fw.tcs[nf]+Bw.tcs[nb];if(v<t){t=v;a=Fw.br[nf];b=Bw.br[nb];}}}
    if(t<1e11){tot[k]=t;sf[k]=a+b;}}
  const blur=(A,R)=>{const T=new Float32Array(A.length);for(let pass=0;pass<2;pass++){   // box average over nearby cells, skipping empty ones, run twice
      for(let y=0;y<NY;y++)for(let x=0;x<NX;x++){let s=0,n=0;for(let q=Math.max(0,x-R);q<=Math.min(NX-1,x+R);q++){const v=A[y*NX+q];if(v===v){s+=v;n++;}}T[y*NX+x]=n&&A[y*NX+x]===A[y*NX+x]?s/n:NaN;}
      for(let y=0;y<NY;y++)for(let x=0;x<NX;x++){let s=0,n=0;for(let q=Math.max(0,y-R);q<=Math.min(NY-1,y+R);q++){const v=T[q*NX+x];if(v===v){s+=v;n++;}}A[y*NX+x]=n&&T[y*NX+x]===T[y*NX+x]?s/n:NaN;}}};
  blur(tot,3);blur(sf,3);for(let k=0;k<NX*NY;k++)if(tot[k]===tot[k]&&tot[k]<best)best=tot[k];
  if(best>1e11)return{fail:1};
  const vals=[];
  for(let j=0;j<by;j++)for(let i=0;i<bx;i++){let bl=0,bs=0,bn=0;for(let y=j*BK;y<Math.min(NY,(j+1)*BK);y++)for(let x=i*BK;x<Math.min(NX,(i+1)*BK);x++){const k=y*NX+x,t=tot[k];if(t===t){bl+=t-best;bs+=best-sf[k];bn++;}}
    if(bn){bl/=bn;bs/=bn;loss[j*bx+i]=Math.max(0,bl);str[j*bx+i]=Math.max(bs,4*Fw.dt);vals.push(Math.max(0,bl)/Math.max(bs,4*Fw.dt)*100);}}
  {const l2=loss.slice(),s2=str.slice();for(let j=1;j<by-1;j++)for(let i=1;i<bx-1;i++){const k=j*bx+i;if(l2[k]===l2[k])continue;let n=0,sl=0,ss=0;for(let y=-1;y<=1;y++)for(let x=-1;x<=1;x++){const q=k+y*bx+x;if(l2[q]===l2[q]){n++;sl+=l2[q];ss+=s2[q];}}if(n>=4){loss[k]=sl/n;str[k]=ss/n;}}}   // fill single empty blocks the search happened not to land in
  vals.sort((p,q)=>p-q);const sc=Math.max(3,Math.min(40,vals.length?vals[Math.floor(vals.length*0.85)]:3));
  const cv=document.createElement('canvas');cv.width=bx;cv.height=by;const g2=cv.getContext('2d'),im=g2.createImageData(bx,by),d=im.data,RP=[[27,63,143],[47,127,193],[53,176,168],[143,207,107],[242,216,75],[217,84,26]],ST=[0,0.5,1,2,5,10];   // colour stops at these percentages: even steps to 1%, then roughly doubling, so the low end is spread out
  for(let j=0;j<by;j++)for(let i=0;i<bx;i++){const k=j*bx+i,q=((by-1-j)*bx+i)*4;if(loss[k]!==loss[k]){d[q+3]=0;continue;}const v=Math.max(0,Math.min(9.999,loss[k]/str[k]*100));let m=0;while(m<4&&v>=ST[m+1])m++;const f=(v-ST[m])/(ST[m+1]-ST[m]),a=RP[m],b=RP[m+1];d[q]=a[0]+(b[0]-a[0])*f;d[q+1]=a[1]+(b[1]-a[1])*f;d[q+2]=a[2]+(b[2]-a[2])*f;d[q+3]=255;}
  g2.putImageData(im,0,0);const KX=60*CK,w=Fw.cs*BK,ie=$('rcImg'),a=xy({lon:Fw.lon0,lat:Fw.lat0+by*w/60}),b=xy({lon:Fw.lon0+bx*w/KX,lat:Fw.lat0});
  ie.setAttribute('x',a[0]);ie.setAttribute('y',a[1]);ie.setAttribute('width',b[0]-a[0]);ie.setAttribute('height',b[1]-a[1]);ie.setAttribute('href',cv.toDataURL('image/png'));
  return{loss,str,bx,by,w,lon0:Fw.lon0,lat0:Fw.lat0,sc,T:best,wp:ML.j-ML.i>1};
}
function schedRc(){
  clearTimeout(rcT);const on=rcOn();$('gRc').style.display=on&&RC&&RC.key===rcKey()&&!RC.fail?'':'none';$('rcLegend').hidden=!on;if(!on)return;
  const note=$('rcNote');if(RC&&RC.key===rcKey()){rcText();return;}if(playT){note.textContent='The route cost map is paused while time is playing.';return;}note.textContent='Working out the route cost map…';
  rcT=setTimeout(()=>{const k=rcKey();let r=null;try{r=rcBuild();}catch(e){r={fail:1};}RC=r||{fail:1};RC.key=k;$('gRc').style.display=RC.fail?'none':'';rcText();},220);
}
function rcText(){
  if(!RC||RC.fail){$('rcNote').textContent='No route could be found for this leg at this time, so there is nothing to map.';$('rcHi').textContent='';return;}
  
  $('rcNote').textContent='For each point the page finds the fastest way from the start of the leg to that point and the fastest way on to the mark, and compares the two together with the fastest route for the whole leg, which takes '+hm(RC.T/3600)+' '+(Math.round(RC.T)%60)+' s here. The colour is the time lost, as a percentage of the time the fastest route takes over the same stretch: from where the way to the point leaves the route to where the way on rejoins it. So 2% means that detour takes 2% longer than staying on the route for that stretch. The colour scale is stretched at the low end, with steps at 0.5, 1, 2, 5 and 10%, and everything at 10% or worse is the same orange. The map is averaged over neighbouring grid cells to take out the graininess of the search, so very narrow features are smoothed away. '+st.tackLoss+' s is charged per tack or gybe on the way to the point and on the way from it, but not for a change of tack at the point itself, so the map has no jumps. Wind and current follow the forecast through the leg, and water under 15 ft is left out.'+(RC.wp?' This leg bends around land; the map ignores the rounding waypoints and treats it as open water between the two marks.':'');
}
function rcRead(p){if(!rcOn()||!RC||RC.fail||RC.key!==rcKey())return'';const i=Math.floor((p.lon-RC.lon0)*60*CK/RC.w),j=Math.floor((p.lat-RC.lat0)*60/RC.w);if(i<0||j<0||i>=RC.bx||j>=RC.by)return'';const l=RC.loss[j*RC.bx+i];if(l!==l)return'';
  return'<br>Through here: <b>'+(l<3?'on or beside the fastest route':Math.round(l)+' s lost, '+(l/RC.str[j*RC.bx+i]*100).toFixed(0)+'% slower over the stretch off the route')+'</b>';}
let EXG=null;''')
rep("+exRead(p)+vmRead(p);}","+rcRead(p)+exRead(p)+vmRead(p);}")
rep("$('lyExg').checked=!!st.lay.exg;","$('lyExg').checked=!!st.lay.exg;$('lyRc').checked=!!st.lay.rc;")
rep("$('lyExg').addEventListener('change',e=>{st.lay.exg=e.target.checked?1:0;renderAll();});","$('lyRc').addEventListener('change',e=>{st.lay.rc=e.target.checked?1:0;if(st.lay.rc){st.lay.exg=0;st.lay.vmh=0;}renderAll();});\n$('lyExg').addEventListener('change',e=>{st.lay.exg=e.target.checked?1:0;if(st.lay.exg){st.lay.rc=0;st.lay.vmh=0;}renderAll();});")
rep("$('lyVmh').addEventListener('change',e=>{st.lay.vmh=e.target.checked?1:0;renderAll();});","$('lyVmh').addEventListener('change',e=>{st.lay.vmh=e.target.checked?1:0;if(st.lay.vmh){st.lay.rc=0;st.lay.exg=0;}renderAll();});")
rep("The VMG centreline is the dashed line","The route cost map works on any leg: it colours each point by how much time you lose if your route passes through it, against the fastest route, so the blue band is the corridor of water that is as good as the best. Only one of the three maps shows at a time. The VMG centreline is the dashed line")
open(F,'w').write(body);print(len(body))
