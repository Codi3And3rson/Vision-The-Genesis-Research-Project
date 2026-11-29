"""G-041 finite, externally routed native-born gate-screen, not an autonomous dock.

The fixed message packet is supplied by the host and the host OBSERVES
native-created free principals and chooses one by a predeclared algorithm.
This is weaker than a self-renewing, fixed physical communication interface.
"""
from __future__ import annotations
import itertools,json, argparse
from collections import Counter
from genesis_kernel import Universe
from g025_codec import pairings
from g036_selector import drain
from g040_cascade import SYMS

def root_world():
    u=Universe(capacity=1000,fuel=1000)
    g=u.new_agent('gamma');q=u.new_agent('delta');a=u.new_agent('delta');r=u.new_agent('delta');s=u.new_agent('gamma')
    u.connect((g,1),(a,0));u.connect((a,1),(r,1));u.connect((a,2),(s,0));u.connect((g,2),(q,0))
    u.validate()
    return u,{'gate':g,'receiver':r}

def packet(u,gate,sym,helpers,shape):
    ids=[u.new_agent(x) for x in (sym,)+helpers]
    pp=[(ids[0],1),(ids[0],2)]+[(x,i) for x in ids[1:] for i in (0,1,2)]
    for a,b in shape:u.connect(pp[a],pp[b])
    if u.active_pairs():raise ValueError('Pre-contact pair')
    u.connect((ids[0],0),(gate,0))
    return ids

def component(u,root):
    seen={root};pending=[root]
    while pending:
        n=pending.pop()
        for i in range(3):
            p=u.wires.get((n,i))
            if p and p[0] not in seen:seen.add(p[0]);pending.append(p[0])
    return seen

def newborn_docks(u,receiver,cutoff,symbol='gamma'):
    connected=component(u,receiver)
    return [n for n,t in sorted(u.agents.items()) if n>=cutoff and n in connected and t==symbol and (n,0) not in u.wires]

def advance(u,gate,receiver,sym,helpers,shape,select='min',gate_symbol='gamma',horizon=75):
    u=Universe.from_state(u.state())
    if gate not in u.agents or (gate,0) in u.wires:return None
    try:
        packet(u,gate,sym,helpers,shape)
        cutoff=u.next_id
        drain(u,horizon=horizon)
        if u.active_pairs() or receiver not in u.agents:return None
        newborn=newborn_docks(u,receiver,cutoff,gate_symbol)
        if not newborn:return None
        return u,newborn[0] if select=='min' else newborn[-1],len(newborn)
    except (ValueError,AssertionError,RuntimeError):return None

def evaluate(helpers,shape,*,depth=3,select='min',gate_symbol='gamma'):
    worlds={():root_world()}
    data={};failed_at=None
    for n in range(1,depth+1):
        nextw={}
        for word,(world,roles) in worlds.items():
            for bit in SYMS:
                hit=advance(world,roles['gate'],roles['receiver'],bit,helpers,shape,select,gate_symbol)
                if hit is None:return {'max_complete_depth':n-1,'failure_prefix':''.join('G' if x=='gamma' else 'D' for x in word+(bit,))}
                newu,gate,num=hit
                nextw[word+(bit,)]=(newu,{'gate':gate,'receiver':roles['receiver']})
                data[''.join('G' if b=='gamma' else 'D' for b in word+(bit,))]={'new_gate':gate,'newborn_candidates':num,
                                                               'agents':len(newu.agents),'rewrites':newu.tick}
        worlds=nextw
    return {'max_complete_depth':depth,'branches':data}

def screen(max_helpers=2,depth=3,limit=8):
    counts=Counter();examples=[];best=0;best_examples=[]
    for h in range(1,max_helpers+1):
      for helpers in itertools.product(SYMS,repeat=h):
       for shape in pairings(2+3*h):
        counts['enumerated']+=1
        # for 2 helpers, ports indices 2 and 5 both principals
        if h==2 and (2,5) in shape:
            counts['premature_skipped']+=1;continue
        # try both gate symbol selections and both deterministic ID choices
        for gatesym in SYMS:
         for select in ('min','max'):
          e=evaluate(helpers,shape,depth=depth,select=select,gate_symbol=gatesym)
          n=e['max_complete_depth']
          counts[f'depth_{n}_branch_complete_attempts']+=1
          if n>best:
              best=n;best_examples=[]
          if n==best and len(best_examples)<limit:
              best_examples.append({'helpers':helpers,'shape':shape,'native_dock_symbol':gatesym,'selector':select,'data':e})
          if n==depth and len(examples)<limit:
              examples.append({'helpers':helpers,'shape':shape,'native_dock_symbol':gatesym,'selector':select,'data':e})
    return {'scope':'G-040-style 5-agent seeded anchor; fixed packet with 1 or 2 gamma/delta helpers, all labeled partial matchings; after each native drain host selects a freshly native-created free gamma/delta principal in the connected component of the surviving receiver, selecting by min or max agent ID. Selection is host performed, not internal!',
            'max_helpers':max_helpers,'target_depth':depth,'counts':dict(counts),'max_complete_depth':best,
            'best_examples':best_examples,'target_examples':examples}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--helpers',type=int,default=2)
    ap.add_argument('--depth',type=int,default=3);ap.add_argument('--output');args=ap.parse_args()
    out=screen(args.helpers,args.depth)
    print('max',out['max_complete_depth']);print(json.dumps(out['counts'],indent=2));print('examples',json.dumps(out['target_examples'][:2],indent=2))
    if args.output:
       with open(args.output,'w') as f:json.dump(out,f,indent=2)
