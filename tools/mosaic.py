import sys, json
sys.argv=['x','/home/claude/site']
import gen
from PIL import Image
CW,CH=440,311
its=sorted(gen.IT,key=lambda i:i.get('d2') or i.get('dt') or '',reverse=True)
seen=set(); pick=[]
for k in gen.WALLK: pick.append(gen.BYK[k]); seen.add(k)
for it in its:
    if len(pick)>=28: break
    if it['k'] in seen: continue
    # variedade de clubes
    if sum(1 for p in pick if p['c']==it['c'])>=8: continue
    pick.append(it); seen.add(it['k'])
import random; random.seed(7); random.shuffle(pick)
cols,rows=7,4; tw,th=300,212; gap=8
W=cols*tw+(cols+1)*gap; H=rows*th+(rows+1)*gap
out=Image.new('RGB',(W,H),(11,20,26))
for n,it in enumerate(pick[:cols*rows]):
    sh=Image.open(f'/home/claude/site/img/l/{it["k"]}.jpg').convert('RGB')
    j=it['ti']; c,r=j%it['sc'], j//it['sc']
    cell=sh.crop((c*CW,r*CH,(c+1)*CW,(r+1)*CH)).resize((tw,th),Image.LANCZOS)
    x=gap+(n%cols)*(tw+gap); y=gap+(n//cols)*(th+gap)
    out.paste(cell,(x,y))
out.save('/home/claude/site/qrz/hero-mosaic.jpg',quality=78,progressive=True)
print(out.size)
