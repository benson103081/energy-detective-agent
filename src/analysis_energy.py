"""BDG2 hourly replay. Run from repository root."""
from statistics import median, mean
from datetime import datetime,timedelta
import csv,random,json,math,shutil
from . import RESULTS as out
from .download import raw,commit,files
def save(name,x):
    # Preserve the line endings of the archived experimental inputs on every OS.
    (out/name).write_text(json.dumps(x,ensure_ascii=False,indent=1,allow_nan=False),
                          encoding='utf8',newline='\r\n')
def read(name):
    return json.loads((out/name).read_text(encoding='utf8'))
def number(s, *, temperature=False):
    try:
        value = float(s)
    except (ValueError, TypeError):
        return None
    return value if math.isfinite(value) and (temperature or value >= 0) else None

def merge(d, t, v):
    # A conflicting duplicate can never become valid again.
    d[t] = v if d.get(t, v) == v else None

def exclusion(y):
    if len(y) != 2016:
        return "length"
    for name, part in zip(("train","cal","test"), (y[:1344],y[1344:1680],y[1680:])):
        if part.count(None) > len(part) * .1:
            return name
    if any(y[i:1344:168].count(None) > 4 for i in range(168)):
        return "sparse"

def metadata():
    with (raw / 'metadata.csv').open(encoding='utf-8-sig', newline='') as f:
        return {r['building_id']: r for r in csv.DictReader(f)
                if r['primaryspaceusage'] in ('Education','Office') and r['site_id']}

def select():
    meta=metadata()
    with open(raw/'electricity.csv',encoding='utf-8-sig',newline='') as f:
        rows=csv.reader(f)
        header=next(rows)
        candidates=sorted(set(header)&meta.keys())
        rejected={}
        for bid in candidates:
            k=header.index(bid)
            f.seek(0)
            next(rows)
            d={}
            for row in rows:
                t=row[0]
                v=number(row[k])
                merge(d,t,v)
            start=datetime.fromisoformat(min(d))
            n=int((datetime.fromisoformat(max(d))-start).total_seconds()/3600)+1
            times=[str(start+timedelta(hours=i)) for i in range(n)]
            values=[d.get(t) for t in times]
            for j in range(n-2015):
                y=values[j:j+2016]
                why=exclusion(y)
                if why:
                    rejected[bid+' '+times[j]]=why
                    continue
                site=meta[bid]['site_id']
                temp={}
                with (raw/'weather.csv').open(encoding='utf-8-sig',newline='') as wf:
                    for row in csv.DictReader(wf):
                        if row['site_id']==site:
                            merge(temp,row['timestamp'],number(row['airTemperature'],temperature=True))
                t=times[j:j+2016]
                return dict(building=bid,site=site,time=t,y=y,temp=[temp.get(a) for a in t],rejected=rejected,source=commit,sha256=files)
    raise ValueError('No eligible building')
def valid(x): return [v for v in x if v is not None]
def fit(y,weekly,quantile=.99):
    if not 0 < quantile <= 1:
        raise ValueError('Invalid quantile')
    train=y[:1344]
    b=[median(valid(train[i::168])) for i in range(168)] if weekly else [median(valid(train))]*168
    errors=sorted(abs(v-b[i%168]) for i,v in enumerate(y[1344:1680]) if v is not None)
    p=(len(errors)-1)*quantile
    return b*2,errors[int(p)]+(p%1)*(errors[math.ceil(p)]-errors[int(p)])
def detect(y,b,q):
    events=[]
    for i,v in enumerate(y):
        if v is None or abs(v-b[i])<=q: continue
        direction='高' if v>b[i] else '低'
        if not events or events[-1]['end']!=i or events[-1]['direction']!=direction:
            events.append(dict(start=i,end=i,direction=direction,delta=0))
        events[-1]['end']=i+1
        events[-1]['delta']+=v-b[i]
    return events
def injections(y,m,seed=42):
    rng=random.Random(seed)
    z=y.copy()
    used=set()
    cases=[]
    for length in [1,4,6]:
        for k in range(10):
            choices=[i for i in range(len(y)-length+1) if not used.intersection(range(i,i+length)) and None not in y[i:i+length] and (any(y[i:i+length]) if length==6 else m>0)]
            if not choices: break
            i=rng.choice(choices)
            a=m*(.5 if k<5 else 1)
            for j in range(i,i+length):
                used.add(j)
                z[j]=0 if length==6 else y[j]+a
            cases.append(dict(start=i,length=length,add=a if length!=6 else None))
    return z,cases
def run(data):
    x=data['y']
    y=x[1680:]
    z,cases=injections(y,median(valid(x[:1344])))
    result={'n':len(valid(y)),'seed':42,'injections':cases,'synthetic':z}
    for model in ['B0','B1']:
        b,q=fit(x,model=='B1')
        events=detect(y,b,q)
        errors=[abs(v-b[i]) for i,v in enumerate(y) if v is not None]
        for c in cases:
            s=c['start']
            idx=range(s,s+c['length'])
            c[model]=dict(before=any(abs(y[i]-b[i])>q for i in idx),delay=next((i-s for i in idx if abs(z[i]-b[i])>q),None))
        result[model]=dict(mae=mean(errors),threshold=q,events=events,baseline=b)
        print(model,mean(errors),q,len(events),events[:3],b[0],[(l,sum(c[model]['delay']!=None for c in cases if c['length']==l)) for l in [1,4,6]],sum(c[model]['before'] for c in cases))
    return result
if __name__=='__main__':
    from .download import validate
    validate()
    out.mkdir(exist_ok=True)
    shutil.copy(raw/'LICENSE',out/'LICENSE')
    data=select()
    print(data['building'],data['time'][1680],data['time'][-1],data['y'].count(None))
    save('sample.json',data)
    save('metrics.json',run(data))
