"""Stage 16: the chart clock steps in 15 minutes and starts at the present time (the next quarter hour) whenever
the present falls inside the chart's dates, so a reload at a mark routes the leg from now."""
import os,json,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
W=json.load(open(R+'/data/processed/window.json'));NTN=48*W['days']
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep(",TS=WIN?0.5:1;",",TS=0.5;")
rep("if(!WIN)st.t=Math.round(st.t);","")
rep("else st.t=((Math.round(t)%NT)+NT)%NT;","else{t=Math.round(t*2)/2;st.t=t>NT-1?0:Math.max(0,t);}")
rep("setInterval(()=>setT(st.t+TS),350)","setInterval(()=>setT(st.t+(WIN?0.5:1)),350)")
body,n=re.subn(r'(id="tb" min="0" max="\d+") step="1"',r'\1 step="0.5"',body);assert n==1
rep('aria-label="Back 30 minutes"','aria-label="Back 15 minutes"');rep('aria-label="Forward 30 minutes"','aria-label="Forward 15 minutes"')
rep('<output id="tbOut" for="tb"></output>','<button type="button" id="tbNow" title="Set the chart to the present time">Now</button>\n        <output id="tbOut" for="tb"></output>')
rep(".tbar{display:grid;grid-template-columns:auto auto minmax(0,1fr) auto auto;",".tbar{display:grid;grid-template-columns:auto auto minmax(0,1fr) auto auto auto;")
rep(".tbar{grid-template-columns:auto auto minmax(0,1fr) auto}",".tbar{grid-template-columns:auto auto minmax(0,1fr) auto auto}")
rep(".tbar button{width:36px;height:34px;padding:0;font-size:15px}",".tbar button{width:36px;height:34px;padding:0;font-size:15px}\n.tbar #tbNow{width:auto;padding:0 9px;font-size:13px}\n.tbar #tbNow:disabled{opacity:.5;cursor:default}")
rep("const st={mode:","""function nowT(){ // the present as a chart time (half-hour units from the first midnight), moved up to the next quarter hour; null outside the chart
  try{const f=new Intl.DateTimeFormat('en-CA',{timeZone:'America/Los_Angeles',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date()),g=k=>+f.find(x=>x.type===k).value;
    const d=(Date.UTC(g('year'),g('month')-1,g('day'))-Date.parse(DAY0+'T00:00:00Z'))/864e5,ti=Math.ceil((d*48+g('hour')*2+g('minute')/30)*2-1e-9)/2,a=WIN?WIN[0]:0,b=WIN?WIN[1]:%d;return ti>=a-0.5&&ti<=b?Math.max(a,ti):null;}catch(e){return null;}
}
const st={mode:"""%(NTN-1))
i=body.index("if(WIN&&(st.win!==WIN.join()");j=body.index("\n",i)
body=body[:j]+"\n{const n=nowT();if(n!==null)st.t=n;}   // a reload during the chart's dates starts at the present"+body[j:]
rep("function gpsNowT(){","function gpsNowT(){return nowT();}\nfunction gpsNowT0(){")
rep("$('tbPrev').onclick=","$('tbNow').onclick=()=>{const n=nowT();if(n!==null)setT(n);};$('tbNow').disabled=nowT()===null;if(nowT()===null)$('tbNow').title='The present is outside the dates on this chart';\n$('tbPrev').onclick=")
rep("'Steady forecast wind and current, no shifts, '","'Wind and current follow the forecast as the leg goes on: each step of the search uses the forecast for that moment, from 15-minute frames where the hourly run reaches and hourly ones beyond. No random shifts, '")
open(F,'w').write(body);print(len(body))
