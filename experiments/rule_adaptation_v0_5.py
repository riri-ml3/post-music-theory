"""Phase 1-E. Run beside v0_2 through v0_4 with Python and NumPy."""
from pathlib import Path
from random import Random
import csv
import numpy as np
import rule_adaptation_v0_4 as d

N = 1000
v = d.v

def generate(beta):
    pa,ca = v.old.distribution(beta)
    pb,cb = v.old.distribution(-beta)
    rows = []
    for seed in range(3000,3000+N):
        rng = Random(seed)
        a = v.old.draw(rng,ca)[:12]
        filler,base = v.old.draw(rng,cb),v.old.draw(rng,cb)[:12]
        lag = 2+seed%2
        history = v.matched(filler[12:],lag,rng)
        rows.append([a,filler[:12],history,base,v.matched(base,lag,rng),
                     v.matched(base,5-lag,rng)])
    a,f,h,b,s,o = np.array(rows).transpose(1,0,2)
    for x in (s,o):
        np.testing.assert_array_equal(d.ADJ[x],d.ADJ[b])
    return np.array(pa),np.array(pb),a,f,h,dict(same=s,other=o,B=b)

def arms(seq,pa,pb,write):
    losses = {name:d.run(seq,pa,pb,h)[0] for name,h in
              [('slow',.005),('ref',.05),('fast',.2)]}
    modes = ('always','gated','swapped')
    for name in modes:
        losses[name] = losses['fast'].copy()
    reads = {name:np.zeros(seq.shape,bool) for name in modes}
    active = np.tile(d.START,(N,1))
    evidence = {name:[] for name in modes}
    for t,i in enumerate(seq.T):
        prior = .8*active+.2*d.START
        # Determine reads before scoring the current motif.
        if t>=write:
            for name in modes:
                e = evidence[name]
                if name=='always':
                    reads[name][:,t] = True
                elif len(e)>=2:
                    reads[name][:,t] = e[-1]*e[-2]>=2
        joint = prior*d.R[i]
        z = joint.sum(axis=1)
        active = joint/z[:,None]
        if t+1==write:
            saved = active.copy()
            swapped = saved.copy()
            swapped[:,[1,3]] = saved[:,[3,1]]
            for a in (saved,swapped):
                np.testing.assert_allclose(a.sum(axis=1),1)
        if t>=write:
            for name in modes:
                a = swapped if name=='swapped' else saved
                ratio = (a*d.R[i]).sum(axis=1)/z
                evidence[name].append(ratio)
                losses[name][:,t] -= np.where(reads[name][:,t],
                                               np.log(.5+.5*ratio)/15,0)
    for name in modes:
        mask = ~reads[name]
        np.testing.assert_array_equal(losses[name][mask],losses['fast'][mask])
    assert not reads['gated'][:,:write+2].any()
    return losses,reads

def study(beta):
    pa,pb,a,f,h,probes = generate(beta)
    for gap in (1,4,12):
        write = 36-gap
        prefix = np.hstack((a,f[:,:12-gap],h,f[:,12-gap:]))
        np.testing.assert_array_equal(np.sort(prefix),np.sort(np.hstack((a,f,h))))
        for case,p in probes.items():
            ls,reads = arms(np.hstack((prefix,p)),pa,pb,write)
            if case=='same':
                baseline = ls,reads
            else:
                for name in ls:
                    np.testing.assert_array_equal(ls[name][:,:36],baseline[0][name][:,:36])
                for name in reads:
                    np.testing.assert_array_equal(reads[name][:,:37],baseline[1][name][:,:37])
            for name,x in ls.items():
                def rate(s):
                    return round(reads[name][:,s].mean(),7) if name in reads else 0
                means = [round(x[:,s].mean(),9) for s in
                         (slice(write,36),slice(36,40),slice(36,None),slice(None))]
                yield [beta,gap,case,name,*means,rate(slice(write,36)),rate(36),
                       rate(slice(36,None)),*d.ci((x-ls['fast'])[:,36:].mean(axis=1)),
                       *d.ci((x-ls['fast']).mean(axis=1))]
            for name in ('fast','swapped','always'):
                diff = (ls['gated']-ls[name])[:,36:].mean(axis=1)
                for lag,s in [('all',slice(None)),('C2',slice(0,None,2)),('C3',slice(1,None,2))]:
                    y = diff[s]
                    margin = 1.96*y.std(ddof=1)/np.sqrt(len(y))
                    m = y.mean()
                    yield [beta,gap,case,name,lag,len(y),round(m,9),
                           round(m-margin,9),round(m+margin,9)]

if __name__=='__main__':
    path = Path(__file__)
    with path.with_suffix('.csv').open('w',newline='') as f, \
         path.with_name('rule_adaptation_contrasts_v0_5.csv').open('w',newline='') as g:
        main,comp = [csv.writer(file,lineterminator='\n') for file in (f,g)]
        main.writerow(('beta gap case model gap_loss early probe full gap_read first_read '
                       'probe_read probe_vs_fast lo hi full_vs_fast full_lo full_hi').split())
        comp.writerow('beta gap case comparator history n gated_minus_comparator lo hi'.split())
        for beta in (.2,.6):
            for row in study(beta):
                (main if len(row)==17 else comp).writerow(row)
