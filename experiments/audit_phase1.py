"""Run in a fresh temporary directory. Requires Python 3.12 and NumPy."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import hashlib
import json
import shutil
import subprocess
import sys

SOURCE = Path(__file__).resolve().parent
A_HASH = '1d770a6958241314bd97c2a7dc6745a071d116a182671d07b77b70cb655feb52'

def require(test, msg):
    if not test:
        raise ValueError(msg)

def positions(s):
    return [3*j+2*(c=='L') for j,c in enumerate(s)]

def key(s):
    return tuple(sum(a==b for a,b in zip(s,s[d:])) for d in range(1,6))

def intervals(s):
    t = positions(s)
    return [b-a for a,b in zip(t,t[1:])]

def collisions():
    seqs = [''.join('L' if j in ids else 'E' for j in range(16))
            for ids in combinations(range(16),8)]
    mapping = {x:key(x) for x in seqs}
    pairs = []
    for x in seqs:
        if x[7:9]=='EL':
            y = x[:7]+'LE'+x[9:]
            if mapping[x]==mapping[y]:
                require(Counter(intervals(x))==Counter(intervals(y)),x)
                pairs.append((x,y))
    x,y = 'EEEELLLELLLLEEEL','EEEELLLLELLLEEEL'
    require((x,y) in pairs and (intervals(x)[7],intervals(y)[7])==(5,1),'gap')
    require(len(set(mapping.values()))==2571,'signature count')
    print('motifs, signatures, matched central-swap pairs',len(seqs),2571,len(pairs))
    print(x,y,key(x),intervals(x),intervals(y))

def main():
    collisions()
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for tag in ['v0_'+str(n) for n in range(1,6)]+['timing_v0_5']:
            name = 'rule_adaptation_'+tag+'.py'
            shutil.copyfile(SOURCE/name,root/name)
            subprocess.run([sys.executable,'-E',name],cwd=root,check=True,
                           stdout=subprocess.DEVNULL)
        j = (root/'rule_adaptation_results_v0_1.json').read_bytes()
        require(hashlib.sha256(j).hexdigest()==A_HASH,'1-A digest')
        trace = json.loads(j)['trace']
        require(len(trace)==400,'trace')
        for case in ('switch','outlier'):
            rows = [r for r in trace if r['case']==case]
            require(len(rows)==100 and all(r['alarms'][12] for r in rows),case)
            if case=='outlier':
                require(all(not r['alarms'][13] for r in rows),'clear')
        counts = []
        for path in sorted(root.glob('*.csv')):
            require(path.read_bytes()==(SOURCE/path.name).read_bytes(),path.name)
            with path.open(newline='') as f:
                counts.append(len(list(csv.DictReader(f))))
            print(path.name,counts[-1])
        require(sorted(counts)==[18,48,108,144,162,240],'CSV counts')
        print('PASS: Phase 1-A digest and 6 CSVs,',sum(counts),'data rows')

if __name__=='__main__':
    main()
