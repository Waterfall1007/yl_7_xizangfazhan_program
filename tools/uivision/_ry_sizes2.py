from PIL import Image
import os
root = r"Assets\UI\安全集成平台_slices"
for f in ["定位卡状态统计.png","报警监测.png","井下实时概况.png","监控设备状态统计.png","报警统计.png","报警情况.png","监控设备数量统计.png","检卡实时监测.png","检卡记录.png","今日情况.png"]:
    p = os.path.join(root,f)
    if os.path.isfile(p):
        print("%-28s %s" % (f, Image.open(p).size))
# compose a preview of the 4 body frames on page bg
d = os.path.join(root,"人员定位")
names = ["定位卡状态统计.png","监控设备状态统计.png","报警监测.png","井下实时概况.png"]
ims = [Image.open(os.path.join(d,n)).convert("RGBA") for n in names]
W = sum(i.width for i in ims) + 40*3
H = max(i.height for i in ims)
bg = Image.new("RGB",(W,H),(9,42,101))
x = 0
for i in ims:
    bg.paste(i,(x,0),i); x += i.width + 40
bg.save(r"tools\uivision\out\ry_frames_preview.png")
print("preview", bg.size)
