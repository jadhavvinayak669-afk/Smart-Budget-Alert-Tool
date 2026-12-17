"""Account document and validated mutations. Only committed versions reach SQLite."""
import calendar, re, secrets, unicodedata
from datetime import date,timedelta
from collections import defaultdict
from .domain import summary

COLORS=["#7047eb","#ed7540","#12aa86","#3888ed","#e84d89","#e99f19","#00879c","#956239"]
ICONS=["utensils","shopping-bag","house","car","popcorn","heart","plane","wallet","target","graduation-cap","coffee","shopping-cart","smartphone","gift"]
METHODS=["UPI","Cash","Debit card","Credit card","Bank transfer","Unspecified"]
FREQ=["Daily","Weekly","Monthly","Yearly"]
DEFAULT={"Groceries":"grocery vegetables supermarket","Food":"lunch dinner restaurant","Transport":"petrol uber metro","Entertainment":"netflix cinema gaming"}


def account():
    return dict(name="",ready=False,sample=False,theme="light",income=0,limit=0,target=0,
        budgets=[],entries=[],goals=[],bills=[],queue=[],rules={},seen=[],mute=[],imports=[])


def require(ok,msg):
    if not ok:raise ValueError(msg)


def clean(v,n=60,optional=False):
    require(isinstance(v,str) and len(v)<=n and (optional or v.strip()) and v.isprintable(),
            f"Use printable text up to {n} characters.")
    return v.strip()


def cash(v,zero=False):
    require(type(v)==int and int(not zero)<=v<=100000000,"Enter an amount up to ₹10,00,000 with at most two decimals.")
    return v


def choose(v,choices):
    require(v in choices,"Choose a valid option.")
    return v


def day(s):
    d=date.fromisoformat(s)
    require(d.year>=2000 and d.isoformat()==s,"Choose a date from 2000 onwards.")
    return d


def uid():return secrets.token_hex(10)


def find(rows,key):
    for row in rows:
        if row["id"]==key:return row
    raise ValueError("Record not found in this account.")


def norm(s):return unicodedata.normalize("NFKC"," ".join(s.split())).casefold()


def budget(b,p,today):
    m=p["month"]
    require(day(m+"-01")<=today,"Choose this month or an earlier one.")
    name=clean(p["name"],40)
    existing=find(b["budgets"],p["id"]) if p.get("id") else None
    if existing:require(existing["month"]==m,"Budget month cannot change.")
    for a in b["budgets"]:
        require(a is existing or a["month"]!=m or norm(a["name"])!=norm(name),"Category already exists in this month.")
    t=p.get("threshold",80)
    require(type(t)==int and 1<=t<=100,"Threshold must be 1–100%.")
    row=existing or dict(id=uid(),archived=False)
    row.update(month=m,name=name,limit=cash(p["limit"]),threshold=t,
               color=choose(p.get("color",COLORS[0]),COLORS),icon=choose(p.get("icon","wallet"),ICONS))
    if not existing:b["budgets"].append(row)
    return row


def occurrence(rule,d):
    start=day(rule["date"])
    if start>d or rule["archived"]:return False
    f=rule["frequency"]
    if f=="Daily":return True
    if f=="Weekly":return start.weekday()==d.weekday()
    return (f=="Monthly" or d.month==start.month) and d.day==min(start.day,calendar.monthrange(d.year,d.month)[1])


def entry(b,p,today):
    d=day(p["date"])
    require(d<=today,"Future transactions belong in Recurring.")
    old=find(b["entries"],p["id"]) if p.get("id") else None
    income=choose(p["kind"],["Income","Expense"])=="Income"
    cat="" if income else find(b["budgets"],p["category"])["id"]
    if cat:
        a=find(b["budgets"],cat)
        require(a["month"]==p["date"][:7] and (not a["archived"] or old and old["category"]==cat),"Select an active budget in the transaction month.")
    clock=p.get("time","12:00")
    require(re.fullmatch("([01][0-9]|2[0-3]):[0-5][0-9]",clock),"Check time.")
    row=dict(id=old["id"] if old else uid(),date=p["date"],time=clock,kind=p["kind"],category=cat,
             amount=cash(p["amount"]),merchant=clean(p.get("merchant",""),80,True),
             method=choose(p.get("method","UPI"),METHODS),note=clean(p.get("note",""),160,True),
             tags=clean(p.get("tags",""),100,True),bill=old["bill"] if old else p.get("bill",""))
    row["source"]=clean(p.get("source","Income"),40) if income else ""
    if row["bill"]:
        rule=find(b["bills"],row["bill"])
        require(occurrence(rule,d) and not any(e!=old and e["bill"]==row["bill"] and e["date"]==row["date"] for e in b["entries"]),"Invalid or already posted occurrence.")
    keys=("kind","date","amount","merchant","category","method")
    if not p.get("allow"):
        require(not any(e is not old and all(e[k]==row[k] for k in keys) for e in b["entries"]),"Possible duplicate. Confirm to save separately.")
    if cat:require(sum(e["amount"] for e in b["entries"] if e is not old and e["category"]==cat)+row["amount"]<=10000000000,"Category total too large.")
    if old:old.update(row)
    else:b["entries"].append(row)
    if p.get("frequency") and not old:
        require(not income and cat,"Recurring setup requires an expense.")
        rule=add_bill(b,dict(p,name=row["merchant"] or a["name"],category=a["name"]))
        row["bill"]=rule["id"]
    if p.get("review"):
        b["queue"].remove(find(b["queue"],p["review"]))


def add_bill(b,p):
    day(p["date"])
    rule=dict(id=uid(),date=p["date"],frequency=choose(p["frequency"],FREQ),amount=cash(p["amount"]),
              name=clean(p["name"],80),category=clean(p["category"],40),archived=False)
    b["bills"].append(rule)
    return rule


def ingest(b,p):
    ref=clean(p["reference"],100)
    require(ref not in b["imports"],"Reference already imported.")
    merchant=clean(p.get("merchant",""),80,True)
    names={name for name,words in DEFAULT.items() if any(x in merchant.casefold() for x in words.split())}
    custom={v for k,v in b["rules"].items() if k in merchant.casefold()}
    names=custom or names
    if p.get("date"):day(p["date"])
    suggestion=b["rules"].get(merchant.casefold()) or (next(iter(names)) if len(names)==1 else "")
    amount=cash(p["amount"]) if p.get("amount") else 0
    b["queue"].append(dict(id=uid(),merchant=merchant,date=p.get("date") or "",amount=amount,
                           suggestion=suggestion,time=p.get("time") if isinstance(p.get("time"),str) and re.fullmatch("([01][0-9]|2[0-3]):[0-5][0-9]",p["time"]) else ""))
    b["imports"].append(ref)


def import_payment(b,p,today):
    ingest(b,p)
    q=b["queue"][-1]
    if not (b.get("auto") and q["merchant"] and q["amount"] and q["date"] and q["suggestion"]):
        return
    match=next((a for a in b["budgets"] if not a["archived"] and a["month"]==q["date"][:7]
                and norm(a["name"])==norm(q["suggestion"])),None)
    if not match or not q["time"]:
        return
    try:
        entry(b,dict(date=q["date"],time=p["time"],category=match["id"],kind="Expense",
                     amount=q["amount"],merchant=q["merchant"],method="UPI",tags="UPI import",
                     review=q["id"]),today)
    except (ValueError,TypeError):
        # Future dates, malformed times and suspected duplicates need human review.
        return


def sample():
    b=account()
    today=date(2026,4,18)
    b.update(ready=True,sample=True,name="Aarav",income=7500000,limit=4500000,target=2500000)
    for k in range(4):
        m=f"2026-{4-k:02}"
        for i,(name,limit,icon,merchant,amounts) in enumerate([
            ("Food",5000,"utensils","Canteen",[1800,950,750]),("Housing",18000,"house","Rent",[14500]),
            ("Groceries",7000,"shopping-cart","Fresh Market",[1230,780,1590]),("Transport",5000,"car","Metro",[600,1200,480]),
            ("Shopping",6500,"shopping-bag","Westside",[1980,620]),("Leisure",3500,"popcorn","Cinema",[840,650])]):
            a=budget(b,dict(name=name,month=m,limit=limit*100,icon=icon,color=COLORS[i]),today)
            for j,v in enumerate(amounts):
                num=([2,8,15][j] if not i else (1+i+j*6))
                entry(b,dict(kind="Expense",merchant=merchant if i else ["Groceries","Canteen lunches","Vegetables and fruit"][j],
                    date=m+f"-{num:02}",category=a["id"],amount=(v+k*(i+1)*13)*100,method=METHODS[i%5]),today)
            if k:entry(b,dict(kind="Expense",merchant=merchant,date=m+"-24",category=a["id"],amount=37000),today)
        entry(b,dict(kind="Income",merchant="Salary",date=m+"-01",amount=7500000,method="Bank transfer"),today)
    add_bill(b,dict(name="Broadband",category="Housing",amount=89900,date="2026-04-21",frequency="Monthly"))
    change(b,"goal",dict(name="Japan trip",target=15000000,date="2026-12-01",saved=4800000,icon="plane",color=COLORS[2]),today)
    return b


def change(b,op,p,today):
    if op=="sample":
        require(b["sample"] or not b["ready"] and not b["entries"] and not b["budgets"],"Samples require an empty new account.")
        b.update(sample())
    elif op in ("setup","settings"):
        b.update(name=clean(p["name"],40),income=cash(p["income"],True),limit=cash(p["limit"]),target=cash(p["target"],True),
                 theme=choose(p["theme"],["light","dark"]),ready=True)
        if op=="setup":
            require(not b["budgets"] and not b["entries"],"Already configured.")
            for a in p["allocations"]:budget(b,a,today)
    elif op=="theme":b["theme"]=choose(p["theme"],["light","dark"])
    elif op=="budget":budget(b,p,today)
    elif op=="copy":
        d=day(p["month"]+"-01")
        prev=(d-timedelta(days=1)).isoformat()[:7]
        src=[a for a in b["budgets"] if a["month"]==prev and not a["archived"]]
        require(src,"No active allocations last month.")
        for a in src:budget(b,dict(a,id="",month=p["month"]),today)
    elif op=="transfer":
        a,c=[find(b["budgets"],p[k]) for k in ("id","to")]
        v=cash(p["amount"])
        require(a!=c and a["month"]==c["month"] and not a["archived"] and not c["archived"],"Choose two active budgets in one month.")
        require(a["limit"]-v>=sum(e["amount"] for e in b["entries"] if e["category"]==a["id"]),"Only available funds can move.")
        a["limit"],c["limit"]=cash(a["limit"]-v),cash(c["limit"]+v)
    elif op in ("entry","preview"):entry(b,p,today)
    elif op=="csv":
        require(0<len(p["rows"])<=500,"Import 1–500 rows.")
        for row in p["rows"]:
            if row["kind"]=="Expense":
                row["category"]=next((a["id"] for a in b["budgets"] if a["month"]==row["date"][:7] and norm(a["name"])==norm(row["category"])),"")
            if row["kind"]=="Income":row["source"]=row.get("category") or "Income"
            entry(b,row,today)
    elif op=="goal":
        require(day(p["date"])>=today,"Pick today or later.")
        b["goals"].append(dict(id=uid(),name=clean(p["name"]),date=p["date"],target=cash(p["target"]),saved=cash(p["saved"],True),
            color=choose(p["color"],COLORS),icon=choose(p["icon"],ICONS),archived=False,start=today.isoformat(),moves=[]))
    elif op=="move":
        g=find(b["goals"],p["id"])
        v=cash(p["amount"])*(-1 if p.get("withdraw") else 1)
        require(not g["archived"] and 0<=g["saved"]+v<=10000000000,"Check the available savings.")
        g["saved"]+=v
        g["moves"].append(dict(date=today.isoformat(),amount=v))
    elif op=="bill":add_bill(b,p)
    elif op=="archive":
        a=find(b[choose(p["collection"],["goals","budgets","bills"])],p["id"])
        a["archived"]=not a["archived"]
    elif op in ("remove","dismiss"):
        rows=b["entries" if op=="remove" else "queue"]
        rows.remove(find(rows,p["id"]))
    elif op=="rule":
        key=clean(p["keyword"]).casefold()
        if p["category"]:b["rules"][key]=clean(p["category"],40)
        else:b["rules"].pop(key,None)
    elif op=="read":b["seen"]=list(set(b["seen"]+[clean(x,200) for x in p["ids"]]))
    elif op=="automatic":b["auto"]=p.get("auto") is True
    elif op=="preferences":b["mute"]=[choose(x,["Budget","Goal","Bill","Review","Unusual"]) for x in p["mute"]]
    else:raise ValueError("Unknown operation.")
def view(b,today):
    month=today.isoformat()[:7]
    result=dict(b,today=today.isoformat(),alerts=[],months={},budgets=[],goals=[],due=[],patterns=[])
    result.pop("imports")
    result["entries"]=list(reversed(b["entries"]))
    def alert(kind,key,text,route):
        if kind not in b["mute"]:
            result["alerts"].append(dict(id=key,kind=kind,text=text,route=route,read=key in b["seen"]))
    totals=defaultdict(int)
    merchants=defaultdict(list)
    for e in sorted(b["entries"],key=lambda e:e["date"]):
        m=e["date"][:7]
        totals[e["category"]]+=e["amount"]
        totals[m+e["kind"]]+=e["amount"]
        if e["kind"]=="Expense" and e["merchant"]:
            history=merchants[e["merchant"].casefold()]
            if len(history)>=3 and e["amount"]*len(history)>2*sum(x["amount"] for x in history):
                alert("Unusual",e["id"],e["merchant"]+" exceeds twice its earlier average.","transactions?id="+e["id"])
            history.append(e)
    for rows in merchants.values():
        if len(rows)>=3 and len({x["amount"] for x in rows[-3:]})==1 and len({x["date"][:7] for x in rows[-3:]})==3:
            result["patterns"].append(rows[-1]["merchant"])
    for a in b["budgets"]:
        s=summary(a["limit"],a["threshold"],totals[a["id"]],a["month"],today)
        result["budgets"].append(dict(a,**s))
        if a["month"]==month and s["status"]!="safe":
            alert("Budget",a["id"]+s["status"],a["name"]+(" is over budget" if s["status"]=="over" else " is near its limit"),"budgets?id="+a["id"])
    for m in {month}|{x["month"] for x in b["budgets"]}|{x["date"][:7] for x in b["entries"]}:
        limit=b["limit"] or 1
        spent=totals[m+"Expense"]
        income=totals[m+"Income"]
        s=summary(limit,80,spent,m,today)
        d=today.day
        n=calendar.monthrange(today.year,today.month)[1]
        end=(limit*d+spent-1)//spent if spent else None
        if spent>=limit:
            running=0
            for e in sorted(b["entries"],key=lambda e:e["date"]):
                if e["date"].startswith(m) and e["kind"]=="Expense":
                    running+=e["amount"]
                    if running>=limit:
                        end=int(e["date"][-2:]);break
        result["months"][m]=dict(s,income=income,net=income-spent,rate=(income-spent)*10000//income if income else None,
            gap=max(0,b["target"]-income+spent),balance=income-(s["projected_paise"] or spent),
            exhaust=day(m+"-01").replace(day=end).isoformat() if m==month and end and end<=n else None)
    for g in b["goals"]:
        left=max(0,g["target"]-g["saved"])
        delta=day(g["date"])
        months=max(1,(delta.year-today.year)*12+delta.month-today.month+1)
        net=sum(x["amount"] for x in g["moves"])
        days=(today-day(g["start"])).days+1
        eta=(left*days+net-1)//net if net>0 else None
        result["goals"].append(dict(g,required=(left+months-1)//months,complete=not left,
            eta=(today+timedelta(days=eta)).isoformat() if eta and eta<1000000 else None))
        if not g["archived"] and 2*g["saved"]>=g["target"]:
            alert("Goal",g["id"]+str(bool(left)),g["name"]+(" reached halfway" if left else " complete"),"goals?id="+g["id"])
    paid={(e["bill"],e["date"]) for e in b["entries"]}
    for rule in b["bills"]:
        for i in range(-31,367):
            d=today+timedelta(days=i)
            if occurrence(rule,d):
                key=d.isoformat()
                done=(rule["id"],key) in paid
                result["due"].append(dict(rule,date=key,paid=done))
                if not done and 0<=i<=7:
                    alert("Bill",rule["id"]+key,rule["name"]+" due "+key,"calendar?day="+key)
    for q in b["queue"]:
        alert("Review",q["id"],"Review UPI payment "+q["merchant"],"transactions?review="+q["id"])
    return result
