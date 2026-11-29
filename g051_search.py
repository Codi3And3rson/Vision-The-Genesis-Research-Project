from genesis_kernel import Universe
from g050_nand import EDGES, SYMBOL, BITS
from g016_port import token
from itertools import product
from collections import Counter

def build(bits,c,spec,extra_edges=()):
    receiver_symbol,helper10,helper11, recv_c_port, c_register_port = spec
    u=Universe(capacity=300, fuel=250)
    for s in ('gamma',SYMBOL[bits[0]],receiver_symbol,'delta','delta',SYMBOL[bits[1]],'delta','gamma',SYMBOL[c],helper10,helper11):u.new_agent(s)
    for i,(x,y) in enumerate(EDGES):
        if i!=1:u.connect(x,y)
    u.connect((3,recv_c_port),(9,0))
    u.connect((3,3-recv_c_port),(10,0))
    u.connect((9,c_register_port),(4,1))
    u.connect((9,3-c_register_port),(11,0))
    for x,y in extra_edges:u.connect(x,y)
    u.validate()
    return u

def run(bits,c,spec,extra_edges=()):
    u=build(bits,c,spec,extra_edges)
    steps=0; hit3=[];hit9=[]; born={}; init_active=set(map(tuple,u.active_pairs())); parents={p:None for p in init_active}
    while u.active_pairs() and steps<125:
        pair=tuple(u.active_pairs()[0]); symbols=[u.agents[k] for k in pair]
        if 3 in pair:
            other=next(x for x in pair if x!=3)
            hit3.append((other, u.agents[other],other>11,parents.get(pair)))
        if 9 in pair:
            other=next(x for x in pair if x!=9)
            hit9.append((other, u.agents[other],other>11,parents.get(pair)))
        old=set(map(tuple,u.active_pairs()));old_next=u.next_id;u.rewrite(*pair)
        for pp in set(map(tuple,u.active_pairs()))-old:parents[pp]=steps
        steps+=1
    t=token(u,(4,1)) if 4 in u.agents else {'status':'lost'}
    peer=u.wires.get((4,1)) if 4 in u.agents else None
    return dict(t=t, born=(peer[0]>11 if peer else False), active=bool(u.active_pairs()), steps=steps, hit3=hit3,hit9=hit9,peer=peer)

if __name__=='__main__':
    target=lambda b,c: 'D' if (b!='GG' and c=='G') else 'G'
    scores=[]
    specs=list(product(('gamma','delta'),('gamma','delta'),('gamma','delta'),(1,2),(1,2)))
    for spec in specs:
      try:
        rr={b+c:run(b,c,spec) for b in BITS for c in 'GD'}
        valid=sum(x['t'].get('peer_port')==0 and x['born'] and not x['active'] for x in rr.values())
        hits=sum(len(x['hit3'])==len(x['hit9'])==1 and x['hit3'][0][2] and x['hit9'][0][2] for x in rr.values())
        output=''.join('G' if r['t'].get('symbol')=='gamma' else 'D' if r['t'].get('symbol')=='delta' else '?' for r in rr.values())
        fits=sum(('G' if r['t'].get('symbol')=='gamma' else 'D' if r['t'].get('symbol')=='delta' else '?')==target(b,c) for (b,c),r in zip(product(BITS,'GD'),rr.values()))
        scores.append((valid,hits,fits,spec,output,rr))
      except Exception as e:print('ERR',spec,e)
    scores.sort(key=lambda x:x[:3],reverse=True)
    for q in scores[:16]:
        valid,hits,fits,spec,output,rr=q
        print('SCORE',valid,hits,fits,'spec',spec,'symbols',output)
        print('  ports',''.join(str(r['t'].get('peer_port','?')) for r in rr.values()), 'births',''.join(str(int(r['born'])) for r in rr.values()),'stage',''.join(str(int(len(r['hit9'])==1)) for r in rr.values()))
