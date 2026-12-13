"""Run in a new scratch directory with path to matched.bin and three-way.csv."""
import csv
import random
import sys
import numpy as np

source=np.memmap(sys.argv[1],mode='r',dtype='<u8').reshape(-1,3)
with open(sys.argv[2]) as cases:
    excluded={int(row['row']) for row in csv.DictReader(cases)}
rng=random.Random(8471291)
ids=[i for i in rng.sample(range(len(source)),255000) if i%524 and i not in excluded][:250000]
if len(ids)!=250000:raise ValueError('short sample')
for name,part in [('train',ids[:100000]),('validation',ids[100000:150000]),('test',ids[150000:])]:
    keys=source[part,0]
    keys.tofile(name+'.keys')
    print(name,len(keys))
