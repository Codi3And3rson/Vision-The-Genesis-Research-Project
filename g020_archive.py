"""G-020 fixed-receiver event archive; replay from stored initial state, no fabricated activity."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from genesis_kernel import Universe,digest
from g018_search import initial
from g019_lab import unique_nearest,relabel, relabel_checks
from g020_lab import receive

WITNESSES=((37726,13),(50574,21),(75574,17))


def counterfactuals(run,receiver):
    out=[]
    for n,state in enumerate(run['pre_round_states'][:run['streak']],1):
        world=Universe.from_state(state)
        arms={s:receive(world,receiver,s)['rounds'][0] for s in 'dge'}
        assert arms['d']['after']!=arms['g']['after'] and arms['d']['after']!=arms['e']['after'],n
        out.append({'round':n,'arms':{s:{k:arms[s].get(k) for k in ('before','after','stop','qualified','native_rewrites')} for s in 'dge'},
                    'distinguishable':True,'no_input_quiescent':not bool(world.active_pairs())})
    return out


def build():
    worlds={}
    for idx,size in WITNESSES:
        trial=initial(idx,size=size)
        assert trial is not None
        w,anchor=trial
        r=receive(w,anchor[0],keep_trace=True)
        prev=r['initial_hash'];logs=[]
        for seq,event in enumerate(r['events'],1):
            entry_hash=digest({'previous':prev,'sequence':seq,'event':event})
            logs.append({'sequence':seq,'previous':prev,'event':event,'entry_hash':entry_hash});prev=entry_hash
        worlds[str(idx)]={'index':idx,'size':size,'anchor':list(anchor),'initial_state':r['initial_state'],
                          'initial_hash':r['initial_hash'],'final_hash':r['final_hash'],
                          'chain_hash':prev,'streak':r['streak'],'rounds':r['rounds'],'events':logs,
                          'counterfactuals':counterfactuals(r,anchor[0]),
                          'relabel_checks':relabel_checks(w,anchor,'d'*8,count=64)}
    return {'format':'genesis-g020-hashchain-1','protocol':'one fixed receiver; externally supplied isolated delta input; no graph reset or native law edits','worlds':worlds}


def replay(archive):
    assert archive['format']=='genesis-g020-hashchain-1'
    totals={'worlds':0,'events':0,'external_inputs':0,'native_rewrites':0,'counterfactuals':0}
    for idx,record in archive['worlds'].items():
        w=Universe.from_state(record['initial_state']);receiver=record['anchor'][0]
        assert digest(w.state())==record['initial_hash']
        prev=record['initial_hash']
        for n,line in enumerate(record['events'],1):
            event=line['event']
            assert line['previous']==prev and line['sequence']==n
            expected=digest({'previous':prev,'sequence':n,'event':event})
            assert expected==line['entry_hash']
            if event['type']=='external_input':
                src,problem=unique_nearest(w,(receiver,1))
                assert not problem and src[0]==event['source']
                new=w.new_agent({'d':'delta','g':'gamma','e':'epsilon'}[event['symbol']])
                assert new==event['node'];w.connect((src[0],0),(new,0))
                totals['external_inputs']+=1
            elif event['type']=='native_rewrite':
                assert tuple(event['pair'])==w.active_pairs()[0]
                assert w.rewrite(*event['pair'])==event['rule']
                totals['native_rewrites']+=1
            else:raise AssertionError('unknown event')
            assert digest(w.state())==event['hash']
            totals['events']+=1;prev=expected
        assert prev==record['chain_hash']
        assert digest(w.state())==record['final_hash']
        baseline=Universe.from_state(record['initial_state'])
        rerun=receive(baseline,receiver,keep_trace=True)
        assert rerun['rounds']==record['rounds']
        assert rerun['streak']==record['streak']
        assert rerun['final_hash']==record['final_hash']
        controls=counterfactuals(rerun,receiver)
        assert controls==record['counterfactuals']
        totals['counterfactuals']+=3*len(controls)
        relabel_result=relabel_checks(baseline,tuple(record['anchor']),'d'*8,count=64)
        assert relabel_result==record['relabel_checks'] and relabel_result['passed']==64
        totals['worlds']+=1
    return totals

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('build','verify'));p.add_argument('--path',default='g020_archive.json');a=p.parse_args()
    path=Path(a.path)
    if a.mode=='build':path.write_text(json.dumps(build(),sort_keys=True,indent=2)+'\n')
    print(replay(json.loads(path.read_text())))
