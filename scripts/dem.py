import numpy as np,tifffile,json,sys,io,base64
from PIL import Image
S=sys.argv[1]
e=tifffile.imread(S+'/ofs/dem.tif').astype('f4')
H,W=e.shape; X0,X1,Y0,Y1=-122.76,-122.20,47.36,48.02
print(e.shape,np.isnan(e).sum(),(e<-1e4).sum(),e.min(),e.max())
ch=json.load(open(S+'/chart.json'))
d=[]
for x,y,z in ch['snd']:
    c=int((x-X0)/(X1-X0)*W); r=int((Y1-y)/(Y1-Y0)*H)
    if 0<=c<W and 0<=r<H: d.append((z,e[r,c]))
d=np.array(d); s=d[:,0]; el=d[:,1]
for lo,hi in ((0,5),(5,20),(20,60),(60,300)):
    m=(s>=lo)&(s<hi); r=el[m]+s[m]; print(lo,hi,m.sum(),'median(elev+sounding)',np.median(r).round(2),'IQR',np.percentile(r,[25,75]).round(2))
OFF=1.1
dep=(-e-OFF)*3.28084
code=np.where(dep<-11.5,255,np.where(dep<0,0,np.minimum(254,1+np.round(np.sqrt(np.maximum(dep,0))*8)))).astype('u1')
im=Image.fromarray(code,'L'); b=io.BytesIO(); im.save(b,'PNG',optimize=True); print('png',len(b.getvalue()))
open(S+'/dem.png','wb').write(b.getvalue())
json.dump(dict(w=W,h=H,x0=X0,x1=X1,y0=Y0,y1=Y1,png='data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()),open(S+'/dem.json','w'))
