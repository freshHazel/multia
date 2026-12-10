"""Export observed message lifecycles, judgment changes and per-day counts from a saved run."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

def export(data,folder):
    folder.mkdir(parents=True,exist_ok=True)
    events=data['events']
    calls={c['event']:c for c in data['calls']}
    messages={e['id']:e for e in events if e['kind']=='sent'}
    delivered={};read={};judged={};replies={}
    invalid={e['parent'] for e in events if e['kind'] in ('invalid_response','invalid_action')}
    days=[Counter() for _ in range(data['config']['days'])]
    for e in events:
        day=min(len(days)-1,e['t']//1440)
        days[day][e['kind']]+=1
        p=e['payload']
        response_to=p.get('responds_to') or p.get('reply_to')
        if e['kind']=='sent' and response_to:
            replies.setdefault((int(response_to),e['actor']),e['t'])
        if e['kind'] in ('delivered','read'):
            target=delivered if e['kind']=='delivered' else read
            target[p['message'],e['actor']]=e['t']
        if e['id'] in calls:
            answer=calls[e['id']]['response']
            if answer.get('action')=='judge' and e['id'] not in invalid:
                source=str(answer.get('source'))
                if source.isdigit():judged.setdefault((int(source),e['actor']),e['t'])
    fields=sorted(set().union(*(d.keys() for d in days)))
    with (folder/'daily.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['day',*fields])
        for i,d in enumerate(days,1):writer.writerow([i,*[d[k] for k in fields]])
    with (folder/'message-lifecycle.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['message','root','channel','sender','recipient','sent_min','delivered_min','read_min','judged_min','first_reply_min','observation_status','discussion_turn'])
        for mid,e in messages.items():
            p=e['payload']
            for a in p['audience']:
                key=(mid,a)
                writer.writerow([mid,p['root'],p['channel'],e['actor'] or 'environment',a,e['t'],delivered.get(key),read.get(key),
                                 judged.get(key),replies.get(key),'read' if key in read else 'unread at observation end',p.get('discussion_turn','')])
    with (folder/'belief-changes.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['event','minute','student','course','dimension','previous','current','source','same_top'])
        previous={}
        for snap in data['snapshots']:
            a=snap['actor'];prev=previous.get(a);previous[a]=snap
            if prev:
                for cid,dims in snap['state']['beliefs'].items():
                    for dim,b in dims.items():
                        before=prev['state']['beliefs'][cid][dim]
                        if b!=before:
                            writer.writerow([snap['event'],snap['t'],a,cid,dim,before['value'],b['value'],b['source'],
                                             snap['ranking'][0]['course']==prev['ranking'][0]['course']])
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('replay',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    export(json.loads(args.replay.read_text()),args.output)
