from PIL import Image
im = Image.open(r"out\安全集成平台-视频监控@2x.png").convert("RGBA")
px = im.load()
def vrle(x_design, y0=90, y1=1200, tol=10):
    x = int(x_design*2)
    runs=[]; cur=None; start=None
    for yd in range(y0,y1):
        c = px[x,int(yd*2)]
        if cur is None or max(abs(c[i]-cur[i]) for i in range(4))>tol:
            if cur is not None: runs.append((start, yd-1, cur))
            cur=c; start=yd
    runs.append((start,y1-1,cur))
    print(f"--- x={x_design} ---")
    for a,b,c in runs:
        if b-a>=2: print(f"    y{a}-{b}: #{c[0]:02X}{c[1]:02X}{c[2]:02X} a{c[3]}")
for x in (35,100,350,430):
    vrle(x)
