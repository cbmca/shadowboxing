exec(open('explore5.py').read().split('# box faces')[0].split('for name')[0])
from PIL import Image, ImageDraw
items=[('p1',s1,17),('p1 empty',allc(17)-s1,17),('p2',s2,13),('p2 empty',allc(13)-s2,13),('p4 kept',k4,16),('p4 cut',allc(16)-k4,16)]
im=Image.new('L',(900,640),170); d=ImageDraw.Draw(im)
for i,(n,s,size) in enumerate(items):
    x,y=(i//2)*300+10,(i%2)*320+20
    for r in range(size):
        for c in range(size):
            d.rectangle([x+c*16,y+r*16,x+c*16+15,y+r*16+15],fill=0 if (r,c) in s else 255)
    d.text((x,y-14),n,fill=0)
im.save('combine_shapes.png')
