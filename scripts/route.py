import numpy as np,tifffile,json,sys,math
from PIL import Image,ImageDraw
from skimage.graph import MCP_Geometric
from skimage.draw import line as skline
from scipy import ndimage as ndi
S=sys.argv[1]
e=tifffile.imread(S+'/ofs/dem.tif').astype('f4'); H,W=e.shape
X0,Y1=-122.76,48.02; D=1/3600
dep=(-e-1.1)*3.28084
ch=json.load(open(S+'/chart.json'))
def rings(ps):
    for rs in ps:
        out=[]
        for a in rs:
            x=y=0;pts=[]
            for i in range(0,len(a),2):
                x+=a[i];y+=a[i+1];pts.append(((x/1e5-X0)/D,(Y1-y/1e5)/D))
            out.append(pts)
        yield out
def raster(ps):
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
    for rs in rings(ps):
        d.polygon(rs[0],fill=1,outline=1)
        for h in rs[1:]: d.polygon(h,fill=0)
    return np.array(im,bool)
land=raster(ch['land']); shoal=raster(ch['dry'])|raster(ch['d2'])
dm=lambda d,m:d+m/60
def rc(p): return (int(round((Y1-p[0])/D)),int(round((p[1]-X0)/D)))
hz=np.zeros((H,W),bool)
for x,y,k,v in ch['haz']:
    c=int((x-X0)/D);r=int((Y1-y)/D)
    if 0<=r<H and 0<=c<W: hz[max(0,r-2):r+3,max(0,c-3):c+4]=True
dry=raster(ch['dry']); d2=raster(ch['d2'])
OBSL=[((dm(47,39.72),-dm(122,26.14)),(dm(47,39.60),-dm(122,26.47))),((dm(47,35.02),-dm(122,28.75)),(dm(47,34.98),-dm(122,28.54))),((dm(47,37.29),-dm(122,29.44)),(47.61224,-122.48573))]
ob=np.zeros((H,W),bool)
for a,bq in OBSL:
    r0,c0=rc(a);r1,c1=rc(bq); rr,cc=skline(r0,c0,r1,c1); ob[rr,cc]=True
ob=ndi.binary_dilation(ob,structure=np.ones((3,3),bool))
SAFE={}
for thr in (15,12,9,6):
    u=(dep<thr)|land|dry|hz|ob
    if thr==15: u|=d2
    s=~ndi.binary_dilation(u,structure=np.ones((3,3),bool)) if thr==15 else ~u
    SAFE[thr]=s
safe=SAFE[15]
lab,n=ndi.label(safe,structure=np.ones((3,3)))
dm=lambda d,m:d+m/60
MK={'S':(dm(47,41.25),-dm(122,25.0)),'R':(dm(47,46.50),-dm(122,24.37)),'T':(dm(47,44.35),-dm(122,28.06)),'W':(dm(47,39.60),-dm(122,26.47)),'K':(dm(47,35.66),-dm(122,28.82)),'D':(dm(47,35.93),-dm(122,23.27)),'1':(dm(47,54.49),-dm(122,26.28)),'2':(dm(47,26.88),-dm(122,22.85)),'3':(dm(47,34.98),-dm(122,28.54)),'4':(47.5375,-122.4925)}
def ll(r,c): return (round(Y1-r*D,5),round(X0+c*D,5))
main=lab[rc(MK['S'])]; safe&=(lab==main)
print('safe frac',safe.mean().round(3),'S safe',safe[rc(MK['S'])])
CK=math.cos(math.radians(47.7)); NMR=D*60; NMC=D*60*CK   # nm per row, per col
def nearest_safe(p):
    r,c=rc(p)
    if safe[r,c]: return (r,c)
    R=150; sub=safe[r-R:r+R+1,c-R:c+R+1]; rr,cc=np.nonzero(sub)
    d=((rr-R)*NMR)**2+((cc-R)*NMC)**2; i=d.argmin(); return (r-R+rr[i],c-R+cc[i])
for k,p in MK.items():
    r,c=rc(p); ns=nearest_safe(p); print(k,'depth_ft',round(float(dep[r,c]),1),'safe',bool(safe[r,c]),'nearest safe nm',round(math.hypot((ns[0]-r)*NMR,(ns[1]-c)*NMC),3))
def brg(a,b): # true bearing from a to b (lat,lon)
    dN=(b[0]-a[0])*60;dE=(b[1]-a[1])*60*CK; return math.degrees(math.atan2(dE,dN))%360
def ray(p,b,l0,l1):
    a=math.radians(b)
    p0=(p[0]+l0*math.cos(a)/60,p[1]+l0*math.sin(a)/60/CK);p1=(p[0]+l1*math.cos(a)/60,p[1]+l1*math.sin(a)/60/CK)
    r0,c0=rc(p0);r1,c1=rc(p1); rr,cc=skline(r0,c0,r1,c1); m=(rr>=0)&(rr<H)&(cc>=0)&(cc<W); return rr[m],cc[m]
def blockmask(rays):
    m=np.zeros((H,W),bool)
    for rr,cc in rays: m[rr,cc]=True
    return ndi.binary_dilation(m,structure=np.ones((3,3),bool)) if rays else m
def window(pts,pad=260):
    rs=[p[0] for p in pts];cs=[p[1] for p in pts]
    return max(0,min(rs)-pad),min(H,max(rs)+pad),max(0,min(cs)-int(pad*1.5)),min(W,max(cs)+int(pad*1.5))
def mcp(free,start,win):
    r0,r1,c0,c1=win; cost=np.where(free[r0:r1,c0:c1],1.0,-1.0)
    m=MCP_Geometric(cost,fully_connected=True,sampling=(NMR,NMC)); cum,_=m.find_costs([(start[0]-r0,start[1]-c0)]); return m,cum
def los(free,a,b):
    rr,cc=skline(a[0],a[1],b[0],b[1]); return bool(free[rr,cc].all())
def simplify(free,path):
    out=[path[0]];i=0
    while i<len(path)-1:
        lo,hi=i+1,len(path)-1
        j=i+1
        # farthest visible via stepping back from the end
        k=len(path)-1
        while k>i+1 and not los(free,path[i],path[k]): k-= max(1,(k-i)//8)
        out.append(path[k]);i=k
    return out
COURSES={3:[('S',),('R','P'),('T','P'),('W','P'),('S',)],4:[('Q',),('K','P'),('W','S'),('S',)],5:[('S',),('W','P'),('K','P'),('W','S'),('S',)],6:[('S',),('W','P'),('K','P'),('D','P'),('W','S'),('S',)],7:[('Q',),('K','P'),('D','P'),('W','S'),('S',)],8:[('S',),('1','P'),('S',)],9:[('S',),('1','P'),('W','P'),('S',)],10:[('S',),('W','P'),('1','P'),('S',)],11:[('S',),('W','P'),('2','P'),('W','S'),('S',)],12:[('S',),('W','P'),('3','S'),('4','P'),('W','S'),('S',)]}
def P(k): return MK['S'] if k=='Q' else MK[k]
gcache={}
def rounding(Ak,Mk,Bk,side):
    key=(Ak,Mk,Bk,side)
    if key in gcache: return gcache[key]
    A,M,B=P(Ak),MK[Mk],P(Bk); bA,bB=brg(M,A),brg(M,B)
    if side=='P':
        sw=(bA-bB)%360
        if sw<25 or Ak==Bk: sw=sw%360+ (360 if sw<25 else 0)
        mid=(bA-sw/2)%360; bin_,bout=(mid-90)%360,(mid+90)%360
    else:
        sw=(bB-bA)%360
        if sw<25: sw+=360
        mid=(bA+sw/2)%360; bin_,bout=(mid+90)%360,(mid-90)%360
    big=Mk=='4'
    Bin=blockmask([ray(M,bin_,0,5)]);Bout=blockmask([ray(M,bout,0,5)])
    As,Bs=nearest_safe(A),nearest_safe(B)
    res=None
    for thr in (15,12,9,6):
        sf=SAFE[thr]
        gr,gc=ray(M,mid,0.045,3.0)
        ok=sf[gr,gc]
        if not ok.any(): continue
        f=int(np.argmax(ok)); dist=np.hypot((gr-gr[f])*NMR,(gc-gc[f])*NMC)
        sel=ok&(np.arange(len(gr))>=f)&(dist<=(0.3 if big else 0.1)); gr2,gc2=gr[sel],gc[sel]
        win=window([As,Bs,rc(M),(gr2.min(),gc2.min()),(gr2.max(),gc2.max())])
        fi=sf&~Bin; fo=sf&~Bout
        for q in (As,Bs): fi[q]=True; fo[q]=True
        _,ci=mcp(fi,As,win); _,co=mcp(fo,Bs,win)
        r0,r1,c0,c1=win; tot=ci[gr2-r0,gc2-c0]+co[gr2-r0,gc2-c0]
        i=int(np.argmin(tot))
        if np.isfinite(tot[i]):
            g=(int(gr2[i]),int(gc2[i])); res=dict(g=g,Bin=Bin,Bout=Bout,thr=thr,noside=False,off=math.hypot((g[0]-rc(M)[0])*NMR,(g[1]-rc(M)[1])*NMC)); break
    if res is None:
        g=nearest_safe(M); Z=np.zeros((H,W),bool); res=dict(g=g,Bin=Z,Bout=Z,thr=15,noside=True,off=math.hypot((g[0]-rc(M)[0])*NMR,(g[1]-rc(M)[1])*NMC))
    gcache[key]=res; return res
def segment(a,b,blocks,thr0):
    for thr in [t for t in (15,12,9,6) if t<=thr0]:
        free=SAFE[thr].copy()
        for m in blocks: free&=~m
        free[a]=True;free[b]=True
        win=window([a,b],pad=330)
        m,cum=mcp(free,a,win); r0,r1,c0,c1=win
        try: tb=m.traceback((b[0]-r0,b[1]-c0))
        except ValueError: continue
        path=[(r+r0,c+c0) for r,c in tb]
        sp=simplify(free,path)
        d=sum(math.hypot((sp[i+1][0]-sp[i][0])*NMR,(sp[i+1][1]-sp[i][1])*NMC) for i in range(len(sp)-1))
        rr=np.concatenate([skline(sp[i][0],sp[i][1],sp[i+1][0],sp[i+1][1])[0] for i in range(len(sp)-1)]);cc=np.concatenate([skline(sp[i][0],sp[i][1],sp[i+1][0],sp[i+1][1])[1] for i in range(len(sp)-1)])
        return sp,d,thr,float(dep[rr,cc].min())
    return [a,b],math.hypot((b[0]-a[0])*NMR,(b[1]-a[1])*NMC),0,float('nan')
out={}
for cid,seq in COURSES.items():
    nodes=[];R=[None]*len(seq);notes=[]
    for i in range(1,len(seq)-1):
        R[i]=rounding(seq[i-1][0],seq[i][0],seq[i+1][0],seq[i][1])
    pts=[];total=0
    for i in range(len(seq)-1):
        a=nearest_safe(P(seq[i][0])) if R[i] is None else R[i]['g']
        b=nearest_safe(P(seq[i+1][0])) if R[i+1] is None else R[i+1]['g']
        blocks=[];thr0=15
        if R[i] is not None: blocks.append(R[i]['Bout']);thr0=min(thr0,R[i]['thr'])
        if R[i+1] is not None: blocks.append(R[i+1]['Bin']);thr0=min(thr0,R[i+1]['thr'])
        sp,d,thr,mind=segment(a,b,blocks,thr0); total+=d
        notes.append((seq[i][0]+'>'+seq[i+1][0],thr,round(mind,1),round(d,2)))
        if i==0: pts.append(dict(m=seq[0][0]))
        for q in sp[1:-1]: pts.append(dict(p=ll(*q)))
        last=dict(m=seq[i+1][0])
        if R[i+1] is not None:
            last['g']=ll(*b); last['s']=seq[i+1][1]
            if R[i+1]['noside']: last['x']=1
        if thr!=15: last['d']=thr
        pts.append(last)
    out[cid]=pts
    print(cid,'routed nm',round(total,2),'nodes',len(pts),notes,[(seq[k][0],round(R[k]['off'],3),R[k]['thr'],R[k]['noside']) for k in range(len(seq)) if R[k] is not None])
json.dump(out,open(S+'/routes.json','w'),separators=(',',':'))
print(json.dumps(out[12]))
