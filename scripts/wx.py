import json,re,sys
from datetime import datetime,timedelta,timezone
S=sys.argv[1]
d=json.load(open(S+'/dl/grid.json'))['properties']
print('updated',d['updateTime'],d['windSpeed']['uom'],d['windGust']['uom'],d['windDirection']['uom'])
def expand(key):
    out={}
    for v in d[key]['values']:
        t,dur=v['validTime'].split('/')
        t0=datetime.fromisoformat(t)
        m=re.match(r'P(?:(\d+)D)?(?:T(\d+)H)?',dur); h=int(m.group(1) or 0)*24+int(m.group(2) or 0)
        for i in range(h): out[t0+timedelta(hours=i)]=v['value']
    return out
ws,wd,wg=expand('windSpeed'),expand('windDirection'),expand('windGust')
PST=timezone(timedelta(hours=-8))
rows=[]
for t in sorted(ws):
    if t in wd:
        lt=t.astimezone(PST)
        if not('2026-11-13'<=lt.strftime('%Y-%m-%d')<='2026-11-15'): continue
        g=wg.get(t)
        rows.append(dict(t=lt.strftime('%Y-%m-%dT%H:%M'),kn=round(ws[t]/1.852),dir=round(wd[t])%360,gust=None if g is None else round(g/1.852)))
print(len(rows),rows[0],rows[-1])
for r in rows:
    if r['t'][11:13] in('08','11','14','17'): print(r)
json.dump(dict(updated=d['updateTime'],rows=rows),open(S+'/wx.json','w'),separators=(',',':'))
# polar
u=json.load(open(S+'/orc/rms_USA.json',encoding='utf-8-sig'))
b=[x for x in u['rms'] if x['RefNo']=='04560004URO'][0]; A=b['Allowances']
sp=lambda a:[round(3600/x,2) for x in a]
P=dict(tws=A['WindSpeeds'],twa=A['WindAngles'],v=[sp(A['R%d'%a]) for a in A['WindAngles']],bv=sp(A['Beat']),ba=A['BeatAngle'],rv=sp(A['Run']),ga=A['GybeAngle'])
print(b['YachtName'],b['SailNo'],b['C_Type'],b['Area_Asym'],b['Area_Sym'],b['IssueDate']); print(json.dumps(P))
json.dump(P,open(S+'/polar.json','w'),separators=(',',':'))
