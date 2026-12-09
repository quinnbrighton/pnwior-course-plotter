"""Ninth build stage: slim the embedded data so the page loads faster.

- current field: drop model cells west of the racing basin, keep the leading modes
- live forecast correction: keep the modes carrying 97% of its energy
- depth grid: crop to the racing basin
- chart: drop the depth-band polygons the page no longer draws
"""
import os,json,base64,io,gzip
import numpy as np
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/pnwior-course-plotter.html'
body=open(F).read();before=len(body)
def get(name):
    a=body.index('\nconst '+name+'=')+1;b=body.index('\n',a);return a,b,json.loads(body[a+len('const '+name+'='):b].rstrip(';'))
def put(name,obj):
    global body
    a,b,_=get(name);body=body[:a]+'const '+name+'='+json.dumps(obj,separators=(',',':'))+';'+body[b:]
LONW=-122.585          # keep cells east of here (drops Port Orchard, Liberty Bay, Dyes Inlet)
_,_,FM=get('FM');N=FM['n'];pos=np.frombuffer(base64.b64decode(FM['pos']),'<u2');lon=FM['lon0']+pos[:N]/65535*(FM['lon1']-FM['lon0'])
keep=lon>=LONW;KM=10
Q=np.frombuffer(base64.b64decode(FM['q']),'i1').reshape(FM['k'],2,N)[:KM][:,:,keep]
FM.update(n=int(keep.sum()),k=KM,sc=FM['sc'][:KM],c=[r[:KM] for r in FM['c']],q=base64.b64encode(Q.tobytes()).decode(),pos=base64.b64encode(np.concatenate([pos[:N][keep],pos[N:][keep]]).astype('<u2').tobytes()).decode())
put('FM',FM)
_,_,FX=get('FX')
if FX['k']:
    co=np.array(FX['coef']);en=(co**2).sum(0);K=int(np.searchsorted(np.cumsum(en)/en.sum(),0.97)+1);K=min(max(K,4),FX['k'])
    Q2=np.frombuffer(base64.b64decode(FX['q']),'i1').reshape(FX['k'],2,N)[:K][:,:,keep]
    FX.update(k=K,sc=FX['sc'][:K],coef=[r[:K] for r in FX['coef']],q=base64.b64encode(Q2.tobytes()).decode());put('FX',FX)
    print('forecast modes kept',K,'of',len(en),'energy',round(float(en[:K].sum()/en.sum()),3))
_,_,DEM=get('DEM');im=Image.open(io.BytesIO(base64.b64decode(DEM['png'].split(',')[1])))
x0,x1,y0,y1=-122.60,-122.30,47.40,47.96;sx=DEM['w']/(DEM['x1']-DEM['x0']);sy=DEM['h']/(DEM['y1']-DEM['y0'])
c0,c1=round((x0-DEM['x0'])*sx),round((x1-DEM['x0'])*sx);r0,r1=round((DEM['y1']-y1)*sy),round((DEM['y1']-y0)*sy)
buf=io.BytesIO();im.crop((c0,r0,c1,r1)).save(buf,'PNG',optimize=True)
put('DEM',dict(w=c1-c0,h=r1-r0,x0=DEM['x0']+c0/sx,x1=DEM['x0']+c1/sx,y0=DEM['y1']-r1/sy,y1=DEM['y1']-r0/sy,png='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()))
_,_,CH=get('CHART')
for k in ('d2','d5','d10'):CH.pop(k,None)
put('CHART',CH)
open(F,'w').write(body)
print('cells',N,'->',int(keep.sum()),'| page MB',round(before/1e6,2),'->',round(len(body)/1e6,2),'| gzipped MB',round(len(gzip.compress(body.encode(),6))/1e6,2))
