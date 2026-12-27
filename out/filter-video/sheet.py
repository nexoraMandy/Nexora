import sys,glob
from PIL import Image
S=sys.argv[1]; ts=sys.argv[2].split(','); n=int(sys.argv[3]) if len(sys.argv)>3 else 3; w=1920//n if n>1 else 1920; h=w*9//16
im=Image.new('RGB',(w*n,h*((len(ts)+n-1)//n)))
for i,x in enumerate(ts): im.paste(Image.open(f'prev/b_{x}.jpg').resize((w,h),Image.LANCZOS),((i%n)*w,(i//n)*h))
im.save(S,quality=88)
