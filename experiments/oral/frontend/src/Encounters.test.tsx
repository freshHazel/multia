import {expect,it} from 'vitest';
import React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import {Encounters} from './Encounters';

it('renders saved encounter content, timing and unknown silence separately',()=>{
  const events=[
    {id:1,t:600,actor:'S01',kind:'encounter',parent:0,payload:{partner:'S02'}},
    {id:2,t:600,actor:'S01',kind:'sent',parent:1,payload:{conversation:1,channel:'encounter',audience:['S02'],text:'Which course?',is_question:true,course_topic:true}},
    {id:3,t:600,actor:'S02',kind:'delivered',parent:2,payload:{message:2}},
    {id:4,t:600,actor:'S02',kind:'read',parent:3,payload:{message:2}},
    {id:5,t:600,actor:'S02',kind:'reply_opportunity',parent:4,payload:{source:'2'}},
    {id:6,t:700,actor:'S02',kind:'encounter',parent:0,payload:{partner:'S01'}}
  ];
  const html=renderToStaticMarkup(<Encounters cohort={2} events={events} calls={[
    {event:1,response:{action:'send'}},{event:5,response:{action:'none'}},{event:6,response:{action:'none'}}
  ]}/>);
  expect(html).toContain('Which course?');
  expect(html).toContain('Sent 600 · Delivered 600 · Read 600 · Reply none');
  expect(html).toContain('Silence motive unknown');
  expect(html).toContain('1 explicit silences / 2 encounters');
});
