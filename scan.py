from parsehtml import *
import requests, re, json, os, sys, concurrent.futures, time
from urllib.parse import urljoin
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
started=datetime.now(ZoneInfo('Europe/Lisbon'))
if '--cached' in sys.argv:
 started=datetime.fromtimestamp(min(f.stat().st_mtime for f in Path('raw').iterdir() if f.is_file()),ZoneInfo('Europe/Lisbon'))
day=started.date().isoformat()
brands='papa-figos monte-velho cartuxa ea assobio esteva herdade-dos-grous esporao carm planalto casal-garcia catarina soalheiro sossego trinca-bolotas'.split()
from more import more
import unicodedata
def slug(s):return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).strip('-')
brands+=Path('extra.txt').read_text().split()
urls={b:'https://granvine.com/pt/marcas/'+b for b in brands}
for suf,t in [('','tinto'),('w','branco')]:
 urls.update({'c'+suf:'https://www.continente.pt/supermercado/bebidas-e-garrafeira/vinhos/vinho-'+t+'/', 'a'+suf:'https://www.auchan.pt/pt/bebidas-e-garrafeira/garrafeira/vinhos-'+t+'s/', 'p'+(suf or 't'):'https://www.pingodoce.pt/home/produtos/vinhos/vinho-'+t})
def download(pair):
 k,url=pair
 try:
  time.sleep(.7)
  if url.split('/')[2] not in ('granvine.com','static.granvine.com','www.continente.pt','www.pingodoce.pt','www.auchan.pt'):raise ValueError('Origem inesperada')
  r=requests.get(url,timeout=35);r.raise_for_status()
  Path('raw/'+k).write_bytes(r.content)
 except Exception as e: print(k,str(e)[:100])
def batch(d):list(concurrent.futures.ThreadPoolExecutor(4).map(download,d.items()))
Path('raw').mkdir(exist_ok=True)
if '--cached' not in sys.argv:
 for f in Path('raw').glob('*'):f.unlink()
 batch(urls)
pages=more()
if '--cached' not in sys.argv:batch(pages)
urls.update(pages)
def norm(s):return slug(' '.join(re.sub(r'\b(vinho|regional|dão|doc|alentejano|alentejo|douro|península de setúbal|palmela|setúbal|verde|tinto|branco|vinhos verdes|20\d\d)\b|[o0]\.75l','',re.sub(r'[o0]\.75 ?l','',s.lower())).split()))
items={};status={}
for k in list(urls)[len(brands):]:
 status[k]=0
 if not os.path.exists('raw/'+k):continue
 for p in read(k).select('.product-tile,.product-tile-pd'):
  a=next((x for x in p.select('a[href]') if tx(x)),None)
  if not a or not re.search(r'75 cl|[0o]\.75 ?l',tx(p).lower()):continue
  name=tx(a); typ='Branco' if k.split('-')[0].endswith('w') else 'Tinto'
  if typ.lower() not in name.lower() or re.search(r'pack|conjunto|caixa|magnum|\d+\s*x\s*75',name.lower()):continue
  if k[0]=='c':
   if p.select_one('.dual-badge-unavailable-message:not(.d-none)'):continue
   price=json.loads(p['data-product-tile-impression'])['price']
  else:
   v=p.select_one('.sales [content]')
   if not v:continue
   price=v['content']
  liquidation=re.search(r'\b(liquidação(?: de stock)?|fim de stock|escoamento de stock|descontinuação)\b',tx(p),re.I)
  end=re.search('até (\\d+/\\d+)',tx(p))
  link=urljoin(urls[k],a['href'])
  if not link.startswith(urls[k].split('/')[0]+'//'+urls[k].split('/')[2]+'/'):continue
  if float(price)<=0:continue
  if end:
   try:
    dd,mm=map(int,end[1].split('/'))
    expiry=datetime(started.year+int(started.month==12 and mm==1),mm,dd).date()
    if expiry<started.date():continue
   except ValueError:continue
  status[k]+=1
  years=re.findall(r'20[0-9]{2}',name)
  items.setdefault((norm(name),typ),{})[k[0]]=dict(clearance=liquidation[0] if liquidation else None,year=years[0] if years else '',title=name,price=float(price),link=link,end=end[1] if end else '')
out={};assets={}
for b in brands:
 if not os.path.exists('raw/'+b):continue
 for p in read(b).select('.ProductItem'):
  im=p.select_one('.ProductItem-photo img[src][alt]')
  if not im or 'Esgotado' in tx(p):continue
  title=im['alt'];m=re.fullmatch(r'(.+) (Branco|Tinto)(?: (20\d\d))?',title)
  if not m or (slug(m[1]) in ['cartuxa','esteva','trinca-bolotas'] and m[2]=='Tinto'):continue
  shops=items.get((norm(title),m[2]))
  if shops:shops={sk:v for sk,v in shops.items() if not v['year'] or v['year']==m[3]}
  if not shops:continue
  ref=p.select_one('.ProductItem-photo')['href']
  if not ref.startswith('https://granvine.com/'):continue
  id={'soalheiro-alvarinho':'soalheiro','esporao-reserva':'esporao','planalto-reserva':'planalto'}.get(slug(m[1]),slug(m[1]))+'-'+m[2]
  if id in out and (out[id]['year'] or '') >= (m[3] or ''):continue
  rating=p.select_one('.-vivino .Label-value')
  if not im['src'].startswith(('https://granvine.com/media/','https://static.granvine.com/media/')):continue
  assets[id]=ref;assets[id+'.png']=im['src']
  out[id]=dict(name=m[1],type=m[2],year=m[3],url=ref,rating=tx(rating) if rating else '',shops=shops)
print(len(out),list(out),flush=True)
batch({k:u for k,u in assets.items() if not os.path.exists('raw/'+k)})
print(status)
from PIL import Image
for i,w in list(out.items()):
 try:
  s=read(i);w['ref']=float(s.select_one('[property="product:price:amount"]')['content'])
  w['region']=re.search(r'Região (.{2,35}?) Volume',tx(s))[1];assert re.search(r'volume 75\s?cl',tx(s).lower()) and tx(s.select_one('h1')).lower()==(w['name']+' '+w['type']+' '+(w['year'] or '')).strip().lower()
  img=Image.open('raw/'+i+'.png').convert('RGBA');img=img.crop(img.getbbox());assert img.width/img.height < .39;img.save('dist/'+i+'.webp',quality=92)
  print(i,w['ref'],[v['price'] for v in w['shops'].values()],img.size)
 except Exception as e:print('skip',i,repr(e));del out[i]
# Reconcile Portuguese supermarket listings against the product page.
from decimal import Decimal
def reconcile(pair):
 i,w=pair
 v=w['shops'].get('p')
 if not v:return
 try:
  time.sleep(1)
  r=requests.get(v['link'],timeout=18)
  r.raise_for_status()
  if r.url.split('?')[0]!=v['link'].split('?')[0]:raise ValueError('redirect')
  s=BeautifulSoup(r.content,'html.parser')
  if not s.title or slug(v['title']) not in slug(tx(s.title)):raise ValueError('title')
  sales=s.select('.sales [content]')
  if not sales:raise ValueError('no price')
  value=Decimal(sales[0]['content'])
  if value!=Decimal(str(v['price'])):raise ValueError('price mismatch')
  if len(sales)>1 and sales[1]['content']!=sales[0]['content']:raise ValueError('ambiguous')
  v['source']='product'
  v['checkedAt']=datetime.now(ZoneInfo('Europe/Lisbon')).isoformat(timespec='minutes')
  print('Pingo Doce verified',i,value)
 except Exception as e:
  print('Pingo Doce omitted',i,type(e).__name__,str(e)[:70])
  del w['shops']['p']
if '--cached' not in sys.argv:
 with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(reconcile,out.items()))
counts={k:sum(k in w['shops'] for w in out.values()) for k in 'cap'}
unavailable=[k for k,n in counts.items() if n<5]
for i,w in list(out.items()):
 for k in unavailable:w['shops'].pop(k,None)
 if not w['shops']:del out[i]
print('Coverage',counts,'unavailable',unavailable)
if len(out)<35 or len(unavailable)>1:
 raise ValueError('Recolha incompleta. Mantida a última versão.')
if any(not 0<w['ref']<float('inf') for w in out.values()):raise ValueError('Referência inválida')
f=Path('dist/data.json')
old=json.loads(f.read_text()) if f.exists() else {}
if not unavailable and len(out)<len(old.get('wines',{}))*.70:raise ValueError('Perda excessiva de referências')
hist=old.get('history',{})
# Never interpret a change of vintage or retailer SKU as a price drop.
for i,w in out.items():
 prev=old.get('wines',{}).get(i,{})
 for k,v in w['shops'].items():
  earlier=prev.get('shops',{}).get(k,{})
  if prev and earlier and (prev.get('year')!=w['year'] or earlier.get('link')!=v['link'] or earlier.get('year')!=v['year']):
   for h in hist.values():
    if i in h:
     h[i].pop(k,None)
     if not h[i]:del h[i]
hist[day]={i:{k:v['price'] for k,v in w['shops'].items()} for i,w in out.items()}
from datetime import timedelta
cutoff=(started.date()-timedelta(days=89)).isoformat()
hist={d:v for d,v in sorted(hist.items()) if cutoff<=d<=day}
updated=started.isoformat(timespec='minutes')
tmp=f.with_suffix('.tmp')
tmp.write_text(json.dumps(dict(date=day,updatedAt=updated,wines=out,history=hist,status=status,unavailable=unavailable,coverage=counts),ensure_ascii=False,allow_nan=False))
tmp.replace(f)
