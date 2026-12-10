import React from 'react';
import type {TraceEvent} from './Flow';

type Measure={label:string,numerator:string[],denominator:string[]};
export function ProcessMeasures({events}:{events:TraceEvent[]}) {
  const sent=events.filter(e=>e.kind==='sent');
  const audience=sent.flatMap(e=>(e.payload.audience??[]).map(a=>`#${e.id} → ${a}`));
  const pairs=(kind:string)=>events.filter(e=>e.kind===kind).map(e=>`#${e.payload.message} → ${e.actor}`);
  const delivered=pairs('delivered');
  const read=pairs('read');
  const measures:Measure[]=[
    {label:'Delivered per intended recipient',numerator:delivered,denominator:audience},
    {label:'Read per delivery',numerator:read,denominator:delivered}
  ];
  return <section aria-label="Message exposure measures"><div><h3>Message exposure</h3>
    {measures.map(m=><details key={m.label}>
      <summary>{m.label} · {m.numerator.length} / {m.denominator.length} · {m.denominator.length?
        'message–recipient pairs':'N/A'}</summary>
      <dl><dt>Numerator · message and recipient</dt><dd>{m.numerator.join(', ')||'None recorded'}</dd>
      <dt>Denominator · message and recipient</dt><dd>{m.denominator.join(', ')||'None recorded'}</dd></dl>
    </details>)}</div></section>;
}
