"""Stage 14: when the update was run with --next18, limit the time bar to the hours the newest hourly HRRR
run reaches and step it in 15 minutes."""
import os,json,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
W=json.load(open(R+'/data/processed/window.json'));WIN=W.get('win')
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep("const st={mode:","const WIN="+json.dumps(WIN)+",TS=WIN?0.5:1;   // chart window in half-hour units and the time bar's step\nconst st={mode:")
body,n=re.subn(r"st\.t=Math\.max\(0,Math\.min\((\d+),Math\.round\(\+st\.t\|\|0\)\)\);",lambda m:"st.t=Math.max(0,Math.min("+m.group(1)+",Math.round((+st.t||0)*2)/2));if(!WIN)st.t=Math.round(st.t);",body);assert n==1
rep("function setT(t){st.t=((Math.round(t)%NT)+NT)%NT;","function setT(t){if(WIN){t=Math.round(t*2)/2;st.t=t>WIN[1]?WIN[0]:Math.max(WIN[0],t);}else st.t=((Math.round(t)%NT)+NT)%NT;")
rep("setInterval(()=>setT(st.t+1),350)","setInterval(()=>setT(st.t+TS),350)")
rep("$('tbPrev').onclick=()=>setT(Math.max(0,st.t-1));$('tbNext').onclick=()=>setT(Math.min(NT-1,st.t+1));","$('tbPrev').onclick=()=>setT(Math.max(0,st.t-TS));$('tbNext').onclick=()=>setT(Math.min(WIN?WIN[1]:NT-1,st.t+TS));")
rep("function tbBuild(){","function tbBuild(){if(WIN)return tbWin();")
rep("tbBuild();\n","""function tbWin(){const tb=$('tb'),a=WIN[0],b=WIN[1],pc=t=>((Math.max(a,Math.min(b,t))-a)/(b-a)*100).toFixed(2)+'%';tb.min=a;tb.max=b;tb.step=0.5;
  $('tbPrev').setAttribute('aria-label','Back 15 minutes');$('tbNext').setAttribute('aria-label','Forward 15 minutes');
  let h='';for(let t=Math.ceil(a/6)*6;t<=b-2;t+=6)h+='<span style="left:'+pc(t)+'">'+(t%48===0||t-6<a?tLabel(t):tLabel(t).slice(-5))+'</span>';$('tbDays').innerHTML=h;
  let c='';if(FX.k){let s0=FX.ti[0],p=s0;FX.ti.concat([1e9]).slice(1).forEach(t=>{if(t-p>2){if(p>=a&&s0<=b)c+='<span style="left:'+pc(s0)+';width:'+(parseFloat(pc(p))-parseFloat(pc(s0))).toFixed(2)+'%"></span>';s0=t;}p=t;});}$('tbCov').innerHTML=c;}
tbBuild();
""")
i=body.index("st.t=Math.max(0,Math.min(");j=body.index("\n",i)
body=body[:j]+"\nif(WIN&&(st.win!==WIN.join()||st.t<WIN[0]||st.t>WIN[1])){st.t=WIN[0];st.win=WIN.join();st.hrrr=true;}"+body[j:]
if WIN:
    import datetime as dt
    d0=dt.date.fromisoformat(W['day0']);lab=lambda t:(d0+dt.timedelta(days=int(t//48))).strftime('%a %d')+' %02d:%02d'%(int(t%48//2),int(t%2*30))
    body=body.replace(', daytime hours, and the tidal',' and the tidal',1)
    body,n=re.subn(r"Data window: [^.]*\.","Showing only the hours the newest hourly forecast reaches: "+lab(WIN[0])+" to "+lab(WIN[1])+", with HRRR wind every 15 minutes (run "+str(W.get('hrun'))+").",body,count=1);assert n==1
open(F,'w').write(body);print(len(body),WIN)
