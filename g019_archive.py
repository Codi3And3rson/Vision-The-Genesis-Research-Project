"""Independent, hash-chained native event replay and counterfactual verification."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from genesis_kernel import Universe,digest
from g018_search import initial, observed
from g019_lab import run_unique, unique_nearest, relabel_checks

WITNESSES=((37726,13),(50574,21))

def counterfactuals(run,receiver):
    out=[]
    for i,state in enumerate(run['pre_round_states'][:4]):
        u=Universe.from_state(state)
        branch={x:run_unique(u,receiver,x)['rounds'][0] for x in 'dge'}
        distinct=(branch['d']['after']!=branch['g']['after'] and branch['d']['after']!=branch['e']['after'])
        out.append({'round':i+1,'distinct':distinct,
                    'no_input_quiescent':not bool(u.active_pairs()),
                    'arms':{x:{k:branch[x].get(k) for k in ('after','native_rewrites','qualified','stop')} for x in 'dge'}})
    return out


def schedule_checks(u,anchor):
    reference=run_unique(u,anchor,'d'*7)
    want=[r.get('after') for r in reference['rounds']]
    result={}
    for sch,seed in [('min',0),('max',0)]+[('random',i) for i in range(8)]:
        r=run_unique(u,anchor,'d'*7,scheduler=sch,seed=seed)
        result[f'{sch}_{seed}']={'same_outputs':want==[p.get('after') for p in r['rounds']], 'streak':r['streak']}
    return result


def build():
    worlds={}
    for idx,size in WITNESSES:
        u,anchor=initial(idx,size=size)
        raw=run_unique(u,anchor,'d'*7,keep_trace=True)
        prev=digest(raw['initial_state'])
        logs=[]
        for sequence,event in enumerate(raw['events'],1):
            h=digest({'previous':prev,'sequence':sequence,'event':event})
            logs.append({'sequence':sequence,'event':event,'previous':prev,'entry_hash':h})
            prev=h
        worlds[str(idx)]={'index':idx,'size':size,'anchor':list(anchor),
                          'initial_state':raw['initial_state'],
                          'initial_hash':digest(raw['initial_state']),
                          'rounds':raw['rounds'],
                          'events':logs,'ending_chain_hash':prev,'final_state_hash':raw['final_hash'],
                          'streak':raw['streak'],
                          'counterfactuals':counterfactuals(raw,anchor),
                          'schedules':schedule_checks(u,anchor),
                          'relabel_checks':relabel_checks(u,anchor,'d'*7,count=64)}
    return {'format':'genesis-g019-hashchain-v1','sequence':'ddddddd',
            'protocol':'distinct preselected receiver, no reset, externally attached input and six original native rewrite rules',
            'worlds':worlds}


def replay(archive):
    assert archive['format']=='genesis-g019-hashchain-v1'
    totals={'worlds':0,'events':0,'external_inputs':0,'native_rewrites':0,'counterfactuals':0}
    for key,record in archive['worlds'].items():
        u=Universe.from_state(record['initial_state']);assert digest(u.state())==record['initial_hash']
        anchor=tuple(record['anchor']);prev=digest(u.state())
        for n,line in enumerate(record['events'],1):
            event=line['event'];assert line['sequence']==n and line['previous']==prev
            expected=digest({'previous':prev,'sequence':n,'event':event});assert line['entry_hash']==expected
            if event['type']=='external_input':
                src,problem=unique_nearest(u,anchor)
                assert problem is None and src[0]==event['source']
                nid=u.new_agent({'d':'delta','g':'gamma','e':'epsilon'}[event['symbol']]);assert nid==event['node']
                u.connect((src[0],0),(nid,0));totals['external_inputs']+=1
            elif event['type']=='native_rewrite':
                pair=tuple(event['pair']);assert pair==u.active_pairs()[0]
                rule=u.rewrite(*pair);assert rule==event['rule'];totals['native_rewrites']+=1
            else:raise AssertionError('unexpected event')
            assert digest(u.state())==event['state_hash']
            prev=expected;totals['events']+=1
        assert prev==record['ending_chain_hash']
        assert digest(u.state())==record['final_state_hash']
        original=Universe.from_state(record['initial_state'])
        full=run_unique(original,anchor,'d'*7,keep_trace=True)
        assert full['rounds']==record['rounds']
        assert full['streak']==record['streak']==4
        cf=counterfactuals(full,anchor)
        assert cf==record['counterfactuals']
        assert all(x['distinct'] and x['no_input_quiescent'] for x in cf)
        assert schedule_checks(original,anchor)==record['schedules']
        assert all(x['same_outputs'] and x['streak']==4 for x in record['schedules'].values())
        relabel=relabel_checks(original,anchor,'d'*7,count=64)
        assert relabel==record['relabel_checks'] and relabel['passed']==64
        totals['counterfactuals']+=12
        totals['worlds']+=1
    return totals

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['create','verify']);ap.add_argument('--path',default='g019_event_archive.json');args=ap.parse_args()
    path=Path(args.path)
    if args.command=='create':path.write_text(json.dumps(build(),sort_keys=True,indent=2)+'\n')
    archive=json.loads(path.read_text())
    print(replay(archive))
