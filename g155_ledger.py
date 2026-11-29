"""Necessary binary event accounting for an exact returning emitter P -> P + D."""

def minimum_events(g,d):
    assert g>=0 and d>=0 and g+d>0
    if (g-d)%2:return None
    m=max(g,d)
    while m-(g+d)//2<1:m+=2 # connected root cannot split by mixed creation alone
    ag=(m-g)//2;ad=(m-d)//2
    return dict(gamma=g,delta=d,mixed=m,gamma_annihilations=ag,delta_annihilations=ad,events=m+ag+ad)
