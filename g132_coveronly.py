from g132_strands import *
if __name__=='__main__':
    jobs=[(6,1,l,'cover',5000) for l in classes(6,1)];rows=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(task,jobs,chunksize=1):
            rows.append(r);print(r['lengths'],r['status'],flush=True);write('g132_coveronly.json',dict(rows=rows))
