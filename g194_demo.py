import json,sys
from g194_audit import *

def main():
    z=read('g194_evidence.json');a=read('g194_audit.json')
    if '--full' in sys.argv:
        assert json.loads(json.dumps(run()))==z
        assert audit(z)==a
    else:
        assert audit(z)==a
    print(json.dumps(dict(grafts=z['graft_stats'],distinct=len(z['screen']),screen_outcomes=Counter(x['status'] for x in z['screen']),lineage_audit=a['stats'],candidate_outcomes=Counter(x['status'] for x in z['searches']),forward=sum((Counter(x['forward']) for x in z['searches']),Counter()),inverse=sum((Counter(x['stats']) for x in z['searches']),Counter()),suffix_audit=sum((Counter(x) for x in a['suffixes']),Counter()),controls=len(z['controls']),autonomous_reproduction=False),indent=2))
if __name__=='__main__':main()
