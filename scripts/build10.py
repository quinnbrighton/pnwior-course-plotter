"""Tenth build stage: move the heavy data out of the page so it paints first and loads currents after.

Writes pnwior-field.json (current field and live forecast) and pnwior-depth.png
(depth grid) next to the page; both must be published alongside it.
"""
import os,json,base64
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read()
def rep(a,b,count=1):
    global body
    n=body.count(a); assert n>=1 and (count==0 or n==count),(a[:70],n); body=body.replace(a,b)
def take(name):
    global body
    a=body.index('\nconst '+name+'=')+1;b=body.index('\n',a);obj=json.loads(body[a+len('const '+name+'='):b].rstrip(';'));return a,b,obj
a,b,FM=take('FM');stub=dict(FM,n=0,k=0,c=[],sc=[],pos='',q='');body=body[:a]+'let FM='+json.dumps(stub,separators=(',',':'))+';'+body[b:]
a,b,FX=take('FX');stub=dict(FX,k=0,coef=[],sc=[],q='');body=body[:a]+'let FX='+json.dumps(stub,separators=(',',':'))+';'+body[b:]
json.dump(dict(FM=FM,FX=FX),open(R+'/pnwior-field.json','w'),separators=(',',':'))
a,b,DEM=take('DEM');open(R+'/pnwior-depth.png','wb').write(base64.b64decode(DEM['png'].split(',')[1]));DEM['png']='pnwior-depth.png'
body=body[:a]+'const DEM='+json.dumps(DEM,separators=(',',':'))+';'+body[b:]
i=body.index("const FN=FM.n,FQ=new Int8Array(b64(FM.q).buffer)");j=body.index("function nearEl(p,maxNm){")
body=body[:i]+r'''const HBX=0.004,HBY=0.0027;
let FN=0,FQ=new Int8Array(0),FLON=new Float32Array(0),FLAT=new Float32Array(0),HNX=1,HNY=1,HST=new Int32Array(2),HEL=new Int32Array(0),FXQ=null,FST=[],NUD=[];
function initField(){ // (re)build the lookup tables from FM and FX; runs once empty, then again when the data file arrives
  FN=FM.n;FQ=new Int8Array(b64(FM.q).buffer);FLON=new Float32Array(FN);FLAT=new Float32Array(FN);
  const p=new Uint16Array(b64(FM.pos).buffer);for(let i=0;i<FN;i++){FLON[i]=FM.lon0+p[i]/65535*(FM.lon1-FM.lon0);FLAT[i]=FM.lat0+p[FN+i]/65535*(FM.lat1-FM.lat0);}
  HNX=Math.ceil((FM.lon1-FM.lon0)/HBX)+1;HNY=Math.ceil((FM.lat1-FM.lat0)/HBY)+1;HST=new Int32Array(HNX*HNY+1);HEL=new Int32Array(FN);
  const cell=i=>Math.floor((FLAT[i]-FM.lat0)/HBY)*HNX+Math.floor((FLON[i]-FM.lon0)/HBX);for(let i=0;i<FN;i++)HST[cell(i)+1]++;for(let c=0;c<HNX*HNY;c++)HST[c+1]+=HST[c];const fill=HST.slice(0,HNX*HNY);for(let i=0;i<FN;i++)HEL[fill[cell(i)]++]=i;
  FXQ=FX.k?new Int8Array(b64(FX.q).buffer):null;FST=FM.stn.map(id=>CUR.find(c=>c.id===id));
  NUD=CUR.filter(c=>c.depth<=40).map(c=>({s:c,e:nearEl(c,0.3)})).filter(q=>q.e>=0);   // near-surface stations only
}
'''+body[j:]
rep("const FXQ=FX.k?new Int8Array(b64(FX.q).buffer):null;\n","")
rep("const FST=FM.stn.map(id=>CUR.find(c=>c.id===id));\n","")
rep("const NUD=CUR.filter(c=>c.depth<=40).map(c=>({s:c,e:nearEl(c,0.3)})).filter(q=>q.e>=0);   // near-surface stations only\n","initField();\n")
rep("{const pc=t=>(t/(NT-1)*100).toFixed(2)+'%';let h='';","function tbBuild(){const pc=t=>(t/(NT-1)*100).toFixed(2)+'%';let h='';")
rep("$('tbCov').innerHTML=c;}","$('tbCov').innerHTML=c;}\ntbBuild();")
rep('<div class="rose" id="rose"></div>','<div class="rose" id="rose"></div>\n        <div class="loadmsg" id="load" role="status">Loading currents…</div>')
rep('.fld{stroke','.loadmsg{position:absolute;left:50%;top:10px;transform:translateX(-50%);background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:5px 10px;font-size:12.5px;max-width:60%;text-align:center}\n.fld{stroke')
i=body.rindex('</script>')
body=body[:i]+r'''fetch('pnwior-field.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json();}).then(d=>{FM=d.FM;FX=d.FX;initField();PAIRS=null;SPD=null;FCACHE=null;CTXC.clear();tbBuild();$('load').hidden=true;renderAll();})
  .catch(()=>{$('load').textContent='The current field did not load, so currents are off. Reload the page to try again.';});
'''+body[i:]
open(F,'w').write(body)
print('page MB',round(len(body)/1e6,2),'field MB',round(os.path.getsize(R+'/pnwior-field.json')/1e6,2),'depth MB',round(os.path.getsize(R+'/pnwior-depth.png')/1e6,2))
