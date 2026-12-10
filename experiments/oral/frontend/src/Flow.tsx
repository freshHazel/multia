import React,{useState} from 'react';
import {MessageGraph} from './MessageGraph';
export type TraceEvent={id:number,t:number,kind:string,actor:string,parent:number,payload:{text?:string,message?:number,root?:string,channel?:string,audience?:string[],source?:string,reply_to?:string,responds_to?:string,discussion_turn?:string}};
type Call={event:number,response:{action:string,source?:string,assessment?:string,claims?:unknown[]}};
type Change={event:number,actor:string,same_top:boolean};
export function Flow({events,calls=[],changes=[],invalid=[],onInspect}:{events:TraceEvent[],calls?:Call[],changes?:Change[],invalid?:number[],onInspect?:(actor:string,source:string)=>void}){
 const [filter,setFilter]=useState('');
 const messages=events.filter(e=>e.kind==='sent');
 const roots=[...new Set(messages.map(m=>m.payload.root??''))];
 const visible=messages.filter(m=>!filter||m.payload.root===filter);
 const targets=new Set(visible.flatMap(m=>m.payload.audience??[]));
 const ids=new Set(visible.map(m=>m.id));
 const delivered=events.filter(e=>e.kind==='delivered'&&ids.has(e.payload.message??-1));
 const read=events.filter(e=>e.kind==='read'&&ids.has(e.payload.message??-1));
 const edges=visible.map(m=>({id:m.id,parent:m.payload.source,sender:m.actor||'Environment',channel:m.payload.channel}));
 const appraised=events.filter(e=>e.kind==='appraise'&&ids.has(Number(e.payload.source)));
 const byId=new Map(events.map(e=>[e.id,e]));
 const linked=calls.filter(c=>ids.has(Number(c.response.source || byId.get(c.event)?.payload.source))&&!invalid.includes(c.event));
 const judged=new Set(linked.filter(c=>c.response.action==='judge'||(!!c.response.assessment||!!c.response.claims?.length)).map(c=>byId.get(c.event)?.actor));
 const linkedIds=new Set(linked.map(c=>c.event));
 const acted=new Set(events.filter(e=>linkedIds.has(e.parent)&&['sent','document_read'].includes(e.kind)).map(e=>e.actor));
 const revised=changes.filter(c=>linkedIds.has(c.event));
 return <><h2>Information flow</h2><label>Root source <select value={filter} onChange={e=>setFilter(e.target.value)}><option value="">All sources</option>{roots.map(r=><option key={r}>{r}</option>)}</select></label><MessageGraph messages={visible} reads={read}/><h3>Information diffusion</h3><p>Unique recipients through the selected event</p>{[['Audience',targets.size],['Delivered',new Set(delivered.map(e=>e.actor)).size],['Read',new Set(read.map(e=>e.actor)).size],['Appraisal opportunity',new Set(appraised.map(e=>e.actor)).size],['Judged',judged.size],['Follow-up action',acted.size],['Changed belief',new Set(revised.map(c=>c.actor)).size],['Changed belief and top course',new Set(revised.filter(c=>!c.same_top).map(c=>c.actor)).size]].map(([label,value])=><div key={label}>{label} <meter min={0} max={Math.max(1,targets.size)} value={value}/> {value}</div>)}{edges.length>0&&<details open={!!filter}><summary>Transmission paths</summary><ol>{edges.map(x=><li key={x.id}>{x.parent?'Source '+x.parent+' → ':''}{x.sender} → Message #{x.id} → {x.channel}</li>)}</ol><table><caption>Cumulative unique readers</caption><thead><tr><th>Day</th><th>Readers</th></tr></thead><tbody>{[...new Set(read.map(e=>Math.floor(e.t/1440)))].map(day=><tr key={day}><td>{day}</td><td>{new Set(read.filter(e=>e.t<(day+1)*1440).map(e=>e.actor)).size}</td></tr>)}</tbody></table></details>}{visible.length===0&&<p>No messages sent.</p>}{visible.map(m=><details key={m.id}><summary>#{m.id} · {m.actor} → {m.payload.channel} · {m.payload.discussion_turn && 'Invited '+m.payload.discussion_turn+' · '}{m.payload.text}</summary><p>Root {m.payload.root} · Simulation minute {m.t} · Reply to {m.payload.responds_to||m.payload.reply_to||'—'}</p><table><thead><tr><th>Recipient</th><th>Delivered at minute</th><th>Read at minute</th></tr></thead><tbody>{m.payload.audience?.map(a=><tr key={a}><td>{a}</td><td>{delivered.find(e=>e.actor===a&&e.payload.message===m.id)?.t??'Pending'}</td><td>{read.find(e=>e.actor===a&&e.payload.message===m.id)?.t??'Unread'}</td>{onInspect&&<td>{read.some(e=>e.actor===a&&e.payload.message===m.id)&&<button onClick={()=>onInspect(a,String(m.id))}>Inspect read evidence</button>}</td>}</tr>)}</tbody></table></details>)}</>
}
