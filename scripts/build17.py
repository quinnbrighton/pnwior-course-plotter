"""Stage 17: passing marks.  A mark the course barely turns at (under 30 degrees) only has to be left on its
side, so it stops being a point the fastest route must touch: the leg runs on to the next mark that is really
rounded, and the line from the passing mark to the shore behind it becomes a wall the route cannot cross."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
rep("""  for(let i=0;i<out.length;i++)if(out[i].k&&MARKS[out[i].k].temp){""","""  for(let i=1;i<out.length-1;i++){const n=out[i];if(!n.k||n.wp||(n.side!=='P'&&n.side!=='S'))continue;let a=i-1;while(a>0&&out[a].wp)a--;let b=i+1;while(b<out.length-1&&out[b].wp)b++;
    const t1=legOf(out[a].p,n.p).t,t2=legOf(n.p,out[b].p).t,tu=Math.abs(((t2-t1+540)%360)-180);if(tu<30){n.pass=1;n.thru=n360(t1+(((t2-t1+540)%360)-180)/2);}}   // a passing mark: left on its side, not rounded
  for(let i=0;i<out.length;i++)if(out[i].k&&MARKS[out[i].k].temp){""")
rep("while(j<N.length-1&&N[j].wp)j++;out.push({i,j,from:N[i].k","while(j<N.length-1&&(N[j].wp||N[j].pass))j++;out.push({i,j,from:N[i].k")
rep("function isoSeg(","""// walls the fastest route may not cross: the charted obstruction lines, and for a passing mark with no such line a ray from the mark to the shore on its wrong side
const WALL0=OBS.map(o=>{const m=Object.values(MARKS).includes(o[1]);return[o[1].lat,o[1].lon,(o[0].lon-o[1].lon)*60*CK,(o[0].lat-o[1].lat)*60,m?0.04:0];});let ISOW=WALL0;
function wallsFor(N,i,j){const W=WALL0.slice();for(let q=i+1;q<j;q++){const n=N[q];if(!n.pass||WALL0.some(w=>Math.abs(w[0]-n.p.lat)<1e-4&&Math.abs(w[1]-n.p.lon)<1e-4))continue;
    const b=n360(n.thru+(n.side==='S'?90:-90));let d=0.05;if(DEMC)for(;d<3;d+=0.03){const z=depthAt(dest(n.p,b,d));if(z!==null&&z<0)break;}else d=1.5;
    W.push([n.p.lat,n.p.lon,d*Math.sin(rad(b)),d*Math.cos(rad(b)),0.04]);}return W;}
function wallHit(la1,lo1,la2,lo2){for(const w of ISOW){const x1=(lo1-w[1])*60*CK,y1=(la1-w[0])*60,rx=(lo2-lo1)*60*CK,ry=(la2-la1)*60,wx=w[2],wy=w[3],dn=rx*wy-ry*wx;if(Math.abs(dn)<1e-12)continue;
    const t=-(x1*wy-y1*wx)/dn;if(t<0||t>1)continue;const u=((x1+t*rx)*wx+(y1+t*ry)*wy)/(wx*wx+wy*wy);if(u>w[4]&&u<=1)return true;}return false;}
function isoSeg(""")
rep("const ql=p.lat+by/60,qo=p.lon+bx/KX;","const ql=p.lat+by/60,qo=p.lon+bx/KX;if(wallHit(p.lat,p.lon,ql,qo))continue;",2)
rep("for(let k=m.i+1;k<=m.j;k++){const r=isoSeg(cur,N[k].p,","ISOW=wallsFor(N,m.i,m.j);for(let k=m.i+1;k<=m.j;k++){if(N[k].pass)continue;const r=isoSeg(cur,N[k].p,")
rep("const Fw=isoTree(ML.a,ML.b,0.04,lim,false,0);","ISOW=wallsFor(N,ML.i,ML.j);const Fw=isoTree(ML.a,ML.b,0.04,lim,false,0);")
open(F,'w').write(body);print(len(body))
