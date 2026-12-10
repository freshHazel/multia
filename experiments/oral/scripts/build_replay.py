"""Package the production React viewer and one recorded run into a portable offline page."""
import argparse
import hashlib
import json
import re
from pathlib import Path

def package(run,dist,pair_path=None):
    source=run.read_text()
    data=json.loads(source)
    expected=data.pop('payload_sha256')
    canonical=json.dumps(data,sort_keys=True,ensure_ascii=False,allow_nan=False)
    if hashlib.sha256(canonical.encode()).hexdigest()!=expected:raise ValueError('replay checksum mismatch')
    if data['config']['protocol']!='fmp-peer-choice-3':raise ValueError('unsupported protocol')
    html=(dist/'index.html').read_text()
    def inline_script(match):
        code=(dist/match[1]).read_text().replace('</script','<\\/script')
        return '<script type="module">'+code+'</script>'
    def inline_style(match):
        return '<style>'+(dist/match[1]).read_text()+'</style>'
    html,count=re.subn(r'<script\b[^>]+src="/(assets/[^"]+\.js)"[^>]*></script>',inline_script,html)
    if count!=1:raise ValueError('expected one production script')
    html,count=re.subn(r'<link\b[^>]+href="/(assets/[^"]+\.css)"[^>]*>',inline_style,html)
    if count!=1:raise ValueError('expected one stylesheet')
    if pair_path:
        pair=json.loads(pair_path.read_text())
        if pair['t0_snapshot_hash'] != data.get('t0_snapshot_hash') or data['config']['run_id'] not in (pair['network_run'],pair['isolation_run']):
            raise ValueError('Different paired experiment')
        embedded=json.dumps(pair,ensure_ascii=False).replace('<',r'\u003c')
        html=html.replace('<div id="root">','<script id="saved-pair" type="application/json">'+embedded+'</script><div id="root">')
    safe=source.replace('<','\\u003c')
    return html.replace('<div id="root">','<script id="saved-run" type="application/json">'+safe+'</script><div id="root">')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--pair',type=Path)
    a=p.parse_args()
    a.output.write_text(package(a.run,Path(__file__).resolve().parents[1]/'frontend/dist',a.pair))
