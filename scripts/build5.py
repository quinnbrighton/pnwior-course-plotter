"""Fifth build stage: set the date window and fold in the live model forecast."""
import os,json,datetime as dt
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html';P=R+'/data/processed'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
W=json.load(open(P+'/window.json'));FX=json.load(open(P+'/forecast_modes.json'))
d0=dt.date.fromisoformat(W['day0']);ND=W['days'];NT=48*ND;last=d0+dt.timedelta(days=ND-1)
lab=lambda d:d.strftime('%a ')+str(d.day)
days=[lab(d0+dt.timedelta(days=i)) for i in range(ND+3)]
tl=lambda t:days[t//48]+f' {t%48//2:02d}:{"30" if t%2 else "00"}'
rep("const POLAR=","const FX="+json.dumps(FX,separators=(',',':'))+";\nconst DAY0='"+W['day0']+"';\nconst POLAR=")
rep("const DAYS=['Fri 13','Sat 14','Sun 15','Mon 16','Tue 17'];","const DAYS="+json.dumps(days)+";")
rep('id="tm" min="0" max="143"','id="tm" min="0" max="%d"'%(NT-1))
rep("st.t=Math.max(0,Math.min(143,Math.round(+st.t||0)));","if(st.day0!==DAY0){st.day0=DAY0;st.t=20;st.fcSel=null;st.fc=WX.rows;st.fcOwn=false;hadSaved=false;}\nst.t=Math.max(0,Math.min(%d,Math.round(+st.t||0)));"%(NT-1))
rep("r.t==='2026-11-13T10:00'","r.t===DAY0+'T10:00'")
rep("st.t=(st.t+1)%144;","st.t=(st.t+1)%%%d;"%NT)
rep("Date.parse('2026-11-13T00:00:00Z')","Date.parse(DAY0+'T00:00:00Z')")
rep("if(ti>=0&&ti<=143)st.t=ti;","if(ti>=0&&ti<=%d)st.t=ti;"%(NT-1))
rep("start_date=2026-11-13&amp;end_date=2026-11-15","start_date=%s&amp;end_date=%s"%(d0,last))
rep("(Sunday midnight)","("+lab(last)+" midnight)")
if FX['k']:
    cov="Currents use the live NOAA model forecast (run %s) from %s to %s, daytime hours, and the tidal estimate at other times."%(FX['run'],tl(FX['ti'][0]),tl(FX['ti'][-1]))
else:
    cov="No live model forecast reaches this window yet, so currents are the tidal estimate throughout."
rep('A planning aid, not for navigation.</p>','A planning aid, not for navigation.</p>\n    <p class="sub">Data window: %s to %s. %s Built %s.</p>'%(lab(d0),lab(last)+last.strftime(' %b'),cov,W['built']))
# residual modes in the field
rep("const FST=FM.stn.map(","const FXQ=FX.k?new Int8Array(b64(FX.q).buffer):null;\nfunction fxCoef(ti){ // live-forecast correction amplitudes at a time, or null outside its hours\n  if(!FX.k)return null;const T=FX.ti;if(ti<T[0]||ti>T[T.length-1])return null;let i=0;while(i<T.length-2&&ti>T[i+1])i++;\n  let f=(ti-T[i])/(T[i+1]-T[i]);if(T[i+1]-T[i]>2){if(ti===T[i])f=0;else if(ti===T[i+1])f=1;else return null;}\n  return FX.coef[i].map((c,m)=>(c*(1-f)+FX.coef[i+1][m]*f)*FX.sc[m]);}\nconst FST=FM.stn.map(")
rep("function elUV(e,a){let u=0,v=0;for(let m=0;m<FM.k;m++){const o=m*2*FN;u+=a[m]*FQ[o+e];v+=a[m]*FQ[o+FN+e];}return[u,v];}","function elUV(e,a,r){let u=0,v=0;for(let m=0;m<FM.k;m++){const o=m*2*FN;u+=a[m]*FQ[o+e];v+=a[m]*FQ[o+FN+e];}if(r)for(let m=0;m<FX.k;m++){const o=m*2*FN;u+=r[m]*FXQ[o+e];v+=r[m]*FXQ[o+FN+e];}return[u,v];}")
rep("const n=st.nudge?NUD.map(q=>{const k=stnCur(q.s,ti),f=elUV(q.e,a);","const r=fxCoef(ti);\n  const n=st.nudge?NUD.map(q=>{const k=stnCur(q.s,ti),f=elUV(q.e,a,r);")
rep("  return{a,n};}","  return{a,r,n};}")
rep("const f=elUV(e,ctx.a);let W=0,dx=0,dy=0;","const f=elUV(e,ctx.a,ctx.r);let W=0,dx=0,dy=0;")
rep("  if(ctx.n.length)for(let e=0;e<FN;e++){let W=0,dx=0,dy=0;for(const q of ctx.n)","  if(ctx.r)for(let m=0;m<FX.k;m++){const a=ctx.r[m],o=m*2*FN;for(let e=0;e<FN;e++){u[e]+=a*FXQ[o+e];v[e]+=a*FXQ[o+FN+e];}}\n  if(ctx.n.length)for(let e=0;e<FN;e++){let W=0,dx=0,dy=0;for(const q of ctx.n)")
rep("$('tmOut').textContent=tLabel(st.t);","$('tmOut').textContent=tLabel(st.t)+(fxCoef(st.t)?' · live forecast':' · tidal estimate');")
rep("n+=st.useCur?' Steer is the heading","n+=fxCoef(st.t)?' Current at the start time comes from the live NOAA model forecast.':' Current at this start time is the tidal estimate; the live model forecast does not reach it.';\n  n+=st.useCur?' Steer is the heading")
open(F,'w').write(body);print(len(body))
