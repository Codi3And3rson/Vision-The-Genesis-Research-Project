"""Independent exhaustive native-ideal audit of compatibility and multiplicity."""
from g173_compat import *
def run():
    stats=collections.Counter();rows=[];examples=[]
    for row in load('g169_audit.json')['rows']:
        R=clone(row['root']);q=tuple(row['q']);h,_=quota_wave(R,q);o=Paths(R,h);seen={0};todo=[0];full=[]
        while todo:
            m=todo.pop();c=h.counts(m)
            if c==q:full.append(m)
            for i,e in enumerate(h.events):
                if m>>i&1 or c[e['rule']]>=q[e['rule']] or e['closure']&~m!=1<<i:continue
                n=m|1<<i
                if n not in seen:seen.add(n);todo.append(n)
        if not full:continue
        m=min(full);P,_,_=h.replay(R,m);C=Constraints(R,P,o.defect(m));assert C.q==q;A=Compatibility(C)
        native=[signatures(h.replay(R,m)[0]) for m in sorted(seen)];stats['native_ideals']+=len(native)
        keys=sorted({k for s in native for k in s},key=lambda k:(len(C.groups[k]),k))[:12]
        ds=[{k:d} for k in keys for d in (1,2,3)]+[{a:1,b:1} for a,b in itertools.combinations(keys,2)]+[{a:2,b:1} for a,b in itertools.combinations(keys[:6],2)]+[{k:1 for k in ks} for ks in itertools.combinations(keys[:6],3)]
        st=collections.Counter()
        for d in ds:
            expected=any(all(s[k]>=v for k,v in d.items()) for s in native);z=A.check(d,10000);assert z['status']!='capped';assert (z['status']=='reachable')==expected,(row['label'],d,z)
            st[z['status']]+=1
            if expected:replay(C,R,z)
            elif len(d)>1 and all(any(s[k]>=v for s in native) for k,v in d.items()):
                st['joint_only_exclusions']+=1
                if len(examples)<6:examples.append(dict(label=row['label'],root=R.state(),target=P.state(),K=o.defect(m),demands=z['demands']))
        rows.append(dict(label=row['label'],ideals=len(native),stats=dict(st)));stats.update(st)
    z=dict(stats=dict(stats),rows=rows,examples=examples);save('g173_audit.json',z);return z
if __name__=='__main__':print(json.dumps(run()['stats'],indent=2))
