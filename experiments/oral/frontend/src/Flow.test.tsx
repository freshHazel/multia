import React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import {describe,expect,it} from 'vitest';
import {Flow,type TraceEvent} from './Flow';
import {Comparison} from './Comparison';

describe('stored process evidence',()=>{
 const sent:TraceEvent={id:1,t:8,kind:'sent',actor:'S01',parent:0,
   payload:{root:'original',channel:'group',text:'Could we compare notes?',audience:['S02','S03']}};
 it('draws one broadcast and only the actual reader',()=>{
   const html=renderToStaticMarkup(<Flow events={[sent,
     {id:2,t:10,kind:'delivered',actor:'S02',parent:1,payload:{message:1}},
     {id:3,t:12,kind:'read',actor:'S02',parent:2,payload:{message:1}}]}/>);
   expect(html).toContain('Could we compare notes?');
   expect(html).toContain('<td>S02</td><td>10</td><td>12</td>');
   expect(html).toContain('<td>S03</td><td>Pending</td><td>Unread</td>');
   expect(html.match(/<circle /g)).toHaveLength(2);
 });
 it('can show a window with no sends',()=>{
   expect(renderToStaticMarkup(<Flow events={[]}/>)).toContain('No messages sent.');
 });
 it('compares only the supplied personal history',()=>{
   const history=[{actor:'S01',event:1,t:0,state:{seen:{},question:'',commitment:'considering'},ranking:[{course:'1',name:'Data Practice',total:.4}]},
   {actor:'S01',event:7,t:48,state:{seen:{M2:'read'},question:'How long?',commitment:'considering'},ranking:[{course:'1',name:'Data Practice',total:.61}]}];
   const html=renderToStaticMarkup(<Comparison history={history}/>);
   expect(html).toContain('0.4000');expect(html).toContain('0.6100');expect(html).toContain('M2');
 });
});

import {ProcessMeasures} from './ProcessMeasures';
it('reports an undefined delivery denominator and exposes actual message-recipient pairs',()=>{
 const empty=renderToStaticMarkup(<ProcessMeasures events={[]}/>);
 expect(empty).toContain('N/A');
 const events:TraceEvent[]=[
  {id:1,t:1,kind:'sent',actor:'S01',parent:0,payload:{audience:['S02','S03']}},
  {id:2,t:2,kind:'delivered',actor:'S02',parent:1,payload:{message:1}},
  {id:3,t:2,kind:'delivered',actor:'S03',parent:1,payload:{message:1}},
  {id:4,t:3,kind:'read',actor:'S02',parent:2,payload:{message:1}}];
 const html=renderToStaticMarkup(<ProcessMeasures events={events}/>);
 expect(html).toContain('1 / 2 · message–recipient pairs');
 expect(html).toContain('#1 → S02, #1 → S03');
});
