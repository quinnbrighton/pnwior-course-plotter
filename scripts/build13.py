"""Stage 13: past the end of the HRRR run, use the hourly National Weather Service forecast for each hour
instead of one fixed wind."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep("function windAt0(p,ti){const h=st.hrrr?hrAt(p,ti):null;","""function nwsAt(ti){ // hourly point forecast for the start area, between its hours
  const Rw=st.fc;if(!Rw||Rw.length<2)return null;
  if(nwsAt.src!==Rw){nwsAt.src=Rw;nwsAt.k=Rw.map(r=>(Date.parse(r.t.slice(0,10)+'T00:00:00Z')-Date.parse(DAY0+'T00:00:00Z'))/864e5*48+(+r.t.slice(11,13))*2+(+r.t.slice(14,16))/30);}
  const K=nwsAt.k;if(!(ti>=K[0]&&ti<=K[K.length-1]))return null;let i=0;while(i<K.length-2&&ti>K[i+1])i++;
  const a=Rw[i],b=Rw[i+1],f=K[i+1]>K[i]?Math.max(0,Math.min(1,(ti-K[i])/(K[i+1]-K[i]))):0;if(K[i+1]-K[i]>12)return null;
  const e=Math.sin(rad(a.dir))*(1-f)+Math.sin(rad(b.dir))*f,n=Math.cos(rad(a.dir))*(1-f)+Math.cos(rad(b.dir))*f,kn=a.kn*(1-f)+b.kn*f,g=(a.gust===null?a.kn:a.gust)*(1-f)+(b.gust===null?b.kn:b.gust)*f;
  return{d:n360(deg(Math.atan2(e,n))),kn,gust:Math.max(g,kn),nws:1};}
function windAt0(p,ti){const h=st.hrrr?(hrAt(p,ti)||nwsAt(ti)):null;""")
rep("return a&&w.hr?{d:n360(w.d+a.dd),kn:w.kn*a.sf,gust:w.gust*a.sf,hr:w.hr,adj:1}:w;}","return a&&(w.hr||w.nws)?{d:n360(w.d+a.dd),kn:w.kn*a.sf,gust:w.gust*a.sf,hr:w.hr,nws:w.nws,adj:1}:w;}")
rep("(W0.hr?'<br><small style=\"color:var(--muted)\">'+(W0.adj?'HRRR, matched to observed':'HRRR at start')+'</small>':'')","(W0.hr?'<br><small style=\"color:var(--muted)\">'+(W0.adj?'HRRR, matched to observed':'HRRR at start')+'</small>':W0.nws?'<br><small style=\"color:var(--muted)\">'+(W0.adj?'NWS hourly, matched':'NWS hourly')+'</small>':'')")
i=body.index("'The HRRR forecast does not reach '");j=body.index("so the wind is the single value set below.'",i)+len("so the wind is the single value set below.'")
body=body[:i]+"'The HRRR forecast does not reach '+tLabel(st.t)+' yet (it covers '+tLabel(HR.ti[0])+' to '+tLabel(HR.ti[HR.ti.length-1])+'). '+(W0.nws?'Until it does, the wind is the National Weather Service hourly forecast for the start area: it changes every hour but is one value across the whole chart, so the wind and shear maps are flat.':'The wind is the single value set below.')"+body[j:]
open(F,'w').write(body);print(len(body))
