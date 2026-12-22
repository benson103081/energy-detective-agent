"""Serve only the local investigation endpoint or export a standalone replay."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import ROOT
from .agent import T, B, D, Q, SCENARIOS, investigate, series, read, review_action

dest = ROOT / 'demo' / 'Demo.html'


def build():
    runs = read('cpu_runs.json')
    reports = [investigate('這兩週有超過門檻的事件嗎？', offline=True)]
    for k in (1, 2, 6, 7, 10):
        r = next(row for row in runs if row['mode']=='agent' and row['case']==k and row['repeat']==0)
        if 'action' in r:
            allowed = [rule for rule in r['rules'] if rule!='weather' or 'temp' in r]
            r['review'] = review_action(r['question'], r['action'], allowed)
        reports.append(r)
    state = dict(time=T, base=B, q=Q, building=D['building'], reports=reports,
                 source=D['source'], **{name:series(name) for name in SCENARIOS if name!='flat'})
    src = (ROOT / 'assets' / 'dashboard.html').read_text(encoding='utf8')
    payload = json.dumps(state,ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(src.replace('/*STATE*/',payload), encoding='utf8', newline='\n')


class UI(BaseHTTPRequestHandler):
    def send(self,data,kind):
        self.send_response(200)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path!='/':
            return self.send_error(404)
        self.send(dest.read_bytes(),'text/html')

    def do_POST(self):
        if (self.path!='/ask' or self.headers.get_content_type()!='application/json'
                or self.headers.get('Host')!=f'127.0.0.1:{self.server.server_port}'):
            return self.send_error(403)
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0 < size <= 4096:
                return self.send_error(413)
            data = json.loads(self.rfile.read(size))
            if not isinstance(data,dict):
                return self.send_error(400)
            q,scenario,a,h = (data[k] for k in ('q','scenario','a','h'))
            mode = data.get('mode','agent')
            if (scenario not in SCENARIOS[:-1] or mode not in ('agent','template','fixed')
                    or not isinstance(q,str) or not 0 < len(q.strip()) <= 200
                    or type(a)!=int or type(h)!=int or not 0<=a<h<=336):
                return self.send_error(400)
        except (KeyError,ValueError,TypeError,RecursionError):
            return self.send_error(400)
        result = investigate(q.strip(),mode=mode,scenario=scenario,window=(a,h))
        self.send(json.dumps(result,allow_nan=False).encode(),'application/json')


HTTPServer = ThreadingHTTPServer
if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--build',action='store_true',help='Export only')
    args = parser.parse_args()
    if args.build or not dest.exists():
        build()
    if not args.build:
        print('http://127.0.0.1:8765',flush=True)
        with HTTPServer(('127.0.0.1',8765),UI) as server:
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
