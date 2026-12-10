from PIL import Image
import numpy as np, os
des=Image.open(r"tools\uivision\out\安全集成平台-视频监控@2x.png").convert("RGB")
def crop1(x,y,w,h):
    return np.asarray(des.crop((int(x*2),int(y*2),int(x*2)+int(w*2),int(y*2)+int(h*2))).resize((int(w),int(h)),Image.LANCZOS),dtype=np.float64)
reg=crop1(63.9,201.4,19,19)
base=np.array([0,17,51],dtype=np.float64)  # panel interior near top
for n in ("井巷选择框.png","井巷选择框_选中.png"):
    s=np.asarray(Image.open(os.path.join(r"Assets\UI\安全集成平台_slices",n)).convert("RGBA").resize((19,19),Image.LANCZOS),dtype=np.float64)
    al=s[:,:,3:4]/255.0
    comp=s[:,:,:3]*al+base*(1-al)
    print(f"{n:22} mean|diff|={np.abs(comp-reg).mean():6.2f}")
    print("   design center",reg[9,9].round().astype(int),"slice",s[9,9].round().astype(int),"comp",comp[9,9].round().astype(int))
    print("   design edge  ",reg[1,9].round().astype(int),"slice",s[1,9].round().astype(int))
