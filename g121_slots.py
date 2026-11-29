"""Finite SMT synthesis of indexed-port periodic boundary constraints.
Requires libz3 (or use z3 Python bindings for the same SMT-LIB). Kernel unchanged.
"""
from itertools import combinations, permutations, product
from collections import Counter
import ctypes as C, ctypes.util, re, json, hashlib
from g120_compensation import exact
from g119_period import transducer,phase_graph,instantiate
from g118_cycle import Universe,clone,passive,mixed_cycle,sign,quotient,canon,read,write
from g064_recurrence import verify_mapping

class Solver:
    def __init__(self):
        self.z=z=C.CDLL(ctypes.util.find_library('z3') or 'libz3.so.4')
        for name,args,res in [('Z3_mk_config',[],C.c_void_p),('Z3_del_config',[C.c_void_p],None),('Z3_mk_context',[C.c_void_p],C.c_void_p),('Z3_del_context',[C.c_void_p],None),('Z3_eval_smtlib2_string',[C.c_void_p,C.c_char_p],C.c_char_p)]:
            f=getattr(z,name);f.argtypes=args;f.restype=res
    def run(self,script,names,timeout=3000):
        z=self.z;cfg=z.Z3_mk_config();ctx=z.Z3_mk_context(cfg);z.Z3_del_config(cfg)
        try:
            result=z.Z3_eval_smtlib2_string(ctx,(f'(set-option :timeout {timeout})\n'+script+'\n(check-sat)').encode()).decode().strip()
            if result=='sat':
                out=z.Z3_eval_smtlib2_string(ctx,('(get-value ('+' '.join(names)+'))').encode()).decode()
                vals=dict(re.findall(r'\((e\w+) (true|false)\)',out));assert set(vals)==set(names),(len(vals),len(names),out[:100]);return result,{k for k,v in vals.items() if v=='true'}
            assert result in ('unsat','unknown'),result
            return result,None
        finally:z.Z3_del_context(ctx)

def AND(*xs):return '(and '+' '.join(xs)+')' if len(xs)>1 else xs[0] if xs else 'true'
def OR(xs):return '(or '+' '.join(xs)+')' if len(xs)>1 else xs[0] if xs else 'false'
def ports(agents):return [(a,i) for a in sorted(agents) for i in range(3)]
def edge(t,x,y):
    if x==y:return 'false'
    a,b=sorted((x,y));return f'e{t}_{a[0]}_{a[1]}_{b[0]}_{b[1]}'

def encode(stages,events,mapping,cyclefree=True,closed=False,pin=None):
    """stages contain native agent IDs/types; events=(consumed,birth IDs).
    Initial->final bijection mapping. Exact Boolean wire relation, with no topology approximations.
    """
    lines=[];initial=[]
    def add(x):lines.append('(assert '+x+')')
    for t,ag in enumerate(stages):
        ps=ports(ag)
        for x,y in combinations(ps,2):
            var=edge(t,x,y);lines.append(f'(declare-const {var} Bool)')
            if t==0:initial.append(var)
        for x in ps:
            es=[edge(t,x,y) for y in ps if y!=x];add('((_ at-most 1) '+' '.join(es)+')')
            if closed or x[1]==0:add(OR(es))
        if cyclefree:
            for a in ag:lines.append(f'(declare-const r{t}_{a} Int)')
            for a in ag:add(f'(and (<= 0 r{t}_{a}) (<= r{t}_{a} {len(ag)}))')
            for x,y in combinations(ps,2):
                a,b=x[0],y[0];sx,sy=sign(ag[a],x[1]),sign(ag[b],y[1])
                if sx==sy:continue
                if sx!=1:a,b=b,a
                op='<' if ag[a]!=ag[b] else '<='
                add(f'(=> {edge(t,x,y)} ({op} r{t}_{a} r{t}_{b}))')
    for t,(pair,birth) in enumerate(events):
        a,b=pair;ag=stages[t];nxt=stages[t+1];add(edge(t,(a,0),(b,0)))
        if birth:
            if ag[a]=='delta':a,b=b,a
            p,q,r,s=birth;back={ (p,0):(a,1),(q,0):(a,2),(r,0):(b,1),(s,0):(b,2)}
            fixed={frozenset(e) for e in [((p,1),(r,1)),((p,2),(s,1)),((q,1),(r,2)),((q,2),(s,2))]}
            for x,y in combinations(ports(nxt),2):
                if frozenset((x,y)) in fixed:rhs='true'
                elif (x[0] in birth and x[1]!=0) or (y[0] in birth and y[1]!=0):rhs='false'
                else:rhs=edge(t,back.get(x,x),back.get(y,y))
                add(f'(= {edge(t+1,x,y)} {rhs})')
        else:
            # two disjoint splice edges; any surviving connection traverses 0, 1 or 2 splices.
            z=3 if ag[a]=='gamma' else 0
            f={(a,i):(b,z-i if z else i) for i in (1,2)};f.update({y:x for x,y in list(f.items())})
            for x,y in combinations(ports(nxt),2):
                terms=[edge(t,x,y)]
                for u,v in f.items():
                    terms.append(AND(edge(t,x,u),edge(t,v,y)))
                    for k,l in f.items():
                        if k in (u,v):continue
                        terms.append(AND(edge(t,x,u),edge(t,v,k),edge(t,l,y)))
                add(f'(= {edge(t+1,x,y)} {OR(terms)})')
    T=len(events)
    assert set(mapping)==set(stages[0]) and set(mapping.values())==set(stages[-1]) and all(stages[0][a]==stages[-1][b] for a,b in mapping.items())
    for x,y in combinations(ports(stages[0]),2):
        add(f'(= {edge(0,x,y)} {edge(T,(mapping[x[0]],x[1]),(mapping[y[0]],y[1]))})')
    if pin is not None:
        for x,y in combinations(ports(stages[0]),2):
            e=edge(0,x,y);add(e if pin.wires.get(x)==y else f'(not {e})')
    return '\n'.join(lines),initial

def template(order,g,d,extra=()):
    """g/d map ordered consumer slots to birth slots (0..3).
    Each birth feeds exactly one consumer at earliest strictly later occurrence.
    No permanent slots; extra names slots with one additional period of residence. Native ID allocation fixed.
    """
    bphase=[i for i,k in enumerate(order) if k=='M'];kinds={};birthslots={};consume={}
    for j,i in enumerate(bphase):
        birthslots[i]=[('d',2*j),('d',2*j+1),('g',2*j),('g',2*j+1)]
    for species,assignment in [('g',g),('d',d)]:
        slots=[]
        for i,k in enumerate(order):
            if k=='M':slots.append(i)
            elif k==species.upper():slots.extend([i,i])
        for i,b in zip(slots,assignment):consume.setdefault(i,[]).append((species,b))
    born_at={s:i for i,ss in birthslots.items() for s in ss};dead_at={s:i for i,ss in consume.items() for s in ss}
    def typ(s):return 'gamma' if s[0]=='g' else 'delta'
    queues={s:[] for s in born_at};n=1
    for s in sorted(queues):
        for _ in range(int(dead_at[s]<=born_at[s])+int(s in extra)):
            queues[s].append(n);n+=1
    initial={s:list(q) for s,q in queues.items()};stages=[{a:typ(s) for s,q in queues.items() for a in q}];events=[]
    for i,k in enumerate(order):
        p=tuple(queues[s].pop(0) for s in consume[i]);birth=[]
        for s in birthslots.get(i,[]):queues[s].append(n);birth.append(n);n+=1
        events.append((p,birth));stages.append({a:typ(s) for s,q in queues.items() for a in q})
    assert all(len(initial[s])==len(queues[s]) for s in queues)
    mapping={a:b for s in queues for a,b in zip(initial[s],queues[s])}
    return stages,events,mapping

def assignments(order,sp):
    slots=[i for i,k in enumerate(order) for _ in range(1 if k=='M' else 2 if k==sp else 0)]
    a=slots.index(order.index(sp));return [p for p in permutations(range(4)) if p[a]<p[a+1]]

def materialize(stages,events,mapping,model):
    u=Universe(capacity=8192,fuel=1000000)
    u.agents=stages[0].copy();u.next_id=max(u.agents,default=0)+1
    for x,y in combinations(ports(u.agents),2):
        if edge(0,x,y) in model:u.connect(x,y)
    u.validate();v=clone(u);trace=[];sizes=[len(u.agents)];cycles=[bool(mixed_cycle(u))];shed=[len(passive(u)[0])]
    for i,(p,birth) in enumerate(events):
        assert tuple(sorted(p)) in v.active_pairs();n=v.next_id;v.rewrite(*p);assert list(range(n,v.next_id))==birth;assert v.agents==stages[i+1];trace.append(list(sorted(p)));sizes.append(len(v.agents));cycles.append(bool(mixed_cycle(v)));shed.append(len(passive(v)[0]))
    assert verify_mapping(u,v,mapping)
    assert set(u.active_pairs())<=set(map(tuple,trace));assert not any(shed)
    return u,trace,dict(initial=u.state(),trace=trace,mapping=mapping,population=sizes,mixed_cycles=cycles,shedding=shed)

def sweep():
    solver=Solver();rows=[];stats=Counter();examples={};
    for order in [('M','M','G','D'),('M','M','D','G'),('M','G','M','D')]:
        for g,d in product(assignments(order,'G'),assignments(order,'D')):
            stages,ev,mapping=template(order,g,d);row=dict(order=order,g=g,d=d,population=[len(a) for a in stages]);stats['templates']+=1
            for cf in (False,True):
                key='cyclefree' if cf else 'unrestricted';script,names=encode(stages,ev,mapping,cf);status,model=solver.run(script,names);row[key]=status;stats[key+'_'+status]+=1
                if status=='sat':
                    u,trace,cert=materialize(stages,ev,mapping,model);assert not cf or not any(cert['mixed_cycles']);t=transducer(u,trace);z=exact(phase_graph(t),t['weights']);cert['compensation']=z;stats[key+'_native_rewrites']+=len(trace);stats[key+'_'+z['status']]+=1;row[key+'_witness']=cert
                    if z['status']=='bounded':cert['quotient']=quotient(u,limit=2048,bound=128);examples.setdefault('bounded',cert)
                    else:examples.setdefault('unbounded',cert)
                if not cf and status=='unsat':row['cyclefree']='implied_unsat';stats['cyclefree_implied_unsat']+=1;break
            rows.append(row)
        print(order,dict(stats),flush=True)
    return dict(stats=dict(stats),rows=rows,examples=examples)
if __name__=='__main__':
    result=sweep();write('g121_slots.json',result);print(result['stats'])
