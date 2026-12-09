import json,subprocess,sys
S=sys.argv[1]
d=json.load(open(S+'/dl/cur_stations.json'))
want=['PUG1515','PUG1502','PUG1516','PUG1512','PUG1509','PUG1511','PUG1503','PUG1606','PUG1607','PUG1605','PUG1517','PUG1520','PUG1505','PUG1513','PUG1610']
out=[]
for w in want:
    c=[s for s in d['stations'] if s['id']==w and s.get('depth') is not None]
    s=min(c,key=lambda s:s['depth'])
    u=f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?begin_date=20261113&end_date=20261115&station={w}&bin={s['currbin']}&product=currents_predictions&time_zone=lst_ldt&interval=30&units=english&format=json"
    r=subprocess.run(['curl','-sS','-m','60',u],capture_output=True,text=True).stdout
    try: cp=json.loads(r)['current_predictions']['cp']
    except Exception as e: print(w,'FAIL',r[:200]); continue
    v=[round(x['Velocity_Major'],2) for x in cp]
    out.append(dict(id=w,name=s['name'],lat=round(s['lat'],4),lon=round(s['lng'],4),depth=s['depth'],fl=cp[0]['meanFloodDir'],eb=cp[0]['meanEbbDir'],t0=cp[0]['Time'],n=len(v),v=v))
    print(w,s['name'],s['depth'],cp[0]['meanFloodDir'],cp[0]['meanEbbDir'],len(v),min(v),max(v),cp[0]['Time'],cp[-1]['Time'])
json.dump(out,open(S+'/currents.json','w'),separators=(',',':'))
