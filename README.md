# pace-prospects

Which insurers need [Pace](https://www.withpace.com) next? A small, rerunnable prospect model built for my application to Pace's Business Operations role (Siddhant Tiwary, [siddhanttiwary.com](https://siddhanttiwary.com)).

## The idea first

**Every new policy hires a back office.** Submission intake, endorsements, COIs and FNOL scale with policy and claim count, not with software. A carrier growing premium 30% a year needs roughly 30% more people doing that work, or it pays an outsourcer. Pace is the third option: AI agents plus expert human review.

**The test:** how fast is this insurer's premium growing, and who is doing the paperwork today?

Why that test works:
1. **Ops cost is variable cost.** Back-office labor is a cost per policy and per claim, so premium growth turns straight into headcount. Agents make the next policy's paperwork close to free.
2. **Outsourcing is the tell.** A 10-K that says "third-party administrators" or "outsourced adjusters" means the insurer already pays someone else for this work. Pace replaces a vendor line, not a team.
3. **The expense ratio is the price tag.** Every point of expense ratio is a point of combined ratio. Carriers above 30% feel every hire.
4. **Pace has already won this shape.** Palomar, a fast-growing specialty carrier, says Pace "resolves more than 90% of cases without a human touch"; Prudential, WTW and Newfront show the same work sells in life and broking.

## The model (out of 100, `prospects/model.py`)

| Factor | Points |
|---|---|
| Premium growth: 30%+ 25, 20%+ 20, 10%+ 13, else 6 (unknown 8) | 25 |
| Already outsources ops: TPAs, outside adjusters, carrier paper | 20 |
| Volume work matches Pace's live workflows (high 15, medium 9, low 3) | 15 |
| Expense ratio: 30%+ 10, 25%+ 7, else 3 (unknown 5) | 10 |
| Scale: $1B+ premium 10, $300M+ 7, else 4 | 10 |
| Why now: expansion, AI-ops push, ops hiring, cat surge (5 each, max 10) | 10 |
| Public or venture-backed | 5 |
| Warm path (shares an investor with Pace: Thrive, Sequoia, Emergence, Pruven) | 5 |

A = 75+, B = 60-74. Excluded (`data/exclusions.json`): Pace's named customers, BPO and insurance-AI competitors, giants with in-house AI programs. Disqualified: companies mid-acquisition (At-Bay, being bought by Munich Re).

## Results (2026-11-28)

20 insurers checked against 10-Ks, earnings releases and funding press; 19 ranked, 6 tier A.

| # | Company | Person | Segment | Premium (latest FY) | Growth | Outsources ops | Fit |
|---|---|---|---|---|---|---|---|
| 1 | Slide Insurance Holdings | Shannon Lucas (President and Chief Operating Officer) | insurtech-carrier | $1795.5M | 34.6% | yes | A 95 |
| 2 | Ethos | Peter Colis (Co-Founder, CEO and Chair) | life | $387.6M | 52% | yes | A 87 |
| 3 | Hippo Holdings | Laura Boettcher (Chief Operating Officer) | insurtech-carrier | $1108.6M | 24.0% | yes | A 85 |
| 4 | Skyward Specialty Insurance Group | Sean Duffy (Executive Vice President & Chief Claims Officer) | specialty-carrier | $2166.2M | 24.3% | yes | A 82 |
| 5 | Ryan Specialty | Steve Keogh (Chief Operating Officer and Co-President) | mga | $3051.1M | 21.3% | yes | A 80 |
| 6 | American Integrity Insurance Group | Robert Ritchie (Chief Executive Officer) | specialty-carrier | $944.6M | 23.1% | yes | A 79 |
| 7 | Root, Inc. | Jonathan Allison (Chief Administrative Officer) | insurtech-carrier | $1505.8M | 15.7% | yes | B 73 |
| 8 | Neptune Insurance Holdings | Trevor Burgess (Chief Executive Officer and Chairman) | mga | $367.3M | 34.1% | yes | B 70 |
| 9 | Openly | Ty Harris (Co-Founder and CEO) | insurtech-carrier | $360M | 19.6% | yes | B 70 |
| 10 | Accelerant Holdings | Matt Sternberg (Chief Operating Officer, Risk Exchange) | mga | $3380.0M | 16.2% | yes | B 67 |
| 11 | Bowhead Specialty Holdings | Steve Feltner (Chief Operating Officer) | specialty-carrier | $862.8M | 24.0% | no | B 64 |
| 12 | Kin Insurance | Sean Harper (Founder and CEO) | insurtech-carrier | $634.4M | 28.1% | no | C 57 |
| 13 | Coalition | Joshua Motta (CEO and Co-Founder) | mga | n/a | n/a | yes | C 56 |
| 14 | HCI Group | Karin Coleman (Chief Operating Officer and Director) | insurtech-carrier | $1294.8M | 11.0% | no | C 44 |
| 15 | Kinsale Capital Group | Michael P. Kehoe (Chairman, CEO and President) | specialty-carrier | $1977.2M | 5.7% | no | C 44 |
| 16 | Steadily | Darren Nix (Co-Founder and CEO) | insurtech-carrier | $250M | n/a | no | C 42 |
| 17 | The Baldwin Group | Trevor Baldwin (Chief Executive Officer) | broker | $1504.9M | 8.3% | no | C 40 |
| 18 | Vouch | Travis Hedge (Co-Founder and CEO) | broker | n/a | n/a | no | C 31 |
| 19 | Branch Insurance | Charlie Wendland (Chief Claims Officer) | insurtech-carrier | $71M | n/a | no | C 30 |

Full rows with evidence quotes, first notes and sources: [`out/ranked.csv`](out/ranked.csv). Two-page summary: [`out/Pace_First30Days.pdf`](out/Pace_First30Days.pdf).

**Honest caveats:**
- Ryan Specialty, The Baldwin Group and Ethos report revenue, not premium; their "premium" column is revenue. Neptune's figure is MGA-written premium; Steadily's is a company-stated annualized run-rate (Apr 2025); Openly's is FY2024.
- Growth is year-over-year on the stated figure; where a company did not state it, it is computed from two stated figures (noted in `why_now`).
- Outsourcing evidence comes from 10-K language, which often describes what a company *may* do (e.g. outside adjusters after catastrophes), not contract sizes. IT vendors and AI tool purchases were not counted.
- Private companies rarely publish headcount or expense ratios; those fields are null rather than guessed. LinkedIn URLs were not collected.
- I don't know Pace's pipeline; some of these may already be customers or in talks. First notes claim only what Pace publishes (FNOL intake, submission intake, COI/endorsements, policy checking, life claims, with expert review). Nothing has been sent to anyone.

## Pipeline

```
RESEARCH-BRIEF.md          what each research pass verifies, field by field
data/candidates_*.jsonl    one verified row per insurer, with sources
data/overrides.json        hand-set notes and judgment calls
data/exclusions.json       customers, competitors, in-house giants
python3 -m prospects.build         -> out/ranked.csv, out/Pace_First30Days.pdf
python3 -m prospects.jobs <slug>   hiring check (Ashby/Greenhouse/Lever)
```
