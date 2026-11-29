"""Genesis G-004: measurable input/output response and component-loss screening.

This is an EXTERNAL OBSERVATION HARNESS. It does not alter the three combinator
symbols or any of the six native rewrite laws. Attaching a test symbol and
removing nodes are experimental initial-condition manipulations, NOT emergent
behaviors or living organisms. Probe outcomes are only operational responses.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import random
from collections import Counter, deque
from pathlib import Path
from typing import Any

from genesis_explorer import random_net
from genesis_kernel import ARITY, Universe, UniverseArchive, canonical, digest
from genesis_resilience import advance, apply_intervention, clone

PROBES = ('gamma', 'delta', 'epsilon')


def available_ports(u: Universe) -> list[tuple[int, int]]:
    return sorted((n, p) for n, symbol in u.agents.items()
                  for p in range(ARITY[symbol] + 1) if (n, p) not in u.wires)


def distance(u: Universe, a: int, b: int) -> int | None:
    q = deque([(a, 0)])
    seen = {a}
    while q:
        n, d = q.popleft()
        if n == b:
            return d
        for p in range(ARITY[u.agents[n]] + 1):
            other = u.wires.get((n, p))
            if other and other[0] not in seen:
                seen.add(other[0])
                q.append((other[0], d + 1))
    return None


def read_port(u: Universe, output: tuple[int, int]) -> list[Any]:
    node, port = output
    if node not in u.agents:
        return ['lost']
    other = u.wires.get(output)
    return ['present', u.agents[node], port,
            None if other is None else [u.agents[other[0]], other[1]]]


def run_probe(base: Universe, input_port: tuple[int, int], output_port: tuple[int, int],
              symbol: str, *, steps: int = 24, scheduler: str = 'min', schedule_seed: int = 0,
              archive: UniverseArchive | None = None, world_name: str | None = None) -> dict[str, Any]:
    if symbol not in PROBES:
        raise ValueError('Unsupported input symbol')
    u = clone(base)
    if input_port not in available_ports(u):
        raise ValueError('Input port is not open')
    if output_port not in available_ports(u) or output_port == input_port:
        raise ValueError('Output port is not a separate open port')
    n = u.new_agent(symbol)
    u.connect(input_port, (n, 0))
    u.validate()
    rng = random.Random(schedule_seed)
    if archive:
        if not world_name:
            raise ValueError('Archive requires a name')
        archive.initialize(world_name, u)
    measures = {'0': read_port(u, output_port)}
    stop = 'horizon_active'
    applied = 0
    for k in range(1, steps + 1):
        if not u.active_pairs():
            stop = 'normal_form'
            break
        if u.fuel == 0:
            stop = 'fuel_exhausted'
            break
        try:
            event = advance(u, scheduler, rng)
        except RuntimeError as e:
            if 'capacity' in str(e) or 'slots' in str(e):
                stop = 'capacity_limited'
                break
            raise
        applied = k
        if archive:
            archive.commit_step(world_name, u, event)
        if k in (1, 4, 8, 12, 24, 48):
            measures[str(k)] = read_port(u, output_port)
    # We deliberately record the actual step count. Do not claim to have
    # observed a horizon if the configuration terminated sooner.
    return {'probe': symbol, 'steps_executed': applied, 'stop': stop,
            'output_at_stop': read_port(u, output_port), 'observations': measures,
            'final_state_hash': digest(u.state()), 'agents': len(u.agents)}


def response_map(base: Universe, inp: tuple[int,int], out: tuple[int,int],
                 *, steps: int = 24, scheduler: str = 'min',
                 archive: UniverseArchive | None = None, prefix: str = '') -> dict[str,Any]:
    return {sym: run_probe(base,inp,out,sym,steps=steps,scheduler=scheduler,
                           archive=archive, world_name=(prefix+'-'+sym if archive else None))
            for sym in PROBES}


def profile(responses: dict[str,dict]) -> tuple[str,...]:
    return tuple(canonical(responses[s]['output_at_stop']) for s in PROBES)


def viable(responses: dict[str,dict]) -> bool:
    ends = profile(responses)
    # Demand a nontrivial input/output distinction and successful execution.
    return (len(set(ends)) > 1 and
            all(responses[s]['steps_executed'] >= 1 for s in PROBES) and
            any(responses[s]['output_at_stop'][0] == 'present' for s in PROBES))


def choose_candidate(*, trials: int = 200, agents: int = 8, open_probability: float = .45,
                     steps: int = 24) -> tuple[Universe, dict[str,Any], dict[str,dict],dict]:
    if trials < 1 or agents < 3 or not (0 < open_probability < 1):
        raise ValueError('Invalid search configuration')
    stats = Counter()
    best = None
    for seed in range(trials):
        u = random_net(seed,n_agents=agents,open_probability=open_probability,
                       capacity=128,fuel=300)
        ports = available_ports(u)
        stats['initial_conditions'] += 1
        if len(ports) < 2:
            continue
        # Pair budget is fixed before seeing outcomes. Avoid adjacent and
        # disconnected input/output ports to reduce trivial readouts.
        pairs = [(a,b) for a in ports[:8] for b in ports[:8]
                 if a != b and a[0] != b[0] and
                 distance(u,a[0],b[0]) is not None and distance(u,a[0],b[0]) >= 2]
        for inp, out in pairs[:20]:
            stats['assayed_port_pairs'] += 1
            responses = response_map(u,inp,out,steps=steps)
            if viable(responses):
                stats['discriminating_pairs'] += 1
                alternate = response_map(u,inp,out,steps=steps,scheduler='max')
                score = (int(profile(responses) == profile(alternate)),
                         int(viable(alternate)),
                         len(set(profile(responses))),
                         sum(r['output_at_stop'][0]=='present' for r in responses.values()),
                         sum(r['steps_executed'] for r in responses.values()), -seed)
                if best is None or score > best[0]:
                    best = (score,clone(u),{'seed':seed,'input':list(inp),'output':list(out)},responses)
    if best is None:
        raise RuntimeError('No valid input-output witness within bounded search; no discovery claimed')
    _, world, identity, responses = best
    return world, identity, responses, dict(stats)


def loss_screen(world: Universe, inp: tuple[int,int], out: tuple[int,int],
                baseline: dict[str,dict], *, steps: int = 24) -> dict[str, Any]:
    tested=[]
    for n in sorted(world.agents):
        if n in (inp[0],out[0]):
            continue
        mutant=apply_intervention(world,{'kind':'remove_node','node':n})
        # Do not evaluate invalid I/O interfaces.
        if inp not in available_ports(mutant) or out not in available_ports(mutant):
            continue
        res=response_map(mutant,inp,out,steps=steps)
        preserved = [s for s in PROBES
                     if res[s]['output_at_stop'] == baseline[s]['output_at_stop']]
        tested.append({'removed_node':n,'preserved_probes':preserved,
                       'matched_all_probes':len(preserved)==len(PROBES),
                       'responses':{s:res[s]['output_at_stop'] for s in PROBES}})
    return {'tested':len(tested),'all_probe_preserved':sum(x['matched_all_probes'] for x in tested),
            'trials':tested,
            'interpretation':'Functional response retention after externally removed material is not evidence of active repair or material regeneration.'}


def manifest_hash(document: dict[str,Any]) -> str:
    return digest({k:v for k,v in document.items() if k!='manifest_hash'})


def search(args: argparse.Namespace) -> None:
    for p in (args.report,args.db):
        if Path(p).exists():
            raise FileExistsError(f'Refusing to overwrite experiment artifact: {p}')
    world, identity, responses, stats = choose_candidate(
        trials=args.trials, agents=args.agents, open_probability=args.open_probability,steps=args.steps)
    inp,out=tuple(identity['input']),tuple(identity['output'])
    alt=response_map(world,inp,out,steps=args.steps,scheduler='max')
    loss=loss_screen(world,inp,out,responses,steps=args.steps)
    with UniverseArchive(args.db) as archive:
        archived=response_map(world,inp,out,steps=args.steps,archive=archive,prefix='probe')
        checks={s:archive.verify('probe-'+s) for s in PROBES}
        assert profile(archived)==profile(responses)
    document={'experiment':'GENESIS G-004 / functional input-output assay',
              'physics':'Unmodified interaction combinator rules (gamma delta epsilon)',
              'method':'External primitive attached at one free port; read state of separate output port after lawful rewrites',
              'parameters':{'trials':args.trials,'agents':args.agents,'steps':args.steps,
                            'open_probability':args.open_probability},
              'search':stats,'selected':identity,'initial_state':world.state(),
              'responses_min':responses,'responses_max':alt,'loss_screen':loss,
              'archive_verification':checks,
              'limitations':['Observed input-output distinctions are operational, not intelligence or an evolved biological function.',
                             'The input injections are external experiments, not internally generated behavior.',
                             'No material supply, metabolism, self-repair or autonomous reproduction is demonstrated.',
                             'No universal claim: sample selection favors a responding witness, and horizon is finite.',
                             'Removal of non-interface nodes may leave output intact without repair; this is retention, not regeneration.']}
    document['manifest_hash']=manifest_hash(document)
    Path(args.report).write_text(json.dumps(document,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print('SEARCH',canonical(stats))
    print('SELECTED',canonical(identity))
    print('RESPONSES_MIN',canonical({s:r['output_at_stop'] for s,r in responses.items()}))
    print('RESPONSES_MAX',canonical({s:r['output_at_stop'] for s,r in alt.items()}))
    print('LOSS_SCREEN',canonical({'tested':loss['tested'],'all_probe_preserved':loss['all_probe_preserved']}))
    print('VERIFY',canonical(checks))
    print('REPORT',args.report)


def verify(args: argparse.Namespace) -> None:
    report=json.loads(Path(args.report).read_text(encoding='utf-8'))
    if report.get('manifest_hash')!=manifest_hash(report):
        raise AssertionError('Manifest changed')
    selected=report['selected']; inp,out=tuple(selected['input']),tuple(selected['output'])
    world=Universe.from_state(report['initial_state'])
    if report['responses_min']!=response_map(world,inp,out,steps=report['parameters']['steps']):
        raise AssertionError('Independent recomputation differs')
    if report['responses_max']!=response_map(world,inp,out,steps=report['parameters']['steps'],scheduler='max'):
        raise AssertionError('Alternative schedule differs')
    if report['loss_screen']!=loss_screen(world,inp,out,report['responses_min'],steps=report['parameters']['steps']):
        raise AssertionError('Loss screen differs')
    with UniverseArchive(args.db) as archive:
        result={s:archive.verify('probe-'+s) for s in PROBES}
        if result!=report['archive_verification']:
            raise AssertionError('Archived history differs')
    print('VERIFY',canonical({'verified':True,'selected':selected,
                              'branches':len(result),'manifest_hash':report['manifest_hash']}))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['search','verify'])
    p.add_argument('--trials',type=int,default=200)
    p.add_argument('--agents',type=int,default=8)
    p.add_argument('--steps',type=int,default=24)
    p.add_argument('--open-probability',type=float,default=.45)
    p.add_argument('--db',default='functional_world.sqlite')
    p.add_argument('--report',default='functional_report.json')
    args=p.parse_args()
    if args.command=='search':search(args)
    else:verify(args)

if __name__=='__main__':main()
