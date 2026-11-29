"""Separate unresolved branches and find exact bounded fair certificates."""
from g188_research import *

def follow(root,rounds=24,popcap=192):
    u=Universe.from_state(root.state());seen={canon(u):0};trace=[];bounds=[len(u.agents)]*2;status='round_cap';period=None;done=0
    for r in range(1,rounds+1):
        ps=u.active_pairs()
        if not ps:status='normal';break
        if len(u.agents)+2*len(ps)>popcap:status='population_cap';break
        for p in ps:
            u.rewrite(*p);trace.append(list(p));bounds=[min(bounds[0],len(u.agents)),max(bounds[1],len(u.agents))]
        done=r
        if len(u.agents)<=48:
            k=canon(u)
            if k in seen:status='cycle';period=[seen[k],r];break
            seen[k]=r
    return dict(initial=root.state(),trace=trace,final=u.state(),status=status,period=period,rounds=done,bounds=bounds)

def run():
    s=read('g188_screen.json');rows=[];results=[];cache={};D=Universe.from_state(read('g064_results.json')['witnesses'][0]['initial']);dc=canon(D)
    # Include selected candidates and twelve largest-active candidates not already selected.
    indices=[x['index'] for x in s['selected']];pool=sorted((i for i,r in enumerate(s['rows']) if r['status'] in ('round_cap','population_cap') and i not in indices),key=lambda i:(-s['rows'][i]['max_active'],-s['rows'][i]['splits'],i));indices+=pool[:12]
    for i in indices:
        r=s['rows'][i];u=Universe.from_state(r['final']);parts=[]
        for ids in components(u):
            b=component(u,ids);k=canon(b)
            if k not in cache:
                z=follow(b);cache[k]=len(rows);rows.append(z)
            j=cache[k];parts.append(dict(ids=sorted(ids),branch=j,initial_exact_daughter=k==dc))
        yieldrow=dict(index=i,parts=parts,bounded=all(rows[p['branch']]['status'] in ('normal','cycle') for p in parts))
        results.append(yieldrow)
    return dict(candidates=results,branches=rows)

if __name__=='__main__':
    z=run();open('g188_branches.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print('candidates',len(z['candidates']),'bounded',sum(r['bounded'] for r in z['candidates']),'branches',len(z['branches']),collections.Counter(x['status'] for x in z['branches']),flush=True)
