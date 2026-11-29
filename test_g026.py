"""G-026 exact baseline, controls, bounded search, replay, law integrity."""
import unittest
from genesis_kernel import Universe
from g026_decoder import build,attach,relabel,run,success,survey,verify_witness
from g016_port import token

P=dict(gate='delta',helper='delta',packet_aux=1,gate_aux=1,helper_port=0)


class BinaryDecoderTests(unittest.TestCase):
    def test_initial_quiescent(self):
        u,r,g=build();self.assertEqual(u.active_pairs(),[])
    def test_initial_receiver_token(self):
        u,r,g=build();self.assertEqual(token(u,(r,1)),{'status':'linked','symbol':'delta','peer_port':1})
    def test_gamma_native_output(self):
        a=run('gamma',**P);self.assertEqual(a['after'],{'status':'linked','symbol':'gamma','peer_port':0})
    def test_delta_native_output(self):
        a=run('delta',**P);self.assertEqual(a['after'],{'status':'linked','symbol':'delta','peer_port':0})
    def test_gamma_two_rules(self):self.assertEqual(run('gamma',**P)['native_rewrites'],2)
    def test_delta_one_rule(self):self.assertEqual(run('delta',**P)['native_rewrites'],1)
    def test_sham_no_steps(self):self.assertEqual(run(None,**P)['native_rewrites'],0)
    def test_no_contact_gamma(self):
        a=run('gamma',contact=False,**P);self.assertFalse(a['native_output_change']);self.assertEqual(a['native_rewrites'],0)
    def test_no_contact_delta(self):
        a=run('delta',contact=False,**P);self.assertFalse(a['native_output_change']);self.assertEqual(a['native_rewrites'],0)
    def test_cut_gamma(self):
        a=run('gamma',cut=True,**P);self.assertEqual(a['after'],{'status':'free'})
    def test_cut_delta(self):
        a=run('delta',cut=True,**P);self.assertEqual(a['after'],{'status':'free'})
    def test_attachment_does_not_touch_output(self):
        self.assertFalse(run('gamma',**P)['direct_attachment_impact']);self.assertFalse(run('delta',**P)['direct_attachment_impact'])
    def test_decoder_causality(self):
        self.assertTrue(success(run('gamma',**P),run('delta',**P),run(None,**P)))
    def test_receiver_survives(self):
        self.assertTrue(all(run(s,**P)['receiver_survives'] for s in ('gamma','delta')))
    def test_receiver_not_reusable(self):
        self.assertTrue(all(not run(s,**P)['receiver_mutable'] for s in ('gamma','delta')))
    def test_tested_structures_count(self):
        s=survey();self.assertEqual(s['designs'],56);self.assertEqual(s['decoders'],12)
    def test_no_mutable_output_decoders(self):
        self.assertEqual(survey()['both_mutable_decoders'],0)
    def test_replay_each_arm(self):
        for symbol in ('gamma','delta',None):self.assertTrue(verify_witness(run(symbol,trace=True,**P))['verified'])
    def test_replay_cut(self):
        self.assertTrue(verify_witness(run('gamma',cut=True,trace=True,**P))['verified'])
    def test_relabeling(self):
        for seed in range(16):
            self.assertTrue(success(run('gamma',relabel_seed=seed,**P),run('delta',relabel_seed=seed,**P),run(None,relabel_seed=seed,**P)))
    def test_scheduler(self):
        for sched in ('min','max','random'):
            self.assertTrue(success(run('gamma',scheduler=sched,**P),run('delta',scheduler=sched,**P),run(None,scheduler=sched,**P)))
    def test_inherited_universe_not_replaced(self):
        from g026_decoder import Universe as experimental
        self.assertIs(Universe,experimental)

if __name__=='__main__':unittest.main()
