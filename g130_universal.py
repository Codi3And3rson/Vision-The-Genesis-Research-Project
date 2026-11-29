"""Run relaxed/all-ancestry endpoint shape queries; UNKNOWN is inconclusive."""
from g130_construct import encode_route,write
if __name__=='__main__':
    for name,full,budget in [('universal',False,30000),('full_ancestry',True,60000)]:
        z=encode_route(None,timeout=budget,universal=True,full_ancestry=full);write('g130_'+name+'.json',z);print(name,z['status'],flush=True)
