"""Regression checks for measurements, held-out trials and the local service."""
import contextlib
import hashlib
import io
import json
import threading
import unittest
import urllib.error
import urllib.request

from src import ROOT, RESULTS, app, robustness
from src.agent import B, D, M, Q, T, Y, investigate, review_action, verify, verify_source
from src.analysis_energy import detect, fit, read, run
from src.evaluate import cases, passed

class Project(unittest.TestCase):
    def test_metrics(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(run(D),M)
        self.assertEqual(M['n'],335)
        for k,n in [('B0',1),('B1',9)]:
            self.assertEqual(sum(c[k]['delay'] is not None for c in M['injections']),n)
            self.assertEqual(M[k]['events'],[])
    def test_boundaries(self):
        self.assertEqual(len(detect([0,0,None,0,3,2],[1]*6,0.9)),3)
        self.assertFalse(detect([2],[1],1))
        self.assertEqual(investigate('測試',window=(-1,50))['status'],'DENIED')
    def test_replay(self):
        rows=read('cpu_runs.json')
        self.assertEqual(len(rows),90)
        for r in rows:
            self.assertEqual(passed(r['case']-1,r),r['pass'])
            if 'claim' in r:
                c=r['claim']
                self.assertTrue(verify(c,r['evidence']))
                i,j=T.index(c['start']),T.index(c['end'])
                y=Y[:105]+[0]*6+Y[111:] if r['scenario']=='zero' else M['synthetic']
                self.assertEqual(sum(y[i:j]),c['actual'])
                self.assertEqual(sum(B[i:j]),c['base'])
                self.assertAlmostEqual(c['actual']-c['base'],c['delta'])
                self.assertEqual(c['unit'],'kWh')
                self.assertEqual(c['building'],D['building'])
                self.assertFalse(verify(dict(c,unit='kW'),r['evidence']))
    def test_cases(self):
        for i,(q,kw) in enumerate(cases):
            r=investigate(q,'template',**kw)
            if i==8:r['outside']=investigate(q,'template',fault='outside')
            self.assertTrue(passed(i,r))
    def test_live(self):
        with app.HTTPServer(('127.0.0.1',0),app.UI) as server:
            server.timeout=5
            t=threading.Thread(target=server.handle_request,daemon=True)
            t.start()
            request=urllib.request.Request('http://127.0.0.1:%s/ask'%server.server_port,json.dumps(dict(q='原始測試',scenario='raw',a=0,h=336)).encode(),{'Content-Type':'application/json'})
            with urllib.request.urlopen(request,timeout=5) as response:
                self.assertEqual(json.load(response)['status'],'CLEAR')
            t.join()

    def test_replication(self):
        data=read('replication.json')
        self.assertEqual(robustness.breakdown(data['runs']),data['summary'])
        self.assertEqual(len(data['runs']),90)
        for name,expected in data['metadata']['source_sha256'].items():
            # The historical run predates the package layout. Keep its exact inputs.
            path = RESULTS/'provenance'/(name+'.txt') if name.endswith('.py') else ROOT/name
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, name)
        for r in data['runs']:
            self.assertEqual(passed(r['case']-1,r),r['pass'])
            self.assertFalse(any(c.get('fallback') for c in r['llm']))
            if 'claim' in r:
                self.assertTrue(verify_source(r['claim'],r['scenario'],r['window']))
        self.assertEqual(sum('claim' in r for r in data['runs']),36)

    def test_sensitivity(self):
        saved=read('robustness.json')
        self.assertEqual(saved['agents'],robustness.breakdown(read('cpu_runs.json')))
        self.assertEqual(saved['sensitivity'],robustness.sensitivity(D['y']))
        for row in saved['sensitivity']:
            self.assertTrue(all(x['n']==30 and 0<=x['new']<=x['hits']<=30 for x in row['runs']))
        self.assertEqual(saved['selected']['Bear']['B1'],M['B1']['mae'])
        self.assertEqual(sum(x['B1']<x['B0'] for x in saved['selected'].values()),12)

    def test_time_split(self):
        changed=D['y'][:1680]+[999]*336
        self.assertEqual(fit(changed,True),(B,Q))
        self.assertEqual(len(set(D['time'])),2016)
        self.assertEqual(D['time'][1680],'2016-03-11 00:00:00')
        self.assertEqual(Y[50],None)

    def test_injection_integrity(self):
        used=set()
        for c in M['injections']:
            for k in range(c['start'],c['start']+c['length']):
                self.assertNotIn(k,used)
                self.assertIsNotNone(Y[k])
                self.assertEqual(M['synthetic'][k],0 if c['length']==6 else Y[k]+c['add'])
                used.add(k)
        self.assertEqual(len(used),110)
        for k in set(range(336))-used:
            self.assertEqual(M['synthetic'][k],Y[k])

    def test_quality_and_duplicates(self):
        from src.analysis_energy import number, merge, exclusion
        for x in ('',None,'NaN','-1','inf','error'):
            self.assertIsNone(number(x))
        self.assertEqual(number('-1',temperature=True),-1)
        self.assertEqual(number('0'),0)
        pairs={}
        for v in [1,1,2,1]:
            merge(pairs,'a',v)
        self.assertIsNone(pairs['a'])
        self.assertIsNone(exclusion(D['y']))
        self.assertEqual(exclusion(D['y'][:1680]+[None]*336),'test')
        self.assertEqual(investigate('讀值',window=(49,59))['status'],'CLEAR')
        self.assertEqual(investigate('讀值',window=(49,58))['status'],'INSUFFICIENT_DATA')

    def test_recompute_against_series(self):
        c=investigate('零值',mode='template',scenario='zero')['claim']
        self.assertTrue(verify_source(c,'zero',(0,336)))
        self.assertFalse(verify_source(c,'zero',(106,336)))
        for key,value in dict(id='E1',scenario='inject',unit='kW',actual=1,
                base=0,delta=0,building='wrong',start=T[106],end=T[110]).items():
            wrong=dict(c,**{key:value})
            self.assertFalse(verify_source(wrong,'zero',(0,336)))
        self.assertFalse(verify_source(None,'zero',(0,336)))

    def test_model_fallback_is_not_a_pass(self):
        from unittest.mock import patch
        with patch('src.agent.urllib.request.urlopen',side_effect=TimeoutError()):
            r=investigate('查氣溫與偏高',scenario='inject')
        self.assertTrue(r['llm'][0]['fallback'])
        self.assertFalse(passed(0,r))
        self.assertIsNotNone(r['review'])
        self.assertIsNone(review_action('不要查天氣','meter',['weather']))

    def test_safe_inputs(self):
        for window in ((-1,1),(0,337),(2,2),(True,5),(1,2,3),'bad'):
            self.assertEqual(investigate('a',window=window)['status'],'DENIED')
        self.assertEqual(investigate('a',scenario='bad')['status'],'DENIED')
        self.assertEqual(investigate(' ')['status'],'NEED_INPUT')

    def test_api_errors(self):
        with app.HTTPServer(('127.0.0.1',0),app.UI) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                for body,status in [(b'{',400),(b'[]',400),(b'{}',400),(b'X'*4200,413),
                        (b'{"a":0,"h":345,"q":"q","scenario":"raw"}',400)]:
                    req=urllib.request.Request(f'http://127.0.0.1:{server.server_port}/ask',body,
                                               {'Content-Type':'application/json'})
                    with self.assertRaises(urllib.error.HTTPError) as fail:
                        urllib.request.urlopen(req,timeout=5)
                    self.assertEqual(fail.exception.code,status)
                    fail.exception.close()
            finally:
                server.shutdown()
                thread.join()

if __name__=='__main__': unittest.main()
