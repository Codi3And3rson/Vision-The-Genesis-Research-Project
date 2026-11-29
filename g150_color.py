"""Check the conserved cross-color wire count in all bounded native periods."""
import json
from pathlib import Path
from g122_lineage import get_trace,permanent
from g143_guard import clone,wires
from g123_routing import fixed_transducer
from g119_period import phase_graph
import networkx as nx

def run():
    a=json.loads(Path('g150_compartment.json').read_text())['rows'];b=json.loads(Path('g150_controls.json').read_text())['rows'];out=[]
    for r in a+b:
        if r['gain']:continue
        w=r['witness'];u,v,ev,m=get_trace(w);assert not permanent(u,v,m);g=phase_graph(fixed_transducer(u,w['trace'],m));ci={j:i for i,c in enumerate(nx.strongly_connected_components(g)) for j in c};death={a:ci[i] for i,(p,_) in enumerate(ev) for a in p};colors={};inv={b:a for a,b in m.items()}
        for a in u.agents:
            t=a;seen=set()
            while t not in death:assert t not in seen;seen.add(t);t=inv[t]
            colors[a]=death[t]
        start=colors.copy();cross=lambda:sum(colors[a[0]]!=colors[b[0]] for a,b in wires(u));initial=cross();checks=0;active=0
        for i,(p,born) in enumerate(ev):
            assert all(colors[a]==ci[i] for a in p);n=u.next_id;u.rewrite(*p)
            for a in p:del colors[a]
            for a in range(n,u.next_id):colors[a]=ci[i]
            assert cross()==initial;checks+=1
            for q in u.active_pairs():assert colors[q[0]]==colors[q[1]];active+=1
        assert all(start[a]==colors[b] for a,b in m.items());assert initial==0 if not r['wire_dead'] else True
        out.append(dict(group=r.get('group','product'),id=r.get('id',r.get('pair')),scc=r['scc'],cross_wires=initial,period_checks=checks,active_pair_checks=active,boundary_color_checks=len(m)))
    Path('g150_color.json').write_text(json.dumps(dict(rows=out),indent=2)+'\n');print('color',len(out),sum(r['period_checks'] for r in out),sum(r['active_pair_checks'] for r in out),flush=True)
if __name__=='__main__':run()
