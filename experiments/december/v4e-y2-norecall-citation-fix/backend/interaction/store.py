"""Shared persistence and ordered export for event-driven simulations."""
import json
import sqlite3
from .population import ranking

def encode(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=False,allow_nan=False)

class EventStore:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.row_factory=sqlite3.Row

    def add(self,t,kind,actor='',payload=None,parent=None):
        return self.db.execute('insert into queue(t,kind,actor,payload,parent) values(?,?,?,?,?)',
                               (t,kind,actor,encode(payload or {}),parent)).lastrowid

    def save(self,event,aid,t,s,courses):
        self.db.execute('insert into snapshots values(?,?,?,?,?)',(event,aid,t,encode(s),encode(ranking(s,courses,t))))

    def export(self):
        cfg,cs,status=self.db.execute('select * from run').fetchone()
        def rows(sql,fields):
            result=[]
            for row in self.db.execute(sql):
                d=dict(row)
                for f in fields:d[f]=json.loads(d[f])
                result.append(d)
            return result
        return dict(config=json.loads(cfg),courses=json.loads(cs),status=status,
                    events=rows('select * from queue where done=1 order by t,id',['payload']),
                    snapshots=rows('select * from snapshots order by t,event',['state','ranking']),
                    calls=rows('select * from calls order by event',['visible','response','usage']))
