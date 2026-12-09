import json,subprocess,sys
S=sys.argv[1]
d=json.load(open(S+'/dl/cur_stations.json'))
out={}
for w in ['PUG1515','PUG1606','PUG1502','PUG1503','PUG1509','PUG1517']:
    c=[s for s in d['stations'] if s['id']==w and s.get('depth') is not None]; s=min(c,key=lambda s:s['depth'])
    u=f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?begin_date=20261025&end_date=20261110&station={w}&bin={s['currbin']}&product=currents_predictions&time_zone=gmt&interval=30&units=english&format=json"
    r=subprocess.run(['curl','-sS','-m','90',u],capture_output=True,text=True).stdout
    cp=json.loads(r)['current_predictions']['cp']
    out[w]=dict(t0=cp[0]['Time'],v=[x['Velocity_Major'] for x in cp]); print(w,len(cp),cp[0]['Time'],cp[-1]['Time'])
json.dump(out,open(S+'/refpred.json','w'))
