import unittest
from g119_controls import *
class G119(unittest.TestCase):
    def test_causal(self):
        from g119_causal import survey
        z=survey();assert z==read('g119_causal.json') or plain(z)==read('g119_causal.json')
    def test_period(self):
        from g119_period import experiment
        assert plain(experiment())==read('g119_period.json')
    def test_synthesis(self):
        from g119_synthesis import experiment
        assert plain(experiment())==read('g119_synthesis.json')
    def test_controls(self):
        from g119_controls import experiment
        assert plain(experiment())==read('g119_controls.json')
    def test_abstract_phase_bounds(self):
        # Synthetic phase-graph controls (not claimed native periods).
        rng=random.Random(119555)
        for n in (2,4,6,8):
            for _ in range(100):
                g=nx.DiGraph();g.add_nodes_from(range(n));weights=[2]*(n//2)+[-2]*(n//2);rng.shuffle(weights)
                for a in range(n):
                    for b in range(n):
                        if rng.random()<.3:g.add_edge(a,b,lag=rng.randrange(1,5))
                assert maximum_ideal(g,weights)[0]==all_ideals(g,weights)[-1][0]
                z=bound_certificate(g,weights)
                if z['status']=='bounded':
                    for _ in range(30):
                        c=[rng.randrange(10) for i in range(n)]
                        if all(c[b]<=c[a]+d['lag'] for a,b,d in g.edges(data=True)):
                            assert sum(a*b for a,b in zip(c,weights))<=z['extra_population_bound']
    def test_serial_causality(self):
        u=Universe(capacity=8192,fuel=1000000)
        for _ in range(6):u.new_agent('delta')
        u.connect((1,0),(2,0));u.connect((3,0),(4,0));u.connect((1,1),(5,0));u.connect((2,1),(3,1));u.connect((4,1),(6,0))
        z=verify_trace(u,[(1,2),(3,4),(5,6)],119999);assert z['parents']==[[],[],[0,1]]
    def test_native_period_larger(self):
        for row in read('g115_certificates.json')['rows']:
            z=certify(clone(row['initial']),[e['pair'] for e in row['period']],64);assert z['population'][-1]==270 and z['max_gain']==4
    def test_kernel(self):
        import hashlib
        assert hashlib.sha256(open('genesis_kernel.py','rb').read()).hexdigest()=='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'

def plain(x):
    import json
    return json.loads(json.dumps(x))
if __name__=='__main__':unittest.main()
