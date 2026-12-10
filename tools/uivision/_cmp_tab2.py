from PIL import Image
import numpy as np, os
des=Image.open(r"tools\uivision\out\安全集成平台-视频监控@2x.png").convert("RGB")
box=(int(29.2*2), int(123.3*2), int(29.2*2)+816, int(123.3*2)+94)
crop=np.asarray(des.crop(box).resize((408,47), Image.LANCZOS),dtype=np.float64)
bg=np.array([0,6,24],dtype=np.float64)
for n in ("视频监控-井巷工程.png","视频监控-设备列表.png"):
    s=np.asarray(Image.open(os.path.join(r"Assets\UI\安全集成平台_slices",n)).convert("RGBA"),dtype=np.float64)
    a=(s[:,:,3:4]/255.0)
    comp=s[:,:,:3]*a + bg*(1-a)
    d=np.abs(comp-crop).mean()
    print(f"{n:26} mean|diff|={d:6.2f}  max={np.abs(comp-crop).max():6.1f}")
    for x in (5,60,120,240,300,380):
        print(f"    x={x:3d} design={crop[24,x].round().astype(int)} comp={comp[24,x].round().astype(int)}")
