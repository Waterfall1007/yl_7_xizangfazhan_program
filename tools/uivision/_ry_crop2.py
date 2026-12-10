import os
from PIL import Image
OUT = os.path.join('tools','uivision','out')
d = Image.open(os.path.join(OUT,'安全集成平台-人员定位@2x.png')).convert('RGB')
for name,box in [('tab',(2120,380,2400,820)),('compass',(2100,900,3096,1204))]:
    x0,y0,x1,y1 = [int(v*2) for v in box]
    c = d.crop((x0,y0,x1,y1))
    p = os.path.join(OUT,'ry_'+name+'.png')
    c.save(p)
    print(name, c.size)
