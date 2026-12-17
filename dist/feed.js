const remote='https://raw.githubusercontent.com/mailcoimbra-cell/WineFlow/main/dist/'
const validDate=d=>/^\d{4}-\d{2}-\d{2}$/.test(d)
function validateFeed(d){
 if(!validDate(d.date)||!Number.isFinite(Date.parse(d.updatedAt))||d.updatedAt.slice(0,10)!==d.date||Date.parse(d.updatedAt)>Date.now()+900000)throw Error('Data inválida')
 const hosts={a:'www.auchan.pt',p:'www.pingodoce.pt',c:'www.continente.pt'}
 const validPrice=n=>Number.isFinite(n)&&n>0
 const safe=(url,host)=>host&&new URL(url).origin==='https://'+host
 if(Object.keys(d.wines).length<35)throw Error('Recolha incompleta')
 for(const [id,w] of Object.entries(d.wines)){
  if(!/^[a-z0-9-]+-(Tinto|Branco)$/.test(id)||!['Tinto','Branco'].includes(w.type)||!safe(w.url,'granvine.com')||!validPrice(w.ref)||w.year&&!/^20\d\d$/.test(w.year))throw Error('Vinho inválido')
  for(const [k,v] of Object.entries(w.shops)){
   if(!Object.hasOwn(hosts,k)||!safe(v.link,hosts[k])||!validPrice(v.price)||v.end&&!/^\d{1,2}\/\d{1,2}$/.test(v.end))throw Error('Loja inválida')
  }
 }
 for(const [day,h] of Object.entries(d.history)){
  if(!validDate(day)||!Object.values(h).every(row=>Object.values(row).every(validPrice)))throw Error('Histórico inválido')
 }
 return d
}
if(typeof module!=='undefined')module.exports={validateFeed}
