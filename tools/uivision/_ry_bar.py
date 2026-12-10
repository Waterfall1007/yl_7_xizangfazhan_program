from PIL import Image
im = Image.open(r"Assets\UI\安全集成平台_slices\barHeader.png").convert("RGBA")
bg = Image.new("RGB",(im.width, im.height*2+10),(9,42,101))
bg.paste(im,(0,0),im); bg.paste(im,(0,im.height+10),im)
bg = bg.resize((im.width*2, (im.height*2+10)*2), Image.LANCZOS)
bg.save(r"tools\uivision\out\ry_bar_header.png")
print("ok", im.size)
