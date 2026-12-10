import React,{useState} from 'react';
import type {TraceEvent} from './Flow';
export function MessageGraph({messages,reads}:{messages:TraceEvent[],reads:TraceEvent[]}) {
 const [id,select]=useState<number|null>(null);
 const chosen=messages.find(m=>m.id===id)??messages[0];
 if(!chosen)return null;
 const readers=reads.filter(e=>e.payload.message===chosen.id);
 const height=Math.max(86,readers.length*32+22);
 return <div>
   <label>Message <select value={chosen.id} onChange={e=>select(+e.target.value)}>
     {messages.map(m=><option key={m.id} value={m.id}>#{m.id} · {m.actor||'Environment'} · {m.payload.channel}</option>)}
   </select></label>
   <svg viewBox={`0 0 540 ${height}`} style={{width:'100%',maxHeight:'32rem'}} role="img" aria-label="Sender, one message, and its actual readers">
     <line x1={90} y1={height/2} x2={247} y2={height/2} stroke="#487068"/>
     <circle cx={88} cy={height/2} r={7} fill="#435b68"/>
     <text x={4} y={height/2-13}>{chosen.actor||'Environment'}</text>
     <rect x={237} y={height/2-9} width={18} height={18} fill="#9e6d35"/>
     <text x={178} y={height/2-15}>{chosen.payload.channel} #{chosen.id}</text>
     {readers.map((r,i)=><g key={r.id}><line x1={255} y1={height/2} x2={420} y2={22+i*32} stroke="#487068"/>
       <circle cx={420} cy={22+i*32} r={6} fill="#28674e"/><text x={432} y={27+i*32}>{r.actor}</text></g>)}
   </svg><blockquote>{chosen.payload.text}</blockquote>
 </div>
}
