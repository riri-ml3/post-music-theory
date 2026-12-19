"""Matched histories, Phase 1-D. Run beside v0_2 and v0_3."""
import csv
from pathlib import Path
from random import Random
import numpy as np
import rule_adaptation_v0_3 as v

N = 1000
H = (.005, .05, .20, 1.)
R = np.array(v.ratios)
START = np.array([.5]+[.0625]*8)
ADJ = np.array(v.counts)[:,1]

def generate(beta):
    pa,ca = v.old.distribution(beta)
    pb,cb = v.old.distribution(-beta)
    rows = []
    for seed in range(2000,2000+N):
        rng = Random(seed)
        a = v.old.draw(rng,ca)[:12]
        b = v.old.draw(rng,cb)
        p = v.old.draw(rng,cb)[:12]
        rows.append([a,b[:12],v.matched(b[:12],2,rng),b[12:],p,
                     v.matched(p,2,rng),v.matched(p,3,rng)])
    a,b,c,g,p,q,r = np.array(rows).transpose(1,0,2)
    for x,y in [(b,c),(p,q),(p,r)]:
        assert np.array_equal(ADJ[x],ADJ[y])
    return np.array(pa),np.array(pb),a,b,c,g,{'B':p,'C2':q,'C3':r}

def run(seq,pa,pb,h):
    w = np.zeros(N)
    bank = np.tile(START,(N,1))
    losses,prior23 = [],[]
    for i in seq.T:
        prior = (1-h)*bank+h*START
        prior23.append(prior[:,[1,3]])
        ab = .05+.9*w
        mass = (1-ab)*pa[i]+ab*pb[i]
        joint = prior*R[i]
        z = joint.sum(axis=1)
        losses.append((-np.log(2*mass)-np.log(z))/15)
        w = ab*pb[i]/mass
        bank = joint/z[:,None]
    return np.array(losses).T,np.stack(prior23,axis=1)

def ci(x):
    m = x.mean()
    e = 1.96*x.std(ddof=1)/np.sqrt(N)
    return [round(t,9) for t in (m,m-e,m+e)]

def study(beta):
    pa,pb,a,b,c,g,probes = generate(beta)
    for gap in (1,4,12):
        t = 24+gap
        prefix = {}
        for case,p in probes.items():
            results = {}
            for history,x in [('B',b),('C2',c)]:
                seq = np.hstack((a,x,g[:,:gap],p))
                for h in H:
                    loss,weights = run(seq,pa,pb,h)
                    if h==.05:
                        check = v.forecast(seq[0].tolist(),pa,pb)[0]
                        np.testing.assert_allclose(loss[0],[s[10] for s in check],
                                                   rtol=0,atol=1e-12)
                    key = history,h
                    if case=='B':
                        prefix[key] = weights[:,:t+1]
                    else:
                        assert np.array_equal(prefix[key],weights[:,:t+1])
                    if h==1 and history=='C2':
                        assert np.array_equal(loss[:,24:],results['B',1.][0][:,24:])
                    results[key] = loss,weights[:,t:]
            for h in H:
                for history in ('B','C2'):
                    loss,w = results[history,h]
                    policy = results[history,.05][0]
                    other = results['B',h][0]
                    row = [beta,gap,case,h,history]
                    for window in (slice(24,t),slice(t,t+1),slice(t,t+4),
                                   slice(t,None),slice(24,None)):
                        y = loss[:,window].mean(axis=1)
                        row.extend([round(y.mean(),9),*ci(y-other[:,window].mean(axis=1)),
                                    *ci(y-policy[:,window].mean(axis=1))])
                    if case=='B':
                        row.extend(['']*3)
                    else:
                        sel = w[:,:,0 if case=='C2' else 1]>.5
                        hit = sel.any(axis=1)
                        row.extend([hit.sum(),sel[:,0].sum(),
                                    np.where(hit,sel.argmax(axis=1)+1,13).mean()])
                    yield row

if __name__=='__main__':
    columns = 'beta gap probe h history'.split()
    for k in ('gaploss','first','early','probe12','combined'):
        columns.extend(k+s for s in ('','_hist','_hist_lo','_hist_hi',
                                      '_policy','_policy_lo','_policy_hi'))
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(columns+['hits','already','first_or_13'])
        for beta in (.2,.6):
            writer.writerows(study(beta))
