"""Stage 11: live boat position from the device's GPS, drawn on the chart with a track, following the boat,
with the chart clock on the present time and the map values under the boat."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep('<button type="button" id="mapTog" aria-expanded="true" aria-controls="mapsel">Map</button>','<button type="button" id="gpsBtn" aria-pressed="false">GPS off</button>\n          <button type="button" id="mapTog" aria-expanded="true" aria-controls="mapsel">Map</button>')
rep('<div class="loadmsg" id="load" role="status">','<div class="gpsout" id="gpsOut" role="status" hidden></div>\n        <div class="loadmsg" id="load" role="status">')
rep('.mapside{position','''#gpsBtn{font-weight:600}
#gpsBtn[aria-pressed="true"]{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.gpsout{position:absolute;right:10px;bottom:64px;max-width:min(300px,70%);background:color-mix(in srgb,var(--panel) 94%,transparent);border:1px solid var(--line);border-radius:6px;padding:7px 10px;font-size:12.5px;line-height:1.4;font-variant-numeric:tabular-nums;pointer-events:none}
.gpsout .big{font-size:17px;font-weight:650}
.boat{fill:var(--accent);stroke:var(--panel);stroke-width:1.6}
.boatacc{fill:var(--accent);fill-opacity:.12;stroke:var(--accent);stroke-opacity:.5;stroke-width:1}
.boattrk{fill:none;stroke:var(--accent);stroke-width:2.2;stroke-linejoin:round;stroke-linecap:round;opacity:.9}
.mapside{position''')
rep("  dyn.innerHTML=s;\n}","  s+=gpsSvg();\n  dyn.innerHTML=s;\n}")
rep("if(ptr.size===1){view.cx-=(e.clientX-o[0])/view.k;","if(ptr.size===1){if(GPS.on&&GPS.follow&&Math.hypot(e.clientX-o[0],e.clientY-o[1])>2){GPS.follow=false;gpsUi();}view.cx-=(e.clientX-o[0])/view.k;")
rep("function resize(){","""const GPS={on:false,id:null,p:null,trk:[],follow:true,msg:'',lock:null,clk:null};
function gpsSvg(){
  if(!GPS.on||!GPS.p)return'';let s='';
  if(GPS.trk.length>1)s+='<path class="boattrk" d="'+GPS.trk.map((q,i)=>{const a=px({lat:q[0],lon:q[1]});return(i?'L':'M')+a[0].toFixed(1)+' '+a[1].toFixed(1);}).join('')+'"/>';
  const a=px(GPS.p),r=Math.min(400,(GPS.p.acc||0)/1852*view.k);
  if(r>12)s+='<circle class="boatacc" cx="'+a[0]+'" cy="'+a[1]+'" r="'+r.toFixed(1)+'"/>';
  s+=GPS.p.cog===null?'<circle class="boat" cx="'+a[0]+'" cy="'+a[1]+'" r="7"/>':'<path class="boat" transform="translate('+a[0].toFixed(1)+' '+a[1].toFixed(1)+') rotate('+GPS.p.cog.toFixed(0)+')" d="M0 -14L7 9L0 5L-7 9Z"/>';
  return s;
}
function gpsNowT(){ // chart time index (30 min steps from local midnight of the first day) for the present moment
  try{const f=new Intl.DateTimeFormat('en-CA',{timeZone:'America/Los_Angeles',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date()),g=k=>+f.find(x=>x.type===k).value;
    const d=(Date.UTC(g('year'),g('month')-1,g('day'))-Date.parse(DAY0+'T00:00:00Z'))/864e5,ti=Math.round(d*48+g('hour')*2+g('minute')/30);return ti>=0&&ti<NT?ti:null;}catch(e){return null;}
}
function gpsClock(){const ti=gpsNowT();if(GPS.on&&ti!==null&&ti!==st.t)setT(ti);}
function gpsUi(){
  const b=$('gpsBtn'),o=$('gpsOut');b.setAttribute('aria-pressed',GPS.on);b.textContent=!GPS.on?'GPS off':GPS.follow?'GPS ● following':'GPS · recentre';
  o.hidden=!GPS.on;if(!GPS.on)return;
  if(!GPS.p){o.textContent=GPS.msg||'Waiting for a position…';return;}
  const p=GPS.p,la=p.lat,lo=-p.lon;let h='<span class="big">'+(p.sog===null?'–':p.sog.toFixed(1))+' kn · '+(p.cog===null?'–':b3(p.cog)+'°T')+'</span><br>'+Math.floor(la)+'°'+((la%1)*60).toFixed(3)+'′N '+Math.floor(lo)+'°'+((lo%1)*60).toFixed(3)+'′W · ±'+Math.round(p.acc*3.281)+' ft';
  try{const d=depthAt(p),c=curAt(p,st.t,1),sp=Math.hypot(c[0],c[1]);h+='<br><b>'+(d===null?'no depth data':d<0?'land':d<1?'dries':Math.round(d)+' ft')+'</b>'+(sp>=0.05?' · current '+sp.toFixed(1)+' kn → '+b3(n360(deg(Math.atan2(c[0],c[1]))))+'°T':'')+fdRead(p)+rcRead(p)+exRead(p)+vmRead(p);}catch(e){}
  if(gpsNowT()===null)h+='<br>Now is outside the chart dates; time bar left as set.';
  o.innerHTML=h;
}
function gpsFix(g){
  const c=g.coords,p={lat:c.latitude,lon:c.longitude,acc:c.accuracy||0,t:g.timestamp,sog:null,cog:null},l=GPS.p;
  if(c.speed!==null&&c.speed>=0)p.sog=c.speed*1.94384;
  if(c.heading!==null&&c.heading===c.heading&&p.sog!==null&&p.sog>0.4)p.cog=n360(c.heading);
  if(l&&(p.sog===null||p.cog===null)){const dn=(p.lat-l.lat)*60,de=(p.lon-l.lon)*60*Math.cos(rad(p.lat)),d=Math.hypot(dn,de),dt=(p.t-l.t)/36e5;
    if(dt>0&&p.sog===null)p.sog=d/dt;if(p.cog===null)p.cog=d>0.004?n360(deg(Math.atan2(de,dn))):l.cog;}
  GPS.p=p;GPS.msg='';const q=GPS.trk[GPS.trk.length-1];
  if(!q||Math.hypot((p.lat-q[0])*60,(p.lon-q[1])*60*Math.cos(rad(p.lat)))>0.004){GPS.trk.push([p.lat,p.lon]);if(GPS.trk.length>6000)GPS.trk.splice(0,1000);}
  if(GPS.follow){const z=xy(p);view.cx=z[0];view.cy=z[1];}
  draw();gpsUi();
}
function gpsLock(){if(GPS.on&&navigator.wakeLock&&document.visibilityState==='visible')navigator.wakeLock.request('screen').then(l=>{GPS.lock=l;}).catch(()=>{});}
function gpsStop(){if(GPS.id!==null)navigator.geolocation.clearWatch(GPS.id);GPS.id=null;GPS.on=false;clearInterval(GPS.clk);if(GPS.lock){try{GPS.lock.release();}catch(e){}GPS.lock=null;}draw();gpsUi();}
function gpsStart(){
  GPS.on=true;GPS.follow=true;GPS.p=null;GPS.msg='';
  if(!navigator.geolocation){GPS.msg='This browser gives the page no position.';gpsUi();return;}
  GPS.id=navigator.geolocation.watchPosition(gpsFix,e=>{GPS.msg=e.code===1?'Position is blocked here. Allow location for this page; inside the Claude app it is not offered, so open the standalone page.':'No position yet ('+(e.message||'unavailable')+').';if(!GPS.p)gpsUi();},{enableHighAccuracy:true,maximumAge:1000,timeout:30000});
  gpsClock();GPS.clk=setInterval(gpsClock,30000);gpsLock();gpsUi();
}
document.addEventListener('visibilitychange',gpsLock);
$('gpsBtn').onclick=()=>{if(!GPS.on)gpsStart();else if(!GPS.follow){GPS.follow=true;if(GPS.p){const z=xy(GPS.p);view.cx=z[0];view.cy=z[1];draw();}gpsUi();}else gpsStop();};
function resize(){""")
open(F,'w').write(body);print(len(body))
