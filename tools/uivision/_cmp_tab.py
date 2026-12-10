from PIL import Image, ImageChops
import numpy as np, os
des=Image.open(r"tools\uivision\out\安全集成平台-视频监控@2x.png").convert("RGBA")
# design tab bar at (29.2,123.3) 408x47 -> 2x region
box=(int(29.2*2), int(123.3*2), int(29.2*2)+816, int(123.3*2)+94)
crop=des.crop(box).resize((408,47), Image.LANCZOS)
crop.save(r"tools\uivision\out\_designtab.png")
for n in ("视频监控-井巷工程.png","视频监控-设备列表.png"):
    s=Image.open(os.path.join(r"Assets\UI\安全集成平台_slices",n)).convert("RGBA")
    a=np.asarray(crop,dtype=np.int16); b=np.asarray(s,dtype=np.int16)
    # composite slice over the design crop to see if it is an overlay
    d=np.abs(a[:,:,:3]-b[:,:,:3]).max(axis=2)
    print(n, "mean|diff|=", round(float(np.abs(a[:,:,:3]-b[:,:,:3]).mean()),1), " pixels>24:", round(float((d>24).mean())*100,1),"%")
    for x in (5,60,120,200,240,300,380):
        print(f"   x={x:3d} design={tuple(a[24,x,:3])} slice={tuple(b[24,x])}")
