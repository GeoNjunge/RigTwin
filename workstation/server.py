"""Local HTTP adapter; static assets and JSON API."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs
from pathlib import Path
import json,csv,io,tempfile
from analytics.report_export import write_html
from .service import Service
from historian.database import Historian
STATIC=Path(__file__).parent/'static'

def make_server(path,port=8080,host="127.0.0.1",public=False):
    service=Service(path)
    class Handler(BaseHTTPRequestHandler):
        def send(self,data,kind='application/json',status=200):
            if kind=='application/json': data=json.dumps(data,allow_nan=False).encode()
            self.send_response(status); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(data)
        def do_GET(self):
            u=urlsplit(self.path); q=parse_qs(u.query)
            try:
                assets={'/':('index.html','text/html'),'/app.js':('app.js','text/javascript'),'/style.css':('style.css','text/css')}
                assets.update({'/digital_twin/':('digital_twin/viewer.html','text/html'), **{'/digital_twin/'+f:('digital_twin/'+f,'text/javascript') for f in ('viewer.js','models.js','registry.js')}})
                if u.path=='/health': return self.send({'status':'ok'})
                if u.path in assets:
                    f,k=assets[u.path]; data=(STATIC/f).read_bytes()
                    if public and u.path=='/': data=data.replace(b'<details>',b'<details hidden>')
                    return self.send(data,k+'; charset=utf-8')
                if u.path=='/api/delta':
                    run=int(q['run'][0]); after=int(q.get('after',['-1'])[0]); h=Historian(path)
                    try: result=[dict(r) for r in h.db.execute('SELECT * FROM telemetry WHERE run_id=? AND sequence>? ORDER BY sequence LIMIT 500',(run,after))]
                    finally: h.close()
                    return self.send(result)
                routes={'/api/operations':'operations','/api/runs':'runs','/api/live':'live','/api/history':'history','/api/trends':'trends','/api/incidents':'incidents','/api/incident':'incident','/api/report':'report','/api/export':'report'}
                if u.path not in routes: return self.send({'error':'Not found'},status=404)
                get=lambda k,d=None: int(q[k][0]) if k in q else d
                result=service.read(routes[u.path],get('run'),get('start',0),get('end'),get('index',0))
                if u.path=='/api/export':
                    if q.get('format')==['csv']:
                        out=io.StringIO(); row={k:v for k,v in result.items() if k!='incidents'}; w=csv.DictWriter(out,fieldnames=list(row)); w.writeheader(); w.writerow(row); return self.send(out.getvalue().encode(),'text/csv; charset=utf-8')
                    with tempfile.TemporaryDirectory() as tmp:
                        p=Path(tmp)/'report.html'; write_html(p,result,q.get('note',[])); return self.send(p.read_bytes(),'text/html; charset=utf-8')
                self.send(result)
            except (ValueError,KeyError) as e: self.send({'error':str(e)},status=400)
        def do_POST(self):
            if public: return self.send({'error':'Hosted demonstration is read-only'},status=403)
            if self.path!='/api/demo': return self.send({'error':'Not found'},status=404)
            try:
                if self.headers.get('Content-Type')!='application/json': raise ValueError('JSON required')
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=4096: raise ValueError('Invalid body length')
                body=json.loads(self.rfile.read(n)); self.send(service.demo(body['scenario'],int(body['seconds'])))
            except (ValueError,KeyError,TypeError) as e: self.send({'error':str(e)},status=400)
    return ThreadingHTTPServer((host,port),Handler)
