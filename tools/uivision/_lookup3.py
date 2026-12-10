from PIL import Image
import re,os
base=r"Assets\UI\安全集成平台_slices"
names=["视频监控-井巷工程.png","视频监控-设备列表.png","安全集成平台-视频监控-列表框.png","安全集成平台-视频监控-设备数量统计.png","井巷选择框.png","井巷选择框_选中.png","井巷箭头_下.png","井巷箭头_右.png","接入总数.png","监控设备数量统计.png"]
for n in names:
    p=os.path.join(base,n)
    im=Image.open(p); 
    mt=open(p+".meta",encoding="utf-8").read()
    tt=re.search(r"textureType: (\d+)",mt); sm=re.search(r"spriteMode: (\d+)",mt); bb=re.search(r"spriteBorder: \{x: ([\d.]+), y: ([\d.]+), z: ([\d.]+), w: ([\d.]+)\}",mt)
    print(f"{n:44} {im.size[0]}x{im.size[1]} mode={im.mode} textureType={tt.group(1) if tt else '?'} spriteMode={sm.group(1) if sm else '?'} border={bb.groups() if bb else None}")
im=Image.open(os.path.join(base,"视频监控-井巷工程.png")).convert("RGBA"); px=im.load()
print("tab bar samples:", [(x, px[x,24]) for x in (2,40,120,240,260,350,405)])
