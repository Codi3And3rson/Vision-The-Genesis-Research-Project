"""Positive controls for the full cover/extension/witness pipeline."""
from g169_ideal import *

def run():
    states,tr=phase_states();rows=[]
    for i in (9,21,26,41,42):
        R=clone(states[i]);P,q,K=ledger_trace(R,tr[i:i+4]);h,b=quota_wave(R,q);s,stats,complete=covers(h,q,len(blocks(P)));assert complete and s
        f=finish(h,R,P,q,K,s);assert f['witness']
        w,c,k=ledger_trace(R,f['witness']['trace']);assert canon(w)==canon(P) and c==q and k==K
        rows.append(dict(window=i,q=q,K=K,events=len(h.events),covers=len(s),cover_stats=stats,finish=f))
    return dict(rows=rows)
if __name__=='__main__':save('g169_positive.json',run())
