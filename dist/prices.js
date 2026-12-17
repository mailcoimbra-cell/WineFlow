function compare(ref,price){
 const base=Math.round(ref*100), paid=Math.round(price*100)
 return {amount:(base-paid)/100,d:100*(base-paid)/base}
}
function matches(ref,price,{min,max,percent,amount,either}){
 const result=compare(ref,price)
 if((max!==''&&price>Number(max))||ref>0&&ref<Number(min))return false
 let p=percent===''||result.d>=Number(percent),e=amount===''||result.amount>=Number(amount)
 return either&&percent!==''&&amount!==''?p||e:p&&e
}
if(typeof module!=='undefined')module.exports={compare,matches}

// A comparison is a lead, never evidence of a pricing error by itself.
function radar(data,id,k){
 const w=data.wines[id],v=w.shops[k],p=v.price
 const valid=x=>Number.isFinite(x)&&x>0
 if(!valid(p)||!valid(w.ref)||v.year&&w.year&&v.year!==w.year)return []
 const days=Object.entries(data.history||{}).filter(([date])=>date<data.date&&Date.parse(data.date)-Date.parse(date)<=30*86400000)
 const prior=days.map(([,h])=>h[id]?.[k]).filter(valid).sort((a,b)=>a-b)
 const others=Object.entries(w.shops).filter(([j,t])=>j!==k&&valid(t.price)&&(!t.year||!w.year||t.year===w.year)).sort((a,b)=>a[1].price-b[1].price)
 const ref=compare(w.ref,p),list=[]
 const add=(title,base,source)=>list.push({title,base,source,...compare(base,p)})
 if(v.clearance)list.push({title:'Liquidação anunciada',source:'A loja indica “'+v.clearance+'” na ficha de produto.'})
 if(prior.length>=3){
  const mid=Math.floor(prior.length/2),median=(prior[mid]+prior[Math.floor((prior.length-1)/2)])/2
  if(compare(median,p).d>=30)add('Queda na mesma loja',median,'mediana dos '+prior.length+' dias anteriores com preço nesta loja')
 }
 if(others.length&&ref.d>=15&&compare(others[0][1].price,p).d>=20){
  add('Abaixo das outras lojas',others[0][1].price,'melhor preço dos restantes supermercados')
 }
 if(ref.d>=50||ref.amount>=50)add(ref.d>=75?'Diferença extrema':'Grande poupança',w.ref,'preço da Granvine')
 return list
}
if(typeof module!=='undefined')module.exports.radar=radar
