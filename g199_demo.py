"""Summarize stored evidence; use README for independent regeneration."""
from g199_research import *
def main():
    s=read('g199_screen.json');a=read('g199_audit.json');m=read('g199_math_audit.json');r=read('g199_recovery_24.json');f=read('g199_refine.json');z={'screen':a['stats'],'density':m['density'],'arithmetic':m['quota'],'union':m['union'],'control_cases':len(a['controls']),'control_trials':sum(x['brute_trials'] for x in a['controls']),'recovery_cases':len(r['rows']),'recovery_quotas':sum(len(x['rows']) for x in r['rows']),'initial_status':dict(Counter(y['status'] for x in r['rows'] for y in x['rows'])),'refinement_status':dict(Counter(x['cut']['status'] for x in f['rows'])),'frontier_replay_interactions':sum(x['audit_steps'] for x in r['rows'])};print(json.dumps(z,indent=2))
if __name__=='__main__':main()
