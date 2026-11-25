import json,os,re
from PIL import Image
SRC='/workspace/sre-day-2026/art/refs/medabots-ax/all'
OUT='dataset'
BG=(198,214,224)   # flat bluish-gray, solid uniform
CAN=128; SCALE=8   # 128*8=1024
n=0
for f in sorted(os.listdir(SRC)):
    if not f.endswith('Side.gif'): continue
    im=Image.open(f'{SRC}/{f}'); im.seek(0); im=im.convert('RGBA')
    bbox=im.getchannel('A').getbbox(); im=im.crop(bbox)
    w,h=im.size
    c=Image.new('RGBA',(CAN,CAN),BG+(255,))
    c.alpha_composite(im,((CAN-w)//2,CAN-h-8))
    c=c.convert('RGB').resize((CAN*SCALE,CAN*SCALE),Image.NEAREST)
    name=f[3:-8].replace('_',' ')
    stem=re.sub(r'[^A-Za-z0-9]+','_',f[:-4])
    c.save(f'{OUT}/{stem}.png')
    open(f'{OUT}/{stem}.txt','w').write('mdbax style, pixel art side-view battle sprite of a robot, 3/4 side view facing right, limited 16-color palette, dark outline, cel shading, flat solid light gray-blue background')
    n+=1
print(n)
