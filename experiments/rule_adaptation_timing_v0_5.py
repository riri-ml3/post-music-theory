"""Post hoc read timing control. Exchange schedules within disjoint pairs."""
import csv
from pathlib import Path
import numpy as np
import rule_adaptation_v0_5 as e

def timing(beta):
    pa,pb,a,f,h,probes = e.generate(beta)
    # 3000 <-> 3002, 3001 <-> 3003, etc. Same lag, independent seed.
    partner = np.arange(e.N)^2
    for gap in (1,4,12):
        for case,p in probes.items():
            seq = np.hstack((a,f[:,:12-gap],h,f[:,12-gap:],p))
            loss,reads = e.arms(seq,pa,pb,36-gap)
            mask = reads['gated'][:,36:]
            control = mask[partner]
            for lag in (0,1):
                np.testing.assert_array_equal(mask[lag::2].sum(0),control[lag::2].sum(0))
            y = np.where(control,loss['always'][:,36:],loss['fast'][:,36:])
            diff = (loss['gated'][:,36:]-y).mean(axis=1)
            pair = diff[np.arange(e.N)<partner]
            paired = (pair+diff[partner[np.arange(e.N)<partner]])/2
            m = paired.mean()
            error = 1.96*paired.std(ddof=1)/np.sqrt(len(paired))
            yield beta,gap,case,int(mask.sum()),len(paired),round(m,9),round(m-error,9),round(m+error,9)

if __name__=='__main__':
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('beta gap case reads pairs gated_minus_exchanged lo hi'.split())
        for beta in (.2,.6):
            writer.writerows(timing(beta))
