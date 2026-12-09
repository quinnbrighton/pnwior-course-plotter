import fiona,sys,glob,json,warnings,collections,math
from shapely.geometry import shape,box,mapping,Point
from shapely.ops import unary_union
from shapely.validation import make_valid
warnings.filterwarnings('ignore')
S=sys.argv[1]
B=box(-122.80,47.30,-122.15,48.02)
C=box(-122.7,47.4,-122.1,48.0)
def cells(pref): return sorted(glob.glob(f'{S}/enc/{pref}*/ENC_ROOT/*/*.000'))
def feats(f,l):
    try:
        if l not in fiona.listlayers(f): return
        with fiona.open(f,layer=l) as s:
            for ft in s:
                if ft['geometry'] is None: continue
                try:
                    g=shape(ft['geometry'])
                    if not g.is_valid: g=make_valid(g)
                except Exception: continue
                yield dict(ft['properties']),g
    except Exception as e: print('ERR',f[-12:],l,e,file=sys.stderr)
def polys(g):
    if g.is_empty: return []
    if g.geom_type=='Polygon': return [g]
    if g.geom_type in('MultiPolygon','GeometryCollection'): return [p for x in g.geoms for p in polys(x)]
    return []
def lines(g):
    if g.is_empty: return []
    if g.geom_type=='LineString': return [g]
    if g.geom_type in('MultiLineString','GeometryCollection'): return [p for x in g.geoms for p in lines(x)]
    return []
def enc_ring(c):
    out=[];px=py=0
    for x,y in c:
        ix,iy=round(x*1e5),round(y*1e5)
        if out and ix==px and iy==py: continue
        out+= [ix-px,iy-py]; px,py=ix,iy
    return out
def enc_poly(g,tol,minarea=2e-8):
    g=g.intersection(B).simplify(tol,preserve_topology=True)
    out=[]
    for p in polys(g):
        if p.area<minarea: continue
        rings=[enc_ring(p.exterior.coords)]+[enc_ring(r.coords) for r in p.interiors if abs(shapely_area(r))>minarea]
        out.append(rings)
    return out
def shapely_area(r):
    from shapely.geometry import Polygon
    return Polygon(r).area
U4,U3=cells('US4'),cells('US3')
out={}
# land
l4=unary_union([g for f in U4 for p,g in feats(f,'LNDARE') if g.geom_type in('Polygon','MultiPolygon')])
l3=unary_union([g for f in U3 for p,g in feats(f,'LNDARE') if g.geom_type in('Polygon','MultiPolygon')])
land=unary_union([l4.intersection(C),l3.difference(C)])
out['land']=enc_poly(land,0.00006)
# depth classes by shallowest possible value
def cls(p):
    a=p.get('DRVAL1'); 
    if a is None: return None
    if a<0: return 'dry'
    if a<3.6: return 'd2'
    if a<9.1: return 'd5'
    if a<18.2: return 'd10'
    return None
dc=collections.defaultdict(list)
for f in U4:
    for p,g in feats(f,'DEPARE'):
        k=cls(p)
        if k: dc[k].append(g.intersection(C))
for f in U3:
    for p,g in feats(f,'DEPARE'):
        k=cls(p)
        if k: dc[k].append(g.difference(C))
for k in ('dry','d2','d5','d10'):
    out[k]=enc_poly(unary_union(dc[k]),0.00008,5e-8)
# traffic scheme
def collect(layer,keep=lambda p:True):
    gs=[g.intersection(C) for f in U4 for p,g in feats(f,layer) if keep(p)]+[g.difference(C) for f in U3 for p,g in feats(f,layer) if keep(p)]
    return gs
out['sep']=enc_poly(unary_union(collect('TSEZNE')),0.00005,1e-9)
out['prec']=enc_poly(unary_union(collect('PRCARE')),0.00005,1e-9)
lanes=[]
for f in U4:
    for p,g in feats(f,'TSSLPT'):
        g=g.intersection(B)
        for q in polys(g):
            c=q.representative_point()
            lanes.append(dict(o=p.get('ORIENT'),c=[round(c.x,5),round(c.y,5)],r=[enc_ring(q.simplify(0.00005).exterior.coords)]))
for f in U3:
    for p,g in feats(f,'TSSLPT'):
        g=g.difference(C).intersection(B)
        for q in polys(g):
            if q.area<1e-7: continue
            c=q.representative_point()
            lanes.append(dict(o=p.get('ORIENT'),c=[round(c.x,5),round(c.y,5)],r=[enc_ring(q.simplify(0.00005).exterior.coords)]))
out['lanes']=lanes
fer=[]
for f in U4:
    for p,g in feats(f,'FERYRT'):
        for l in lines(g.intersection(B)): fer.append(enc_ring(l.simplify(0.0001).coords))
out['ferry']=fer
# soundings thinned
grid={}
for f in U4:
    for p,g in feats(f,'SOUNDG'):
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            x,y,z=q.x,q.y,q.z
            if not B.contains(Point(x,y)): continue
            k=(round(x/0.006),round(y/0.004))
            if k not in grid or z<grid[k][2]: grid[k]=(x,y,z)
out['snd']=[[round(x,5),round(y,5),round(z,1)] for x,y,z in grid.values()]
# aids to navigation
ALL=cells('US5')+U4+[f for f in U3]
def band(f): return int(f.split('/')[-1][2])
lights=[]
for f in ALL:
    for p,g in feats(f,'LIGHTS'):
        if g.geom_type=='Point': lights.append((g.x,g.y,p,band(f)))
CH={1:'F',2:'Fl',3:'LFl',4:'Q',5:'VQ',6:'UQ',7:'Iso',8:'Oc',9:'IQ',10:'IVQ',11:'IUQ',12:'Mo',13:'FFl',14:'Fl+LFl',15:'OcFl',16:'FLFl',17:'AlOc',18:'AlLFl',19:'AlFl',20:'Al',25:'Q+LFl',26:'VQ+LFl',27:'UQ+LFl',28:'Al',29:'AlF Fl'}
COL={'1':'W','3':'R','4':'G','6':'Y','2':'Bk','11':'Or','5':'Bu','7':'Gy','9':'Am'}
def litstr(p):
    c=''.join(COL.get(x,'') for x in (p.get('COLOUR') or []))
    s=CH.get(p.get('LITCHR'),'')
    grp=p.get('SIGGRP') or ''
    if grp and grp not in('(1)','()'): s+=grp
    s=(s+' '+c).strip()
    if p.get('SIGPER'): s+=' %gs'%p['SIGPER']
    return s
def findlight(x,y):
    best=None
    for lx,ly,p,b in lights:
        d=math.hypot((lx-x)*math.cos(math.radians(y)),ly-y)
        if d<0.00015 and (best is None or d<best[0]): best=(d,p)
    return litstr(best[1]) if best else ''
aids={}
for f in ALL:
    for layer,kind in (('BOYLAT','b'),('BOYSPP','b'),('BOYCAR','b'),('BOYISD','b'),('BOYSAW','b'),('BCNLAT','n'),('BCNSPP','n'),('BCNCAR','n'),('BCNISD','n')):
        for p,g in feats(f,layer):
            if g.geom_type!='Point' or not B.contains(g): continue
            nm=p.get('OBJNAM')
            if not nm: continue
            if 'Security Barrier' in nm: continue
            col=(p.get('COLOUR') or [''])[0]
            c={'3':'r','4':'g','6':'y','1':'w'}.get(col,'o')
            key=nm
            if key in aids and aids[key]['band']>=band(f): continue
            aids[key]=dict(band=band(f),k=kind,c=c,n=nm,p=[round(g.x,5),round(g.y,5)],l=findlight(g.x,g.y))
# named standalone lights (lighthouses)
for lx,ly,p,b in lights:
    nm=p.get('OBJNAM')
    if not nm or not B.contains(Point(lx,ly)) or 'Security' in nm: continue
    if nm in aids and aids[nm]['band']>=b: continue
    if any(math.hypot(a['p'][0]-lx,a['p'][1]-ly)<0.0002 for a in aids.values()): continue
    aids[nm]=dict(band=b,k='l',c='y',n=nm,p=[round(lx,5),round(ly,5)],l=litstr(p))
out['aids']=[{k:v for k,v in a.items() if k!='band'} for a in aids.values()]
# hazards
hz={}
for f in ALL:
    for layer,kind in (('UWTROC','r'),('WRECKS','w'),('OBSTRN','o')):
        for p,g in feats(f,layer):
            if g.geom_type!='Point' or not B.contains(g): continue
            v=p.get('VALSOU')
            if v is not None and v>10: continue
            k=(round(g.x,4),round(g.y,4))
            if k in hz and hz[k][0]>=band(f): continue
            hz[k]=(band(f),[round(g.x,5),round(g.y,5),kind,None if v is None else round(v,1)])
out['haz']=[v[1] for v in hz.values()]
json.dump(out,open(S+'/chart.json','w'),separators=(',',':'))
for k,v in out.items(): print(k,len(v),len(json.dumps(v,separators=(',',':'))))
for n in ('West Point Lighted Buoy 1','Decatur Reef Lighted Buoy 2','Wing Point Reef Buoy 2','Scatchet Head Lighted Gong Buoy 1','Blakely Rock Light','Duwamish Head Light','Blakely Rock Shoal Daybeacon 4'):
    print(n,aids.get(n))
print([n for n in aids if 'Blakely' in n or 'Duwamish' in n or 'Tree' in n or 'Scatchet' in n or 'Wing' in n or 'Jefferson' in n or 'Wells' in n])
