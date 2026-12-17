from datetime import date
import pytest
from app.domain import summary


@pytest.mark.parametrize("limit,t,s,state,left,over",[
    (500000,80,0,"safe",500000,0),(500000,80,399999,"safe",100001,0),
    (500000,80,400000,"near",100000,0),(500000,80,400001,"near",99999,0),
    (500000,80,499999,"near",1,0),(500000,80,500000,"near",0,0),
    (500000,80,500001,"over",-1,1),(500000,100,499999,"safe",1,0),
    (500000,100,500000,"near",0,0),(3,80,2,"safe",1,0),(3,80,3,"near",0,0)])
def test_t04(limit,t,s,state,left,over):
    x=summary(limit,t,s,"2026-04",date(2026,4,18))
    assert (x["status"],x["remaining_paise"],x["over_paise"])==(state,left,over)


@pytest.mark.parametrize("spent,pace",[(299999,"behind"),(300000,"equal"),(300001,"ahead")])
def test_t11(spent,pace):
    x=summary(500000,80,spent,"2026-04",date(2026,4,18))
    assert (x["elapsed_bp"],x["pace"])==(6000,pace)
    assert x["guidance"]==("daily" if pace=="ahead" else None)


@pytest.mark.parametrize("day,spent,days,daily,projection",[
    ("2024-02-01",0,29,34,0),("2025-02-01",0,28,35,0),
    ("2026-01-02",1,30,33,16),("2026-04-30",990,1,10,990),
    ("2026-04-01",100,30,30,3000),("2026-04-18",1000,13,0,1667)])
def test_t12_t14(day,spent,days,daily,projection):
    x=summary(1000,80,spent,day[:7],date.fromisoformat(day))
    assert (x["days_left"],x["daily_paise"],x["projected_paise"])==(days,daily,projection)
    if spent==1000:
        assert x["guidance"]=="pause"
