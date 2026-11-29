"""Independent NumPy phase-slot audit using exact integer Gram determinants."""
import numpy as np,itertools,json

def audit():
    p=np.array(list(itertools.permutations(range(8),4)),dtype=np.int64);idx=np.arange(4);match=np.zeros(5,dtype=np.int64);reach=match.copy();full=match.copy();timing=match.copy();eligible=0
    for g in p:
        d=p;a=g//2;b=d//2;gp=g[b];dp=d[:,a];good=(gp//2==dp//2)&(g%2==gp%2)&(d%2==dp%2);ng=good.sum(1);match+=np.bincount(ng,minlength=5)
        for t,u in itertools.combinations(range(4),2):
            cl=[j for j in range(4) if j not in (t,u)];sel=np.flatnonzero(good[:,cl].all(1));eligible+=len(sel)
            if not len(sel):continue
            ds=d[sel];r=np.zeros((len(sel),4),dtype=bool);r[:,[t,u]]=True
            for _ in range(4):
                nxt=r[:,a]|np.take_along_axis(r,ds//2,axis=1)|np.take_along_axis(r,gp[sel]//2,axis=1);nxt[:,[t,u]]=False;r|=nxt
            cnt=r.sum(1);reach+=np.bincount(cnt,minlength=5);sel=sel[cnt==4];full+=np.bincount(ng[sel],minlength=5)
            if not len(sel):continue
            # Each mismatch row has coefficients in {-1,0,1}. Gram determinants are exact int64.
            z=np.zeros((len(sel),4,8),dtype=np.int64)
            for j in range(4):
                z[:,j,j]+=1;z[:,j,4+a[j]]+=1;z[:,j,4+j]-=1;z[np.arange(len(sel)),j,d[sel,j]//2]-=1
            x,y=z[:,cl[0]],z[:,cl[1]];dot=lambda a,b:np.sum(a*b,axis=1);xx,yy,xy=dot(x,x),dot(y,y),dot(x,y);det=xx*yy-xy*xy;ok=np.ones(len(sel),dtype=bool)
            for j in (t,u):
                v=z[:,j];vv,xv,yv=dot(v,v),dot(x,v),dot(y,v)
                outside=np.where(det>0,det*vv-yy*xv*xv-xx*yv*yv+2*xy*xv*yv>0,np.where(xx>0,xx*vv-xv*xv>0,np.where(yy>0,yy*vv-yv*yv>0,vv>0)))
                ok&=(~good[sel,j])|outside
            timing+=np.bincount(ng[sel[ok]],minlength=5)
    return dict(injections=len(p),pairs=len(p)**2,eligible=int(eligible),match=match.tolist(),reach=reach.tolist(),full=full.tolist(),timing=timing.tolist())
if __name__=='__main__':
    z=audit();print(z);json.dump(z,open('g127_phase_check.json','w'),indent=2)
