# Independent check, written without reference to faseD_analisi.py
import math, itertools, json
from scipy.stats import chi2, binom, norm
arms={'PARTNER 3':(5,8.626),'Evolut LR':(8.814,12.882),'NOTION':(5,4.154),'SURTAVI':(13.532,35.82),
 'PARTNER 2A':(41,59.218),'CoreValve HR':(16,26.775),'PARTNER 1A':(22,41.067)}
def oe(o,e):
    lo=chi2.ppf(.025,2*o)/(2*e) if o>0 else 0.0
    hi=chi2.ppf(.975,2*o+2)/(2*e)
    return o/e,lo,hi
out={}
O=sum(a for a,b in arms.values());E=sum(b for a,b in arms.values())
out['pooled']=oe(O,E);out['O']=O;out['E']=E
# leave one out
out['loto']={k:oe(O-a,E-b) for k,(a,b) in arms.items()}
# Cochran Q on log O/E (Poisson variance 1/O)
ls=[math.log(a/b) for a,b in arms.values()];w=[a for a,b in arms.values()]
m=sum(x*y for x,y in zip(ls,w))/sum(w);Q=sum(y*(x-m)**2 for x,y in zip(ls,w))
out['Q']=(Q,6,chi2.sf(Q,6),max(0,(Q-6)/Q)*100)
# integer rounding configurations of the two fractional arms
conf={}
for a8,a13 in itertools.product((8,9),(13,14)):
    o=O-8.814-13.532+a8+a13;conf[f'{a8},{a13}']=oe(o,E)
out['integer_configs']=conf
# robotic O/E
Er=245*0  # placeholder
Ero=4.363;Or=2
r=oe(Or,Ero);out['robotic']=r
rr=oe(O,E)
# quotient of robotic to reference, conditional (binomial) interval
def quotient(o1,e1,o2,e2):
    # conditional on total deaths: o1 ~ Bin(o1+o2, p) with p = (e1 r)/(e1 r + e2) ; r=ratio of O/E
    n=o1+o2
    from scipy.stats import beta
    lo_p=beta.ppf(.025,o1,n-o1+1) if o1>0 else 0
    hi_p=beta.ppf(.975,o1+1,n-o1)
    f=lambda p:(p/(1-p))*(e2/e1)
    return (o1/e1)/(o2/e2),f(lo_p),f(hi_p)
out['quotient']=quotient(Or,Ero,O,E)
# calibration scenarios: expected robotic deaths scaled by factor
out['calibration']={str(f):oe(Or,Ero*f) for f in (0.5,0.75,1.0,1.25,1.5)}
out['calib_break_even']={'E_for_upper_below_1':chi2.ppf(.975,2*Or+2)/2}
# sample size: exact one-sample binomial, H0 p0, H1 p1, one-sided alpha<=.025, power>=.8
import numpy as np
def powers(p0,p1,nmax):
    ns=np.arange(1,nmax+1)
    c=binom.ppf(0.025,ns,p0).astype(int)
    # largest c with cdf(c)<=alpha
    c=np.where(binom.cdf(c,ns,p0)>0.025,c-1,c)
    pw=np.where(c>=0,binom.cdf(np.maximum(c,0),ns,p1),0.0)
    return ns,pw
def first_and_stable(p0,p1,nmax,target=.8):
    ns,pw=powers(p0,p1,nmax)
    ok=pw>=target
    first=int(ns[np.argmax(ok)])
    stable=None
    for i in range(len(ns)-250):
        if ok[i:i+251].all(): stable=int(ns[i]);break
    return first,stable
sz={}
for p0 in (.005,.01,.015,.02):
    h=first_and_stable(p0,p0/2,40000);t=first_and_stable(p0,p0*.7,60000)
    sz[str(p0)]={'halve_first':h[0],'halve_stable250':h[1],'30pct_first':t[0],'30pct_stable250':t[1]}
out['sample_size']=sz
ns,pw=powers(.01,.005,600)
out['power_halving_1pct']={str(n):float(pw[n-1]) for n in (366,367,407,424,425,500)}
# normal approximation for comparison
def napprox(p0,p1,a=.025,b=.2):
    za=norm.ppf(1-a);zb=norm.ppf(1-b)
    return ((za*math.sqrt(p0*(1-p0))+zb*math.sqrt(p1*(1-p1)))/(p0-p1))**2
out['normal_approx']={'halve':napprox(.01,.005),'30pct':napprox(.01,.007)}
json.dump(out,open('check2_results.json','w'),indent=1,default=float)
print(json.dumps(out,indent=1,default=float))
