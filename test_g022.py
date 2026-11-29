"""G-022 laboratory regression tests, independent of previous 357 tests."""
import copy
import unittest

from genesis_kernel import Universe, ARITY, digest
from g016_port import token
from g019_invariants import port_class
from g022_packets import (build, gate_symbols, relabel, inject, drain, run,
    counterfactual_controls, missing_loop_control, wrong_socket_control,
    missing_gate_wire_control, experiment, make_archive, replay)

class PacketCircuitTests(unittest.TestCase):
    def test_gate_pattern(self):
        self.assertEqual(gate_symbols(5),['gamma','delta','gamma','delta','gamma'])
        self.assertEqual(gate_symbols(3,'uniform','delta'),['delta']*3)

    def test_invalid_pattern(self):
        for invalid in (-1,0):
            with self.assertRaises(ValueError):gate_symbols(invalid)
        with self.assertRaises(ValueError):gate_symbols(7,'parallel')
        with self.assertRaises(ValueError):gate_symbols(7,first_symbol='epsilon')

    def test_dormant_and_all_gates_free(self):
        w,r,p,t,gates,types=build(8)
        self.assertEqual(w.active_pairs(),[])
        self.assertEqual(len(gates),8)
        self.assertEqual(len(w.agents),3*8+2)
        self.assertTrue(all((g,0) not in w.wires for g in gates))
        self.assertTrue(all((a,0) in w.wires and (b,0) in w.wires for a,b in p))

    def test_original_arity(self):
        self.assertEqual(ARITY,{'gamma':2,'delta':2,'epsilon':0})

    def test_single_matching_packet(self):
        w,r,p,t,gates,types=build(8)
        old=token(w,(r,1))
        pkt=inject(w,gates[0],types[0],loop=True)
        self.assertEqual(token(w,(r,1)),old)
        self.assertEqual(w.wires[(pkt,1)],(pkt,2))
        rules=drain(w)
        self.assertEqual(rules,['gamma-gamma','gamma-gamma'])
        self.assertNotEqual(token(w,(r,1)),old)
        self.assertEqual(port_class(w,r,1),'mutable_auxiliary')

    def test_alternating_packets(self):
        result=run(8,rounds=7)
        self.assertEqual(result['packet_symbols'],['gamma','delta']*3+['gamma'])
        self.assertEqual(result['receiver_changes'],7)
        self.assertEqual(result['native_rewrites'],14)
        self.assertEqual(result['external_packets'],7)
        self.assertEqual(result['externally_joined_internal_pairs'],0)
        self.assertTrue(result['future_gate_ready'])
        self.assertTrue(result['receiver_mutable'])

    def test_no_stage_reset(self):
        result=run(8,rounds=7)
        self.assertEqual(result['rows'][0]['remaining_agents'],3*8+2+1-4)
        self.assertTrue(all(x['receiver_survives'] for x in result['rows']))
        self.assertEqual(len(set(x['packet'] for x in result['rows'])),7)

    def test_repeated_gamma(self):
        r=run(12,rounds=12,pattern='uniform')
        self.assertEqual(r['packet_symbols'],['gamma']*12)
        self.assertEqual(r['receiver_changes'],12)

    def test_repeated_delta(self):
        r=run(12,rounds=12,pattern='uniform',first_symbol='delta')
        self.assertEqual(r['packet_symbols'],['delta']*12)
        self.assertEqual(r['receiver_changes'],12)

    def test_lengths(self):
        for n in (7,8,12,32,64,96):
            out=run(n,rounds=n)
            self.assertEqual(out['native_rewrites'],2*n)
            self.assertEqual(out['final_agents'],2)
            self.assertTrue(out['receiver_mutable'])

    def test_seven_message_capacity_spare(self):
        r=run(8,rounds=7)
        self.assertEqual(r['final_agents'],5)
        self.assertTrue(r['future_gate_ready'])

    def test_control_no_aux_loop(self):
        row=missing_loop_control()
        self.assertEqual(row['native_rules'],['gamma-gamma'])
        self.assertTrue(row['receiver_unchanged'])

    def test_wrong_socket_does_not_advance_receiver(self):
        row=wrong_socket_control()
        self.assertEqual(len(row['native_rules']),2)
        self.assertTrue(row['receiver_unchanged'])

    def test_missing_internal_wire_prevents_transmission(self):
        row=missing_gate_wire_control()
        self.assertEqual(len(row['native_rules']),1)
        self.assertTrue(row['receiver_unchanged'])

    def test_counterfactuals_all_stages(self):
        r=counterfactual_controls()
        self.assertTrue(r['all_pass'])
        self.assertEqual(len(r['controls']),7)
        for row in r['controls']:
            matched=row['alternatives'][row['expected_symbol']]
            self.assertTrue(matched['changed'] and matched['mutable'])
            self.assertTrue(all(x['after']!=matched['after'] for symbol,x in row['alternatives'].items() if symbol!=row['expected_symbol']))

    def test_epsilon_is_destructive_alternative(self):
        r=counterfactual_controls()
        for row in r['controls']:
            self.assertFalse(row['alternatives']['epsilon']['mutable'])

    def test_illegal_epsilon_loop(self):
        w,r,p,t,g,s=build(8)
        with self.assertRaises(ValueError):inject(w,g[0],'epsilon',loop=True)

    def test_bad_packet_symbol(self):
        w,r,p,t,g,s=build(8)
        with self.assertRaises(ValueError):inject(w,g[0],'unknown')

    def test_existing_socket_rejects_reuse(self):
        w,r,p,t,g,s=build(8)
        inject(w,g[0],s[0])
        with self.assertRaises(ValueError):inject(w,g[0],s[0])

    def test_round_count(self):
        with self.assertRaises(ValueError):run(8,rounds=0)
        with self.assertRaises(ValueError):run(8,rounds=9)

    def test_scheduler(self):
        base=run(12,rounds=11)
        for policy in ('min','max','random'):
            candidate=run(12,rounds=11,scheduler=policy,scheduler_seed=400)
            self.assertEqual([x['after'] for x in candidate['rows']],[x['after'] for x in base['rows']])

    def test_bad_scheduler(self):
        w,r,p,t,g,s=build(8)
        with self.assertRaises(ValueError):drain(w,scheduler='unknown')

    def test_relabel(self):
        base=run(8,rounds=7)
        for seed in range(16):
            c=run(8,rounds=7,relabel_seed=seed)
            self.assertEqual([x['after'] for x in c['rows']],[x['after'] for x in base['rows']])
            self.assertEqual([x['rules'] for x in c['rows']],[x['rules'] for x in base['rows']])

    def test_relabel_preserves_topology(self):
        w,r,p,t,g,s=build(8)
        v,rr,pp,tt,gg=relabel(w,r,p,t,g,31)
        self.assertEqual(len(w.wires),len(v.wires))
        self.assertEqual(token(w,(r,1)),token(v,(rr,1)))
        self.assertEqual(len(gg),len(g))
        v.validate()

    def test_archived_histories_replay(self):
        archive=make_archive()
        self.assertEqual(len(archive['histories']),4)
        for h in archive['histories']:
            self.assertTrue(replay(h)['verified'])

    def test_detect_event_hash_tamper(self):
        h=run(8,rounds=7,history=True)
        h['events'][0]['state_hash']='0'*64
        with self.assertRaises(AssertionError):replay(h)

    def test_detect_rule_tamper(self):
        h=run(8,rounds=7,history=True)
        h['events'][1]['rule']='gamma-delta'
        with self.assertRaises(AssertionError):replay(h)

    def test_detect_wrong_gate(self):
        h=run(8,rounds=7,history=True)
        h['events'][0]['gate']=h['receiver']
        with self.assertRaises((AssertionError,ValueError)):replay(h)

    def test_run_does_not_modify_source(self):
        w,r,p,t,g,s=build(8)
        before=w.state()
        run(8,rounds=7)
        self.assertEqual(w.state(),before)

    def test_report_recompute(self):
        r=experiment()
        self.assertEqual(len(r['constructed']),24)
        self.assertEqual(sum(x['passed'] for x in r['relabel']),256)
        self.assertEqual(r['scheduling'],{'attempted':48,'passed':48})

if __name__=='__main__':unittest.main()
