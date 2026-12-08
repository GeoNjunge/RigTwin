import argparse,json,time
from industrial.client import Client,ModbusError

def main():
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=1502); p.add_argument('--samples',type=int,default=10); a=p.parse_args(); c=Client(port=a.port)
    for i in range(a.samples):
        try: print(json.dumps(c.sample(),allow_nan=False),flush=True)
        except (OSError,EOFError,ModbusError,ValueError) as e: print(json.dumps({'error':str(e) or type(e).__name__}),flush=True)
        if i+1<a.samples: time.sleep(1)
if __name__=='__main__': main()
