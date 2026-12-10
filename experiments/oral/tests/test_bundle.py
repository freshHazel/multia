import hashlib
from backend.interaction.runtime import Run,encode
from backend.interaction.verify import verify
from backend.interaction.design import VERSION
import pytest

def test_bundle_hash_and_recomputation(tmp_path):
    run=Run(tmp_path/'db')
    run.initialize(dict(count=4,seed=2,budget=1,days=4,stage='contract',protocol=VERSION))
    while run.step(lambda ctx:(dict(action='wait'),{},0)):pass
    data=run.export()
    p=tmp_path/'record.json'
    def sign():
        data.pop('payload_sha256',None)
        data['payload_sha256']=hashlib.sha256(encode(data).encode()).hexdigest()
        p.write_text(encode(data))
    sign();assert verify(p)['calls']==4
    data['snapshots'][0]['ranking'][0]['total']+=1
    p.write_text(encode(data))
    with pytest.raises(ValueError,match='checksum'):verify(p)
    sign()
    with pytest.raises(ValueError,match='score'):verify(p)

def test_identical_network_and_isolation_start(tmp_path):
    states=[]
    for stage in ['isolation','network']:
        run=Run(tmp_path/stage)
        run.initialize(dict(count=74,seed=42,days=14,budget=4,stage=stage))
        states.append(run.export()['snapshots'])
    assert len(states[0])==74 and states[0]==states[1]
