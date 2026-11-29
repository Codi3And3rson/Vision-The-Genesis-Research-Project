"""Replay G-166 certificates using only the Python standard library."""
from g166_lineage import *

def norm(x):return json.loads(json.dumps(x))
def check_wave(r):
    u=clone(r['root']);z=wave_run(u,r['round_limit'],r['pop_cap'],r['event_cap']);assert norm(z)=={k:r[k] for k in z}
    if r['cycle']:
        a,b=r['cycle'];assert a<b and b==len(r['ends'])
    if r['normal']:assert not clone(r['final']).active_pairs()
    return z

def demo():
    rows=load('g166_waves.json')['rows'];st=collections.Counter()
    for r in rows:
        check_wave(r);st[r['stop']]+=1
    ex=load('g166_extended.json');check_wave(ex);assert ex['finite_bound']==[60,120,2,2,288] and max(len(h[2]) for h in ex['hist'])==2
    emb=load('g166_embedding.json')['rows']
    for r in emb:
        z=embed_audit(clone(r['root']),r['trace']);assert norm(z)=={k:r[k] for k in z}
    ls=load('g166_lineage.json')['rows'];ds=collections.Counter()
    for r in ls:
        z=lineage(clone(r['root']),r['trace'],set(r['daughter_ids']));assert norm(z)=={k:r[k] for k in z};ds.update(z['stats']);assert z['daughter_turnover']
    prs=load('g166_prefix.json')['rows'];raw=collections.Counter();reduced=collections.Counter()
    for r in prs:raw.update(r['raw']);reduced.update(r['reduced']);assert r['endpoints']==r['reduced']['schedules']
    assert len(prs)==4
    return dict(waves=dict(roots=len(rows),rounds=sum(len(r['ends']) for r in rows),events=sum(len(r['trace']) for r in rows),stops=dict(st),global_exclusions=st['normal']+st['cycle']),extended=dict(rounds=len(ex['ends']),events=len(ex['trace']),initial_population=ex['hist'][0][0],final_population=ex['hist'][-1][0],final_components=ex['hist'][-1][2],excluded_emission_lengths_at_most=ex['finite_bound'][0]),embedding=dict(cases=len(emb),events=sum(r['length'] for r in emb),residual=sum(r['residual'] for r in emb),max_rounds=max(r['rounds'] for r in emb)),lineage=dict(cases=len(ls),extra_rounds=sum(r['extra_rounds'] for r in ls),**ds,turnover=sum(r['daughter_turnover'] for r in ls),daughter_range=[min(h[1] for r in ls for h in r['history']),max(h[1] for r in ls for h in r['history'])]),product_prefix=dict(cases=len(prs),raw=dict(raw),reduced=dict(reduced),endpoint_incidences=sum(r['endpoints'] for r in prs),depth=3),exact_returning_constructor=False)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
