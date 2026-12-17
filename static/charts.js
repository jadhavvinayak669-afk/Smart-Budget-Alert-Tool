const by=(arr,key)=>{
 const totals=new Map()
 for(const e of arr){let k=key(e);totals.set(k,(totals.get(k)||0)+e.amount)}
 return [...totals].sort((a,b)=>b[1]-a[1])
}
const metrics=()=>data.months[month]||{income:0,spent_paise:0,net:0,remaining_paise:data.limit,rate:null}
const metric=(t,v,i)=>'<div><small>'+ic(i)+' '+t+'</small><strong>'+v+'</strong></div>'
const plot=(id,t)=>'<div class="plot"><canvas id="'+id+'" role="img" aria-label="'+esc(t)+'"></canvas></div><details><summary>View data</summary><div class="table" id="'+id+'Table"></div></details>'
const selectedExpenses=()=>rows().filter(paid)
function dashboard(){
 const s=metrics(),ex=selectedExpenses(),prev=shift(month,-1)
 const before=data.entries.filter(e=>paid(e)&&e.date.startsWith(prev)&&(month!==current()||e.date.slice(-2)<=data.today.slice(-2)))
 const difference=sum(ex)-sum(before)
 const comparison=before.length?fmt(Math.abs(difference))+(difference>0?' more':difference<0?' less':' change')+' than the same period last month':'No comparable spending last month'
 let ribbon='<section class="ribbon">'+waves+'<div><small>Available budget</small><h1>'+fmt(s.remaining_paise)+'</h1><p>'+pct(s.usage_bp||0)+' used of '+fmt(data.limit)+'</p></div>'+metric('Income',fmt(s.income),'arrow-down-left')+metric('Expenses',fmt(s.spent_paise),'arrow-up-right')+metric('Net cash flow',fmt(s.net),'wallet')+metric('Savings rate',pct(s.rate),'piggy-bank')+'</section>'
 const forecasts=selected().filter(a=>a.projected_paise>a.limit).map(a=>esc(a.name)+' could exceed its limit by '+fmt(a.projected_paise-a.limit)+'.')
 let notes=[comparison,...forecasts]
 if(s.daily_paise!=null)notes.unshift('Keep spending to '+fmt(s.daily_paise)+' a day for '+s.days_left+' days.'+(s.exhaust?' Estimated limit date '+titleDate(s.exhaust)+'.':''))
 if(data.target)notes.push(fmt(Math.max(0,s.net))+' net savings toward '+fmt(data.target)+'.')
 const bills=data.alerts.filter(x=>x.kind==='Bill')
 if(bills.length)notes.push(bills.length+(bills.length===1?' upcoming payment':' upcoming payments')+' in the next week.')
 const tools='<div class="dashboard-tools">'+btn('Spending Replay','spotlight','replay','','history')+
   btn('Budget Rescue','spotlight','rescue','','shield-check')+'</div>'
 return ribbon+tools+(!selected().length?card('Start planning','<p>Create a monthly category to track expenses. Planned income is separate from recorded income.</p>',link('budgets','Set up budgets')):'')+
 '<div class="columns">'+card('Spending pace',plot('pace','Cumulative spending compared with plan')+'<small>'+comparison+'</small>',select('Chart dates','window',[['31','Full month'],['7','Last 7 days'],['14','Last 14 days']],filter.window))+
 card('Spending by category',ring(ex),link('analytics','Details'))+'</div>'+
 '<div class="columns"><div class="stack">'+card('Recent transactions',txList(rows().slice(0,5)),link('transactions?month='+month))+card('Your insights',notes.map(n=>'<p class="insight">'+ic('sparkles')+' '+n+'</p>').join(''),btn('What if?','sim','','secondary','calculator'))+'</div>'+
 card('Budget health',selected().map(a=>health(a,false)).join('')||blank('No budgets this month.'),link('budgets?month='+month,'Manage'))+'</div>'
}
function ring(ex){
 if(!ex.length)return blank('Record an expense to see the category mix.')
 return '<div class="ring"><canvas id="ring" role="img" aria-label="Expense distribution"></canvas><div><small>Total spent</small><h2>'+fmt(sum(ex))+'</h2></div></div>'+by(ex,nameOf).map(([name,n])=>{
 const a=cat(ex.find(x=>nameOf(x)===name).category)
 return '<button class="legend" data-act="segment" data-id="'+a.id+'"><i style="background:'+a.color+'"></i>'+esc(name)+'<small>'+pct(Math.round(n*10000/sum(ex)))+'</small><b>'+fmt(n)+'</b></button>'
 }).join('')
}
function period(n){
 const now=new Date(data.today+'T12:00Z')
 let start=current()+'-01',finish=data.today
 if(n==='This week'){now.setUTCDate(now.getUTCDate()-(now.getUTCDay()+6)%7);start=now.toISOString().slice(0,10)}
 if(n==='Last month'){start=shift(current(),-1)+'-01';finish=end(shift(current(),-1))}
 if(n.includes('months'))start=shift(current(),1-Number(n[5]))+'-01'
 if(n==='This year')start=data.today.slice(0,4)+'-01-01'
 range={start,end:finish};filter={};content()
}
function report(){
 const [from,to]=bounds()
 return data.entries.filter(x=>x.date>=from&&x.date<=to)
}
function analytics(){
 const list=report(),ex=list.filter(paid),inc=sum(list)-sum(ex),[from,to]=bounds()
 const merchants=by(ex,e=>e.merchant||'Unnamed').slice(0,8)
 const weeks=sum(ex.filter(e=>[0,6].includes(new Date(e.date+'T12:00Z').getUTCDay())))
 const prior=shift(from.slice(0,7),-1)
 const priorSpend=data.entries.filter(e=>paid(e)&&e.date.startsWith(prior))
 return card('Reporting period','<div class="inline">'+['This week','This month','Last month','Last 3 months','Last 6 months','This year'].map(t=>btn(t,'period',t,'secondary')).join('')+'</div><form class="filters" data-op="filter">'+dates()+submit('Apply range')+'</form>')+
 '<div class="stats card">'+stat('Income',fmt(inc))+stat('Expenses',fmt(sum(ex)))+stat('Cash flow',fmt(inc-sum(ex)))+stat('Weekdays / weekends',fmt(sum(ex)-weeks)+' / '+fmt(weeks))+'</div>'+
 '<div class="columns"><div class="stack">'+card('Income vs expenses',plot('bars','Income and expenses by month'))+card('Daily spending',plot('daily','Daily expense trend'))+'</div><div class="stack">'+card('Top categories',ring(ex))+card('Highest spend merchants',merchants.map(([k,n])=>'<div class="between"><span>'+esc(k)+'</span><b>'+fmt(n)+'</b></div>').join('')||blank('No merchants to compare.'))+'</div></div>'+
 '<div class="pair">'+card('Monthly savings · net cash flow',plot('saving','Recorded income less expenses by month'))+card('Budget vs actual',plot('plan','Selected spending versus full monthly allocations'))+'</div>'+
 card('Spending intensity',heat(from,to,ex))+
 card('Expenditure comparison','<p>Month before range · '+(priorSpend.length?fmt(sum(priorSpend)):'No data')+'</p>'+monthsIn(from,to).map((m,i,ms)=>{
 let total=sum(ex.filter(x=>x.date.startsWith(m))),prev=i?sum(ex.filter(x=>x.date.startsWith(ms[i-1]))):sum(priorSpend)
 return '<div class="between"><b>'+m+'</b>'+fmt(total)+'<span>'+(prev?fmt(total-prev)+' vs prior month':'No baseline')+'</span></div>'
 }).join(''))
}
function daysIn(from,to){
 const list=[]
 for(let d=Date.parse(from);d<=Date.parse(to);d+=86400000)list.push(new Date(d).toISOString().slice(0,10))
 return list
}
const monthsIn=(a,b)=>[...new Set(daysIn(a,b).map(d=>d.slice(0,7)))]
function line(label,values,color,more={}){
 return {label,data:values,borderColor:color,backgroundColor:color,pointRadius:0,pointHoverRadius:5,borderWidth:2.5,tension:.18,borderRadius:5,...more}
}
function drill(id){
 const a=cat(id),[start,finish]=page==='analytics'?bounds():[month+'-01',end(month)]
 location.assign('/transactions?'+new URLSearchParams({start,end:finish,...(page==='analytics'?{group:a.name}:{category:id}),month:a.month}))
}
function chart(id,type,labels,sets,click){
 let canvas=$('#'+id)
 if(!canvas||!window.Chart)return
 const css=getComputedStyle(document.body),color=css.getPropertyValue('--muted'),grid=css.getPropertyValue('--line')
 const donut=id==='ring'
 charts.push(new Chart(canvas,{type,data:{labels,datasets:sets},options:{responsive:true,maintainAspectRatio:false,
 animation:matchMedia('(prefers-reduced-motion:reduce)').matches?false:{duration:160},cutout:donut?'74%':undefined,
 interaction:{mode:donut?'nearest':'index',intersect:donut},
 onClick:(e,items)=>{if(items.length&&click)click(items[0].index)},
 plugins:{legend:{display:!donut,position:'bottom',labels:{boxWidth:10,boxHeight:8,usePointStyle:true,color,font:{size:11},padding:14}},
 tooltip:{callbacks:{label:c=>c.dataset.label+' '+fmt(c.raw)}}},
 scales:donut?{}:{x:{ticks:{color,maxTicksLimit:6,maxRotation:0},grid:{display:false}},y:{beginAtZero:true,grid:{color:grid},ticks:{color,maxTicksLimit:5,callback:v=>fmt(Math.round(v))}}}}}))
 if(!donut)$('#'+id+'Table').innerHTML='<table><thead><tr><th>Period</th>'+sets.map(s=>'<th>'+esc(s.label)+'</th>').join('')+'</tr></thead><tbody>'+labels.map((l,i)=>'<tr><th>'+esc(l)+'</th>'+sets.map(s=>'<td>'+fmt(s.data[i])+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
}
function draw(){
 if(!['dashboard','analytics'].includes(page))return
 const ex=page==='analytics'?report().filter(paid):selectedExpenses(),groups=by(ex,nameOf)
 const cats=groups.map(([k])=>cat(ex.find(x=>nameOf(x)===k).category))
 if(ex.length)chart('ring','doughnut',groups.map(x=>x[0]),[{label:'Spent',data:groups.map(x=>x[1]),backgroundColor:cats.map(a=>a.color),borderWidth:3,borderColor:getComputedStyle(document.body).getPropertyValue('--paper')}],i=>drill(cats[i].id))
 const purple=document.body.classList.contains('dark')?'#b298ff':'#7047eb',teal='#0ba88a'
 if(page==='dashboard'){
 const s=metrics(),days=daysIn(month+'-01',end(month)),n=days.length,d=month===current()?Number(data.today.slice(-2)):n
 const prev=data.entries.filter(x=>paid(x)&&x.date.startsWith(shift(month,-1)))
 const cum=(list,i)=>sum(list.filter(x=>Number(x.date.slice(-2))<=i+1))
 const start=filter.window&&filter.window!=='31'?Math.max(0,d-Number(filter.window)):0
 const values=f=>days.map((_,i)=>f(i)).slice(start)
 let ctx=$('#pace').getContext('2d'),fill=ctx.createLinearGradient(0,0,0,245)
 fill.addColorStop(0,'#8462ff61');fill.addColorStop(1,'#8462ff03')
 const sets=[line('Spent',values(i=>i<d?cum(ex,i):null),purple,{fill:true,backgroundColor:fill,pointRadius:values(i=>i===d-1?5:0)}),
 line('Pace',values(i=>Math.floor(data.limit*(i+1)/n)),teal,{borderDash:[5,5]}),
 line('Limit',values(()=>data.limit),'#dc7751',{borderDash:[3,4]})]
 if(d<n&&s.projected_paise!=null)sets.push(line('Estimate',values(i=>i+1<d?null:Math.round(s.spent_paise*(i+1)/d)),purple,{borderDash:[6,4]}))
 if(prev.length)sets.push(line('Previous',values(i=>cum(prev,i)),'#929ab2'))
 chart('pace','line',days.slice(start).map(x=>titleDate(x)),sets,i=>dayLink(days[start+i]))
 }else{
 const [a,b]=bounds(),days=daysIn(a,b),months=monthsIn(a,b),all=report()
 const values=kind=>months.map(m=>sum(all.filter(x=>x.kind===kind&&x.date.startsWith(m))))
 let income=values('Income'),expense=values('Expense')
 chart('bars','bar',months,[line('Income',income,teal),line('Expenses',expense,purple)],i=>location.assign('/transactions?month='+months[i]))
 chart('saving','line',months,[line('Net',income.map((x,i)=>x-expense[i]),teal,{pointRadius:4})])
 const daily=new Map(by(ex,x=>x.date))
 chart('daily','line',days.map(x=>titleDate(x)),[line('Expenses',days.map(x=>daily.get(x)||0),purple)],i=>dayLink(days[i]))
 const budgets=data.budgets.filter(x=>months.includes(x.month)),names=[...new Set(budgets.map(x=>x.name))]
 chart('plan','bar',names,[line('Plan',names.map(k=>budgets.filter(x=>x.name===k).reduce((s,a)=>s+a.limit,0)),'#a695ef'),line('Actual',names.map(k=>sum(ex.filter(e=>nameOf(e)===k))),teal)],i=>drill(budgets.find(x=>x.name===names[i]).id))
 }
}
function dayLink(d){location.assign('/transactions?start='+d+'&end='+d)}
Object.assign(views,{dashboard,analytics})
