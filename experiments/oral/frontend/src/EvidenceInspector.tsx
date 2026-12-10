import React,{useState} from 'react';
import type {TraceEvent} from './Flow';

type V2Claim = {index:number;adopted:boolean;error_code?:string;stance?:string;action?:string;
  evidence_ids?:string[];quotes?:string[];confidence?:number};
type Decision = {event:number;usage?:{appraisal_v2?:{attempt:number;claims:V2Claim[]}};response:{reason?:string;claims?:{quote:string;assessment:string;applicability:string;dimension:string}[]}};
type RecordState = {actor:string;event:number;t:number;state:{seen:Record<string,unknown>;personal_leaning?:string;open_questions?:string[]}};
export function EvidenceInspector({actor,history,events,calls,initialSource}:{initialSource?:string;actor:string;history:RecordState[];events:TraceEvent[];calls:Decision[]}) {
  const [selected,select]=useState(initialSource??'');
  const state=history.at(-1)?.state;
  const sources=Object.keys(state?.seen??{});
  const source=sources.includes(selected)?selected:sources.at(-1);
  if(!source||!state)return <p>No evidence read by {actor} at this point.</p>;
  const record=state.seen[source] as {text:string;root:string;sender:string;read:number;source_type:string;year:string};
  const message=events.find(e=>e.kind==='sent'&&String(e.id)===source);
  const delivery=events.find(e=>e.kind==='delivered'&&e.actor===actor&&String(e.payload.message)===source);
  const evaluations=events.filter(e=>e.actor===actor&&e.payload.source===source&&['appraise','appraisal_fallback'].includes(e.kind));
  return <div><label>Read source for {actor} <select value={source} onChange={e=>select(e.target.value)}>
    {sources.map(key=><option key={key}>{key}</option>)}</select></label>
    <blockquote>{record.text}</blockquote><p>{record.sender||'Environment'} · {record.source_type} · {record.year} · Root {record.root}</p>
    <p>{message&&<>Sent {message.t} · Delivered {delivery?.t??'Pending'} · </>}Read {record.read<0?'before opening':record.read}</p>
    {evaluations.length===0&&<p>No appraisal recorded at this point.</p>}
    {evaluations.map(e=>{
      const call=calls.find(c=>c.event===e.id);
      const answer=call?.response;
      const v2=call?.usage?.appraisal_v2;
      const failure=events.find(x=>x.kind==='validation_failed'&&x.parent===e.id);
      if(failure)return <details key={e.id}><summary>#{e.id} · Appraisal failed validation</summary>
        <p>Recorded failure #{failure.id} · {(failure.payload as {reason?:string}).reason||'Invalid response'}</p>
        <p>This attempt produced no judgement update.</p></details>;
      const i=history.findIndex(s=>s.event===e.id);
      return <details key={e.id} open><summary>#{e.id} · Minute {e.t} · {e.kind}</summary>
        {v2&&<div><p>Appraisal v2 · Attempt {v2.attempt}</p>{v2.claims.map(c=><div key={c.index}>
          {c.adopted?<><blockquote>{c.quotes?.join(' ')}</blockquote><p>{c.stance} · {c.action} · confidence {c.confidence}</p>
          <small>Evidence {c.evidence_ids?.join(', ')}</small></>:<p>Claim {c.index} · excluded · {c.error_code}</p>}
        </div>)}</div>}
        {!v2&&answer?.claims?.map((c,j)=><div key={j}><q>{c.quote}</q><p>{c.assessment} · {c.dimension} · {c.applicability}</p></div>)}
        <p>{answer?.reason||'No valid assessment recorded'}</p>
        <p>Private leaning · {history[i-1]?.state.personal_leaning||'Undecided'} → {history[i]?.state.personal_leaning||'Undecided'}</p>
        <p>Next recorded action · {events.find(x=>x.actor===actor&&x.parent===e.id&&x.kind==='opportunity')?.id??'None at this point'}</p>
      </details>})}</div>;
}
