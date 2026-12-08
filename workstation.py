import argparse
from pathlib import Path
from workstation.server import make_server
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--db',default='data/workstation.db'); p.add_argument('--port',type=int,default=8080); a=p.parse_args(); Path(a.db).parent.mkdir(parents=True,exist_ok=True)
    with make_server(a.db,a.port) as server:
        print(f'RigTwin: http://127.0.0.1:{a.port}',flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
