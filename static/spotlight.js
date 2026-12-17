'use strict'
export function mountTools(root, snapshot, initialTool, selectedMonth) {
const el = id => root.getElementById(id)
const sum = rows => rows.reduce((total, row) => total + row.amount, 0)
const money = value => (value < 0 ? '−' : '') + '₹' +
  (Math.abs(value) / 100).toLocaleString('en-IN', {minimumFractionDigits: value % 100 ? 2 : 0})
const text = (id, value) => { el(id).textContent = value }
const width = value => Math.max(0, Math.min(100, value)) + '%'
let ledger, today, month, days, expenses, categories, cumulative, daily, peak, bills, cash, budget, timer

function dateLabel(day) {
  return new Date(month + '-' + String(day).padStart(2, '0') + 'T12:00:00')
    .toLocaleDateString('en-IN', {day:'numeric',month:'short'})
}

function prepare(data, period = data.today.slice(0,7)) {
  ledger = data
  if (!snapshot) document.documentElement.classList.toggle('dark', data.theme === 'dark')
  month = period
  days = new Date(Date.UTC(+month.slice(0,4), +month.slice(5), 0)).getUTCDate()
  today = month === data.today.slice(0,7) ? Number(data.today.slice(-2)) : days
  const entries = data.entries.filter(e => e.date.startsWith(month) && e.date <= data.today)
  expenses = entries.filter(e => e.kind === 'Expense')
  categories = data.budgets.filter(b => b.month === month)
  daily = Array(today+1).fill(0)
  for (const e of expenses) daily[+e.date.slice(-2)] += e.amount
  cumulative = [0]
  peak = 1
  for (let i=1; i<=today; i++) {
    cumulative.push(cumulative[i-1]+daily[i])
    if (daily[i] > daily[peak]) peak = i
  }
  bills = data.due.filter(b => !b.paid && b.date.startsWith(month))
  cash = sum(entries.filter(e => e.kind === 'Income')) - cumulative[today]
  budget = data.limit - cumulative[today]
  text('source', (data.sample ? 'Sample ledger' : 'Your ledger') + ' · ' + dateLabel(today) + ' ' + month.slice(0,4))
  text('start', dateLabel(1))
  text('finish', dateLabel(today))
  text('peak', daily[peak] ? 'Biggest day · ' + dateLabel(peak) + ' · ' + money(daily[peak]) : 'No spending recorded')
  el('peak').disabled = !daily[peak]
  el('day').max = today
  el('play').disabled = el('day').disabled = today === 1
  text('budget', money(budget))
  text('cash', money(cash))
  text('bills', money(sum(bills)))
  text('billNames', bills.slice(0,4).map(b => b.name + ' · ' + dateLabel(+b.date.slice(-2))).join(' / ') +
    (bills.length > 4 ? ' + ' + (bills.length-4) + ' more' : ''))
  text('target', money(data.target))
  renderDay(today)
  calculate()
}

function chart(day) {
  const max = Math.max(1, cumulative[today], ledger.limit*today/days)
  const x = i => 6 + 308*i/today
  const y = amount => 104 - 96*amount/max
  const points = cumulative.slice(0,day+1).map((v,i) => x(i)+','+y(v)).join(' ')
  // Only calculated numbers enter the SVG. Merchant and category names use textContent.
  el('chart').innerHTML =
    '<path d="M6 8H314 M6 56H314 M6 104H314" stroke="#ffffff35"/>' +
    '<path d="M6 104L314 '+ y(ledger.limit*today/days) +'" stroke="white" stroke-dasharray="4 4"/>' +
    '<polygon points="'+points+' '+x(day)+',104" fill="#92ffe11f"/>' +
    '<polyline points="'+points+'" fill="none" stroke="#92ffe1" stroke-width="3" stroke-linejoin="round"/>' +
    '<circle cx="'+x(day)+'" cy="'+y(cumulative[day])+'" r="4" fill="white" stroke="#5436b5"/>'
}

function item(parent, name, value) {
  const row = document.createElement('div')
  row.className = 'item'
  const line = document.createElement('div')
  line.className = 'line'
  const label = document.createElement('span')
  const total = document.createElement('b')
  label.textContent = name
  total.textContent = value
  line.append(label,total)
  row.append(line)
  el(parent).append(row)
  return row
}

function renderDay(day) {
  el('day').value = day
  el('day').setAttribute('aria-valuetext', dateLabel(day) + ', ' + money(cumulative[day]) + ' spent')
  text('asof','Spent through ' + dateLabel(day))
  text('spent',money(cumulative[day]))
  text('usage',cumulative[day] > ledger.limit ? 'Over budget' : Math.floor(100*cumulative[day]/ledger.limit) + '% of limit')
  const difference = cumulative[day] - Math.floor(ledger.limit*day/days)
  text('pace',difference ? money(Math.abs(difference)) + (difference>0?' above':' below') + ' even pace' : 'On pace')
  chart(day)
  text('activity',dateLabel(day) + ' purchases')
  text('subtotal',money(daily[day]))
  text('purchases',daily[day] ? '' : 'No expenses recorded.')
  const totals = new Map()
  for (const e of expenses) {
    const d = +e.date.slice(-2)
    if (d > day) continue
    totals.set(e.category, (totals.get(e.category) || 0) + e.amount)
    if (d === day) item('purchases',e.merchant || 'Expense',money(e.amount))
  }
  text('categories',categories.length ? '' : 'No category budgets this month.')
  for (const b of categories) {
    const spent = totals.get(b.id) || 0
    const over = spent > b.limit
    const near = spent*100 >= b.threshold*b.limit
    const row = item('categories',b.name + (b.archived ? ' (archived)' : ''),
      over ? 'Over by '+money(spent-b.limit) : near ? 'Near limit' : 'Safe')
    if (over || near) row.classList.add(over ? 'over' : 'near')
    const track = document.createElement('div')
    track.className = 'meter'
    const fill = document.createElement('div')
    fill.style.width = width(100*spent/b.limit)
    track.append(fill)
    row.append(track,money(spent)+' of '+money(b.limit))
  }
}

function calculate() {
  const raw = el('cost').value.trim()
  const valid = /^\d{1,7}(\.\d{1,2})?$/.test(raw) && Number(raw)<=1000000
  const cost = valid ? Math.round(Number(raw)*100) : null
  text('error', valid ? '' : 'Enter ₹0 to ₹10,00,000 without commas, up to two decimal places.')
  el('cost').setAttribute('aria-invalid',String(!valid))
  for (const button of root.querySelectorAll('[data-cost]'))
    button.setAttribute('aria-pressed',String(cost === Number(button.dataset.cost)*100))
  el('result').parentElement.hidden = !valid
  const minimum = Number(el('minimum').value)*100
  text('minimumLabel', money(minimum))
  el('minimum').setAttribute('aria-valuetext',money(minimum)+' per day')
  text('plan','')
  if (!valid) return
  const balance = cash - (el('protect').checked ? ledger.target : 0)
  const available = Math.min(balance,budget) - (el('reserve').checked ? sum(bills) : 0)
  const left = available - cost
  const count = days-today+1
  const allowance = Math.floor(Math.max(left,0)/count)
  const original = Math.floor(Math.max(available,0)/count)
  el('result').parentElement.classList.toggle('alert',left<0)
  text('resultLabel',left<0 ? 'Shortfall at month end' : 'Daily allowance · '+count+' days left')
  text('result',money(left<0 ? -left : allowance))
  text('impact',left<0 ? 'No daily allowance left.' : money(left)+' left' + (cost ? ' · '+money(original-allowance)+' less per day' : ' for the rest of the month'))
  el('remaining').style.width = width(available>0 ? 100*left/available : 0)
  text('explanation',available<0 ? 'Already short by '+money(-available)+' before this cost.' :
    left<0 ? 'Reduce the extra cost to '+money(available)+' to break even.' :
    (balance<budget ? 'Available cash' : 'Your monthly budget') + ' sets the limit.' + (cost ? ' Before this cost: '+money(original)+'/day.' : ''))
  const cap = available - minimum*count
  text('plan',cap < 0 ? 'Even with no extra purchase, this daily goal needs another '+money(-cap)+'.' :
    'You can spend up to '+money(cap)+' now and keep '+money(minimum)+' for each of the next '+count+' days, including today.'+
    (cost > cap ? ' Defer '+money(cost-cap)+' of this cost to stay on track.' : ''))
}

function stop() {
  clearInterval(timer)
  timer = null
  text('play','▶ Play')
}

function switchTool(tool) {
  stop()
  const rescue = snapshot ? tool === 'rescue' : location.hash === '#rescue'
  if (snapshot) {
    const currentMonth = snapshot.today.slice(0,7)
    const period = !rescue && selectedMonth < currentMonth ? selectedMonth : currentMonth
    if (period !== month) prepare(snapshot, period)
  }
  el('timeline').hidden = rescue
  el('scenario').hidden = !rescue
  el('rescue').setAttribute('aria-pressed',String(rescue))
  el('replay').setAttribute('aria-pressed',String(!rescue))
}

async function load() {
  stop()
  el('refresh').disabled = true
  el('tools').hidden = true
  el('message').hidden = false
  text('message','Opening your ledger…')
  try {
    const response = await fetch('/api/state',{cache:'no-store', signal:AbortSignal.timeout?.(10000)})
    const data = response.ok ? await response.json() : null
    if (response.status === 401 || (data && !data.ready)) {
      const link = document.createElement('a')
      link.href = '/dashboard'
      link.target = '_blank'
      link.rel = 'noopener'
      link.textContent = 'Open BudgetLedger ↗'
      text('message','Sign in and complete setup in the new tab. Return here and tap Refresh.')
      el('message').append(link)
      return
    }
    if (!response.ok) throw Error()
    prepare(data)
    switchTool()
    el('message').hidden = true
    el('tools').hidden = false
  } catch {
    text('message','Could not load the ledger. Check your connection and tap Refresh.')
  } finally {
    el('refresh').disabled = false
  }
}

el('play').onclick = () => {
  if (timer) return stop()
  if (+el('day').value === today) renderDay(1)
  text('play','Ⅱ Pause')
  timer = setInterval(() => {
    const next = +el('day').value + 1
    renderDay(next)
    if (next >= today) stop()
  },850)
}
el('peak').onclick = () => {stop(); renderDay(peak)}
el('day').oninput = event => {stop(); renderDay(+event.target.value)}
for (const tool of ['replay','rescue']) el(tool).onclick = () => {
  if (snapshot) switchTool(tool)
  else location.hash = tool
}
document.addEventListener('visibilitychange',stop)
for (const id of ['cost','reserve','protect','minimum']) el(id).oninput = calculate
function showResult() {
  calculate()
  if (snapshot) root.host.closest('dialog').scrollTop = 0
  else window.scrollTo(0,0)
}
for (const button of root.querySelectorAll('[data-cost]'))
  button.onclick = () => {el('cost').value = button.dataset.cost; showResult()}
el('reset').onclick = () => {
  el('cost').value = '0'
  el('minimum').value = '500'
  el('reserve').checked = el('protect').checked = true
  showResult()
}
if (snapshot) {
  switchTool(initialTool)
  el('tools').hidden = false
  return () => {
    stop()
    document.removeEventListener('visibilitychange',stop)
  }
}
window.addEventListener('hashchange',switchTool)
window.addEventListener('pageshow',event => {if (event.persisted) load()})
el('refresh').onclick = load
load()
}

if (document.getElementById('tools')) mountTools(document)
