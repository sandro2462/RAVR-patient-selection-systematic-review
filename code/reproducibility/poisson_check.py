import numpy as np
from scipy.stats import poisson
def powers(r0,r1,nmax,a=.025):
    ns=np.arange(1,nmax+1);m0=ns*r0;m1=ns*r1
    c=poisson.ppf(a,m0).astype(int)
    c=np.where(poisson.cdf(c,m0)>a,c-1,c)
    pw=np.where(c>=0,poisson.cdf(np.maximum(c,0),m1),0.0)
    return ns,pw
def fs(r0,r1,nmax,step):
    ns,pw=powers(r0,r1,nmax);ok=pw>=.8
    first=int(ns[np.argmax(ok)])
    for i in range(len(ns)-250):
        if ok[i:i+251:step].all(): return first,int(ns[i])
res={}
for r0 in (.005,.01,.015,.02):
    res[r0]={'halve':{s:fs(r0,r0/2,40000,s) for s in (1,10)},'30pct':{s:fs(r0,r0*.7,60000,s) for s in (1,10)}}
for k,v in res.items(): print(k,v)
ns,pw=powers(.01,.005,600)
print({n:round(float(pw[n-1]),4) for n in (366,367,407,424,425,500)})
