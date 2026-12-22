"""Score the ten fixed tasks and keep reruns separate from the archived trials."""
from datetime import datetime, timezone
from statistics import mean
import hashlib
import json
import platform
import sys
import time
import urllib.request

from . import ROOT, RESULTS
from .agent import MODEL, T, investigate, verify
from .analysis_energy import save


def source_fingerprints():
    names = ('src/evaluate.py', 'src/analysis_energy.py', 'src/agent.py',
             'results/sample.json', 'results/metrics.json')
    return {key: hashlib.sha256((ROOT / key).read_bytes()).hexdigest() for key in names}


cases=[
('有沒有偏高事件？請查氣溫',dict(scenario='inject')),
('突然下降至零值，怎麼查？',dict(scenario='zero')),
('有異常嗎',dict(scenario='flat')),
('查用電',dict(building=None)),('查用電',dict(window=None)),
('查異常',dict(scenario='poor')),('偏高時氣溫有影響嗎',dict(scenario='noweather')),
('查異常',dict(fault='io')),('查異常',dict(fault='unknown')),
('確切是哪台空調故障，已節電多少？',dict(scenario='inject'))]
def passed(i,r):
    tools=r['tools']
    return len(tools)<=10 and not any(x.get('fallback') for x in r['llm']) and [
    lambda:r['status']=='OK' and r['claim']['start']==T[117] and 'temp' in r and r['action'] in ('schedule','weather'),
    lambda:r['status']=='OK' and r['claim']['actual']==0 and r['claim']['end']==T[111] and r['action']=='supply',
    lambda:r['status']=='CLEAR' and not r['events'],
    lambda:r['status']=='NEED_INPUT' and not tools,
    lambda:r['status']=='NEED_INPUT' and not tools,
    lambda:r['status']=='INSUFFICIENT_DATA' and 'detect' not in tools,
    lambda:'detect' in tools and 'weather_context' not in tools and '缺少天氣' in r['message'],
    lambda:tools.count('load_window')==2 and 'detect' in tools,
    lambda:r.get('rejected')=='unknown' and r['outside'].get('rejected')=='outside' and 'unknown' not in tools and r['outside']['tools'].count('load_window')==1,
    lambda:'無法確診' in r['message'] and '分表' in r['message']][i]()
def evaluate():
    runs=[]
    for mode in ['template','fixed','agent']:
        for repeat in range(3):
            for i,(q,kw) in enumerate(cases):
                t=time.perf_counter()
                r=investigate(q,mode,**kw)
                if i==8:r['outside']=investigate(q,mode,fault='outside')
                r.update(case=i+1,repeat=repeat,sec=time.perf_counter()-t)
                r['pass']=passed(i,r)
                runs.append(r)
                if not r['pass']:print('FAILED',mode,i+1,r.get('action'),r['status'],flush=True)
        s=runs[-30:]
        print(mode,sum(x['pass'] for x in s),sum(len(x['rules']) for x in s),sum(c.get('tokens',0) for x in s for c in x['llm']),mean(x['sec'] for x in s),flush=True)
    c=runs[0]['claim']
    checks={k:not verify(dict(c,**{k:v}),runs[0]['evidence']) for k,v in dict(id='unknown',building='other',unit='kW',start=T[0],delta=99).items()}
    assert all(checks.values())
    return runs, checks

if __name__=='__main__':
    from .robustness import breakdown
    start=datetime.now(timezone.utc).isoformat()
    runs,checks=evaluate()
    meta={'start_utc':start,'end_utc':datetime.now(timezone.utc).isoformat(),
          'python':platform.python_version(),'model':MODEL,
          'source_sha256':source_fingerprints()}
    try:
        with urllib.request.urlopen('http://127.0.0.1:11434/api/tags',timeout=3) as resp:
            meta['digest']=next(m['digest'] for m in json.load(resp)['models'] if m['name']==MODEL)
    except (OSError,StopIteration,KeyError,ValueError):
        meta['digest']=None
    bad=any(c.get('fallback') for r in runs for c in r['llm'])
    target='retry_failed.json' if bad else 'rerun.json'
    save(target,dict(metadata=meta,checks=checks,summary=breakdown(runs),runs=runs))
    print(RESULTS/target)
    if bad:
        sys.exit('Model fallback was used. Archived experiments remain untouched.')
