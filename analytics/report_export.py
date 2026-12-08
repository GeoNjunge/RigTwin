"""Presentation only: escaped HTML and machine-readable CSV."""
import csv,json,html

def write_csv(path,rows):
    if not rows: raise ValueError('no rows to export')
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def write_html(path,report,notes=()):
    esc=lambda x:html.escape(str(x))
    metrics=''.join(f'<tr><th>{esc(k.replace("_"," "))}</th><td>{esc(round(v,3) if isinstance(v,float) else v)}</td></tr>' for k,v in report.items() if k!='incidents')
    incidents=''.join(f'<li>{esc(i["kind"])} — detected at {i["detected"]} s — {esc(i["status"])}<pre>{esc(json.dumps(i["evidence"],indent=2))}</pre></li>' for i in report['incidents']) or '<li>No detected incidents in available data.</li>'
    text='<!doctype html><html lang="en"><meta charset="utf-8"><title>RigTwin shift report</title><style>body{font:16px system-ui;max-width:850px;margin:40px auto;padding:20px}th{text-align:left}td,th{padding:8px;border-bottom:1px solid #ddd}table{width:100%}pre{white-space:pre-wrap}</style><h1>RigTwin | Shift report</h1><p>Synthetic advisory data. Not a safety assessment. Missing intervals are not inferred.</p><table>'+metrics+'</table><h2>Diagnostic incidents</h2><ul>'+incidents+'</ul><h2>Engineer observations</h2><ul>'+''.join('<li>'+esc(n)+'</li>' for n in notes)+'</ul></html>'
    from pathlib import Path
    Path(path).write_text(text,encoding='utf-8')
