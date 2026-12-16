"""Phase 1-B. Python 3.11+, standard library. Run from this directory."""
from itertools import combinations, accumulate
from math import exp, log, fsum
from random import Random
from bisect import bisect_right
from pathlib import Path
from statistics import mean
import csv

N = 1000
pool = []
for indices in combinations(range(16), 8):
    x = tuple(int(i in indices) for i in range(16))
    pool.append(tuple(sum(a == b for a,b in zip(x, x[d:])) for d in (1,2)))
assert len(pool) == 12870

def distribution(beta, index=0):
    weights = [exp(beta*x[index]) for x in pool]
    total = fsum(weights)
    p = [v/total for v in weights]
    assert abs(fsum(p)-1) < 1e-12
    return p, list(accumulate(weights))

def draw(rng, cdf):
    return [bisect_right(cdf, rng.random()*cdf[-1]) for _ in range(24)]

def evaluate(seq, pa, pb):
    w = smooth = 0.
    streak = 0
    losses, runs = [], []
    for i in seq:
        prior = .05 + .9*w
        a, b = pa[i], pb[i]
        mix = a + prior*(b-a)
        # Predict before seeing this motif. Hard gates use the previous streak.
        probs = [1/len(pool), a, a+smooth*(b-a), mix]
        probs.extend(b if streak >= k else a for k in (1,2,3))
        losses.append(tuple(-log(2*p)/15 for p in probs))
        w = prior*b/mix
        smooth = .75*smooth + .25*b/(a+b)
        streak = streak+1 if w > .9 else 0
        runs.append(streak)
    return losses, runs

def study(beta):
    pa, ca = distribution(beta)
    pb, cb = distribution(-beta)
    _, cc = distribution(.9, 1)
    groups = {}
    for i,(n1,n2) in enumerate(pool):
        groups.setdefault(n1, []).append(i)
    conditional = {n:list(accumulate(exp(.9*pool[i][1]) for i in ids))
                   for n,ids in groups.items()}
    cases = {}
    for seed in range(N):
        rng = Random(seed)
        a,b,c = [draw(rng, v) for v in (ca,cb,cc)]
        seqs = {'stable':a, 'switch':a[:12]+b[12:], 'one':a[:12]+b[12:13]+a[13:],
                'three':a[:12]+b[12:15]+a[15:], 'lag2':a[:12]+c[12:]}
        for rate in (.1,.25):
            seqs[str(rate)] = a[:12]+[b[i] if rng.random()<rate else a[i] for i in range(12,24)]
        # Diagnostic added after inspecting lag2. Match every adjacent count.
        matched = []
        for i in b[12:]:
            n = pool[i][0]
            cdf = conditional[n]
            matched.append(groups[n][bisect_right(cdf,rng.random()*cdf[-1])])
        seqs['matchedC'] = a[:12]+matched
        for name,seq in seqs.items():
            loss, runs = evaluate(seq, pa, pb)
            if name == 'switch':
                reference = loss,runs
            if name in ('one','three'):
                n = 13 if name=='one' else 15
                assert (loss[:n],runs[:n]) == (reference[0][:n],reference[1][:n])
            if name == 'matchedC':
                assert (loss,runs) == reference
            cases.setdefault(name,[]).append((loss[12:],runs[12:],mean(pool[i][1] for i in seq[12:])))
    for name,rows in cases.items():
        metrics = [mean(v) for v in zip(*(l for ls,_,_ in rows for l in ls))]
        for k in (1,2,3):
            delays = [next((j for j,v in enumerate(rs,1) if v>=k),13) for _,rs,_ in rows]
            hits = [d for d in delays if d<=12]
            yield [beta,name,k,len(hits),N-len(hits),round(mean(hits),4) if hits else '',
                   *[round(v,7) for v in metrics[:4]+[metrics[3+k]]],round(mean(r[2] for r in rows),5)]

if __name__ == '__main__':
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('beta case k hits censored mean_hit uniform staticA ewma bayes hardK mean_n2'.split())
        for beta in (.2,.6):
            writer.writerows(study(beta))
