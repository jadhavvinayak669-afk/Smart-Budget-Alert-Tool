# Financial rules

India fixed UTC+05:30. The explicit sample uses April 18, 2026. Money is integer paise, entered as ungrouped rupees with at most two decimals, limited to ₹10,00,000 per positive amount. Parse digits directly. Negative transactions and future posting are rejected. Income is independent of expense categories. A monthly category has a normalised unique name and positive limit. Exact cross-multiplication defines status. For default 80% a ₹5,000 Food limit has these boundaries.

|Spent|Result|
|---|---|
|₹3,999.99|Safe|
|₹4,000–₹5,000|Near limit|
|₹5,000.01|Over budget by ₹0.01|

With S spent, L limit, d current day and N actual month length, days available = N−d+1. Usable daily amount = floor(max(L−S,0)/days available). Estimated final spending = S×N/d rounded half up to a paisa. Compare S×N against L×d for pace. Expected chart line is L×day/N. Exhaustion is the first actual crossing or ceiling(L×d/S) when within this month. Zero spending yields no crossing. Closed months omit active predictions.

Net cash flow = recorded income − spending. Rate = net / income, undefined at zero income. The savings gap is max(target−net,0). Estimated ending balance assumes no further income and subtracts projected expenses from recorded income. What-if applies the same transaction validation to a discarded copy. Dashboard comparisons use the same elapsed days in the previous month where available. Analytics uses selected days and full monthly limits for included months. Partial months are partial observations.

Goal movements are separate allocations, never additional spending. Required contribution rounds remaining paise up over inclusive calendar months to the target. Completion estimate uses net contributions divided by observed days from goal creation, omitted without positive progress. Schedules use their original anchor day, clamped to month end. An occurrence is completed by one linked expense, never by loading a page.

An unusual expense exceeds twice the prior mean for that merchant after at least three earlier expenses. Possible repeats use three equal expenses at one merchant in distinct months. Budget notices key by category and severity, goal notices by halfway or complete, bills by scheduled date, imports and unusual expenses by record ID. Read states persist while conditions can disappear.
