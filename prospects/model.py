"""The fit model: which insurers need Pace next.

THESIS: Every new policy hires a back office. Intake, endorsements, COIs and
FNOL scale with policy and claim count, not with software. A carrier growing
premium 30% a year needs roughly 30% more people doing that work, or it pays
an outsourcer. Pace is the third option: agents plus expert human review.

TEST:   "How fast is premium growing, and who is doing the paperwork today?"

Why (economics, not vibes):
 1. Ops cost is variable cost. Insurance back-office labor is a cost per
    policy and per claim, so premium growth turns straight into headcount.
    Agents make the next policy's paperwork close to free.
 2. Outsourcing is the tell. A 10-K that says "third-party administrators" or
    "outsourced adjusters" means the carrier already pays someone else for
    this work. Pace replaces a vendor line, not a team: an easier sale.
 3. The expense ratio is the price tag. Every point of expense ratio is a
    point of combined ratio. Carriers above 30% feel each new hire.
 4. Pace has already won this shape. Palomar (fast-growing specialty carrier)
    says Pace resolves 90%+ of cases without a human touch; Prudential, WTW
    and Newfront show it sells to life, brokers and carriers alike.

One JSON line per company in data/candidates_*.jsonl (fields: RESEARCH-BRIEF.md).
"""

W = {
    "workflow_match": {"high": 15, "medium": 9, "low": 3},
    "stage": {"public": 5, "private-vc": 5, "mutual": 3, "subsidiary": 2},
    "signals": {"ai_ops_push": 5, "expansion": 5, "ops_hiring": 5, "cat_volume": 5},
}
OUTSOURCED = 20
WARM = 5


def pts_growth(g):
    if g is None:
        return 8
    return 25 if g >= 30 else 20 if g >= 20 else 13 if g >= 10 else 6


def pts_expense(e):
    if e is None:
        return 5
    return 10 if e >= 30 else 7 if e >= 25 else 3


def pts_scale(gwp):
    if not isinstance(gwp, (int, float)):
        return 4
    return 10 if gwp >= 1000 else 7 if gwp >= 300 else 4


def sig_types(c):
    return sorted({s if isinstance(s, str) else s.get("type", "") for s in c.get("signals", [])})


def score(c):
    s = pts_growth(c.get("gwp_growth_pct"))
    s += OUTSOURCED if c.get("outsourcing_evidence") else 0
    s += W["workflow_match"].get(c.get("workflow_match"), 3)
    s += pts_expense(c.get("expense_ratio_pct"))
    s += pts_scale(c.get("gwp_musd"))
    s += min(10, sum(W["signals"].get(t, 0) for t in sig_types(c)))
    s += W["stage"].get(c.get("stage"), 2)
    s += WARM if c.get("warm_path") else 0
    return min(100, s)


def tier(p):
    return "A" if p >= 75 else "B" if p >= 60 else "C"


def disqualify(c, excl):
    n = c.get("company", "").lower()
    for g, names in excl.items():
        if g.startswith("_"):
            continue
        if any(x.lower() == n for x in names):
            return f"excluded: {g}"
    if c.get("pending_acquirer"):
        return f"being acquired by {c['pending_acquirer']}; buyer decides"
    if not c.get("sources"):
        return "no source"
    if not c.get("person"):
        return "no named decision-maker"
    return ""
