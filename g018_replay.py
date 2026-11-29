"""G-018 independently replayable native interaction-combinator communication events.

Archive source is the post-stabilization initial world. Each external addition and
native rewrite is distinguished and linked by SHA-256. Verification executes
recorded actions using the unchanged native Universe, independently of run().
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from genesis_kernel import Universe, canonical, digest
from g018_search import initial,run,source_port,observed

WITNESSES=((13,8764),(13,10097),(9,25985),(9,26171))


def event_hash(prev, event):
    return hashlib.sha256(canonical({'previous':prev,'event':event}).encode()).hexdigest()


def build():
    archive={'format':'genesis-g018-events-1','physics':'genesis-ic-0.1',
       'initial_conditions': 'postquiescent random_net with G-018 generator',
       'protocol':'6 delta pulses, nearest gamma, fixed two-port receiver, min scheduler', 'worlds':{}}
    for size,index in WITNESSES:
        u,receiver=initial(index,size=size)
        trace=run(u,receiver,'dddddd',readout='dual',source_policy='nearest',scheduler='min',trace=True)
        initial_state=trace['initial_state'];previous=digest(initial_state)
        entries=[]
        for e in trace['events']:
            record={'event':e,'previous_hash':previous,'event_hash':event_hash(previous,e)}
            previous=record['event_hash'];entries.append(record)
        archive['worlds'][str(index)]={'size':size,'index':index,'receiver':list(receiver),
            'initial_state':initial_state,'initial_state_hash':digest(initial_state),
            'entries':entries,'rounds':trace['rounds'],'event_chain_tip':previous,
            'final_state_hash':trace['final_hash'],'final_state':trace['final_state']}
    return archive


def verify(data):
    if data.get('format')!='genesis-g018-events-1':raise AssertionError('Archive format')
    sums={'worlds':0,'entries':0,'native_rewrites':0,'external_inputs':0,'rounds':0}
    for key,w in data['worlds'].items():
        u,anchor=initial(int(key),size=w['size'])
        if list(anchor)!=w['receiver'] or digest(u.state())!=w['initial_state_hash'] or u.state()!=w['initial_state']:
            raise AssertionError('Wrong initial state or receiver')
        previous=digest(u.state());current_round=0
        events_by_round={}
        for item in w['entries']:
            e=item['event']
            if item['previous_hash']!=previous or item['event_hash']!=event_hash(previous,e):
                raise AssertionError('Event hash chain tampered')
            if e['kind']=='external_input':
                if e['round']!=current_round+1 or u.active_pairs():raise AssertionError('Invalid input ordering')
                selected=source_port(u,anchor,'nearest')
                if selected is None or e['source']!=selected[0] or e['symbol']!='delta':
                    raise AssertionError('External input violated fixed port policy')
                new=u.new_agent('delta')
                if new!=e['node']:raise AssertionError('Wrong external node ID')
                u.connect((selected[0],0),(new,0))
                current_round+=1;sums['external_inputs']+=1
            elif e['kind']=='native_rewrite':
                pairs=u.active_pairs()
                if not pairs or list(pairs[0])!=e['pair'] or e['round']!=current_round:
                    raise AssertionError('Rewrite differs from original scheduler')
                rule=u.rewrite(*e['pair'])
                if e['rule']!=rule:raise AssertionError('Native rule mismatch')
                sums['native_rewrites']+=1
            else:raise AssertionError('Unknown event kind')
            if e['state_hash']!=digest(u.state()):raise AssertionError('Recorded state mismatch')
            previous=item['event_hash'];sums['entries']+=1
            events_by_round.setdefault(current_round,[]).append(e)
        if previous!=w['event_chain_tip'] or digest(u.state())!=w['final_state_hash'] or u.state()!=w['final_state']:
            raise AssertionError('Final state or journal tip mismatch')
        original=run(Universe.from_state(w['initial_state']),anchor,'dddddd',readout='dual',source_policy='nearest',trace=True)
        if original['rounds']!=w['rounds'] or original['final_hash']!=w['final_state_hash']:
            raise AssertionError('Round-level replay mismatch')
        if current_round!=6:raise AssertionError('Missing input rounds')
        sums['worlds']+=1;sums['rounds']+=current_round
    return sums

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('build','verify'))
    ap.add_argument('--file',default='g018_event_archive.json');args=ap.parse_args()
    p=Path(args.file)
    if args.command=='build':p.write_text(json.dumps(build(),sort_keys=True,indent=2)+'\n')
    print(json.dumps(verify(json.loads(p.read_text())),sort_keys=True))
