import re,html
from pathlib import Path
def more():
 d={}
 for k in ['a','aw','c','cw','pt','pw']:
  if not Path('raw/'+k).exists():continue
  t=html.unescape(Path('raw/'+k).read_text())
  u=re.search(r'''https://www\.[^"' <>]+Search-UpdateGrid[^"' <>]+srule=(?:price-high-to-low|PD_PriceDesc)[^"' <>]+''',t)
  if u:
   size=35 if k.startswith("c") else 70
   for n in range(6 if size==35 else 4):d[k+"-"+str(n)]=re.sub(r"start=0&sz=\d+",f"start={n*size}&sz={size}",u[0])
 return d
