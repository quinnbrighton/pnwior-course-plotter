import sys,re,json
import xml.etree.ElementTree as ET
t=ET.parse(sys.argv[1]); r=t.getroot()
def tag(e): return e.tag.split('}')[-1]
n=0
for cell in r.iter():
    if tag(cell)!='cell': continue
    d={tag(c):(c.text or '').strip() for c in cell if len(c)==0}
    lats=[];lons=[]
    for v in cell.iter():
        if tag(v)=='vertex':
            vv={tag(c):float(c.text) for c in v}
            lats.append(vv.get('lat'));lons.append(vv.get('long'))
    if not lats: continue
    if min(lats)<47.95 and max(lats)>47.4 and min(lons)<-122.3 and max(lons)>-122.65:
        print(d.get('name'),d.get('cscale'),d.get('lname'),d.get('zipfile_location'),round(min(lats),2),round(max(lats),2),round(min(lons),2),round(max(lons),2))
