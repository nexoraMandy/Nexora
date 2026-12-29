# python3 sheet.py out.jpg cols width a.jpg b.jpg …
import sys
from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);F=sys.argv[4:];h=w*9//16;s=Image.new('RGB',(c*w,-(-len(F)//c)*h))
import os
F=[f for f in F if os.path.exists(f)]
for i,f in enumerate(F): s.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
s.save(o,quality=88)
