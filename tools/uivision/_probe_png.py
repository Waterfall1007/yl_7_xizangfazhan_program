import sys
from PIL import Image
im = Image.open(r"out\安全集成平台-视频监控@2x.png").convert("RGBA")
W,H = im.size
px = im.load()
def rle(y_design, x0=0, x1=520, tol=10):
    y = int(y_design*2)
    runs=[]; cur=None; start=None
    for xd in range(x0, x1):
        x = int(xd*2)
        c = px[x,y]
        if cur is None or max(abs(c[i]-cur[i]) for i in range(4))>tol:
            if cur is not None: runs.append((start, xd-1, cur))
            cur=c; start=xd
    runs.append((start, x1-1, cur))
    out=[]
    for a,b,c in runs:
        if b-a>=2: out.append(f"x{a}-{b}: #{c[0]:02X}{c[1]:02X}{c[2]:02X} a{c[3]}")
    print(f"--- y={y_design} ---")
    for o in out: print("   ",o)
for y in (100,118,130,150,170,180,200,400,600,760,790,900,1100,1150,1180):
    rle(y)
