"""Phase 1-C. Run beside rule_adaptation_v0_2.py with Python 3.12."""
from bisect import bisect_right
from collections import defaultdict
from itertools import accumulate, combinations
from math import exp, fsum, log, sqrt
from pathlib import Path
from random import Random
from statistics import mean, stdev
import csv
import rule_adaptation_v0_2 as old

N = 1000
names = 'uniform staticA ewma AB hard1 hard2 hard3 fixed2 half2 adapt2 bank staticBank'.split()
features = [0, 2, -2, 3, -3, 4, -4, 5, -5]
counts, groups = [], defaultdict(list)
for i, indices in enumerate(combinations(range(16), 8)):
    x = [int(j in indices) for j in range(16)]
    row = [sum(a == b for a,b in zip(x,x[d:])) for d in range(6)]
    assert tuple(row[1:3]) == old.pool[i]
    counts.append(row)
    groups[row[1]].append(i)

def weights(ids, d, scale):
    return [exp((scale if d > 0 else -scale)*counts[i][abs(d)]) for i in ids]

# E[ratio | n1] = 1 under the uniform conditional law shared by A and B.
ratios = [[1.] for _ in counts]
cdfs = {}
for n, ids in groups.items():
    for d in features[1:]:
        w = weights(ids, d, .6)
        avg = fsum(w)/len(ids)
        for i,v in zip(ids,w):
            ratios[i].append(v/avg)
        assert abs(mean(ratios[i][-1] for i in ids)-1) < 1e-12
    for d in (2,3):
        cdfs[n,d] = list(accumulate(weights(ids,d,.9)))

def matched(b, d, rng):
    result = []
    for i in b:
        n = counts[i][1]
        cdf = cdfs[n,d]
        j = groups[n][bisect_right(cdf,rng.random()*cdf[-1])]
        assert counts[j][1] == n
        result.append(j)
    return result

def forecast(seq, pa, pb):
    base, _ = old.evaluate(seq, pa, pb)
    start = [.5]+[.0625]*8
    bank, single = start[:], .5
    losses, choices = [], []
    for i, scores in zip(seq,base):
        prior = [.95*w+.05*p for w,p in zip(bank,start)]
        p2 = .95*single+.025
        # Selections are recorded before the current observation.
        choices.append((2 if p2>.5 else 0,
                        next((d for d,p in zip(features,prior) if p>.5),0)))
        r = ratios[i]
        joint = [p*v for p,v in zip(prior,r)]
        z = sum(joint)
        z2 = 1-p2+p2*r[1]
        losses.append(scores+tuple(scores[3]-log(v)/15
                                    for v in (r[1],.5+.5*r[1],z2,z,
                                              sum(v*p for v,p in zip(r,start)))))
        single = p2*r[1]/z2
        bank = [v/z for v in joint]
    return losses, choices

def summary(values):
    m = mean(values)
    e = 1.96*stdev(values)/sqrt(len(values))
    return [round(v,8) for v in (m,m-e,m+e)]

def study(beta):
    pa,ca = old.distribution(beta)
    pb,cb = old.distribution(-beta)
    data = defaultdict(list)
    for seed in range(1000,1000+N):
        rng = Random(seed)
        a = old.draw(rng,ca)
        b = old.draw(rng,cb)[:12]
        back = old.draw(rng,ca)[:12]
        c = matched(b,2,rng)
        for case,mid in [('A',a[12:]),('B',b),('C2',c),('one',c[:1]+b[1:]),
                         ('C3',matched(b,3,rng))]:
            ls, choices = forecast(a[:12]+mid+back,pa,pb)
            if case == 'B':
                ref = ls,choices
            elif case != 'A':
                assert [x[:7] for x in ls] == [x[:7] for x in ref[0]]
                assert choices[:13] == ref[1][:13]
            if case == 'C2':
                c_ref = ls,choices
            if case == 'one':
                assert ls[:13] == c_ref[0][:13] and choices[:14] == c_ref[1][:14]
            for block,t in [('test',12),('return',24)]:
                vals = [sum(v)/12 for v in zip(*ls[t:t+12])]
                for j,model in enumerate(names):
                    sel = [x[j-9] for x in choices[t:t+12]] if j in (9,10) else []
                    data[case,block,model].append((vals[j],vals[j]-vals[3],
                                                   vals[j]-vals[9],sel))
    for (case,block,model),rows in data.items():
        losses,dab,da2,sel = zip(*rows)
        out = [beta,case,block,model,round(mean(losses),8),*summary(dab),*summary(da2)]
        if model in ('bank','adapt2'):
            out.extend([sum(any(s) for s in sel),sum(bool(s[0]) for s in sel),
                        sum(bool(s[-1]) for s in sel)])
            if block=='test' and case in ('C2','C3'):
                target = int(case[1])
                first = [s.index(target)+1 for s in sel if target in s]
                out.extend([len(first),round(mean(first),4) if first else ''])
        yield out+['']*(16-len(out))

if __name__ == '__main__':
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(('beta case block model loss delta_AB lo_AB hi_AB delta_adapt2 '
                         'lo_adapt2 hi_adapt2 any first last target_hits target_time').split())
        for beta in (.2,.6):
            writer.writerows(study(beta))
