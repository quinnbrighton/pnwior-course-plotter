import numpy as np,sys,subprocess,os,datetime as dt
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; O=S+'/ofs/h'; os.makedirs(O,exist_ok=True)
lon=np.load(S+'/ofs/lonc.npy');lat=np.load(S+'/ofs/latc.npy')
m=(lon>-122.66)&(lon<-122.28)&(lat>47.38)&(lat<47.98)
idx=np.nonzero(m)[0]; i0,i1=int(idx.min()),int(idx.max()); rel=idx-i0
np.save(S+'/ofs/sel_lon.npy',lon[idx]);np.save(S+'/ofs/sel_lat.npy',lat[idx])
jobs=[]
d=dt.date(2026,10,26)
while d<=dt.date(2026,11,9):
    for r in (3,9,15,21):
        for n in range(1,7):
            jobs.append((d,r,n))
    d+=dt.timedelta(days=1)
def get(j):
    d,r,n=j; name=f'{d:%Y%m%d}_{r:02d}_{n}'
    out=f'{O}/{name}.npz'
    if os.path.exists(out): return 'have'
    u=f"https://opendap.co-ops.nos.noaa.gov/thredds/dodsC/NOAA/SSCOFS/MODELS/{d:%Y/%m/%d}/sscofs.t{r:02d}z.{d:%Y%m%d}.fields.n{n:03d}.nc.dods?time,u%5B0%5D%5B0%5D%5B{i0}:{i1}%5D,v%5B0%5D%5B0%5D%5B{i0}:{i1}%5D"
    for attempt in range(3):
        b=subprocess.run(['curl','-sS','-m','180',u],capture_output=True).stdout
        k=b.find(b'Data:\n')
        if k<0: continue
        try:
            o=k+6
            c=int.from_bytes(b[o:o+4],'big'); t=np.frombuffer(b,'>f8',c,o+8)[0]; o+=8+8*c
            c=int.from_bytes(b[o:o+4],'big'); U=np.frombuffer(b,'>f4',c,o+8); o+=8+4*c
            c=int.from_bytes(b[o:o+4],'big'); V=np.frombuffer(b,'>f4',c,o+8)
            if len(U)!=i1-i0+1 or len(V)!=len(U): continue
            np.savez(out,t=t,u=U[rel].astype('f4'),v=V[rel].astype('f4')); return 'ok'
        except Exception as e: pass
    return 'FAIL '+name
with ThreadPoolExecutor(6) as ex:
    res=list(ex.map(get,jobs))
import collections; print(collections.Counter(r.split()[0] for r in res)); print([r for r in res if r.startswith('FAIL')][:20])
