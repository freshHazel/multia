"""Reuse the November defense HTML and embed completed v4e run exports for offline replay."""
import argparse
import base64
import gzip
import json
import re
from html import escape
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('template', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('runs', nargs='+', type=Path)
args = parser.parse_args()
template = args.template.read_text()
head = template.split('</head>', 1)[0]
module = re.search(r'<script type="module">(.*?)</script>', head, re.S)
head = head[:module.start()] + head[module.end():]
head += "<style>" + Path(__file__).with_name("defense-replay.css").read_text() + "</style>"
options, payloads, pairs = [], [], {}
labels = {'':'自然交流', '-independent':'独立组', '-noreview':'关闭私人反思', '-norecall':'关闭记忆回顾', '-norecall-citationfix':'关闭记忆回顾（引用修复）'}
for path in args.runs:
    raw = path.read_bytes()
    run = json.loads(raw)
    rid = run['config']['run_id']
    year, suffix = re.fullmatch(r'v4e-y([23])-s42(.*)', rid).groups()
    assert run['status']=='complete' and run['analysis']['validation']['passed']
    label = ('大二' if year=='2' else '大三') + ' · ' + labels[suffix]
    options.append(f'<option value="{rid}">{label}</option>')
    packed = base64.b64encode(gzip.compress(raw, compresslevel=6, mtime=0)).decode()
    payloads.append(f'<script type="application/octet-stream" id="data-{rid}">{packed}</script>')
    if suffix not in ('','-independent'): continue
    choices, final = {}, {}
    for snap in run['snapshots']:
        actor, state = snap['actor'], snap['state']
        final[actor] = state
        if state.get('choice') and actor not in choices:
            choices[actor] = dict(course=state['choice'], reason=state['submission_reason'], minute=snap['t'], event=snap['event'])
    assert len(choices)==30
    sent = {e['id']:e for e in run['events'] if e['kind']=='sent' and e['actor']}
    reads = {(e['payload']['message'],e['actor']) for e in run['events'] if e['kind']=='read' and e['payload']['message'] in sent}
    participants = {e['actor'] for e in sent.values() if e['payload'].get('course_topic')}
    participants.update(a for msg,a in reads if sent[msg]['payload'].get('course_topic'))
    counts = dict(messages=len(sent),read_receipts=len(reads),unique_readers=len({a for _,a in reads}),
                  belief_changed_students=len({e['actor'] for e in run['analysis']['belief_changes']}),decided=len(choices),participants=len(participants))
    pairs.setdefault(year,{})['isolation' if suffix else 'network'] = (rid, run['t0_snapshot_hash'],choices,counts,
        {a:(s['name'],s['private_opening']['course']) for a,s in final.items()}, {c['id']:c['name'] for c in run['courses']})
for sides in pairs.values():
    if sides.keys()!={'network','isolation'}: continue
    n,i = sides['network'],sides['isolation']
    assert n[1]==i[1] and n[4]==i[4] and n[5]==i[5]
    pair = dict(protocol='fmp-peer-choice-3',unit='one matched pair of simulated networks',t0_snapshot_hash=n[1],network_run=n[0],isolation_run=i[0],
                network=n[3],isolation=i[3],course_names=n[5],students=[dict(student=a,name=name,opening=opening,network=n[2][a],isolation=i[2][a]) for a,(name,opening) in sorted(n[4].items())])
    payloads.append(f'<script type="application/json" id="pair-{n[0]}">'+json.dumps(pair).replace('<','\\u003c')+'</script>')
args.output.write_text(head + '''</head><body><div style="max-width:1180px;margin:auto;padding:12px 20px"><label>v4e 实验回放 <select id="experiment">''' + ''.join(options) +
    '''</select></label> · <a href="v4-summary.html">分年级汇总与学长答复</a></div><div id="root" aria-live="polite">正在载入逐人记录…</div>''' + ''.join(payloads) +
    '<script id="defense-app" type="text/plain">'+module[1]+'</script>'+"""
<script type="module">
const selector = document.querySelector('#experiment');
const url = new URL(location.href);
if ([...selector.options].some(o=>o.value===url.searchParams.get('run'))) selector.value=url.searchParams.get('run');
selector.onchange=()=>{url.searchParams.set('run',selector.value);url.hash='';location.assign(url.href)};
function inject(id, text, type='application/json') {
  const el=document.createElement('script');el.id=id;el.type=type;el.textContent=text;document.body.append(el);
}
try {
  const id=selector.value;
  const compressed=Uint8Array.from(atob(document.getElementById('data-'+id).textContent),c=>c.charCodeAt(0));
  const stream=new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'));
  inject('saved-run',await new Response(stream).text());
  const pair=document.getElementById('pair-'+id.replace(/-independent$/,''));
  if(pair) inject('saved-pair',pair.textContent);
  inject('active-app',document.getElementById('defense-app').textContent,'module');
} catch(error) {document.querySelector('#root').textContent='回放载入失败：'+error.message;}
</script></body></html>""")
