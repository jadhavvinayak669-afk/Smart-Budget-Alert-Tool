from datetime import date
from calendar import monthrange


def summary(limit: int, threshold: int, spent: int, month: str, today: date) -> dict:
    left = limit - spent
    status = "over" if left < 0 else "near" if spent * 100 >= limit * threshold else "safe"
    out = dict(spent_paise=spent, remaining_paise=left, over_paise=max(0, -left),
               usage_bp=10000 * spent // limit, status=status, days_left=0,
               elapsed_bp=None, daily_paise=None, projected_paise=None, pace=None, guidance=None)
    if month != today.isoformat()[:7]:
        return out
    n, d = monthrange(today.year, today.month)[1], today.day
    days = n - d + 1
    delta = spent * n - limit * d
    pace = "ahead" if delta > 0 else "behind" if delta < 0 else "equal"
    guidance = ("review" if left < 0 else "pause" if not left else
                "daily" if status == "near" or delta > 0 else None)
    out.update(days_left=days, elapsed_bp=10000*d//n, daily_paise=max(0,left)//days,
               projected_paise=(2*spent*n+d)//(2*d), pace=pace, guidance=guidance)
    return out
