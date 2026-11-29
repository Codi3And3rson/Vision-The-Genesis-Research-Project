import unittest
from g200_lineage import *
class G200Tests(unittest.TestCase):
    def test_variants(self):
        z=read('g200_redesign.json');old=read('g199_screen.json')['rows'];keys=set()
        for r in z['rows']:
            P=ready(old[r['source']]['initial']);e,f,flip=r['intervention'];e,f=tuple(map(tuple,e)),tuple(map(tuple,f));v=switch(P,e,f,flip);self.assertEqual(canon(v),canon(ready(r['initial'])));self.assertEqual(species(P),species(v));self.assertEqual(len(components(v)),1);self.assertTrue(v.active_pairs());k=canon(v);self.assertNotIn(k,keys);keys.add(k);active={tuple(sorted(((a,0),(b,0)))) for a,b in P.active_pairs()};self.assertEqual(e in active or f in active,r['group']=='active_edge')
        self.assertEqual(len(keys),120)
    def test_screen_replay(self):
        self.assertEqual(audit_screen(read('g200_redesign.json')),read('g200_audit.json'))
    def test_forced_controls(self):
        z=read('g200_control.json');self.assertEqual(len(z['controls']),52);self.assertEqual(sum(r['hits'] for r in z['controls']),28);self.assertEqual(len(z['matched']),18)
        for r in read('g199_audit.json')['controls'][-4:]:
            A,T=ready(r['initial']),ready(r['target']);hits=[]
            for q in quotas6(species(A),species(T),r['depth']):
                f,reg=frontier6(A,q,3000,3000);pr=propagate(f)
                if pr['status']=='open':
                    b=forced_cut(f,reg,T,pr,3000);self.assertNotEqual(b['status'],'capped')
                    if b['status']=='hit':hits.append(list(q))
            self.assertEqual(sorted(hits),sorted(r['hits']))
    def test_deeper_quota_coverage(self):
        old=read('g199_recovery_24.json')['rows'];new=read('g200_recovery.json')['rows'];self.assertEqual(len(new),11)
        for r,n in zip(old,new):
            self.assertEqual((r['index'],r['step']),(n['index'],n['step']));self.assertEqual({tuple(x['frontier']['quota']) for x in n['rows']},set(quotas6(species(ready(r['A'])),species(ready(r['P'])),28))-set(quotas6(species(ready(r['A'])),species(ready(r['P'])),24)))
        self.assertFalse(any(x['status']=='hit' for r in new for x in r['rows']))
    def test_new_recovery(self):
        a=read('g200_audit.json')['shared'];b=read('g200_new_recovery.json')['rows'];self.assertEqual(len(a),len(b));self.assertEqual(len(b),35)
        for r,n in zip(a,b):
            self.assertEqual((r['index'],r['step']),(n['index'],n['step']));self.assertEqual({tuple(x['frontier']['quota']) for x in n['rows']},set(quotas6(species(ready(r['A'])),species(ready(r['P'])),12)));self.assertTrue(all(x['status']=='negative' for x in n['rows']))
    def test_lineage_graph(self):self.assertEqual(graph_audit(),read('g200_lineage.json'))
    def test_full_mask_audit(self):
        from g200_mask_audit import audit
        z=read('g200_masks.json');self.assertEqual(z['rows'][0]['result']['status'],'bounded_negative');self.assertEqual(sum(x['hits'] for x in z['controls']),28);self.assertEqual(audit(),read('g200_mask_audit.json'))
if __name__=='__main__':unittest.main()
