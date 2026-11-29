"""G-047: a stable SERVICE NAME with EXPLICIT non-native boundary-token semantics.

Two implementations are compared: the inherited G-045 host root dereference,
and this environment-managed token which observes root-wire changes *after* each
native rewrite and supplies the physical principal port for every host contact.
The client does not see physical IDs, but the environment still performs routing.
No change to genesis_kernel.py or the six interaction-combinator rules.
"""
from __future__ import annotations
import argparse
import itertools
import json
import random
from dataclasses import dataclass, field
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe, digest
from g045_binary_pointer import (build, packet, read_bit, root_target, run as moving_run,
                                 KERNEL_SHA, SYMS)
from g036_selector import relabel

ROOT=Path(__file__).resolve().parent
SERVICE_ADDRESS='genesis://binary-inlet/one'  # environmental namespace, NOT a port primitive


class BoundaryUnavailable(RuntimeError):
    pass


@dataclass
class BoundaryToken:
    """Minimal external adapter: an address anchored at root. NOT native Genesis.

    The environment reads root's edge immediately after each *native* rewrite.
    It never rewires the existing Genesis seed, but host packet contacts require
    its knowledge of the currently free replacement principal port. This is an
    additional host-side event observer plus address mapper, not spontaneous
    routing performed by native graph rewrites.
    """
    address: str
    root: int
    peer: tuple[int,int] | None
    ready_port: tuple[int,int] | None
    observations: int = 0
    peer_changes: int = 0
    ready_changes: int = 0
    contact_resolutions: int = 0
    history: list = field(default_factory=list)

    @classmethod
    def register(cls,u:Universe,root:int,address:str=SERVICE_ADDRESS):
        if not isinstance(address,str) or not address:
            raise ValueError('Service address required')
        if u.agents.get(root)!='delta' or (root,1) not in u.wires:
            raise BoundaryUnavailable('No stable anchored root')
        p=u.wires[(root,1)]
        ready=cls._ready(u,p)
        if ready is None:
            raise BoundaryUnavailable('No initial native receiving gate')
        return cls(address,root,p,ready,observations=1,
                   history=[{'event':'registration','root_peer':list(p),'ready_port':list(ready)}])

    @staticmethod
    def _ready(u,peer):
        if peer and peer[1]==1 and u.agents.get(peer[0])=='gamma' and (peer[0],0) not in u.wires:
            return (peer[0],0)
        return None

    def resolve(self,u,address):
        """HOST service lookup: uses cached port, not a native wire or rewrite."""
        if address != self.address:
            raise BoundaryUnavailable('Unknown service address')
        self.contact_resolutions+=1
        # Validate cached endpoint without chasing root; stale port must fail.
        if (self.ready_port is None or not u._valid_port(self.ready_port)
                or self.ready_port in u.wires):
            raise BoundaryUnavailable('Cached target is unavailable')
        if u.agents.get(self.ready_port[0])!='gamma' or self.ready_port[1]!=0:
            raise BoundaryUnavailable('Cached target is not a gamma principal')
        return self.ready_port

    def observe(self,u):
        """Additional environment rule, called AFTER every native rewrite.

        Follow exactly one anchored root edge; do not traverse a graph or call
        Universe.connect. A transient not-ready peer is permitted during rewrite.
        """
        if u.agents.get(self.root)!='delta':
            raise BoundaryUnavailable('Anchored root consumed')
        newpeer=u.wires.get((self.root,1))
        newready=self._ready(u,newpeer)
        changed=newpeer!=self.peer
        ready_changed=newready!=self.ready_port
        self.observations+=1
        if changed:self.peer_changes+=1
        if ready_changed:self.ready_changes+=1
        if changed or ready_changed:
            self.history.append({'event':'environment_retarget','after_tick':u.tick,
                                 'old_peer':list(self.peer) if self.peer else None,
                                 'new_peer':list(newpeer) if newpeer else None,
                                 'new_ready':list(newready) if newready else None})
        self.peer=newpeer
        self.ready_port=newready


def native_with_observer(u,service,*,scheduler='min',seed=0,trace=False,horizon=100):
    if scheduler not in ('min','max','random'):
        raise ValueError('Unsupported scheduler')
    rng=random.Random(seed)
    events=[];count=0
    for _ in range(horizon):
        pairs=u.active_pairs()
        if not pairs:break
        pair=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
        rule=u.rewrite(*pair)
        service.observe(u)  # EXTERNAL event observer, not a Genesis native operation.
        count+=1
        if trace:
            events.append({'pair':list(pair),'rule':rule,'after_hash':digest(u.state()),
                           'environment_ready':list(service.ready_port) if service.ready_port else None,
                           'environment_peer':list(service.peer) if service.peer else None})
    else:raise RuntimeError('Rewrite horizon reached')
    assert not u.active_pairs()
    return count,events


def normalize_word(word):
    if not isinstance(word,str) or not word or any(c not in 'GD' for c in word):
        raise ValueError('Expected a nonempty G/D word')
    return word


def run_service(word,*,trace=False,relabel_seed=None,scheduler='min',sched_seed=0):
    """A fixed client service name; an ENVIRONMENT resolves changing physical IDs.

    No host changes any existing seed wire after construction. New host packet
    agents and one host contact per symbol are explicit in the event record.
    No additional generator or unbounded capacity is claimed.
    """
    word=normalize_word(word)
    u,roles=build(len(word))
    if relabel_seed is not None:u,roles=relabel(u,roles,relabel_seed)
    root=roles['root']
    initial=u.state() if trace else None
    service=BoundaryToken.register(u,root)
    stages=[];consumed_gates=[];native_births=0
    for i,c in enumerate(word):
        symbol={'G':'gamma','D':'delta'}[c]
        oldcodes=''.join(read_bit(u,roles[f'register_{j}']) for j in range(i))
        reg=roles[f'register_{i}']
        assert (reg,1) in u.wires and read_bit(u,reg)=='?'
        before=u.state() if trace else None
        port=service.resolve(u,SERVICE_ADDRESS)
        # This assertion is a scientific check; the environmental SERVICE did
        # not use the reference function to resolve the receiving endpoint.
        assert port[0]==roles[f'gate_{i}']
        ids=packet(u,symbol)  # EXTERNAL manufacturing, independent of client address.
        prepared=u.state() if trace else None
        u.connect((ids[0],0),port)  # EXTERNAL routing/contact.
        contacted=u.state() if trace else None
        assert oldcodes==''.join(read_bit(u,roles[f'register_{j}']) for j in range(i))
        assert read_bit(u,reg)=='?'
        next_before=u.next_id
        count,events=native_with_observer(u,service,scheduler=scheduler,
                                          seed=sched_seed+i*913,trace=trace)
        assert count==3 and not u.active_pairs()
        assert port[0] not in u.agents
        assert read_bit(u,reg)==c
        assert oldcodes==''.join(read_bit(u,roles[f'register_{j}']) for j in range(i))
        assert (root,1) in u.wires and root in u.agents
        native_births+=u.next_id-next_before
        consumed_gates.append(port[0])
        stages.append({'index':i,'bit':c,'client_address':SERVICE_ADDRESS,
                       'environment_contact_target':list(port),
                       'host_packet_ids':ids,'host_packet_contact':True,
                       'native_rewrites':count,'native_births':u.next_id-next_before,
                       'register_id':reg,'readout':read_bit(u,reg),
                       'root_peer_after':list(u.wires[(root,1)]),
                       'ready_port_after':list(service.ready_port) if service.ready_port else None,
                       'state_sha256':digest(u.state()),
                       **({'before_state':before,'prepared_state':prepared,
                           'contacted_state':contacted,'native_events':events,
                           'after_state':u.state()} if trace else {})})
    code=''.join(read_bit(u,roles[f'register_{i}']) for i in range(len(word)))
    assert code==word
    expected_next=(roles[f'gate_{len(word)}'],0)
    assert service.ready_port==expected_next
    assert len(set(consumed_gates))==len(word)
    return {'experiment':'G-047 environment-managed boundary token','input_word':word,
            'output_code':code,'accepted':len(word),'client_address':SERVICE_ADDRESS,
            'address_stays_fixed':True,'host_resolves_each_contact':True,
            'host_creates_each_packet':True,'external_service_adapter_present':True,
            'native_stages':len(word),'native_rewrites':3*len(word),
            'native_births':native_births,'prebuilt_registers':len(word),
            'prebuilt_gates':len(word)+1,'prebuilt_seed_agents':4*len(word)+2,
            'host_packet_agents':3*len(word),'contact_resolutions':service.contact_resolutions,
            'environment_root_edge_reads':service.observations,
            'environment_peer_changes':service.peer_changes,
            'environment_ready_changes':service.ready_changes,
            'distinct_consumed_physical_gates':len(set(consumed_gates)),
            'final_ready_port':list(service.ready_port),
            'root_id':root,'roles':roles,'stages':stages,
            'client_never_provides_agent_id':True,
            'fully_native_fixed_external_interface':False,
            'perpetual_communication':False,
            'service_history':service.history if trace else None,
            **({'initial_state':initial,'final_state':u.state()} if trace else {})}


def frozen_token_control(word='GD'):
    """Without environment retargeting the stable label fails after one input."""
    normalize_word(word)
    if len(word)<2:raise ValueError('At least two messages required')
    u,roles=build(len(word));root=roles['root']
    svc=BoundaryToken.register(u,root)
    before=svc.ready_port
    ids=packet(u,{'G':'gamma','D':'delta'}[word[0]])
    u.connect((ids[0],0),svc.resolve(u,SERVICE_ADDRESS))
    native_count=0
    for _ in range(12):
        active=u.active_pairs()
        if not active:break
        u.rewrite(*active[0]);native_count+=1
    assert native_count==3
    assert before[0] not in u.agents
    assert svc.ready_port==before
    try:svc.resolve(u,SERVICE_ADDRESS)
    except BoundaryUnavailable as exc:failure=str(exc)
    else:raise AssertionError('Frozen token unexpectedly resolved a consumed gate')
    return {'first_symbol':word[0],'second_symbol':word[1],
            'first_message_native_rewrites':native_count,
            'frozen_target':list(before),'native_root_target_after':root_target(u,root),
            'second_contact_rejected':True,'reason':failure,
            'external_observer_needed':True}


def no_contact_control(symbol='gamma'):
    """Preparing a packet is not a native message or a memory write."""
    u,roles=build(2);root=roles['root'];reg=roles['register_0']
    svc=BoundaryToken.register(u,root)
    initial=digest(u.state());target=svc.ready_port
    ids=packet(u,symbol)
    assert not u.active_pairs()
    assert svc.ready_port==target and read_bit(u,reg)=='?'
    return {'symbol':symbol,'initial_state_hash':initial,
            'packet_agents_created':ids,'host_contact_occurred':False,
            'native_rewrites':0,'register_readout':read_bit(u,reg),
            'token_unchanged':True}


def wrong_root_control():
    u,r=build(2)
    other=u.new_agent('delta')
    try:BoundaryToken.register(u,other)
    except BoundaryUnavailable as exc:return {'unwired_anchor_rejected':True,'reason':str(exc)}
    raise AssertionError('Unwired root should not register')


def enumerate_words(depth=8):
    if depth<1:raise ValueError('Positive depth required')
    distinct=set();total_native=0;total_retarget=0
    for letters in itertools.product('GD',repeat=depth):
        w=''.join(letters)
        r=run_service(w)
        assert r['output_code']==w
        distinct.add(r['output_code'])
        total_native+=r['native_rewrites']
        total_retarget+=r['environment_peer_changes']
    return {'depth':depth,'histories':2**depth,'accepted_histories':len(distinct),
            'distinct_terminal_vectors':len(distinct),'total_native_rewrites':total_native,
            'total_environment_peer_changes':total_retarget}


def comparison(word,trace=False):
    moving=moving_run(word,trace=trace)
    service=run_service(word,trace=trace)
    assert moving['output_code']==service['output_code']==word
    assert moving['native_rewrites']==service['native_rewrites']==3*len(word)
    assert moving['native_births']==service['native_births']
    assert [s['host_target_id'] for s in moving['stages']]==[s['environment_contact_target'][0] for s in service['stages']]
    assert [s['final_state_sha256'] for s in moving['stages']]==[s['state_sha256'] for s in service['stages']]
    if trace:assert moving['final_state']==service['final_state']
    return {'word':word,'identical_native_terminal_state':True,
            'same_physical_contacts':True,'same_native_rewrites':True,
            'moving_host_dereferences_root':True,
            'stable_token_environment_dereferences_root_after_rewrites':True,
            'native_fixed_physical_dock':False}


def compare_all_eight():
    checks=0
    for bits in itertools.product('GD',repeat=8):
        comparison(''.join(bits))
        checks+=1
    return {'depth':8,'histories_checked':checks,'terminal_state_hashes_equal':checks,
            'moving_gate_contact_sequence_equal':checks}


def relabel_and_schedule():
    words=('GDGGDDGD','DDDDGGGG','GGGGGGGG','DGDGDGDG')
    counts=Counter()
    for w in words:
        for seed in (0,1,7,19,42,99):
            x=run_service(w,relabel_seed=seed)
            assert x['output_code']==w
            counts['relabel_cases']+=1
        for scheduler,sched_seed in (('max',0),('random',11),('random',89)):
            x=run_service(w,scheduler=scheduler,sched_seed=sched_seed)
            assert x['output_code']==w
            counts['scheduler_cases']+=1
    return dict(counts)


def study():
    witness=run_service('GDGGDDGD',trace=True)
    return {'experiment':'G-047 stable external service label / moving internal gate',
            'kernel_sha256':KERNEL_SHA,'service_address':SERVICE_ADDRESS,
            'witness':witness,'second_witness':run_service('DGDGDGDGDGDGDGDG',trace=True),
            'comparison':comparison('GDGGDDGD',trace=True),
            'exhaustive_eight':enumerate_words(8),
            'g045_equivalence_eight':compare_all_eight(),
            'mixed_64_summary':{k:v for k,v in run_service('GD'*32).items()
                                if k not in ('roles','stages','service_history')},
            'relabel_scheduler':relabel_and_schedule(),
            'frozen_token':frozen_token_control(),
            'no_contact_gamma':no_contact_control('gamma'),
            'no_contact_delta':no_contact_control('delta'),
            'wrong_root':wrong_root_control(),
            'native_only_strict_fixed_port_service':False,
            'environment_token_adds_capability':True,
            'packet_and_contact_remain_host_operations':True,
            'prebuilt_finite_gates_and_registers':True,
            'native_unbounded_autonomy_demonstrated':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--save',action='store_true')
    opts=p.parse_args();result=study()
    if opts.save:(ROOT/'g047_service_results.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'codes':result['exhaustive_eight']['distinct_terminal_vectors'],
                      'witness_rewrites':result['witness']['native_rewrites'],
                      'external_root_edge_reads':result['witness']['environment_root_edge_reads']},indent=2))
