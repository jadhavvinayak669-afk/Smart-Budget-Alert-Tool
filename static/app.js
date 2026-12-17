"use strict";
const $=s=>document.querySelector(s),root=$('#root'),modal=$('dialog')
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const ic=k=>'<i data-lucide="'+esc(k)+'"></i>'
const logo='<a class="logo" href="/dashboard"><span>'+ic('layers')+'</span>BudgetLedger</a>'
const waves='<svg class="waves" viewBox="0 0 600 225" preserveAspectRatio="none">'+Array.from({length:29},(_,i)=>'<path d="M0 '+(210+i*2)+' C210 '+(235-i*10)+' 255 '+(320+i*2)+' 410 '+(135-i*4)+' S580 '+(135+i*4)+' 650 '+(10+i*5)+'"/>').join('')+'</svg>'
const btn=(txt,act,id='',cls='',icon='')=>'<button type="button" class="'+cls+'" data-act="'+act+'" data-id="'+esc(id)+'" aria-label="'+esc(txt)+'">'+(icon?ic(icon):'')+(cls.includes('icon')?'':esc(txt))+'</button>'
const field=(label,name,val='',type='text',attrs='required')=>'<label>'+esc(label)+'<input name="'+name+'" type="'+type+'" value="'+esc(val)+'" '+attrs+'></label>'
const check=(t,n,v=false)=>'<label class="check"><input type="checkbox" name="'+n+'" '+(v?'checked':'')+'>'+esc(t)+'</label>'
const select=(t,n,items,v)=>'<label>'+esc(t)+'<select name="'+n+'">'+items.map(x=>{let [a,b]=Array.isArray(x)?x:[x,x];return '<option value="'+esc(a)+'" '+(a===v?'selected':'')+'>'+esc(b)+'</option>'}).join('')+'</select></label>'
const submit=t=>'<p role="alert"></p><button class="primary">'+esc(t)+'</button>'
let page=location.pathname.slice(1),data,month,query=new URLSearchParams(location.search),timer,busy=false
function toast(t){$('#toast').textContent=t;clearTimeout(timer);timer=setTimeout(()=>$('#toast').textContent='',4000)}
function icons(){window.lucide?.createIcons()}
function motion(el,props={opacity:[.55,1]}){
 if(!el||!window.anime?.animate||matchMedia('(prefers-reduced-motion: reduce)').matches)return
 try{anime.utils.remove(el);anime.animate(el,{...props,duration:165,ease:'outQuad'})}catch{}
}
async function api(path,p){
 const res=await fetch('/api/'+path,{signal:AbortSignal.timeout(12000),method:p?'POST':'GET',headers:{'Content-Type':'application/json','X-Ledger':'1'},body:p?JSON.stringify({...p,version:data?.version}):undefined})
 if(res.status===401&&!['login','register'].includes(page))location.replace('/login')
 const obj=await res.json()
 if(!res.ok)throw Error(obj.error||'Check the submitted fields.')
 return obj
}
function dialog(title,html,op='',save='Save'){
 modal.innerHTML='<div class="between"><h2 id="title">'+esc(title)+'</h2>'+btn('Close','close','','icon','x')+'</div>'+(op?'<form data-op="'+op+'">'+html+submit(save)+'</form>':html)
 icons();if(!modal.open)modal.showModal()
 modal.querySelector('input:not([type=hidden]),select')?.focus()
 motion(modal,{translateX:[24,0]})
}
function auth(op){
 document.title=({login:'Sign in',register:'Create account',recover:'Recovery'})[op]+' · BudgetLedger'
 const reg=op==='register',rec=op==='recover'
 root.innerHTML='<main class="auth"><section>'+logo+'<div><h1>See where your<br>money goes.</h1><p>Track daily spending, plan your month and save for what’s next.</p><div class="art">'+waves+'<div class="coin">₹</div></div></div><p>'+ic('shield-check')+' Your ledger stays on this device.</p></section><div><form data-op="'+op+'"><h1>'+(reg?'Create your account':rec?'Recover access':'Welcome back')+'</h1><p>'+(reg?'Start your private ledger.':rec?'Use the recovery code saved during registration.':'Sign in to BudgetLedger.')+'</p>'+field('Email','email','','email')+(rec?field('Recovery code','code'):'')+field(rec?'New password':'Password','password','','password','required minlength="10" maxlength="256" placeholder="At least 10 characters"')+(!reg&&!rec?'<div class="between">'+check('Remember me','remember')+btn('Forgot password?','recover','','link')+'</div>':'')+submit(reg?'Create account':rec?'Reset password':'Sign in')+'<p>'+(reg||rec?'<a href="/login">Back to sign in</a>':'New here? <a href="/register">Create an account</a>')+'</p></form></div></main>'
 icons()
}
document.addEventListener('submit',async e=>{
 e.preventDefault()
 if(busy)return
 const form=e.target,op=form.dataset.op,p=Object.fromEntries(new FormData(form))
 const button=form.querySelector('.primary:last-child')
 busy=true;if(button)button.disabled=true
 try{
  if(['login','recover','register','password','pair','unpair','delete'].includes(op)){
   p.remember=!!p.remember
   let r=await api(op,p)
   if(r.code)dialog(op==='pair'?'Device token':'Save your recovery code','<p>Store this privately. It will only appear once.</p><code>'+esc(r.code)+'</code><a class="primary" href="/">I’ve saved it</a>')
   else location.assign('/')
  }else await saveForm(op,p,form)
 }catch(err){const box=form.querySelector('[role=alert]');if(box)box.textContent=err.message;else toast(err.message)}
 finally{busy=false;if(button)button.disabled=false}
})
document.addEventListener('click',async e=>{
 const b=e.target.closest('[data-act]');if(!b||busy)return
 const {act,id}=b.dataset
 try{
 if(act==='close'){modal.close();if(modal.querySelector('code'))location.assign('/')}
 else if(act==='recover')auth('recover')
 else await action(act,id,b)
 }catch(err){toast(err.message)}
})
async function init(){
 if(['login','register'].includes(page))return auth(page)
 try{
  data=await api('state')
  month=query.get('month')||query.get('day')?.slice(0,7)||data.today.slice(0,7)
  if(!/^20\d{2}-(0[1-9]|1[012])$/.test(month))month=data.today.slice(0,7)
  render()
  if(query.has('id')||query.has('review'))focusLinkedRecord()
 }catch(e){root.innerHTML='<p class="card">Could not open ledger. '+esc(e.message)+' <a href="">Retry</a></p>'}
}
modal.addEventListener('cancel',e=>{if(busy||modal.querySelector('code'))e.preventDefault()})
window.addEventListener('pageshow',e=>{if(e.persisted)location.reload()})
document.addEventListener('DOMContentLoaded',init)
