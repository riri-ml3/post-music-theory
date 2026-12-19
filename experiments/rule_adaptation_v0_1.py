"""Synthetic diagnostic, not human perception. Python standard library."""
import random, math, json, statistics
from collections import Counter
from pathlib import Path

# Each 16-event motif has eight offsets -1 and eight +1. Rule A favors
# persistence, B alternation. Both have identical marginal offset counts.
# Onsets 3*j + offset + 1 are strictly increasing.
def pool(rule):
    from itertools import combinations
    out=[]
    for pos in combinations(range(16),8):
        s=set(pos); x=tuple(1 if j in s else -1 for j in range(16))
        n=sum(a==b for a,b in zip(x,x[1:]))
        if (rule==0 and n>=11) or (rule==1 and n<=4): out.append(x)
    return out

def fit(xs):
    return (1+sum(a==b for x in xs for a,b in zip(x,x[1:])))/(2+15*len(xs))

def run():
    pools=[pool(r) for r in (0,1)]
    assert all(len(set(x))==2 and sum(x)==0 for p in pools for x in p)
    results={}; traces=[]
    for seed in range(100):
        rng=random.Random(seed); p=[rng.sample(v,len(v)) for v in pools]
        train=p[0][:12]; a=p[0][12:36]; b=p[1][:24]
        assert not set(train)&set(a) and not set(a)&set(b)
        q=fit(train); qb=1-q
        for case,seq in [('repeat',train*2),('transfer',a),('switch',a[:12]+b[:12]),('outlier',a[:12]+b[:1]+a[13:])]:
            w=0.0; scores={m:[] for m in ('fixed','memory','static','adaptive')}; alarms=[]; recovery=None
            for i,x in enumerate(seq):
                # Bayesian two-state filter with fixed transition hazard per motif.
                w=.05+.90*w
                for j in range(1,16):
                    prev=x[j-1]; y=x[j]; matches=[t[j] for t in train if t[:j]==x[:j]]
                    pm=(1+sum(v==1 for v in matches))/(2+len(matches))
                    pa=q if prev==1 else 1-q; pb=qb if prev==1 else 1-qb
                    probs={'fixed':.5,'memory':pm,'static':pa,'adaptive':(1-w)*pa+w*pb}
                    for m,pr in probs.items():
                        loss=-math.log(pr if y==1 else 1-pr); scores[m].append(loss)
                    la=pa if y==1 else 1-pa; lb=pb if y==1 else 1-pb
                    w=w*lb/((1-w)*la+w*lb)
                alarms.append(w>.9)
                if case=='switch' and i>=12 and recovery is None and w>.9: recovery=i-12+1
            rec={'seed':seed,'case':case,'loss':{m:statistics.mean(v) for m,v in scores.items()},'post12':{m:statistics.mean(v[180:]) for m,v in scores.items()},'alarms':alarms,'recovery':recovery}
            traces.append(rec)
    for case in ('repeat','transfer','switch','outlier'):
        rows=[r for r in traces if r['case']==case]
        results[case]={'mean_log_loss':{m:round(statistics.mean(r['loss'][m] for r in rows),6) for m in rows[0]['loss']},'post12_log_loss':{m:round(statistics.mean(r['post12'][m] for r in rows),6) for m in rows[0]['loss']},'pre12_alarm_fraction':sum(sum(r['alarms'][:12]) for r in rows)/1200,'post12_alarm_fraction':sum(sum(r['alarms'][12:]) for r in rows)/1200,'detected':sum(r['recovery'] is not None for r in rows),'median_detection_motifs':statistics.median([r['recovery'] for r in rows if r['recovery'] is not None]) if case=='switch' and any(r['recovery'] is not None for r in rows) else None}
    return {'pool_sizes':list(map(len,pools)),'seeds':100,'results':results,'trace':traces}
if __name__=='__main__':
    out=run(); Path('rule_adaptation_results_v0_1.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps({k:v for k,v in out.items() if k!='trace'},indent=2))
