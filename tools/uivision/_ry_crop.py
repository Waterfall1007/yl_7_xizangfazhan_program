import sys
from PIL import Image
src = r"tools\uivision\out\安全集成平台-人员定位@2x.png"
im = Image.open(src)
print(im.size)
# design top-left coords -> 2x
def crop(x0,y0,x1,y1,out,scale=1.0):
    b = (int(x0*2), int(y0*2), int(x1*2), int(y1*2))
    c = im.crop(b)
    if scale != 1.0:
        c = c.resize((int(c.width*scale), int(c.height*scale)), Image.LANCZOS)
    c.save(out)
    print(out, c.size)
crop(2240, 60, 2710, 1180, r"tools\uivision\out\ry_design_col1.png", 0.62)
crop(2660, 60, 3096, 1180, r"tools\uivision\out\ry_design_col2.png", 0.62)
