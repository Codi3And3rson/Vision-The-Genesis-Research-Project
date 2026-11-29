"""Exhaustive bounded depth-first search of isolated input symbols; no reset within a path.
Search is explicitly laboratory-controlled, not self-selected input behavior.
"""
from __future__ import annotations
import argparse,json
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe
from g018_search import initial
from g020_lab import receive


def bounded_sequences(u,receiver,depth=7):
    branch_counts=Counter(); successes=[];best=[];fail_examples=[]
    frontier=['']
    for level in range(1,depth+1):
        new=[]
        for prefix in frontier:
            for sym in 'dge':
                seq=prefix+sym
                r=receive(u,receiver,seq)
                branch_counts['attempted']+=1
                if r['streak']==len(seq):
                    new.append(seq)
                    branch_counts[f'qualified_length_{level}']+=1
                    if not best or len(seq)>len(best[0]):best=[seq]
                    elif len(seq)==len(best[0]):best.append(seq)
                    if level==depth:successes.append(seq)
                else:
                    branch_counts[f'failed_length_{level}']+=1
                    if len(fail_examples)<8:fail_examples.append({'sequence':seq,'streak':r['streak'],'last':r['rounds'][-1].get('stop')})
        frontier=new
        if not frontier:break
    return {'depth':depth,'counts':dict(branch_counts),'max_streak':len(best[0]) if best else 0,
            'best_sequences':best[:30],'successes':successes[:30],
            'failure_examples':fail_examples}


def selected_search(indices_sizes=((37726,13),(50574,21),(75574,17),(77389,21))):
    rows=[]
    for index,size in indices_sizes:
        trial=initial(index,size=size)
        if trial is None:rows.append({'index':index,'eligible':False});continue
        u,anchor=trial
        result=bounded_sequences(u,anchor[0])
        rows.append({'index':index,'size':size,'anchor':list(anchor),'eligible':True,'result':result})
    return {'protocol':'all gamma/delta/epsilon prefix branches up to length seven; prune failed branches',
            'rows':rows}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args()
    result=selected_search()
    Path(args.output).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print([{'index':x['index'],'max_streak':x['result']['max_streak'],'best':x['result']['best_sequences'][:5],'attempts':x['result']['counts']['attempted']} for x in result['rows']])
