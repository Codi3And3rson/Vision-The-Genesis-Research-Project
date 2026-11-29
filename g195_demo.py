import sys
from g195_audit import *
def main():
    s=read('g195_screen.json');z=read('g195_search.json');a=read('g195_audit.json');rows=z['searches']+z['adaptive']
    if '--audit' in sys.argv or '--full' in sys.argv:
        assert audit_screen(s)==a['screen'];assert audit_search(z)==a['suffixes']
    if '--full' in sys.argv:
        assert json.loads(json.dumps(run_screen()))==s
        assert json.loads(json.dumps(run_search(s)))==z
    print(json.dumps(dict(inherited_profiles=len(s['profiles']),extended_outcomes=Counter(r['status'] for r in s['extended']),new_grafts=len(s['grafts']),graft_outcomes=Counter(r['status'] for r in s['grafts']),screen_audit=a['screen'],search_outcomes=Counter(r['status'] for r in rows),forward=sum((Counter(r['forward']) for r in rows),Counter()),inverse=sum((Counter(r['stats']) for r in rows),Counter()),suffix_audit=sum((Counter(x) for x in a['suffixes']),Counter()),autonomous_reproduction=False),indent=2))
if __name__=='__main__':main()
