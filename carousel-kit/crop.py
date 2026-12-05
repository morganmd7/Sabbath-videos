# python3 crop.py <stillsDir> <outPrefix> <count>  -> <outPrefix>_1.jpg .. 1080x1350 (layout y 190..1090) + <outPrefix>_preview.jpg
import sys;from PIL import Image
d,pre,n=sys.argv[1],sys.argv[2],int(sys.argv[3]);th=[]
for i in range(n):
  im=Image.open(f'{d}/v_{i:02d}.png');s=im.size[0]/720
  c=im.crop((0,int(190*s),im.size[0],int(1090*s))).resize((1080,1350),Image.LANCZOS);c.save(f'{pre}_{i+1}.jpg',quality=92);th.append(c.resize((216,270)))
o=Image.new('RGB',(216*n,270),'white')
for i,c in enumerate(th):o.paste(c,(i*216,0))
o.save(f'{pre}_preview.jpg',quality=88)
