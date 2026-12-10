import numpy as np
from PIL import Image
im = Image.open(r"tools\uivision\out\安全集成平台-人员定位@2x.png").convert("RGB")
a = np.asarray(im).astype(np.int32)
s = a.sum(2)
# panel-ish = darker than page bg (page bg sum ~192)
mask = s < 165
# restrict to right half
m = np.zeros_like(mask)
m[:, 4400:] = mask[:, 4400:]
# column/row profiles to find panel spans
colsum = m.sum(0); rowsum = m.sum(1)
def runs(v, thr):
    out=[]; st=None
    for i,x in enumerate(v):
        if x>thr and st is None: st=i
        elif x<=thr and st is not None: out.append((st,i-1)); st=None
    if st is not None: out.append((st,len(v)-1))
    return [(s//2,e//2) for s,e in out if (e-s)>20]
print("col spans (x):", runs(colsum, 300))
# per column band rows
for (x0,x1) in runs(colsum, 300):
    sub = m[:, x0*2:(x1+1)*2]
    rs = sub.sum(1)
    print("  x %d..%d rows:" % (x0,x1), runs(rs, 100)[:8])
