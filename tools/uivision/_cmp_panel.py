from PIL import Image
import numpy as np
des=Image.open(r"tools\uivision\out\安全集成平台-视频监控@2x.png").convert("RGB")
def crop1(x,y,w,h):
    b=(int(x*2),int(y*2),int(x*2)+int(w*2),int(y*2)+int(h*2))
    return des.crop(b).resize((int(w),int(h)), Image.LANCZOS)
for name,(x,y,w,h) in {"列表框":(28.2,177.2,410,550),"设备数量统计":(30.2,785.5,410,340)}.items():
    c=np.asarray(crop1(x,y,w,h),dtype=np.float64)
    s=Image.open(rf"Assets\UI\安全集成平台_slices\安全集成平台-视频监控-{name}.png").convert("RGBA").resize((int(w),int(h)), Image.LANCZOS)
    a=np.asarray(s,dtype=np.float64); al=a[:,:,3:4]/255.0
    comp=a[:,:,:3]*al+np.array([0,6,24])*(1-al)
    print(f"{name}: mean|diff|={np.abs(comp-c).mean():6.2f} max={np.abs(comp-c).max():6.1f} alpha_mean={al.mean():.3f}")
    # is text baked? sample a row text pixel (design row1 text x160.6..; panel-relative 132, 62)
    for (px,py) in ((132,62),(90,24),(36,24)):
        print(f"    panel({px},{py}) design={c[py,px].round().astype(int)} slice={a[py,px].round().astype(int)}")
