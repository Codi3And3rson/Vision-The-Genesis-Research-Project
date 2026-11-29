"""Genesis G-025: rigorous tests of binary symbol independence at one fixed spatial dock.

All native rewrites call unchanged genesis_kernel.Universe.rewrite. The only
external action is injection of a packet at the unique free principal in DOCK.
Search/ablation operations modify an *initial construction* before the run;
those alterations are not native repair and are explicitly recorded.
"""
from __future__ import annotations
import argparse, itertools, json, random
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class
from g024_renewal import generate, free_at_dock, attach_at_dock, native_drain, run, search_words, DOCK

ROOT=Path(__file__).resolve().parent
SYMS=('gamma','delta')


def first_round(world,receiver,positions,bit,*,packet_shape='loop',sched='min'):
    """Independently evaluate input alternative on a *copy* of one initial world.

    Packet shape is identical for gamma and delta; the symbol alone changes.
    This is a one-round *feasibility* test, not a communication proof.
    """
    w=Universe.from_state(world.state()); p=dict(positions)
    assert not w.active_pairs()
    before=token(w,(receiver,1))
    choices=free_at_dock(w,p)
    if len(choices)!=1:return {'valid':False,'reason':'nonunique_dock','options':len(choices)}
    agent=w.new_agent(bit);p[agent]=DOCK
    if packet_shape=='loop':w.connect((agent,1),(agent,2))
    elif packet_shape=='bare':pass
    elif packet_shape in ('gamma_tip','delta_tip','epsilon_tips'):
        if packet_shape=='epsilon_tips':
            for i in (1,2):
                e=w.new_agent('epsilon');p[e]=DOCK;w.connect((agent,i),(e,0))
        else:
            kind=packet_shape.split('_')[0]
            e=w.new_agent(kind);p[e]=DOCK
            w.connect((agent,1),(e,1));w.connect((agent,2),(e,2))
    else:raise ValueError(packet_shape)
    w.connect((agent,0),(choices[0],0));w.validate()
    assert token(w,(receiver,1))==before
    try: rules=native_drain(w,p,scheduler=sched,horizon=96)
    except (RuntimeError,AssertionError) as e:return {'valid':False,'reason':type(e).__name__}
    after=token(w,(receiver,1));mut=receiver in w.agents and port_class(w,receiver,1)=='mutable_auxiliary'
    out={'valid':True,'changed':after!=before,'mutable':mut,'dock_ready':len(free_at_dock(w,p))==1,
         'readout':after,'rule_count':len(rules),'first_rule':rules[0] if rules else None,
         'native_rules':rules,'final_hash':digest(w.state())}
    out['ready']=out['changed'] and out['mutable'] and out['dock_ready']
    return out


def packet_screen():
    cases=[]
    for gate in SYMS:
        # Only the first gate symbol is changed; the rest of the source construction is identical.
        w,r,p,meta=generate(8,'alternating','gamma')
        w.agents[meta['gates'][0]]=gate;w.validate()
        for shape in ('loop','bare','gamma_tip','delta_tip','epsilon_tips'):
            arms={sym:first_round(w,r,p,sym,packet_shape=shape) for sym in SYMS}
            cases.append({'gate':gate,'shape':shape,'gamma':arms['gamma'],
                          'delta':arms['delta'], 'both_ready':all(arms[x].get('ready',False) for x in SYMS),
                          'distinguishable':arms['gamma'].get('readout')!=arms['delta'].get('readout')})
    return {'packet_morphologies':5,'gate_types':2,'cases':cases,
            'both_ready_count':sum(c['both_ready'] for c in cases),
            'distinguishable_ready_count':sum(c['both_ready'] and c['distinguishable'] for c in cases)}


def four_bit_programming():
    """Exhaustive every four-bit program vs every possible four-bit input word.

    Uses an 5-stage G024 ladder; only the four gate symbols are varied at
    *initial construction time*. No interventions occur between rounds.
    """
    tests=[]
    for program in itertools.product(SYMS,repeat=4):
        w0,r0,p0,meta=generate(5,'alternating','gamma')
        for k,s in enumerate(program):w0.agents[meta['gates'][k]]=s
        w0.validate()
        for word in itertools.product(SYMS,repeat=4):
            w=Universe.from_state(w0.state());p=dict(p0);toks=[];raw=[];halt=None
            for b in word:
                before=token(w,(r0,1))
                packet,choices=attach_at_dock(w,p,b)
                if packet is None:halt='no_dock';break
                try:rules=native_drain(w,p,horizon=96)
                except RuntimeError:halt='horizon';break
                after=token(w,(r0,1));ready=(r0 in w.agents and
                      port_class(w,r0,1)=='mutable_auxiliary' and len(free_at_dock(w,p))==1)
                toks.append(before!=after and ready);raw.append(rules)
                if not ready:halt='absorbed';break
            good=len(toks)==4 and all(toks)
            tests.append({'program':''.join(s[0] for s in program),
                          'word':''.join(s[0] for s in word),'processed':len(toks),'good':good,
                          'halt':halt})
    wins=[x for x in tests if x['good']]
    return {'programs':16,'words_per_program':16,'trials':256,'successes':len(wins),
            'all_programs_accept_all_words':sum(all(t['good'] for t in tests[k*16:(k+1)*16]) for k in range(16)),
            'winners':wins, 'max_accepted_words_per_program':max(sum(t['good'] for t in tests[k*16:(k+1)*16]) for k in range(16)),
            'response_length_distribution':dict(sorted(Counter(x['processed'] for x in tests).items()))}


def graph_edges(w):
    return [(a,b) for a,b in w.wires.items() if a<b]


def mutation_search(*,count=2000,seed=2500000,holdout=False):
    """Pre-registered random 1-2 wire swaps near first dock gate.

    A mutation swaps endpoints of two pre-existing wires, retaining total
    agents/ports and original six rewrite rules. It never changes the receiver
    or input type, and never alters wires incident on receiver.
    All candidate graphs must be initially quiescent with a unique dock.
    Both input alternatives are independently evaluated from the same graph.
    """
    rng=random.Random(seed)
    base,r,pos,meta=generate(8,'alternating','gamma')
    gate=meta['gates'][0]
    # This is a local, prechosen subgraph; no input-specific rewiring.
    first=meta['pairs'][:2];caps=meta['caps'][:2]
    neighborhood={gate,*meta['gates'][:3],*(n for pair in first+caps for n in pair)}
    original_edges=graph_edges(base)
    # Nearby edges only, with neither endpoint touching receiver.
    eligible=[edge for edge in original_edges
              if (edge[0][0] in neighborhood or edge[1][0] in neighborhood)
              and r not in (edge[0][0],edge[1][0])]
    output={'attempts':count,'seed':seed,'local_edge_pool':len(eligible),'valid_mutations':0,
            'both_ready':0,'both_ready_distinguishable':0,
            'gamma_ready':0,'delta_ready':0,'best_examples':[],
            'failure_reasons':Counter()}
    seen=set()
    for _ in range(count):
        w=Universe.from_state(base.state());p=dict(pos)
        edits=[]
        for __ in range(1 if rng.random()<.8 else 2):
            a,b=rng.sample(eligible,2)
            if a not in graph_edges(w) or b not in graph_edges(w):continue
            # Break edges and recouple to preserve linear port invariant.
            (p1,p2),(q1,q2)=a,b
            if rng.randrange(2):new=[(p1,q1),(p2,q2)]
            else:new=[(p1,q2),(p2,q1)]
            if any(x==y for x,y in new):continue
            for x,y in (a,b):
                w.wires.pop(x);w.wires.pop(y)
            try:
                for x,y in new:w.connect(x,y)
                w.validate()
            except (ValueError,AssertionError):
                break
            edits.append({'removed':[[list(x),list(y)] for x,y in (a,b)],
                          'added':[[list(x),list(y)] for x,y in new]})
        else:
            h=digest(w.state())
            if h in seen:continue
            seen.add(h)
            if w.active_pairs() or len(free_at_dock(w,p))!=1:continue
            output['valid_mutations']+=1
            arms={s:first_round(w,r,p,s) for s in SYMS}
            g=arms['gamma'].get('ready',False);d=arms['delta'].get('ready',False)
            output['gamma_ready']+=int(g);output['delta_ready']+=int(d)
            if g and d:
                output['both_ready']+=1
                distinctive=arms['gamma'].get('readout')!=arms['delta'].get('readout')
                output['both_ready_distinguishable']+=int(distinctive)
                if len(output['best_examples'])<3:
                    output['best_examples'].append({'edits':edits,'first_gamma':arms['gamma'],'first_delta':arms['delta'],
                                                    'distinguishable':distinctive})
            else:
                output['failure_reasons'][('gamma' if not g else '')+('delta' if not d else '')]+=1
    output['failure_reasons']=dict(output['failure_reasons'])
    return output


def experiment(mutations=2000,holdout=2000):
    baseline=search_words(7)
    return {'experiment':'G-025','founding_laws_unchanged':True,
            'success_criterion':'for every gamma/delta word of length seven, seven native receiver responses, same receiver mutable, sole dock ready',
            'baseline':{'trials':baseline['attempts'],'successes':baseline['successes'],
                        'successful_words':baseline['successful_words']},
            'packet_shapes':packet_screen(),
            'four_bit_programming':four_bit_programming(),
            'local_mutations':mutation_search(count=mutations,seed=2500000),
            'holdout_mutations':mutation_search(count=holdout,seed=3500000,holdout=True),
            'limitations':['finite prebuilt stages','loop-bearing packets are externally assembled',
              'contact at idealized fixed spatial dock is experimental physics',
              'only explored a restricted family of local mutations, not arbitrary universal nets',
              'no autonomous interface discovery or circuit regeneration']}


def archive():
    cases=[('matched_alternating',('gamma','delta','gamma','delta','gamma','delta','gamma'),8,'alternating','gamma'),
           ('first_mismatch',('delta',),8,'alternating','gamma'),
           ('second_mismatch',('gamma','gamma'),8,'alternating','gamma'),
           ('matched_uniform_delta',('delta',)*7,8,'uniform','delta')]
    return {'experiment':'G-025','witnesses':[{'name':name,'history':run(word,stages=n,pattern=pattern,first_symbol=first,history=True)}
                                  for name,word,n,pattern,first in cases]}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['experiment','archive'])
    p.add_argument('--mutations',type=int,default=2000)
    p.add_argument('--holdout',type=int,default=2000)
    args=p.parse_args()
    out=experiment(args.mutations,args.holdout) if args.action=='experiment' else archive()
    fn=ROOT/('g025_report.json' if args.action=='experiment' else 'g025_archive.json')
    fn.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'output':str(fn),'bytes':fn.stat().st_size,
                      'mutations':out.get('local_mutations',{}).get('valid_mutations'),
                      'dual_successes':out.get('local_mutations',{}).get('both_ready'),
                      'packet_both_ready':out.get('packet_shapes',{}).get('both_ready_count')}))

if __name__=='__main__':main()


def mixed_symbol_mutation_search(*,count=8000,seed=4500000,initial_gate='gamma'):
    """Independent broader exploratory family, with 1-3 wire swaps and 1-3 gamma/delta flips.

    Neither contact policy nor core rewrite changes. Only initial graph construction differs.
    Mutations near the first two gates/caps are identical for both test inputs.
    """
    rng=random.Random(seed)
    w0,r,pos,meta=generate(8,'alternating','gamma')
    first=meta['pairs'][:3];caps=meta['caps'][:3]
    neighborhood={*meta['gates'][:4],*(n for pair in first+caps for n in pair)}
    edges=[edge for edge in graph_edges(w0)
           if (edge[0][0] in neighborhood or edge[1][0] in neighborhood)
           and r not in (edge[0][0],edge[1][0])]
    mutable_nodes=[n for n in sorted(neighborhood) if n in w0.agents and w0.agents[n] in SYMS]
    w0.agents[meta['gates'][0]]=initial_gate
    out={'attempts':count,'initial_gate':initial_gate,'seed':seed,'edge_pool':len(edges),
         'type_pool':len(mutable_nodes),'valid_distinct':0,'gamma_ready':0,'delta_ready':0,
         'both_ready':0,'both_readout_distinct':0,'witnesses':[], 'failures':Counter()}
    seen=set()
    for i in range(count):
        w=Universe.from_state(w0.state())
        muts=[]
        type_count=rng.randint(0,3)
        if type_count:
            for node in rng.sample(mutable_nodes,type_count):
                w.agents[node]=SYMS[1] if w.agents[node]==SYMS[0] else SYMS[0]
                muts.append(('type',node,w.agents[node]))
        num_swaps=rng.choice((0,1,1,2,2,3))
        for k in range(num_swaps):
            potential=[e for e in edges if e in graph_edges(w)]
            if len(potential)<2:break
            a,b=rng.sample(potential,2)
            (p1,p2),(q1,q2)=a,b
            new=[(p1,q1),(p2,q2)] if rng.randrange(2) else [(p1,q2),(p2,q1)]
            if any(x==y for x,y in new):continue
            for x,y in (a,b):w.wires.pop(x);w.wires.pop(y)
            for x,y in new:w.connect(x,y)
            muts.append(('swap',a,b,new))
        w.validate()
        if w.active_pairs() or len(free_at_dock(w,pos))!=1:continue
        h=digest(w.state())
        if h in seen:continue
        seen.add(h)
        out['valid_distinct']+=1
        arms={s:first_round(w,r,pos,s) for s in SYMS}
        good={s:arms[s].get('ready',False) for s in SYMS}
        out['gamma_ready']+=int(good['gamma']);out['delta_ready']+=int(good['delta'])
        if all(good.values()):
            out['both_ready']+=1
            distinguished=arms['gamma']['readout']!=arms['delta']['readout']
            out['both_readout_distinct']+=int(distinguished)
            if len(out['witnesses'])<5:
                out['witnesses'].append({'edits':repr(muts),'initial_state':w.state(),
                  'results':arms,'distinguishable':distinguished})
        else:out['failures'][('gamma' if not good['gamma'] else '')+('delta' if not good['delta'] else '')]+=1
    out['failures']=dict(out['failures'])
    return out


def packet_port_matchings():
    """All partial non-overlapping pairings of the five aux/tag ports.

    Index 0,1 = carrier gamma auxiliary ports; index 2=payload principal;
    index 3,4 = payload auxiliary ports. The carrier principal attaches at
    the dock; the initial packet shape is identical for both payload values.
    """
    def recurse(unused):
        if not unused:
            yield ()
            return
        f=unused[0]
        for rest in recurse(unused[1:]):yield rest
        for i in range(1,len(unused)):
            s=unused[i]
            for rest in recurse(unused[1:i]+unused[i+1:]):yield ((f,s),)+rest
    return sorted(set(tuple(sorted(tuple(sorted(x)) for x in y)) for y in recurse((0,1,2,3,4))), key=lambda x:(len(x),x))


def carrier_packet_round(world,receiver,positions,bit,shape,*,carrier_symbol='gamma',horizon=120):
    """Test common-symbol header with a variable-symbol payload, no type-based socket selection."""
    w=Universe.from_state(world.state());p=dict(positions)
    slots=free_at_dock(w,p)
    if len(slots)!=1 or w.active_pairs():return {'valid':False,'reason':'dock_or_active'}
    before=token(w,(receiver,1))
    head=w.new_agent(carrier_symbol);tail=w.new_agent(bit)
    p[head]=DOCK;p[tail]=DOCK
    mapped=((head,1),(head,2),(tail,0),(tail,1),(tail,2))
    for a,b in shape:w.connect(mapped[a],mapped[b])
    w.connect((head,0),(slots[0],0));w.validate()
    assert token(w,(receiver,1))==before
    try:rules=native_drain(w,p,horizon=horizon)
    except (RuntimeError,AssertionError) as e:return {'valid':False,'reason':type(e).__name__}
    after=token(w,(receiver,1));mutable=receiver in w.agents and port_class(w,receiver,1)=='mutable_auxiliary'
    ready=mutable and len(free_at_dock(w,p))==1
    return {'valid':True,'changed':after!=before,'ready':ready and after!=before,
            'receiver_mutable':mutable,'dock_ready':len(free_at_dock(w,p))==1,
            'readout':after,'rules':rules, 'tail_survives':tail in w.agents,
            'native_rewrites':len(rules)}


def binary_carrier_screen():
    all_cases=[]
    for gate in SYMS:
        w,r,p,meta=generate(8,'alternating','gamma')
        w.agents[meta['gates'][0]]=gate;w.validate()
        for head in SYMS:
            for pairing in packet_port_matchings():
                arms={bit:carrier_packet_round(w,r,p,bit,pairing,carrier_symbol=head) for bit in SYMS}
                both=all(arms[b].get('ready',False) for b in SYMS)
                diff=both and arms['gamma']['readout']!=arms['delta']['readout']
                all_cases.append({'gate':gate,'header':head,'pairing':[list(x) for x in pairing],
                                  'both_ready':both,'distinguishable':diff,
                                  'arms':arms})
    return {'partial_pairing_shapes':len(packet_port_matchings()),'tested':len(all_cases),
            'both_ready':sum(x['both_ready'] for x in all_cases),
            'both_ready_distinguishable':sum(x['distinguishable'] for x in all_cases),
            'witnesses':[x for x in all_cases if x['both_ready']][:12],
            'distribution':dict(Counter(('both' if x['both_ready'] else 'failed') for x in all_cases))}
