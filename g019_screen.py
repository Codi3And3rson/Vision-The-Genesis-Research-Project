"""Search predeclared world/receiver policies for >4 input-dependent native responses.

The unique/structurally-ranked nearest input source is computed from graph
geometry only; it refuses unresolved symmetric ties rather than using node IDs.
"""
import argparse,json
from pathlib import Path
from collections import Counter
from g018_search import initial
from g019_lab import run_unique

def screen(*,start,n,size,rounds=7):
    counts=Counter();witnesses=[];rows=[]
    for index in range(start,start+n):
        trial=initial(index,size=size)
        if trial is None:
            counts['ineligible']+=1;continue
        u,anchor=trial
        r=run_unique(u,anchor,'d'*rounds)
        counts['eligible']+=1;counts[f'initial_streak_{r["streak"]}']+=1
        if r['streak']>=1:counts['one_response']+=1
        if r['streak']>=2:counts['two_responses']+=1
        if r['streak']>=3:counts['three_responses']+=1
        if r['streak']>=4:counts['four_responses']+=1
        if r['streak']>=5:counts['five_responses']+=1
        if r['streak']>=7:counts['seven_responses']+=1
        stop=next((x.get('stop') for x in r['rounds'] if x.get('stop') != 'quiescent'),'quiescent')
        counts['stop_'+stop]+=1
        rows.append({'index':index,'anchor':list(anchor),'streak':r['streak'],'completed':r['completed'],'last_output':r['last_output'],'first_stop':stop})
        if r['streak']>=3:witnesses.append({'index':index,'anchor':list(anchor),'streak':r['streak'],'result':r})
    return {'parameters':{'start':start,'n':n,'size':size,'rounds':rounds,'source':'geometric nearest; unique structurally distinguished tie (5-step port-labeled WL); unresolved tie stops'},
            'counts':dict(counts),'witnesses':witnesses,'rows':rows}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,default=36000);ap.add_argument('--n',type=int,default=2048);ap.add_argument('--size',type=int,default=13);ap.add_argument('--output',default='g019_screen.json');args=ap.parse_args()
    data=screen(start=args.start,n=args.n,size=args.size)
    Path(args.output).write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    print(args.output,data['counts'])
