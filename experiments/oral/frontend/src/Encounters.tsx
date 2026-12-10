import React from 'react';
import type {TraceEvent} from './Flow';

type Event = TraceEvent & {payload: TraceEvent['payload'] & {conversation?:number;partner?:string; is_question?:boolean;course_topic?:boolean;turn?:number;topic_class?:string;cap_reached?:boolean;reason?:string}};
type Call = {event:number;response:{action?:string;reason?:string}};
export function Encounters({events,calls,cohort}:{events:Event[];calls:Call[];cohort:number}) {
  const answers=new Map(calls.map(c=>[c.event,c.response]));
  const encounters=events.filter(e=>e.kind==='encounter');
  const messages=events.filter(e=>e.kind==='sent');
  const failures=events.filter(e=>e.kind==='validation_failed');
  const documentReads=events.filter(e=>e.kind==='document_read');
  const failed=new Set(failures.map(e=>e.parent));
  const final=events.some(e=>e.kind==='deadline');
  const stages=(kind:string,mid:number,a:string)=>events.find(e=>e.kind===kind&&e.actor===a&&e.payload.message===mid);
  const misses=messages.flatMap(m=>(m.payload.audience??[]).flatMap(a=>{
    const delivered=stages('delivered',m.id,a),read=stages('read',m.id,a);
    if(!delivered)return [`#${m.id} → ${a}: delivery`];
    if(read&&m.actor&&(m.payload.is_question||m.payload.channel==='encounter')&&!m.payload.cap_reached&&
      !events.some(e=>e.kind==='reply_opportunity'&&e.actor===a&&Number(e.payload.source)===m.id))return [`#${m.id} → ${a}: reply opportunity`];
    return [];
  }));
  for (const e of encounters) {
    if(!answers.has(e.id))misses.push(`#${e.id}: encounter decision missing`);
    if(answers.get(e.id)?.action==='send'&&!failed.has(e.id)&&!messages.some(m=>m.parent===e.id))
      misses.push(`#${e.id}: selected utterance missing`);
  }
  return <section aria-label="Peer communication audit"><div><h2>Encounter conversations</h2>
    {encounters.map(e=><details key={e.id}><summary>#{e.id} · {e.actor} → {e.payload.partner} · {failed.has(e.id)?'Validation failed':(answers.get(e.id)?.action??'No recorded decision')}</summary>
      {!failed.has(e.id)&&answers.get(e.id)?.action==='none'&&<p>{answers.get(e.id)?.reason||'Silence motive unknown'}</p>}
      {messages.filter(m=>m.payload.conversation===e.id).map(m=><div key={m.id}>
        <p>#{m.id} · {m.actor} → {m.payload.audience?.join(', ')} · {m.payload.course_topic?'Course-related':'Other or unclassified'} · {m.payload.is_question?'Question':'Statement'} {m.payload.cap_reached&&'· Turn cap reached'}</p>
        <blockquote>{m.payload.text}</blockquote>{m.payload.audience?.map(a=>{
          const reply=events.find(r=>r.kind==='reply_opportunity'&&r.actor===a&&Number(r.payload.source)===m.id);
          return <p key={a}>Sent {m.t} · Delivered {stages('delivered',m.id,a)?.t??'Pending'} · Read {stages('read',m.id,a)?.t??'Unread'} · Reply {reply?(answers.get(reply.id)?.action??'No valid response'):'No opportunity recorded'}</p>;
        })}</div>)}</details>)}
    <h3>Direct and group conversations</h3>
    {[...new Set(messages.filter(m=>m.payload.channel!=='encounter').map(m=>m.payload.conversation))].map(id=>
      <details key={id}><summary>Conversation #{id}</summary>
        {messages.filter(m=>m.payload.conversation===id).map(m=><div key={m.id}>
          <p>Turn {m.payload.turn} · #{m.id} · {m.actor||'Environment'} · {m.payload.channel} · {m.payload.topic_class}</p>
          <blockquote>{m.payload.text}</blockquote>
          <table><thead><tr><th>Recipient</th><th>Delivered</th><th>Read</th><th>Appraisal</th></tr></thead><tbody>
            {(m.payload.audience??[]).map(a=><tr key={a}><td>{a}</td><td>{stages('delivered',m.id,a)?.t??'Pending'}</td>
              <td>{stages('read',m.id,a)?.t??'Unread'}</td><td>{events.find(e=>e.kind==='appraise'&&!failed.has(e.id)&&e.actor===a&&Number(e.payload.source)===m.id)?.t??'No valid appraisal'}</td></tr>)}
          </tbody></table></div>)}
      </details>)}
    <h3 id="channels">Channel use</h3><p>Handbook consultations · {documentReads.length} reads · {new Set(documentReads.map(e=>e.actor)).size} readers / {cohort} students</p>
    <ul>{['direct','group','encounter'].map(channel=><li key={channel}>{channel} · {messages.filter(m=>m.payload.channel===channel&&m.actor).length} / {messages.filter(m=>m.actor).length} student utterances</li>)}</ul>
    <p>Synthetic group messages · {messages.filter(m=>!m.actor).length}</p>
    <h3 id="silence">Silence and missing opportunities</h3>
    <p>{events.filter(e=>e.kind==='budget_exhausted').length} exhausted budgets · {events.filter(e=>e.kind==='suppressed_by_condition').length} suppressed opportunities</p>
    <p>{encounters.filter(e=>!failed.has(e.id)&&answers.get(e.id)?.action==='none').length} explicit silences / {encounters.length} encounters · {failures.length} validation failures</p>
    <details><summary>{misses.length} {final?'missing':'pending'} delivery or reply records</summary><ul>{misses.map(s=><li key={s}>{s}</li>)}</ul></details>
    {failures.map(e=><p key={e.id}>#{e.id} · {e.actor} · {e.payload.reason}</p>)}
  </div></section>;
}
