"""Measure one vs two in-flight requests on identical saved private openings."""
import argparse
import json
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.__main__ import load, location, write
from backend.peer_choice.model import Transport, validate

def measure(model,requests,workers):
    start=time.monotonic()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results=list(pool.map(model,requests))
    seconds=time.monotonic()-start
    for req,(answer,_,_) in zip(requests,results,strict=True):validate(req,answer)
    return seconds,[r[0] for r in results]

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_id')
    args=parser.parse_args()
    data=load(args.run_id)
    openings={e['id'] for e in data['events'] if e['kind']=='private_opening' and not e['payload'].get('retry')}
    requests=[c['usage']['request_context'] for c in data['calls'] if c['event'] in openings][:6]
    if len(requests)<2:raise ValueError('at least two saved requests required')
    model=Transport(data['config'])
    trials=[];answers=[]
    for workers in (1,2,2,1):
        elapsed,output=measure(model,requests,workers)
        trials.append(dict(workers=workers,seconds=elapsed));answers.append(output)
    result=dict(provider=data['config']['provider'],model=data['config']['model'],revision=data['config']['revision'],
                requests_per_trial=len(requests),trials=trials,identical_outputs=all(r==answers[0] for r in answers),
                seconds={n:statistics.mean(t['seconds'] for t in trials if t['workers']==n) for n in (1,2)})
    write(location(args.run_id)/'opening-benchmark.json',result)
    print(json.dumps(result))
