# Gera moodboard-v1.png (contact sheet low-fi). Requer: pillow, fonttools[woff] (brotli).
import math, os
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
F=R+'/runbook-ui/public/fonts/'; T='/tmp/mb'; os.makedirs(T,exist_ok=True)
for n in ['MartianMono-100-800','IBMPlexSans-400']:
    if not os.path.exists(f'{T}/{n}.ttf'):
        f=TTFont(F+n+'.woff2'); f.flavor=None; f.save(f'{T}/{n}.ttf')
W,H=2400,1720
BG=(9,8,13); BG2=(17,16,24); BG3=(24,22,31); FG=(244,242,248); DIM=(163,159,176); DIM2=(138,133,151); AMB=(222,166,39); RULE=(44,41,54); OK=(127,184,134); PAGER=(224,92,191); VIO=(176,122,214)
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
for x in range(0,W,24):
    for y in range(0,H,24): d.point((x,y),fill=(30,28,38))
def mono(sz,wdth=100,wght=400):
    f=ImageFont.truetype(f'{T}/MartianMono-100-800.ttf',sz); f.set_variation_by_axes([wght,wdth]); return f
def plex(sz): return ImageFont.truetype(f'{T}/IBMPlexSans-400.ttf',sz)
M=80
d.text((M,60),'// MOOD BOARD · STORYBOARD V1',font=mono(22),fill=DIM2)
d.text((M,100),'Cluster Agêntico com kagent',font=mono(64,112,500),fill=FG)
d.text((M,185),'gdantas · Operator: escuro, um amber por ideia, linha fina, muito respiro. Nada aqui é arte final.',font=plex(26),fill=DIM)
y=260; x=M
for name,c in [('#09080d bg',BG),('#111018 bg-2',BG2),('#18161f bg-3',BG3),('#f4f2f8 fg',FG),('#a39fb0 dim',DIM),('#dea627 amber',AMB),('#7fb886 ok',OK),('#e05cbf pager',PAGER),('#b07ad6 violet',VIO)]:
    w=300 if c==AMB else 220
    d.rounded_rectangle((x,y,x+w,y+110),radius=12,fill=c,outline=RULE)
    d.text((x,y+122),name,font=mono(17),fill=AMB if c==AMB else DIM2); x+=w+16
y=440
d.text((M,y),'Martian Mono wide 500 · títulos',font=mono(18),fill=DIM2)
d.text((M,y+30),'O condomínio',font=mono(72,112,500),fill=FG)
d.text((M+760,y),'Martian Mono condensed 300 · a analogia',font=mono(18),fill=DIM2)
d.text((M+760,y+40),'É como a ',font=mono(38,75,300),fill=FG)
d.text((M+760+d.textlength('É como a ',font=mono(38,75,300)),y+40),'planta na prefeitura',font=mono(38,75,500),fill=AMB)
d.text((M+1600,y),'IBM Plex Sans · corpo',font=mono(18),fill=DIM2)
d.text((M+1600,y+40),'O Argo lê o repo e\nsincroniza o cluster.',font=plex(32),fill=DIM)
y0=620; d.text((M,y0),'// WIREFRAMES (low-fi)',font=mono(22),fill=DIM2)
ww,hh,gap=700,300,40
def frame(i,title):
    x=M+(i%3)*(ww+gap); y=y0+44+(i//3)*(hh+70)
    d.rounded_rectangle((x,y,x+ww,y+hh),radius=10,fill=BG2,outline=RULE,width=2)
    d.text((x,y+hh+12),title,font=mono(18),fill=DIM); return x,y
def box(x,y,w,h,fill=BG3,ol=RULE): d.rounded_rectangle((x,y,x+w,y+h),radius=6,fill=fill,outline=ol,width=2)
def bar(x,y,w,h=10,c=DIM2): d.rectangle((x,y,x+w,y+h),fill=c)
A=R+'/art/codex-tests/'
def spr(n,k=1.0):
    s=Image.open(A+n+'.png').convert('RGBA'); return s.resize((int(s.width*k),int(s.height*k)),Image.NEAREST)
x,y=frame(0,'A · conceito: título-analogia + figura iso')
bar(x+28,y+28,90,6); bar(x+28,y+50,300,24,FG); bar(x+28,y+84,240,24,FG); bar(x+28,y+130,260,8,DIM); bar(x+28,y+146,200,8,DIM)
for i in range(4): bar(x+28,y+186+i*24,90,6,DIM2); bar(x+134,y+186+i*24,130,6,DIM)
cx,cy=x+520,y+150
d.polygon([(cx,cy-80),(cx+140,cy),(cx,cy+80),(cx-140,cy)],outline=DIM2,width=2)
d.polygon([(cx,cy-30),(cx+52,cy),(cx,cy+30),(cx-52,cy)],outline=AMB,width=3)
x,y=frame(1,'B · código: arquivo + terminal ao avançar')
bar(x+28,y+28,90,6); bar(x+28,y+48,280,20,FG)
box(x+28,y+86,370,186,(7,6,10))
for i in range(9): bar(x+46,y+102+i*18,60+(i*37)%180,6,AMB if i in (4,5) else DIM2)
box(x+418,y+86,254,186,(7,6,10)); bar(x+432,y+100,140,6,OK)
for i in range(5): bar(x+432,y+122+i*18,40+(i*53)%160,6,DIM)
d.rounded_rectangle((x+418,y+232,x+672,y+272),radius=4,fill=(40,32,14),outline=AMB); d.text((x+432,y+242),'Enter confirma · seta pula',font=mono(15),fill=FG)
x,y=frame(2,'C · anatomia do agente: sprite + peças')
s=spr('bugadeiro-front/bugadeiro-front-v2',1.0); s=s.resize((int(s.width*230/s.height),230),Image.NEAREST); im.paste(s,(x+40,y+36),s)
for i,l in enumerate(['template','model config','tools / MCP','skill','rbac']):
    by=y+30+i*50; o=AMB if i==2 else RULE
    d.line((x+260,y+150,x+380,by+19),fill=RULE,width=1)
    box(x+380,by,290,38,BG3,o); d.text((x+394,by+9),l,font=mono(16),fill=AMB if i==2 else DIM)
x,y=frame(3,'D · conversa A2A + evidência')
box(x+300,y+28,372,46,BG3); bar(x+318,y+46,260,6,FG); d.text((x+600,y+38),'eu',font=mono(15),fill=DIM2)
box(x+28,y+92,470,74,BG2)
v=spr('vigia-front/vigia-front-v1'); v=v.resize((int(v.width*54/v.height),54),Image.NEAREST); im.paste(v,(x+40,y+102),v)
bar(x+110,y+112,300,6,FG); bar(x+110,y+132,220,6,DIM)
for i in range(3): box(x+28+i*218,y+190,200,84,BG3,AMB if i==1 else RULE); bar(x+46+i*218,y+210,110,6,DIM2); bar(x+46+i*218,y+228,80,6,DIM)
x,y=frame(4,'E · linha do tempo / número grande')
d.line((x+28,y+90,x+672,y+90),fill=RULE,width=2)
for i in range(7):
    xx=x+40+i*90; c=AMB if i==6 else DIM2
    d.rectangle((xx,y+83,xx+14,y+97),fill=c if i==6 else BG2,outline=c); bar(xx,y+112,62,8,FG); bar(xx,y+130,72,6,DIM)
d.text((x+28,y+182),'1a 8m',font=mono(64,112,500),fill=FG); d.text((x+330,y+210),'a 1.0 tem 3 semanas',font=mono(22,75,300),fill=AMB)
x,y=frame(5,'F · arquitetura isométrica (peça acesa por passo)')
def iso(px,py,pz,s=30,ox=x+350,oy=y+60): return (ox+(px-py)*math.cos(math.pi/6)*s, oy+(px+py)*0.5*s-pz*s)
def ibox(a,b,c,w,dd,h,col=DIM2):
    t=[iso(a,b,c+h),iso(a+w,b,c+h),iso(a+w,b+dd,c+h),iso(a,b+dd,c+h)]
    l=[iso(a,b+dd,c),iso(a+w,b+dd,c),iso(a+w,b+dd,c+h),iso(a,b+dd,c+h)]
    r=[iso(a+w,b,c),iso(a+w,b+dd,c),iso(a+w,b+dd,c+h),iso(a+w,b,c+h)]
    for p,f in ((l,(13,12,18)),(r,BG2),(t,BG3)): d.polygon(p,fill=f,outline=col)
ibox(0,0,0,7,6,0.3); ibox(0.6,0.6,0.3,1.2,1.2,1.2); ibox(0.6,3.5,0.3,1,1,2.2); ibox(3,0.5,0.3,2.5,2,0.9,AMB); ibox(3.2,4.3,0.3,1.4,1,0.6)
yb=y0+44+2*(hh+70)+10
d.text((M,yb),'// ELENCO (sprites de art/codex-tests)',font=mono(22),fill=DIM2)
names=['bugadeiro-front/bugadeiro-front-v2','vigia-front/vigia-front-v1','grafos-front/grafos-front-v1','helm-front/helm-front-v1','jeronimo-front/jeronimo-front-v1','forasteiro-front/forasteiro-front-v1']
lab=['Bugadeiro · cria','Vigia · investiga','Grafos · métricas','Helmiro · prompts','Jerônimo · postmortem','Forasteiro · A2A']
for i,n in enumerate(names):
    s=spr(n); s=s.resize((int(s.width*150/s.height),150),Image.NEAREST)
    xx=M+i*370; im.paste(s,(xx,yb+44),s); d.text((xx,yb+206),lab[i],font=mono(18),fill=AMB if i<2 else DIM)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'moodboard-v1.png')); print(im.size)
