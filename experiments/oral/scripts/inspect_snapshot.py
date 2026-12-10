"""Optional posthoc interview recorded separately from the simulated run."""
import argparse
import json
import re
import time
from pathlib import Path
import httpx

def main():
    p=argparse.ArgumentParser()
    p.add_argument('replay',type=Path)
    p.add_argument('actor')
    p.add_argument('event',type=int)
    p.add_argument('question')
    p.add_argument('output',type=Path)
    args=p.parse_args()
    data=json.loads(args.replay.read_text())
    if data['config']['protocol']!='fmp-choice-process-1':p.error('posthoc interview requires a process-protocol run')
    sequence=[e['id'] for e in data['events']]
    if args.event not in sequence:p.error('event not in observed timeline')
    allowed=set(sequence[:sequence.index(args.event)+1])
    snapshots=[s for s in data['snapshots'] if s['actor']==args.actor and s['event'] in allowed]
    if not snapshots:p.error('no personal snapshot at that event')
    snapshot=snapshots[-1]
    from backend.interaction.student_view import build
    from backend.interaction.request_audit import check_request
    personal=build(args.actor,snapshot['state'],data['courses'],snapshot['t'],'interview',None,False)
    sources=personal['state']['seen']
    references=[]
    for key,item in sources.items():
        text=item['text']
        spans=list(dict.fromkeys([text,*re.split(r'(?<=[.!?])\s+',text)]))
        references.append(dict(type='object',properties=dict(source=dict(type='string',enum=[key]),
                               quote=dict(type='string',enum=spans)),required=['source','quote'],additionalProperties=False))
    quotes=dict(type='array',items=dict(oneOf=references)) if references else dict(type='array',maxItems=0)
    schema=dict(type='object',properties=dict(explanation=dict(type='string'),quotes=quotes),required=['explanation','quotes'])
    body=dict(model='qwen3:8b',stream=False,think=False,format=schema,
              messages=[dict(role='system',content='Answer the researcher directly in the first person as the student at this saved time. Identify unknowns. For material you actually read, cite exact text and its visible source ID. Distinguish your own sent utterances from received evidence.'),
                        dict(role='user',content=json.dumps(dict(question=args.question,snapshot=personal)))])
    if check_request(body):
        p.error('restricted field in interview request')
    start=time.monotonic()
    response=httpx.post('http://127.0.0.1:11434/api/chat',json=body,timeout=180,trust_env=False)
    response.raise_for_status();result=response.json()
    answer=json.loads(result['message']['content'])
    valid=all(q['source'] in sources and q['quote'].strip() and q['quote'] in sources[q['source']]['text'] for q in answer['quotes'])
    entry=dict(kind='posthoc',run=data['config']['run_id'],model=body['model'],actor=args.actor,event=args.event,snapshot=snapshot['event'],
               question=args.question,request=body,answer=answer,citations_valid=valid,visible_ids=list(sources),seconds=time.monotonic()-start)
    with args.output.open('x') as out:json.dump(entry,out,indent=2)

if __name__=='__main__':main()
