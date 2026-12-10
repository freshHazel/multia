import React from 'react';
type State = {event:number;t:number;state:{personal_leaning?:string;open_questions?:string[];beliefs:unknown;
  seen:Record<string,unknown>;choice?:string;last_peer_assessment?:{reason?:string;source?:string;claims?:{assessment:string}[]}}};
type Event = {id:number;parent:number;kind:string;payload:{source?:string}};
export function DecisionEvolution({history,events}:{history:State[];events:Event[]}) {
  const byId=new Map(events.map(e=>[e.id,e]));
  const failed=new Set(events.filter(e=>e.kind==='validation_failed').map(e=>e.parent));
  const rows=history.flatMap((snap,i)=>{
    if(!i)return [];
    const before=history[i-1].state,after=snap.state,e=byId.get(snap.event);
    if(!e)return [];
    const resolved=(before.open_questions??[]).filter(q=>!after.open_questions?.includes(q));
    let outcome='';
    if(e.kind==='validation_failed')outcome='Technical failure';
    else if(after.choice!==before.choice)outcome='Submitted';
    else if(after.personal_leaning!==before.personal_leaning)outcome=e.kind==='private_opening'?'Private opening':'Private preference changed';
    else if(JSON.stringify(after.beliefs)!==JSON.stringify(before.beliefs))outcome='Belief changed, preference maintained';
    else if(resolved.length)outcome='Question removed, preference maintained';
    else if(e.kind==='appraise'&&!failed.has(e.id)&&after.last_peer_assessment!==undefined&&after.last_peer_assessment.source===e.payload.source)
      outcome='Appraised, preference maintained';
    else if(e.kind==='deadline_final')outcome='Deadline reached';
    if(!outcome)return [];
    return [{id:snap.event,t:snap.t,outcome,preference:after.personal_leaning,reason:e.kind==='appraise'?after.last_peer_assessment?.reason:'',source:e.payload.source,resolved}];
  });
  if(!rows.length)return <p>No recorded transition for this student at this point.</p>;
  return <table><caption>Private judgement and evidence over time</caption><thead><tr><th>Event</th><th>Minute</th>
    <th>Observed transition</th><th>Private leaning</th><th>Source and explanation</th></tr></thead>
    <tbody>{rows.map(r=><tr key={r.id}><td>#{r.id}</td><td>{r.t}</td><td>{r.outcome}</td><td>{r.preference||'Undecided'}</td>
      <td>{r.source&&<strong>{r.source} </strong>}{r.reason}{r.resolved.length>0&&<p>Questions removed · {r.resolved.join(' ')}</p>}</td></tr>)}</tbody></table>;
}
