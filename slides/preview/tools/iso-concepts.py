# Gera o SVG hairline isométrico dos recursos do kagent 1.0 (slide de conceitos).
# Cada peça tem data-k = chave do passo; o CSS acende a peça do passo atual.
import math
S=46; C=math.cos(math.pi/6)
def P(x,y,z=0,ox=560,oy=120): return (ox+(x-y)*C*S, oy+(x+y)*0.5*S-z*S)
def pts(ps): return ' '.join(f'{a:.1f},{b:.1f}' for a,b in ps)
def box(k,x,y,w,d,h):
    top=[P(x,y,h),P(x+w,y,h),P(x+w,y+d,h),P(x,y+d,h)]
    left=[P(x,y+d,0),P(x+w,y+d,0),P(x+w,y+d,h),P(x,y+d,h)]
    right=[P(x+w,y,0),P(x+w,y+d,0),P(x+w,y+d,h),P(x+w,y,h)]
    return (f'<g class="part" data-k="{k}">'
      f'<polygon class="f-l" points="{pts(left)}"/><polygon class="f-r" points="{pts(right)}"/>'
      f'<polygon class="f-t" points="{pts(top)}"/></g>')
def link(k,a,b):
    (x1,y1),(x2,y2)=P(*a),P(*b)
    return f'<line class="link" data-k="{k}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>'
slab=[P(0,0),P(12,0),P(12,10),P(0,10)]
out=[f'<svg viewBox="20 40 1090 640" xmlns="http://www.w3.org/2000/svg" class="iso">',
     f'<polygon class="slab" points="{pts(slab)}"/>']
for i in range(1,12): out.append(f'<line class="grid" x1="{P(i,0)[0]:.1f}" y1="{P(i,0)[1]:.1f}" x2="{P(i,10)[0]:.1f}" y2="{P(i,10)[1]:.1f}"/>')
for j in range(1,10): out.append(f'<line class="grid" x1="{P(0,j)[0]:.1f}" y1="{P(0,j)[1]:.1f}" x2="{P(12,j)[0]:.1f}" y2="{P(12,j)[1]:.1f}"/>')
# ligações no chão (centros)
out+= [link('template',(3,5.5),(6,5)), link('harness',(6,5),(9,5.5)), link('model',(2,2),(3,5.5)),
       link('mcp',(4.5,2),(3,5.5)), link('skills',(1.5,8.5),(3,5.5)), link('pool',(10,8.5),(9,5.5)), link('a2a',(6,5),(6,9))]
# ordem de pintura: de trás pra frente (x+y menor primeiro)
parts=[('model',1.2,1.2,1.6,1.6,0.8),('mcp',3.7,1.2,1.6,1.6,1.2),('template',2.0,4.5,2,2,1.4),
       ('agent',5,4,2,2,2.2),('harness',8,4.5,2,2,1.4),('skills',0.7,7.7,1.6,1.6,0.6),
       ('a2a',5.2,8.2,1.6,1.6,1.0),('pool',9.2,7.7,1.6,1.6,1.8)]
for k,*g in sorted(parts,key=lambda p:p[1]+p[2]): out.append(box(k,*g))
out.append('</svg>')
print('\n'.join(out))
