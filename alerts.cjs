const fs=require('node:fs'),{radar,compare}=require('./dist/prices.js')
const read=path=>JSON.parse(fs.readFileSync(path))
const d=require('./dist/feed.js').validateFeed(read('dist/data.json')),prev=fs.existsSync(process.argv[2])?read(process.argv[2]):null
const signals=[],money=n=>n.toFixed(2).replace('.',',')+' €'
const names={c:'Continente',a:'Auchan',p:'Pingo Doce'}
function exceptional(data,id,k){
 const w=data?.wines[id],v=w?.shops[k]
 if(!v)return false
 const ref=compare(w.ref,v.price)
 return ref.amount>=50||ref.d>=50||radar(data,id,k).some(r=>r.title==='Queda na mesma loja')
}
for(const [id,w] of Object.entries(d.wines)){
 if(!fs.existsSync('dist/'+id+'.webp')||!(w.ref>0))throw Error('Referência incompleta')
 for(const [k,v] of Object.entries(w.shops)){
  if(!(v.price>0)||!names[k])throw Error('Oferta inválida')
  if(!exceptional(d,id,k))continue
  const old=prev?.wines[id]?.shops[k]
  if(old?.link===v.link&&old.price<=v.price&&exceptional(prev,id,k))continue
  const name=(w.name+' '+w.type).replace(/[^\p{L}\p{N} .-]/gu,'')
  signals.push('- '+name+' · '+names[k]+' **'+money(v.price)+'** · Granvine '+money(w.ref))
 }
}
fs.writeFileSync('/tmp/wine-alert.md',signals.length?d.updatedAt+'\n\n'+signals.join('\n')+'\n\n[Ver WineFlow](https://wineflow-adega-pt.beadedaloha32.chatgpt.site) · Confirmar colheitas e disponibilidade.':'')
console.log(Object.keys(d.wines).length,'vinhos,',signals.length,'novos alertas')
