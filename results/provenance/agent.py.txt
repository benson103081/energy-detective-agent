"""Bounded investigation, with local Ollama and deterministic fallback."""
import urllib.request,json,time
from analysis_energy import read,detect,datetime,timedelta,mean,valid,fit
D=read('sample.json')
M=read('metrics.json')
B=M['B1']['baseline']
Q=M['B1']['threshold']
Y=D['y'][-336:]
T=D['time'][-336:]+[str(datetime.fromisoformat(D['time'][-1])+timedelta(hours=1))]
MODEL='qwen2.5:3b'
SCENARIOS=('raw','inject','zero','poor','noweather','flat')
def series(scenario):
    if scenario not in SCENARIOS:
        raise ValueError('Unknown scenario')
    if scenario in ('inject','noweather'):
        return M['synthetic'].copy()
    if scenario=='flat':
        return B.copy()
    y=Y.copy()
    if scenario=='zero':
        y[105:111]=[0]*6
    if scenario=='poor':
        y[:80]=[None]*80
    return y

def check_bundle():
    if len(D['time'])!=2016 or len(D['temp'])!=2016 or len(Y)!=336:
        raise ValueError('Unexpected replay length')
    if (B,Q)!=fit(D['y'],True) or Q<=0:
        raise ValueError('Baseline or threshold does not match the data')

check_bundle()
RULES={
 'schedule':'比對當天教室預約與設備排程，確認是否有額外活動。',
 'supply':'先查電表通訊、停用及供電紀錄，確認讀值下降原因。',
 'weather':'對照鄰近時段的氣溫與空調紀錄，檢查負載是否同步變化。',
 'meter':'比對分表與總表時間戳，排除抄表問題。'}
def ask(prompt,options,record):
    item={'prompt':prompt,'options':options}
    record.append(item)
    payload={'model':MODEL,'stream':False,'prompt':prompt+' Choose one key: '+','.join(options),
      'format':{'type':'object','properties':{'key':{'type':'string','enum':options}},'required':['key']},
      'options':{'temperature':0,'seed':42,'num_predict':30,'num_ctx':2048,'num_gpu':0}}
    try:
        with urllib.request.urlopen('http://127.0.0.1:11434/api/generate',json.dumps(payload).encode(),timeout=45) as f:
            r=json.load(f)
        item.update(tokens=r['eval_count']+r['prompt_eval_count'],raw=r['response'],model=r['model'])
        k=json.loads(r['response'])['key']
        if k in options: return k
    except Exception as e: item['error']=str(e)
    item['fallback']=True
    return options[0]
def verify(claim,evidence):
    return (isinstance(claim,dict) and isinstance(claim.get('id'),str)
            and claim==evidence.get(claim['id']))

def verify_source(claim, scenario, window):
    """Recalculate directly from the selected series and trained baseline."""
    if not isinstance(claim,dict) or scenario not in SCENARIOS:
        return False
    try:
        i,j = T.index(claim['start']),T.index(claim['end'])
    except (KeyError, ValueError):
        return False
    if not window[0]<=i<j<=window[1]:
        return False
    ys=series(scenario)[i:j]
    if None in ys or any(type(claim.get(k)) not in (float,int) for k in ('actual','base','delta')):
        return False
    a,h=window
    events=detect(series(scenario)[a:h],B[a:h],Q)
    if not any(e['start']==i-a and e['end']==j-a for e in events):
        return False
    # Match sequential event accumulation (Python 3.12 sum uses compensation).
    delta=0
    for k,v in enumerate(ys):
        delta += v-B[i+k]
    return claim==dict(id=f'E{i}',building=D['building'],scenario=scenario,
                       start=T[i],end=T[j],unit='kWh',actual=sum(ys),
                       base=sum(B[i:j]),delta=delta)

def review_action(question,action,available):
    """Post-hoc suggestion for the UI only. Never overwrite the model or its score."""
    if any(x in question for x in ('不要','不需要','不查','不用','別查')):
        return None
    for words,key in [(('氣溫','天氣','溫度'),'weather'),(('排程','預約'),'schedule'),
                      (('抄表','時間戳'),'meter'),(('供電','停電'),'supply')]:
        if any(x in question for x in words) and key in available and key!=action:
            return RULES[key]

def investigate(question,mode='agent',scenario='raw',building=D['building'],window=(0,336),fault='',offline=False):
    log=[]; calls=[]; evidence={}
    r=dict(question=question,scenario=scenario,mode=mode,building=building,window=window,tools=log,llm=calls,evidence=evidence,rules=[],events=[])
    def finish(status,msg):
        r.update(status=status,message=msg)
        return r
    if not building or not window or not isinstance(question,str) or not question.strip():
        return finish('NEED_INPUT','請提供問題、建築名稱與查詢起訖時間。')
    if (not isinstance(window,(tuple,list)) or len(window)!=2
            or any(type(x) is not int for x in window)
            or scenario not in SCENARIOS or mode not in ('agent','fixed','template')):
        return finish('DENIED','查詢參數無效。')
    a,h=window
    if building!=D['building'] or not 0<=a<h<=336: return finish('DENIED','超出可查範圍。')
    def tool(name,start=a,end=h):
        if name not in ['load_window','quality','detect','weather_context','rules','verify'] or not a<=start<end<=h or len(log)>=10:
            raise ValueError('rejected')
        log.append(name)
    if fault in ('unknown','outside'):
        try: tool('unknown' if fault=='unknown' else 'load_window',a-1 if fault=='outside' else a)
        except ValueError: r['rejected']=fault
    for attempt in range(2):
        try:
            tool('load_window')
            if fault=='io' and not attempt: raise OSError('simulated')
            y=series(scenario)
            break
        except OSError:
            if attempt: raise
            r['retry']=True
    tool('quality')
    temp=D['temp'][-336:] if scenario!='noweather' else [None]*336
    r['valid']=len(valid(y[a:h]))
    r['weather']=len(valid(temp[a:h]))>=.9*(h-a)
    if r['valid']<.9*(h-a): return finish('INSUFFICIENT_DATA','有效率低於 90%，請先補查缺測資料。')
    tool('detect')
    events=detect(y[a:h],B[a:h],Q)
    for e in events:
        e['start']+=a; e['end']+=a
    want='高' if any(w in question for w in ('偏高','增加','尖峰')) else '低' if any(w in question for w in ('下降','偏低','零值')) else ''
    chosen=sorted([e for e in events if not want or e['direction']==want],key=lambda e:-abs(e['delta']))
    r['events']=chosen
    limit='總表無法確診設備或證明節電量，需分表、工單與介入紀錄。'
    if not r['weather']: limit='缺少天氣資料。'+limit
    if not chosen: return finish('CLEAR','查詢範圍內沒有符合條件的超門檻事件。'+limit)
    e=chosen[0]; i,j=e['start'],e['end']
    high=e['direction']=='高'
    claim=dict(id='E'+str(i),building=building,scenario=scenario,start=T[i],end=T[j],unit='kWh',actual=sum(y[i:j]),base=sum(B[i:j]),delta=e['delta'])
    evidence[claim['id']]=claim.copy()
    def choose(p,opts): return opts[0] if offline or mode=='template' else ask(p,opts,calls)
    if r['weather'] and (mode!='agent' or choose(f'觀察到用電偏{e["direction"]}。若問題涉及氣溫或用電偏高選 weather_context，否則選 skip。問題：'+question,['weather_context','skip'] if high or '氣溫' in question else ['skip','weather_context'])=='weather_context'):
        tool('weather_context',i,j)
        vals=valid(temp[i:j])
        if vals: r['temp']=mean(vals)
    tool('rules')
    for key in RULES:
        if mode=='agent' and key not in (['schedule','weather','meter'] if high else ['supply','meter']): continue
        r['rules'].append(key)
    allowed=[k for k in r['rules'] if {'schedule':high,'weather':high and 'temp' in r,'supply':not high,'meter':True}[k]]
    key=choose(f'用電偏{e["direction"]}，事件氣溫 {r.get("temp","未知")}。選最相關查核：'+question+str({k:RULES[k] for k in allowed}),allowed)
    r['action']=key
    tool('verify')
    if not verify(claim,evidence) or not verify_source(claim,scenario,window):
        return finish('DENIED','證據不符。')
    r['claim']=claim
    r['source']=dict(commit=D['source'],file='data/meters/raw/electricity.csv',
                     indices=[1680+i,1680+j],raw=Y[i:j],baseline=B[i:j],values=y[i:j],
                     temperature=temp[i:j] if 'temp' in r else None)
    r['review']=review_action(question,key,allowed)
    return finish('OK',RULES[key]+' '+limit)

