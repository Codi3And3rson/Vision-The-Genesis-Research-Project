"""Compare quota-saturated histories with unfiltered native wave prefixes."""
from g169_ideal import *

def run():
    rows=[]
    for r in load('g168_repair.json')['rows']:
        R=clone(r['remainder']);P=clone(r['root']);full=History(R);stop=full.wave(6);full.prepare();assert stop=='horizon'
        index={e['pair']:i for i,e in enumerate(full.events)}
        for K in (1,2):
            q=quota(R,P,K);h,_=quota_wave(R,q);ids={a:a for a in R.agents};match={}
            for i,e in enumerate(h.events):
                j=index[tuple(sorted(ids[a] for a in e['pair']))];f=full.events[j];assert f['rule']==e['rule']
                match[i]=j;ids.update(zip(e['born'],f['born']));assert {match[k] for k in bits(e['closure'])}==set(bits(f['closure']))
            eligible={i for i,e in enumerate(full.events) if all(a<=b for a,b in zip(full.counts(e['closure']),q))};assert set(match.values())==eligible
            rows.append(dict(label=r['label'],K=K,full_rounds=6,full_events=len(full.events),matched=len(match),eligible=len(eligible)))
    return dict(rows=rows)
if __name__=='__main__':
    z=run();save('g169_wavecheck.json',z);print(json.dumps(z,indent=2))
