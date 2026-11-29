"""Independent bounded per-root closure to avoid combinatorial aggregate timeout."""
from g109_neutral import *
def run():
    rows=[]
    for n in (6,8,12,24):
        data=read(f'g109_survey_{n}.json')['rows']
        for i in range(0,len(data),max(1,len(data)//8)):
            r=audit([clone(data[i]['normalized'])],limit=128);rows.append(dict(n=n,index=i,**r))
    return rows
if __name__=='__main__':
    r=run();write('g109_neutral_sample.json',r);print(Counter(x['status'] for x in r),sum(x['stats']['states'] for x in r),flush=True)
