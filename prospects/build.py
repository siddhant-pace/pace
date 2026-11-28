"""Score verified insurers; write out/ranked.csv and the 2-page PDF.

  python3 -m prospects.build
"""
import csv, html, json, subprocess
from pathlib import Path
from .model import score, tier, disqualify, sig_types

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SEG = {"specialty-carrier": "Specialty & E&S carriers", "insurtech-carrier": "Insurtech & homeowners carriers",
       "mga": "MGAs & wholesale", "broker": "Brokers", "life": "Life"}
STATS = {}


def load():
    rows, seen = [], set()
    for f in sorted((ROOT / "data").glob("candidates*.jsonl")):
        for l in f.read_text().splitlines():
            if l.strip():
                c = json.loads(l)
                k = c["company"].lower()
                if k not in seen:
                    seen.add(k); rows.append(c)
    over = json.loads((ROOT / "data/overrides.json").read_text())
    excl = json.loads((ROOT / "data/exclusions.json").read_text())
    keep, dropped = [], []
    for c in rows:
        c.update(over.get(c["company"], {}))
        why = disqualify(c, excl)
        if why:
            dropped.append((c["company"], why)); continue
        c["score"] = score(c); c["tier"] = tier(c["score"])
        keep.append(c)
    keep.sort(key=lambda c: (-c["score"], -(c.get("gwp_growth_pct") or 0)))
    STATS.update(verified=len(rows), kept=len(keep),
                 out=sum(bool(c.get("outsourcing_evidence")) for c in keep),
                 fast=sum((c.get("gwp_growth_pct") or 0) >= 20 for c in keep))
    return keep, dropped


def cut(t, n):
    t = (t or "").strip().rstrip(".")
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:(") + "…"


def short_name(c):
    return c["company"].split(" (")[0]


def money(c):
    g = c.get("gwp_musd")
    if not isinstance(g, (int, float)):
        return "premium not public"
    s = f"${g/1000:.2f}B" if g >= 1000 else f"${g:.0f}M"
    gr = c.get("gwp_growth_pct")
    return s + (f" (+{gr:.0f}%)" if isinstance(gr, (int, float)) else "") + f" {c.get('gwp_year') or ''}".rstrip()


def write_csv(keep):
    cols = ["tier", "score", "company", "segment", "lines", "stage", "person", "title", "gwp_musd", "gwp_year", "gwp_growth_pct",
            "employees", "expense_ratio_pct", "outsourcing_evidence", "workflow_match", "signals", "warm_path", "why_now", "first_note", "stage_note", "sources"]
    (ROOT / "out").mkdir(exist_ok=True)
    with open(ROOT / "out/ranked.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for c in keep:
            w.writerow({**c, "signals": "; ".join(sig_types(c)), "sources": " ".join(c.get("sources", []))})


def render(keep, top=16):
    e = html.escape
    pick = keep[:top]
    order = sorted(pick, key=lambda c: (list(SEG).index(c["segment"]) if c["segment"] in SEG else 9, -c["score"]))
    rows, last, n = [], None, 1
    for c in order:
        if c["segment"] != last:
            rows.append(f'<tr class="g"><td colspan="6">{e(SEG.get(c["segment"], c["segment"]))}</td></tr>'); last = c["segment"]
        who = cut(c.get("outsourcing_evidence"), 75) if c.get("outsourcing_evidence") else "no outsourcing found; in-house"
        warm = f'<br><span class="w">Warm: {e(cut(c["warm_path"], 80))}</span>' if c.get("warm_path") else ""
        title = c["title"].split(" (")[0]
        rows.append(
            f'<tr><td class="n">{n}</td><td><b>{e(c["person"])}</b><br><span class="m">{e(cut(title, 40))}</span></td>'
            f'<td><b>{e(short_name(c))}</b><br><span class="m">{e(cut(c.get("lines"), 34))}</span></td>'
            f'<td><span class="st">{e(money(c))}</span> · {e(cut(c.get("why_now"), 90))}<br><span class="m">Paperwork today: {e(who)}</span>{warm}</td>'
            f'<td class="q">{e(cut(c["first_note"], 175))}</td><td class="s">{c["tier"]}<br>{c["score"]}</td></tr>')
        n += 1
    page = ((ROOT / "prospects/template.html").read_text()
            .replace("{{ROWS}}", "".join(rows)).replace("{{N}}", str(len(pick)))
            .replace("{{VERIFIED}}", str(STATS["verified"])).replace("{{OUT}}", str(sum(bool(c.get("outsourcing_evidence")) for c in pick)))
            .replace("{{FAST}}", str(sum((c.get("gwp_growth_pct") or 0) >= 20 for c in pick)))
            .replace("{{TOPA}}", str(sum(c["tier"] == "A" for c in pick))))
    (ROOT / "out/first30.html").write_text(page)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={ROOT/'out/Pace_First30Days.pdf'}", str(ROOT / "out/first30.html")],
                   check=True, capture_output=True)


if __name__ == "__main__":
    keep, dropped = load()
    write_csv(keep); render(keep)
    print(f"kept {len(keep)} (A={sum(c['tier']=='A' for c in keep)}, B={sum(c['tier']=='B' for c in keep)}), dropped {len(dropped)}")
    for n_, w in dropped:
        print(f"  dropped {n_}: {w}")
    for c in keep:
        print(f"  {c['tier']} {c['score']:3d} {c['company']} | {c['person']}")
