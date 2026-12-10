from PIL import Image
import os
paths = [r"Assets\UI\安全集成平台_slices\barHeader.png",
         r"Assets\UI\安全集成平台_slices\人员定位\列表.png"]
for p in paths:
    im = Image.open(p)
    print(p, im.size, im.mode)
# plus icons folder
d = r"Assets\UI\安全集成平台_slices\人员定位"
for f in sorted(os.listdir(d)):
    if f.endswith('.png'):
        im = Image.open(os.path.join(d, f))
        print('  icon', f, im.size)
