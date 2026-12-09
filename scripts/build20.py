"""Stage 20: time markers on the remaining tracks: every Monte Carlo winning track, and the boat's own GPS track."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep("function schedSim(){","""function mcDots(){ // a small dot on every Monte Carlo track at each time step, with the time written once at the middle of the group
  if(!(MC&&MC.wins&&MC.wins.length&&MC.key===mcKey()&&st.vis.includes(st.focus)))return'';let T=0;MC.wins.forEach(w=>{const e=w.pts[w.pts.length-1];if(e&&e[4]>T)T=e[4];});T/=60;
  const iv=T>=30?15:T>=12?5:2;let s='';for(let m=iv;m<T-0.5&&m<=iv*40;m+=iv){let sx=0,sy=0,n=0;MC.wins.forEach(w=>{const a=trkAt(w.pts,m*60);if(!a)return;const q=px(a);s+='<circle class="mcD" cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="2.4"/>';sx+=q[0];sy+=q[1];n++;});
    if(n)s+='<text class="mcDT halo" x="'+(sx/n).toFixed(1)+'" y="'+(sy/n-7).toFixed(1)+'">'+m+' min</text>';}return s;}
function schedSim(){""")
rep("  s+=cmpSvg();\n","  s+=mcDots()+cmpSvg();\n")
rep(".cmpI{fill:var(--ink)",".mcD{fill:var(--ink);stroke:var(--panel);stroke-width:.8;opacity:.85}.mcDT{fill:var(--ink);font-size:10.5px;font-weight:700;text-anchor:middle}\n.gpsD{fill:var(--panel);stroke:var(--accent);stroke-width:2}.gpsDT{fill:var(--accent);font-size:10.5px;font-weight:700;text-anchor:middle}\n.cmpI{fill:var(--ink)")
# GPS track: keep the time of each point and mark every quarter hour of clock time
rep("GPS.trk.push([p.lat,p.lon]);","GPS.trk.push([p.lat,p.lon,p.t]);")
rep("""  const a=px(GPS.p),r=Math.min(400,(GPS.p.acc||0)/1852*view.k);""","""  {const fm=new Intl.DateTimeFormat('en-GB',{timeZone:'America/Los_Angeles',hour:'2-digit',minute:'2-digit',hourCycle:'h23'});
    for(let i=1;i<GPS.trk.length;i++){const u=GPS.trk[i-1],v=GPS.trk[i];if(!u[2]||!v[2])continue;const b=Math.floor(v[2]/900000);if(b===Math.floor(u[2]/900000))continue;const tb=b*900000,f=v[2]>u[2]?(tb-u[2])/(v[2]-u[2]):1,q=px({lat:u[0]+(v[0]-u[0])*f,lon:u[1]+(v[1]-u[1])*f});
      s+='<circle class="gpsD" cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="4"/><text class="gpsDT halo" x="'+q[0].toFixed(1)+'" y="'+(q[1]-8).toFixed(1)+'">'+fm.format(new Date(tb))+'</text>';}}
  const a=px(GPS.p),r=Math.min(400,(GPS.p.acc||0)/1852*view.k);""")
open(F,'w').write(body);print(len(body))
