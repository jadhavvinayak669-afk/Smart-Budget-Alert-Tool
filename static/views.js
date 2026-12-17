const pages={dashboard:'layout-dashboard',transactions:'arrow-left-right',budgets:'wallet',analytics:'chart-no-axes-combined',goals:'target',recurring:'repeat',calendar:'calendar-days',notifications:'bell',settings:'settings',profile:'user-round'}
const titles={dashboard:'Dashboard',transactions:'Transactions',budgets:'Budgets',analytics:'Analytics',goals:'Savings goals',recurring:'Recurring',calendar:'Calendar',notifications:'Notifications',settings:'Settings',profile:'Profile',onboarding:'Set up your ledger'}
const colors=['#7047eb','#ed7540','#12aa86','#3888ed','#e84d89','#e99f19','#00879c','#956239']
const symbols=['utensils','shopping-bag','house','car','popcorn','heart','plane','wallet','target','graduation-cap','coffee','shopping-cart','smartphone','gift']
const methods=['UPI','Cash','Debit card','Credit card','Bank transfer','Unspecified'],freq=['Daily','Weekly','Monthly','Yearly']
const fmt=n=>n==null?'—':(n<0?'−':'')+'₹'+(BigInt(Math.abs(n))/100n).toLocaleString('en-IN')+(n%100?'.'+String(Math.abs(n)%100).padStart(2,'0'):'')
const digits=n=>fmt(n).replace(/[₹,]/g,'')
function cents(s){
 if(!/^\d+(\.\d{1,2})?$/.test(s))throw Error('Use digits and up to two decimal places.')
 const [a,b='']=s.split('.'),n=BigInt(a+b.padEnd(2,'0'))
 if(n>100000000n)throw Error('Maximum ₹10,00,000 per amount.')
 return Number(n)
}
const money=(t,n,v)=>field(t+' (₹)',n,v===undefined?'':digits(v),'text','required inputmode="decimal" maxlength="18"')
const pct=x=>x==null?'—':Number((x/100).toFixed(2))+'%'
const titleDate=(s,opt={day:'numeric',month:'short'})=>new Date(s+'T12:00:00').toLocaleDateString('en-IN',opt)
const shift=(s,n)=>{let d=new Date(s+'-01T00:00Z');d.setUTCMonth(d.getUTCMonth()+n);return d.toISOString().slice(0,7)}
const end=m=>new Date(Date.parse(shift(m,1)+'-01')-86400000).toISOString().slice(0,10)
const current=()=>data.today.slice(0,7),selected=()=>data.budgets.filter(a=>a.month===month)
const cat=id=>data.budgets.find(a=>a.id===id)
const nameOf=e=>cat(e.category)?.name||e.source||'Income'
const paid=e=>e.kind==='Expense'
const sum=arr=>arr.reduce((s,x)=>s+x.amount,0)
const rows=()=>data.entries.filter(e=>e.date.startsWith(month)).sort(recent)
const recent=(a,b)=>(b.date+b.time).localeCompare(a.date+a.time)
const tag=(a={})=>'<span class="badge" style="--c:'+esc(a.color||colors[2])+'">'+ic(a.icon||'banknote')+'</span>'
const link=(route,text='View all')=>'<a href="/'+route+'">'+text+' '+ic('arrow-up-right')+'</a>'
const card=(title,body,side='')=>'<section class="card"><div class="between"><h2>'+esc(title)+'</h2>'+side+'</div>'+body+'</section>'
const blank=t=>'<p class="blank">'+esc(t)+'</p>'
const stat=(l,v)=>'<div><small>'+esc(l)+'</small><strong>'+esc(v)+'</strong></div>'
const status=s=>({safe:'Safe',near:'Near limit',over:'Over budget'})[s]
const bar=(v,c,elapsed,threshold)=>'<div class="bar"><div style="background:'+c+';width:'+Math.min(100,Math.max(0,v))+'%"></div>'+(elapsed!=null?'<i title="Month elapsed" style="left:'+elapsed/100+'%"></i>':'')+(threshold?'<b title="Warning threshold" style="left:'+threshold+'%"></b>':'')+'</div>'
const pair=(a,b)=>'<div class="pair">'+a+b+'</div>'
const appearance=a=>pair(select('Colour','color',colors.map((c,i)=>[c,['Violet','Orange','Emerald','Blue','Pink','Amber','Teal','Brown'][i]]),a.color),select('Icon','icon',symbols,a.icon))
const form=(op,html,t)=>'<form data-op="'+op+'">'+html+submit(t)+'</form>'
let offset=0,filter={},range={},charts=[],activeDay,editId='',billId='',reviewId='',previewSeq=0
function render(){
 charts.forEach(x=>x.destroy());charts=[]
 document.body.classList.toggle('dark',data.theme==='dark')
 document.title=titles[page]+' · BudgetLedger'
 if(page==='onboarding'){
  root.innerHTML='<main class="setup">'+logo+card('Make this ledger yours',settings(true))+btn('Explore a separate sample ledger','sample','','secondary','sparkles')+'</main>'
  icons();return
 }
 const unread=data.alerts.filter(x=>!x.read).length
 const nav=Object.keys(pages).map(k=>'<a title="'+titles[k]+'" href="/'+k+'" '+(page===k?'aria-current="page"':'')+'>'+ic(pages[k])+'<span>'+titles[k]+'</span>'+(k==='notifications'&&unread?'<b>'+unread+'</b>':'')+'</a>').join('')
 const head='<aside>'+logo+'<nav>'+nav+'</nav><div class="bottom">'+btn('Sign out','logout','','','log-out')+'</div></aside>'
 const top='<header class="top">'+btn('Toggle menu','menu','','icon','panel-left')+'<form data-op="search">'+ic('search')+'<input aria-label="Global transaction search" name="search" placeholder="Search transactions…"></form><div class="inline">'+btn('Switch theme','theme','','icon',data.theme==='dark'?'sun':'moon')+'<a class="bell" aria-label="Notifications" href="/notifications">'+ic('bell')+(unread?'<b></b>':'')+'</a>'+btn(data.name[0].toUpperCase(),'profile','','avatar')+'</div></header>'
 const toolbar='<div class="between toolbar"><div><h1>'+titles[page]+'</h1>'+(data.sample?'<small>Sample ledger · 18 April 2026</small>':'')+'</div><div class="inline">'+(['dashboard','transactions','budgets','calendar','analytics'].includes(page)?'<input aria-label="Month" id="month" type="month" min="2000-01" max="'+(page==='calendar'?shift(current(),11):current())+'" value="'+month+'">':'')+btn('Add transaction','add','','primary','plus')+'</div></div>'
 root.innerHTML=head+'<div class="workspace">'+top+'<main>'+toolbar+'<div id="content"></div></main></div>'
 content()
}
function content(){
 charts.forEach(c=>c.destroy());charts=[]
 $('#content').innerHTML=views[page]()
 icons();draw()
}
function settings(setup=false){
 const options=setup?'<h3>Initial allocations</h3><p>Enter zero to skip a category. Add custom budgets anytime.</p>'+['Food','Housing','Groceries','Transport','Shopping','Leisure'].map((n,i)=>money(n,'allocation'+i,0)).join(''):''
 return form(setup?'setup':'settings',field('Display name','name',data.name)+pair(money('Monthly income plan','income',data.income),money('Monthly spending limit','limit',data.limit||undefined))+pair(money('Savings target','target',data.target),select('Theme','theme',['light','dark'],data.theme))+options,setup?'Open my dashboard':'Save preferences')
}
function budgetForm(a={}){
 editId=a.id||''
 dialog(editId?'Edit category':'New category',field('Category name','name',a.name)+pair(money('Limit','limit',a.limit),field('Warn at %','threshold',a.threshold??80,'number','min="1" max="100" required'))+appearance(a),'budget')
}
function categories(date,id){
 return data.budgets.filter(a=>a.month===date.slice(0,7)&&(!a.archived||a.id===id)).map(a=>[a.id,a.name])
}
function entryForm(e={},sim=false){
 editId=e.id||'';billId=e.bill||'';reviewId=e.review||''
 let date=e.date||(month>=current()?data.today:end(month)),cats=categories(date,e.category)
 if((reviewId||billId)&&!e.category)cats.unshift(['','Choose category'])
 let time=new Date(Date.now()+19800000).toISOString().slice(11,16)
 dialog(sim?'What if I spend…':editId?'Edit transaction':'Add transaction',
 (sim?'':select('Type','kind',['Expense','Income'],e.kind))+money('Amount','amount',e.amount||undefined)+
 '<div id="category">'+select('Category','category',cats,e.category||query.get('category'))+'</div>'+(sim?'':'<div id="source">'+field('Income category','source',e.source||'Salary')+'</div>')+'<div id="impact" role="status"></div>'+
 (sim?'':field('Merchant or recipient','merchant',e.merchant,'text','maxlength="80"')+pair(field('Date','date',date,'date','required max="'+data.today+'"'),field('Time','time',e.time||time,'time'))+
 select('Payment method','method',methods,e.method)+field('Notes','note',e.note,'text','maxlength="160"')+field('Tags','tags',e.tags,'text','maxlength="100"')+
 (!editId&&!billId?select('Repeat expense','frequency',[['','Never'],...freq]):'')+check('Allow a matching transaction','allow')),sim?'simulate':'entry',sim?'Done':'Save transaction')
 modal.querySelector('[name=amount]').focus()
 impact()
}
function payload(p){
 return {...p,id:editId,amount:cents(p.amount),bill:billId,review:reviewId}
}
async function impact(){
 let seq=++previewSeq,el=$('#impact')
 if(!el)return
 const p=Object.fromEntries(new FormData(modal.querySelector('form')))
 $('#category').hidden=p.kind==='Income'
 if($('#source')){$('#source').hidden=p.kind!=='Income';$('#source input').disabled=p.kind!=='Income'}
 el.textContent=''
 if(p.kind==='Income')return
 if(!p.category){el.textContent='Choose an active budget for this month first.';return}
 if(!p.amount)return
 try{
 const result=await api('preview',{...payload(p),allow:true,frequency:'',date:p.date||(month===current()?data.today:end(month)),kind:'Expense'})
 if(seq!==previewSeq)return
 let a=result.budgets.find(x=>x.id===p.category),s=result.months[a.month]
 el.textContent=status(a.status)+' · '+fmt(a.remaining_paise)+' left in '+a.name+' · '+fmt(s.remaining_paise)+' overall · '+fmt(s.daily_paise)+'/day · '+fmt(s.gap)+' savings gap · '+fmt(s.balance)+' estimated balance'
 }catch(err){if(seq===previewSeq)el.textContent=err.message}
}
function txList(list){
 return list.map(e=>'<div class="row">'+tag(cat(e.category))+'<button class="desc" data-act="detail" data-id="'+e.id+'"><strong>'+esc(e.merchant||e.note||nameOf(e))+'</strong><small>'+esc(nameOf(e))+' · '+e.method+' · '+titleDate(e.date)+'</small></button><b class="'+(paid(e)?'':'safe')+'">'+(paid(e)?'−':'+')+fmt(e.amount)+'</b>'+btn('Edit transaction','edit',e.id,'icon','pencil')+btn('Delete transaction','remove',e.id,'icon','trash-2')+'</div>').join('')||blank('No transactions in this period.')
}
function health(a,full){
 return '<article id="item'+a.id+'"><div class="row">'+tag(a)+'<div class="desc"><a href="/transactions?month='+a.month+'&category='+a.id+'">'+esc(a.name)+'</a><small>'+fmt(a.spent_paise)+' of '+fmt(a.limit)+'</small></div><div class="right"><b>'+fmt(a.remaining_paise)+' left</b><small class="'+a.status+'">'+status(a.status)+' · '+(a.over_paise&&a.usage_bp===10000?'&gt;100%':pct(a.usage_bp))+'</small></div></div>'+bar(a.usage_bp/100,a.color,a.elapsed_bp,a.threshold)+
 (full?'<div class="between"><small>Warn at '+a.threshold+'%'+(a.days_left?' · '+fmt(a.daily_paise)+'/day · '+a.pace+' pace · '+a.days_left+' days left':' · Closed month')+'</small><div class="inline">'+btn('Edit','budget',a.id,'link')+btn(a.archived?'Restore':'Archive','budgets',a.id,'link')+(!a.archived?btn('Add expense','catAdd',a.id,'icon','plus'):'')+'</div></div>':'')+'</article>'
}
function budgets(){
 const list=selected()
 return '<div class="between"><h2>'+fmt(list.reduce((s,a)=>s+a.limit,0))+' allocated · '+pct(data.months[month]?.usage_bp||0)+' of overall limit spent</h2><div class="inline">'+btn('Copy last month','copy','','secondary','copy')+btn('Reallocate','transfer','','secondary','arrow-right-left')+btn('New category','budget','','primary','plus')+'</div></div><div class="pair grid">'+list.map(a=>'<section class="card">'+(a.archived?'<small>Archived</small>':'')+health(a,true)+'</section>').join('')+'</div>'+(list.length?'':blank('Add your first budget to start recording expenses.'))
}
function bounds(){
 return [range.start||month+'-01',range.end||end(month)]
}
function filtered(){
 const [from,to]=bounds()
 return data.entries.filter(e=>e.date>=from&&e.date<=to&&(!filter.group||nameOf(e)===filter.group)&&(!filter.kind||filter.kind===e.kind)&&(!filter.category||filter.category===e.category)&&(!filter.method||filter.method===e.method)&&[e.note,e.merchant,e.tags,nameOf(e)].join(' ').toLowerCase().includes((filter.q||'').toLowerCase())).sort(filter.sort==='Highest'?(a,b)=>b.amount-a.amount:filter.sort==='Oldest'?(a,b)=>recent(b,a):recent)
}
function dates(){
 let [start,finish]=bounds()
 return field('From','start',start,'date')+field('Through','end',finish,'date')
}
function transactions(){
 let list=filtered()
 return card('Find transactions','<form class="filters" data-op="filter">'+field('Search','q',filter.q,'search','')+dates()+select('Category','category',[['','All'],...data.budgets.map(a=>[a.id,a.name+' · '+a.month])],filter.category)+select('Type','kind',[['','Both'],'Expense','Income'],filter.kind)+select('Method','method',[['','All'],...methods],filter.method)+select('Order','sort',['Latest','Oldest','Highest'],filter.sort)+submit('Apply')+'</form>','<div class="inline">'+btn('Import CSV','import','','link','upload')+btn('Export CSV','export','','link','download')+'</div>')+queueView()+card(list.length+' matching entries',txList(list.slice(offset,offset+10))+'<div class="between">'+(offset?btn('Previous','prev'):'')+(offset+10<list.length?btn('Next','next'):'')+'</div>',link('transactions','Clear filters'))
}
function queueView(){
 return data.queue.length?card('UPI review',data.queue.map(q=>'<div class="row"><div class="desc">'+esc(q.merchant||'Unknown merchant')+' · '+fmt(q.amount)+'<small>'+esc(q.suggestion||'Choose a category')+'</small></div>'+btn('Review','review',q.id,'secondary')+btn('Dismiss','dismiss',q.id)+'</div>').join('')):''
}
async function update(op,p={}){
 const next=await api(op,p)
 const focusName=document.activeElement?.dataset?.act
 modal.close()
 if(op==='setup'||op==='sample'){location.assign('/dashboard');return}
 data=next
 if(op==='entry'){month=p.date.slice(0,7);offset=0;activeDay=p.date}
 if(op==='remove')offset=Math.max(0,Math.min(offset,Math.floor((filtered().length-1)/10)*10))
 render()
 const a=cat(p.category)
 toast(a?status(a.status)+' · '+fmt(a.remaining_paise)+' left in '+a.name:op==='move'&&data.goals.find(g=>g.id===editId)?.complete?'Goal completed!':'Changes saved')
 motion($(op==='theme'?'.workspace':op==='entry'?'.row':'.card'))
 motion($('.ribbon h1'),{translateY:[5,0],opacity:[.55,1]})
 motion($('#toast'),{opacity:[.5,1]})
 if(op==='move')motion($('#item'+editId),{scale:[.98,1]})
 if(op==='remove')motion($('.row'),{translateY:[6,0]})
 if(op==='entry'||op==='remove')$('[data-act=add]')?.focus({preventScroll:true})
 else if(focusName)document.querySelector('[data-act="'+focusName+'"]')?.focus({preventScroll:true})
 document.querySelectorAll('.bar>div').forEach(el=>motion(el,{scaleX:[.8,1]}))
}
async function saveForm(op,p,formEl){
 if(op==='search'){location.assign('/transactions?q='+encodeURIComponent(p.search));return}
 if(op==='delete'&&!confirm('Permanently delete your account and its ledger?'))return
 if(op==='simulate'){modal.close();return}
 if(op==='filter'){
  if(p.start<'2000-01-01'||p.end>'2100-12-31'||p.start>p.end)throw Error('Check date order.')
  range={start:p.start,end:p.end};filter=p;offset=0;content();return
 }
 if(op==='entry'){
 if(p.kind==='Expense'&&!p.category)throw Error('Choose a budget before saving this expense.')
 return update(op,payload(p))
}
 if(op==='setup'){
 p.allocations=[]
 ;['Food','Housing','Groceries','Transport','Shopping','Leisure'].forEach((name,i)=>{
 let limit=cents(p['allocation'+i])
 if(limit)p.allocations.push({name,limit,month:current(),icon:['utensils','house','shopping-cart','car','shopping-bag','popcorn'][i],color:colors[i]})
 })
 }
 if(op==='budget'){p.threshold=Number(p.threshold);p.month=month;p.id=editId}
 if(op==='move')p.id=editId
 if(op==='automatic')p.auto=!!p.auto
 if(op==='preferences')p.mute=new FormData(formEl).getAll('mute')
 if(op==='csv')return update('csv',{rows:parseCSV(await p.file.text())})
 for(let k of ['income','limit','target','amount','saved'])if(k in p)p[k]=cents(p[k])
 await update(op,p)
}
async function openSpotlight(tool){
 dialog('Budget tools','<div class="tool-panel">Opening tools…</div>')
 const panel=modal.querySelector('.tool-panel')
 modal.scrollTop=0
 try{
  const [tools,response]=await Promise.all([
   import('./spotlight.js'),fetch('/static/spotlight.html',{signal:AbortSignal.timeout(10000)})
  ])
  if(!response.ok)throw Error()
  const template=new DOMParser().parseFromString(await response.text(),'text/html')
  if(!modal.open||!panel.isConnected)return
  const style=template.querySelector('link[rel=stylesheet]')
  const content=template.getElementById('tools')
  const shadow=panel.attachShadow({mode:'open'})
  panel.classList.toggle('dark',data.theme==='dark')
  const loading=document.createElement('span')
  loading.textContent='Opening tools…'
  await new Promise((resolve,reject)=>{
   style.onload=resolve
   style.onerror=reject
   shadow.append(loading,style)
  })
  if(!modal.open||!panel.isConnected)return
  loading.replaceWith(content)
  const dispose=tools.mountTools(shadow,data,tool,month)
  modal.scrollTop=0
  modal.addEventListener('close',()=>{dispose();panel.remove()},{once:true})
 }catch{
  panel.replaceWith(Object.assign(document.createElement('p'),{textContent:'Could not open tools. Check your connection and try again.'}))
 }
}
async function action(act,id,b){
 const e=data.entries.find(x=>x.id===id)
 switch(act){
 case 'spotlight':await openSpotlight(id);break
 case 'menu':document.body.classList.toggle('collapsed');motion($('aside'),{translateX:[-10,0]});if(innerWidth<=960&&document.body.classList.contains('collapsed'))$('nav a').focus();break
 case 'logout':await api('logout',{});location.assign('/login');break
 case 'theme':await update('theme',{theme:data.theme==='light'?'dark':'light'});break
 case 'profile':dialog(data.name,link('profile','My profile')+'<hr>'+link('settings','Settings')+btn('Sign out','logout'));break
 case 'add':entryForm();break
 case 'catAdd':entryForm({category:id});break
 case 'edit':entryForm(e);break
 case 'sim':entryForm({},true);break
 case 'budget':budgetForm(cat(id));break
 case 'detail':dialog(e.merchant||nameOf(e),'<h1>'+fmt(e.amount)+'</h1><p>'+esc([e.date,e.time,e.method,nameOf(e),e.note,e.tags].filter(Boolean).join(' · '))+'</p>'+btn('Edit','edit',id));break
 case 'remove':case 'dismiss':if(confirm('Remove this record?'))await update(act,{id});break
 case 'budgets':case 'goals':case 'bills':await update('archive',{collection:act,id});break
 case 'copy':await update('copy',{month});break
 case 'transfer':{
 const items=categories(month)
 dialog('Move available budget',select('From','id',items)+select('To','to',items)+money('Amount','amount'),'transfer');break}
 case 'prev':offset-=10;content();break
 case 'next':offset+=10;content();break
 case 'sample':if(confirm('Load the April sample? This replaces only a sample or unused ledger.'))await update('sample');break
 case 'import':dialog('Import CSV','<p>Use the exported headers. Amounts are rupees. Create matching categories first. Duplicate rows cancel the import.</p>'+field('CSV file','file','','file','accept=".csv" required'),'csv','Import');break
 case 'export':exportCSV();break
 case 'review':{
 const q=data.queue.find(x=>x.id===id)
 entryForm({merchant:q.merchant,time:q.time,date:q.date||data.today,amount:q.amount,review:id,category:data.budgets.find(a=>a.name===q.suggestion&&a.month===(q.date||data.today).slice(0,7))?.id});break}
 default:await extraAction(act,id)
 }
}
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&!modal.open&&innerWidth<=960){document.body.classList.remove('collapsed');$('[data-act=menu]')?.focus()}
})
document.addEventListener('input',e=>{
 if(e.target.closest('dialog')&&$('#impact')){
  if(e.target.name==='date')$('#category').innerHTML=select('Category','category',categories(e.target.value))
  impact()
 }
})
document.addEventListener('change',e=>{
 if(e.target.id==='month'&&e.target.validity.valid&&e.target.value){month=e.target.value;offset=0;range={};filter={};activeDay='';content()}
})
const headers=['date','time','kind','merchant','category','amount','method','note','tags']
function exportCSV(){
 const quote=v=>'"'+String(v).replace(/^([=+@\-])/,"'$1").replaceAll('"','""')+'"'
 const rows=filtered().map(e=>headers.map(k=>quote(k==='category'?nameOf(e):k==='amount'?digits(e.amount):e[k])).join(','))
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([[headers.join(','),...rows].join('\r\n')],{type:'text/csv'}));a.download='ledger.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
function parseCSV(s){
 const lines=s.trim().split(/\r?\n/)
 if(lines.shift()!==headers.join(','))throw Error('Expected '+headers.join(','))
 return lines.map(line=>{
 const values=line.split(/,(?=(?:[^"]*"[^"]*")*[^"]*$)/).map(v=>v.replace(/^"|"$/g,'').replaceAll('""','"'))
 if(values.length!==headers.length)throw Error('Check the CSV column count.')
 let row=Object.fromEntries(headers.map((k,i)=>[k,values[i]]));row.amount=cents(row.amount);return row
 })
}
filter={category:query.get('category'),q:query.get('q'),group:query.get('group')}
if(filter.q&&!query.get('start'))range={start:'2000-01-01',end:'2099-12-31'}
if(/^20[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(query.get('start'))&&/^20[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(query.get('end')))range={start:query.get('start'),end:query.get('end')}
activeDay=/^20[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(query.get('day'))?query.get('day'):''
const views={budgets,transactions}
document.addEventListener('change',e=>{
 if(e.target.name==='window'){filter.window=e.target.value;content()}
})
function focusLinkedRecord(){
 if(query.get('id')||query.get('review')){
 if(query.get('review')&&data?.queue.some(x=>x.id===query.get('review')))return action('review',query.get('review'))
 const id=query.get('id')
 if(page==='transactions'&&data?.entries.some(x=>x.id===id))action('detail',id)
 else document.getElementById('item'+id)?.scrollIntoView()
 }
}
function goals(){
 return '<div class="between"><h2>'+fmt(data.goals.filter(g=>!g.archived).reduce((s,g)=>s+g.saved,0))+' saved toward active goals</h2>'+btn('New goal','goal','','primary','plus')+'</div><div class="pair">'+data.goals.map(g=>card(g.name,
 '<article id="item'+g.id+'"><div class="between"><h1>'+fmt(g.saved)+'</h1><span>of '+fmt(g.target)+'</span></div>'+bar(g.saved*100/g.target,g.color)+
 '<p>'+(g.archived?'Archived':g.complete?'Completed':fmt(g.required)+' per month to reach '+titleDate(g.date,{month:'long',year:'numeric',day:'numeric'}))+'</p><small>'+(g.eta?'Estimated completion '+g.eta:g.complete?'Target reached':'Estimate available after a contribution')+'</small>'+
 '<div class="between">'+(!g.archived?btn('Contribution or withdrawal','move',g.id,'secondary'):'')+btn(g.archived?'Restore':'Archive','goals',g.id,'link')+'</div>'+
 (g.moves.length?'<details><summary>Activity</summary>'+g.moves.map(m=>'<p>'+m.date+' · '+fmt(m.amount)+'</p>').join('')+'</details>':'')+'</article>',tag(g))).join('')+'</div>'+(!data.goals.length?blank('Set a target and record transfers without changing your expenses.'):'')
}
function recurring(){
 return card('Payment schedules',data.bills.map(b=>{
 const upcoming=data.due.find(d=>d.id===b.id&&d.date>=data.today&&!d.paid)
 return '<div class="row">'+tag({icon:'repeat',color:colors[0]})+'<div class="desc"><b>'+esc(b.name)+'</b><small>'+esc(b.category)+' · '+b.frequency+' · '+(b.archived?'Paused':upcoming?'Next '+upcoming.date:'From '+b.date)+'</small></div><b>'+fmt(b.amount)+'</b>'+btn(b.archived?'Resume':'Pause','bills',b.id,'secondary')+'</div>'
 }).join('')+blank('Schedules are reminders. Post a payment once it has been made.'),btn('New schedule','bill','','primary','plus'))+
 card('Due and upcoming',data.due.filter(d=>!d.paid&&d.date>=month+'-01').sort((a,b)=>a.date.localeCompare(b.date)).slice(0,16).map(billRow).join('')||blank('No scheduled payments.'),link('calendar','Calendar'))+
 (data.patterns.length?card('Possible repeats',esc(data.patterns.join(', '))+' · Three matching purchases in distinct months.'):'')
}
function billRow(d){
 return '<div class="row">'+ic('calendar-days')+'<div class="desc">'+esc(d.name)+'<small>'+d.date+' · '+(d.paid?'Completed':d.date<data.today?'Past due':'Scheduled')+'</small></div><b>'+fmt(d.amount)+'</b>'+(!d.paid&&d.date<=data.today?btn('Post','post',d.id+'_'+d.date,'secondary'):'')+'</div>'
}
function heat(start,finish,ex){
 const sums=new Map(by(ex,x=>x.date)),max=Math.max(1,...sums.values())
 return '<div class="heat">'+daysIn(start,finish).map(d=>'<button title="'+d+' · '+fmt(sums.get(d)||0)+'" aria-label="'+d+' '+fmt(sums.get(d)||0)+'" data-act="day" data-id="'+d+'" style="--level:'+Math.ceil((sums.get(d)||0)*90/max)+'%"></button>').join('')+'</div><small>Light to dark · ₹0 to '+fmt(max===1&&!ex.length?0:max)+'</small>'
}
function calendarView(){
 let day=activeDay|| (month===current()?data.today:month+'-01')
 const days=daysIn(month+'-01',end(month)),list=rows(),amount=d=>sum(list.filter(e=>e.date===d&&paid(e)))
 const max=Math.max(1,...days.map(amount))
 return '<div class="calendarLayout">'+card(titleDate(month+'-01',{month:'long',year:'numeric'}),'<div class="calendar">'+['Mon','Tue','Wed','Thu','Fri','Sat','Sun'].map(s=>'<small>'+s+'</small>').join('')+'<span></span>'.repeat((new Date(month+'-01T00:00Z').getUTCDay()+6)%7)+days.map(d=>{
 let bills=data.due.filter(x=>x.date===d&&!x.paid),n=amount(d),count=list.filter(x=>x.date===d).length
 return '<button aria-label="'+d+' '+fmt(n)+' · '+bills.length+' scheduled · '+count+' transactions" aria-pressed="'+(d===day)+'" data-act="choose" data-id="'+d+'" style="--level:'+Math.ceil(n*28/max)+'%">'+Number(d.slice(-2))+(bills.length?ic('clock'):'')+'<small>'+(n?fmt(n):'')+'</small>'+(count?'<i></i>':'')+'</button>'
 }).join('')+'</div><p>Dot · recorded activity &nbsp; Clock · upcoming or unpaid</p>')+card(titleDate(day)+' · '+fmt(amount(day)),data.due.filter(d=>d.date===day).map(billRow).join('')+txList(list.filter(x=>x.date===day)))+'</div>'
}
const types=['Budget','Goal','Bill','Review','Unusual']
function notifications(){
 return card('Notification centre',data.alerts.map(a=>'<div class="row">'+ic(a.read?'mail-open':'mail')+'<a class="desc" href="/'+esc(a.route)+'">'+esc(a.text)+'<small>'+a.kind+' · '+(a.read?'Read':'Unread')+'</small></a>'+(!a.read?btn('Mark read','read',a.id,'secondary'):'')+'</div>').join('')||blank('You’re all caught up.'),link('settings','Preferences'))
}
function options(){
 return '<div class="pair"><div class="stack">'+card('Monthly plan',settings())+card('Mute alerts',form('preferences',types.map(t=>'<label class="check"><input name="mute" value="'+t+'" type="checkbox" '+(data.mute.includes(t)?'checked':'')+'>'+t+'</label>').join(''),'Update alerts'))+'</div><div class="stack">'+
 card('UPI review rules',form('rule',field('Merchant name or keyword','keyword')+field('Assign category · leave blank to remove','category','','text',''),'Save rule')+Object.entries(data.rules).map(([k,v])=>'<p>'+esc(k)+' → '+esc(v)+'</p>').join(''))+
 card('Device pairing','<p>Optional ingestion API only. A separate client must obtain your permission to read Android notifications. No bank connection is active.</p>'+form(data.paired?'unpair':'pair',field('Current password','current','','password'),data.paired?'Revoke token':'Generate device token')+form('automatic',check('Automatically post complete payments with a unique match','auto',data.auto),'Save import preference'))+
 (data.sample?card('Sample data',btn('Reset sample','sample','','secondary')):'')+'</div></div>'
}
function profile(){
 return '<div class="pair">'+card(data.name,'<p>'+esc(data.email)+'</p><p>Monthly income plan · '+fmt(data.income)+'</p>'+link('settings','Edit name and preferences')+btn('Sign out','logout','','secondary','log-out'))+
 card('Password and recovery',form('password',field('Current password','current','','password')+field('New password','password','','password','required minlength="10"'),'Update password'))+
 card('Delete account',form('delete',field('Current password','current','','password')+field('Type DELETE to permanently remove all records','confirm'),'Delete permanently'))+'</div>'
}
Object.assign(views,{goals,recurring,calendar:calendarView,settings:options,profile,notifications})
async function extraAction(act,id){
 switch(act){
 case 'segment':drill(id);break
 case 'day':dayLink(id);break
 case 'period':period(id);break
 case 'choose':activeDay=id;content();motion($('.calendarLayout .card:last-child'));document.querySelector('[aria-pressed=true]')?.focus();break
 case 'read':await update('read',{ids:[id]});break
 case 'goal':dialog('New goal',field('Goal name','name')+money('Target','target')+field('Target date','date','','date')+money('Already saved','saved',0)+appearance({icon:'target'}),'goal');break
 case 'move':editId=id;dialog('Savings transfer',money('Amount','amount')+check('Withdraw instead of contributing','withdraw'),'move');break
 case 'bill':dialog('Schedule expense',field('Name','name','','text','required placeholder="Rent, EMI, electricity…"')+field('Category','category')+money('Amount','amount')+field('First due date','date',data.today,'date')+select('Frequency','frequency',freq,'Monthly'),'bill');break
 case 'post':{
 let [bid,date]=id.split('_'),rule=data.bills.find(x=>x.id===bid)
 entryForm({date,bill:bid,merchant:rule.name,amount:rule.amount,category:data.budgets.find(a=>a.month===date.slice(0,7)&&a.name===rule.category)?.id});break}
 }
}
