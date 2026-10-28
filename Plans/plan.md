# Project plan — Now / Next / Later

**As of 2026-10-28. Submission deadline: 2027-01-06, 23:59 UTC — ~10 weeks out.**
Context: [`eda/report.md`](../eda/report.md) (first-pass correlation EDA), [`outline_2026-10-16.pdf`](outline_2026-10-16.pdf) (original question).

---

## Where we actually stand

The original question had three links. Two work, one doesn't:

| Link | Claim | Status |
|---|---|---|
| **A** (games) | Turning toward the QB → pressure | ✅ Works — but the driver is **speed through the turn**, not tightness |
| **B** (Combine, get-off) | 10-yd split → game get-off | ✅ Works, r = 0.52–0.54 |
| **B** (Combine, bend) | Bend drills → game bend | ❌ Null, r ≈ 0 across 3 drills and 176 tests |
| **C** (join) | Combine players ↔ game snaps | ✅ Built, 30 players at 100+ rushes |

**The strategic problem:** the outline asks "turn tight *without losing speed*." The data says tightness is irrelevant
and speed is everything — and the Combine's bend drills see neither. The project doesn't fail, but the thesis has to
be rewritten around what survived. The next 10 weeks are about committing to that rewrite early and spending the
remaining time on depth, not on re-litigating the frame.

**On the null:** the bend null stays in, stated plainly, with its n and its power. It is a real result about what the
Combine measures and it is the reason the drill-design recommendation (L1) exists. But it is *not* the headline and it
does not get a disproportionate share of the page. One honest subsection and one figure; the weight of the deliverable
goes to the findings that pay off — the speed mechanism, the get-off carryover, and the Edge Speed Score.

---

## The board

| 🔴 NOW — by Nov 11 (de-risk & commit) | 🟡 NEXT — Nov 11 → Dec 15 (build the deliverable) | 🔵 LATER — post-submission / stretch |
|---|---|---|
| Commit to the reframed thesis | Combine-side **projected** Edge Speed Score | Multi-season persistence of the score |
| Held-out validation of the pocket proxy | Grow n: 50+ rush tier with shrinkage | Occlusion problem (blockers untracked) |
| Add weight as a control everywhere | Rush-path clustering → stunts / chips | Draft-class application (project a rookie) |
| Re-run Link A minus unclean plays | xP v2 on a held-out season | Animated / interactive rush explorer |
| Pre-register the pass-rush-drill arc-speed lead | Write the submission notebook | **"What the Combine should measure instead"** |
| **Brainstorm + rank the visualization slate** | **Build the 3 hero visuals** | External pass-rush metrics (outline 1b) |
| **Draft the report skeleton (intro, limitations)** | **Write intro → limitations → conclusion** | Packaged repo / reusable API |
| Confirm track + submission format | Figure + narrative polish pass | — |

---

## 🔴 NOW — by Nov 11

Everything here either changes the story or kills a reviewer objection. Nothing here is new analysis for its own sake.

| # | Item | Why now | Done when | Effort |
|---|---|---|---|---|
| N1 | **Commit to the reframed thesis** | Every downstream figure, title and notebook section depends on it. Deciding this in December wastes December. | A one-paragraph thesis statement at the top of `eda/report.md` that the notebook outline inherits | S |
| N2 | **Pocket proxy on a held-out season** | The proxy was calibrated on the same pressures the xP model predicts. This is the single most attackable thing in the project. | Proxy fit on seasons A, lateral miss + xP AUC reported on held-out season B | M |
| N3 | **Weight as a control in §4–5** | Weight correlates ≈ −0.35 with bend, turn speed *and* get-off. Right now every Combine→game `r` is partly a body-type effect. | Partial correlations reported alongside raw `r` in every Link B table | S |
| N4 | **Re-run Link A excluding flagged plays** | §6 flags quick game (14.8% of rushes, 1.4% pressure) as a *flag*, not an exclusion. If the T = 2.0 s results move, that's a finding; if they don't, it's a robustness line. | §2 table reproduced on the clean subset | S |
| N5 | **Pre-register the arc-speed lead** | The pass-rush drill's minimum arc speed hits r = 0.28–0.39, but across 176 tests. Writing the metric down *before* re-testing is the only way it becomes evidence. | A frozen metric definition committed before the next run; one test, one p-value | S |
| N6 | **Confirm track + submission format** | The 2027 prize pool splits across two tracks. Format (notebook vs. report), page/length limits and reproducibility rules shape the deliverable. | Requirements written into this plan; target track chosen | S |
| N7 | Doc hygiene | `eda/report.md` cites `eda/06_figures.py` (it's `07_figures.py`) and "code in `eda/01`–`04`" (it's 01–07). Small, but it's the first thing a judge checks. | References fixed | XS |
| N8 | **Brainstorm + rank the visualization slate** | Figures are the single highest-leverage thing in a Big Data Bowl submission — judges scroll before they read. Doing the brainstorm *now* means X5/X7 build toward chosen visuals instead of retrofitting the ten EDA figures. | The slate below filled in: ≥10 candidates generated, scored, top 3 picked as heroes with a sketch each | S |
| N9 | **Draft the report skeleton** | Writing intro and limitations last is how projects ship a limitations section that reads as an apology. Drafting them first forces the thesis (N1) to be falsifiable and turns each known weakness into a planned paragraph. | Section headings + 2–3 bullets each committed to `report/outline.md`, including a first-pass limitations list | S |

**Exit criteria for NOW:** the thesis is fixed, no headline number depends on a proxy fit to its own outcome,
every Combine→game correlation is weight-adjusted, the three hero figures are chosen, and the report skeleton —
including a first-pass limitations list — exists on disk.

---

## 🟡 NEXT — Nov 11 → Dec 15

| # | Item | Why | Done when | Effort |
|---|---|---|---|---|
| X1 | **Projected Edge Speed Score** | Right now the Edge Speed Score is a *game* metric — it can't score a player who hasn't played. Projecting it from Combine inputs (10-yd split + weight + the N5 metric) is what makes the work answer the competition's actual question: Combine → future NFL performance. | A Combine-only model predicting the game score, with honest out-of-sample r and a shrunken ranking | L |
| X2 | **Grow the sample** | n = 30 is the binding constraint on every player-level claim (the get-off vs. turn-speed split was a power failure, not a null). The 50+ tier gives 42. | Player-level tables re-run with reliability-weighted shrinkage across both tiers | M |
| X3 | **Rush-path clustering** | Chips, stunts and twists can't be seen directly (non-cohort blockers are untracked). Clustering paths is the only handle on them, and it's the open item from §6. | Cluster labels joined to the rush table; pressure rate and xP by cluster | M |
| X4 | **xP v2** | The current model is rusher-state only and in-sample-ish. A held-out season plus cluster context makes it a credible player outcome rather than a convenience. | Out-of-season AUC + calibration; reliability re-checked | M |
| X5 | **Write the submission notebook** | The notebook *is* the deliverable; it is not a rendering of `report.md`. It needs its own arc: question → pocket proxy → xP → the speed finding → the Combine verdict → the score. | A runnable notebook that stands alone, start to finish | L |
| X7 | **Build the hero visuals** | The three picked in N8. These are purpose-built, not EDA leftovers — each one is supposed to make a single finding obvious at a glance to someone who reads no text. | Three hero figures rendered at submission quality, each passing the "no caption needed" test on a cold reader | L |
| X8 | **Write the report prose** | Intro, methods, findings, limitations, conclusion. Written as prose, not as captions bolted onto figures. The null gets its one honest subsection here. | Full draft, every section non-placeholder, inside the N6 length limit | L |
| X6 | **Figure + narrative pass** | 10 EDA figures exist and each stands alone, which is the right base. They now need to tell *one* story in order with the heroes, with consistent scales and a single palette. | Figures renumbered to notebook order; one visual language across heroes and supporting figures | M |

**Exit criteria for NEXT:** a complete, runnable submission draft exists by **Dec 15** — three weeks before the
deadline, leaving room for a cold read and revision rather than a scramble.

---

## 🔵 LATER — after submission, or if a NEXT item lands early

| # | Item | Why it's later |
|---|---|---|
| L1 | **"What the Combine should measure instead"** | Potentially the most valuable output for an NFL audience: game turns are wide (radius 7 yd, 4.0 yd/s) and the drills are tight and slow (2.7–3.4 yd, 3.5–4.6 yd/s²). That gap is a concrete drill-design recommendation — but it's an *opinion* until the nulls above are airtight, so it rides on NOW finishing. |
| L2 | Multi-season persistence | Needs more seasons than the cohort gives. |
| L3 | The occlusion problem | A rusher who already beat his tackle is *able* to turn at speed. Landmarks fix time-order, not this. Not solvable with untracked blockers — ships as a stated limitation, revisited only if clustering (X3) gives a proxy. |
| L4 | External pass-rush metrics (outline 1b) | Nice validation, but a data-licensing and joining detour. |
| L5 | Reusable package / API | Zero judging value. Post-deadline cleanup. |
| L6 | Animated / interactive rush explorer | The obvious stretch on V1 — scrub a rush and watch xP move. Real judging upside, but it is a build, and a static hero figure has to work first. Only if X7 finishes early. |

---

## Visualization slate (fill in during N8)

**Why this is its own section:** in a public-notebook competition the figures *are* the argument. A judge forms a
verdict from a scroll-through before reading a word of method. Ten competent EDA plots lose to three memorable ones.

**Rule: every figure earns its place or gets cut.** Target for the final deliverable is **3 hero figures + ~5
supporting**, down from the current 10. More than that and nothing is the headline.

### How to prioritize

Score each candidate 1–5 on four axes, then rank by total. Ties break toward *originality*.

| Axis | Question |
|---|---|
| **Insight** | Does it carry a finding that matters, or just describe the data? |
| **Originality** | Has a judge seen this chart in ten other submissions? Scatter + trendline scores 1. |
| **Legibility** | Can a cold reader get it in 5 seconds with no caption? |
| **Cost** | Build time + risk. (Score inverted — cheap scores high.) |

Anything scoring ≤2 on Insight or Legibility is cut regardless of total. An expensive idea (Cost = 1) needs ≥4 on
both Insight and Originality to survive.

### Brainstorm (seed list — expand to ≥10 in N8, then score)

| # | Candidate | What it would show | Original? | Notes |
|---|---|---|---|---|
| V1 | **Rush-path "spaghetti" on the field**, colored by speed through the arc | That fast arcs and pressure co-occur while tight arcs don't — the central mechanism, drawn in field space | High | Closest thing to a signature image. Build from `03_xp_frames` tracks. Risk: clutter — needs a faint-all / bold-few treatment |
| V2 | **Drill arc vs. game arc, same axes, same scale** | The Combine measures a 2.7–3.4 yd turn at 3.5–4.6 yd/s²; the game asks for 7 yd at 4.0 yd/s. Two overlaid envelopes make the null *visual* instead of a table of r ≈ 0 | High | This is the null's one figure, and it doubles as the L1 drill-design argument. High value per unit of page |
| V3 | **xP trace over a single rush**, annotated with landmark events | Makes the frame-by-frame model legible and concrete; good "how it works" anchor | Medium | `fig04` is the base; needs annotation, not a rebuild |
| V4 | **Edge Speed Score leaderboard** with get-off / turn-speed decomposition as a stacked or dumbbell form | Who's good, and *why* — two players at the same score with opposite profiles is the interesting bit | Medium | `fig10` is a plain bar chart today. Decomposition is the upgrade |
| V5 | **Combine → game carryover, side by side**: get-off (r ≈ 0.53) next to bend (r ≈ 0) | One panel where the signal is obvious and one where it plainly isn't — the Combine verdict in a single frame | Medium | Must share axes or it's dishonest |
| V6 | **Small multiples of the top ~8 rushers' mean rush path** | Turns the score into recognizable *styles* (wide-and-fast vs. tight-and-slow) | High | Depends on X2 sample growth |
| V7 | **Pressure rate by rush-path cluster**, clusters shown as path thumbnails on the axis | Makes X3 interpretable — the axis labels *are* the shapes | High | Gated on X3 landing |
| V8 | **Projected vs. actual Edge Speed Score** (X1), with the shrinkage pulled in visibly | Honest out-of-sample performance, and shows the shrinkage doing work | Low | Standard, but required for credibility |
| V9 | **Weight-adjusted vs. raw correlations**, paired arrows per drill | Shows N3 partial-correlation work at a glance; pre-empts the body-type objection | Medium | Cheap, defensive. Likely a supporting figure |
| V10 | **Pocket proxy validation**: predicted vs. held-out actual (N2) | The methods figure that buys trust in everything downstream | Low | Supporting, but non-negotiable — N2 is the biggest attack surface |

Deliberately *not* on the list: correlation heatmaps, a table screenshot, and any figure whose caption is longer than
its message.

### Craft bar

One palette, one font, one figure size. Direct-label series instead of using legends where it fits. Annotate the
finding on the figure itself. Readable in greyscale and at half width. Every axis carries units. Use the `dataviz`
skill conventions when building X7.

---

## Writing the report

The prose is a separate workstream from the analysis, and it starts in NOW (N9), not after the modeling finishes.
Structure the document as follows; word budgets assume a notebook-style submission and get rescaled once N6 confirms
the real length limit.

| § | Section | What goes in it | Budget | When |
|---|---|---|---|---|
| 1 | **Introduction** | The question in football terms, not statistical ones: can you see a pass rusher's ability to win the corner in his Combine numbers? State up front what the data can and can't see. Close with the thesis sentence from N1 and a one-paragraph summary of what was found — no suspense. | 300–400 w | N9 skeleton → X8 prose |
| 2 | **Data & setup** | Cohort, seasons, n at each join step, the 100+/50+ rush tiers, and the pocket-proxy construction. Honest about the 30-player ceiling here so it isn't a reveal later. | 300 w | X8 |
| 3 | **How a rush is measured** | Landmarks, the arc definition, the xP model and its validation (V3, V10). This is the methods section a reviewer actually checks. | 500 w | X8, after N2/X4 |
| 4 | **Finding 1 — pressure comes from speed through the arc, not tight corners** | The lead. Mechanism first, with V1 as the hero. Effect size, not just significance. | 600 w | X8 |
| 5 | **Finding 2 — the Combine sees get-off and nothing else** | Get-off carryover (r ≈ 0.53, weight-adjusted per N3), then the bend null stated plainly with its n, its power, and what would have had to be true to detect an effect. One subsection, V2 and V5. Not a chapter. | 500 w | X8 |
| 6 | **Finding 3 — the Edge Speed Score** | Construction, reliability, leaderboard (V4), and the projection from Combine inputs if X1 lands (V8). What a team would do with it. | 500 w | X8, after X1 |
| 7 | **Limitations** | Written as a list of specific, named weaknesses with what each one does and doesn't invalidate. First draft in N9, updated as items resolve. | 400 w | N9 → X8 |
| 8 | **What the Combine should measure instead** | The payoff of §5: a concrete drill-design recommendation from the drill-vs-game arc gap (L1). Framed as a proposal, scoped by the nulls above. | 300 w | X8, gated on NOW |
| 9 | **Conclusion** | Three sentences on what changed, one on what's next. No new claims. | 150 w | X8 last |

### Limitations — the first-draft list (N9)

Write these down now, revise as the NOW items resolve. Each gets one sentence of *what it means* and one of *what it
doesn't*.

1. **Occlusion** — blockers outside the cohort are untracked, so "turned at speed" may partly mean "was already past
   his man." Known, not solvable with this data (L3); the honest limitation, not a hedge.
2. **n = 30 (42 at the 50+ tier)** — the get-off vs. turn-speed split is underpowered; player-level rankings are
   shrunken for a reason.
3. **Pocket proxy** — the QB is inferred, not tracked. N2's held-out validation is what this rests on.
4. **Bend null is a null, not a zero** — states the detectable effect size given n, so "no relationship" isn't
   overclaimed in either direction.
5. **Multiple comparisons** — 176 tests in the bend exploration. N5's pre-registration is the response; anything not
   pre-registered is labeled exploratory in the text.
6. **Single cohort / limited seasons** — persistence across seasons is untested (L2).
7. **Combine selection effects** — players who test badly at bend may never reach a 100-rush sample.

### Writing cadence

- **N9 (by Nov 11):** headings + bullets + the limitations list above, in `report/outline.md`.
- **X8 (Nov 11 → Dec 15):** sections written in order 2 → 3 → 4 → 5 → 6, then 1 → 7 → 8 → 9. Intro gets drafted early
  and *rewritten last*, once the findings are final.
- **Dec 15 → deadline:** cold read by someone who hasn't seen the analysis; cut, don't add.

---

## Decisions needed from you

1. ~~**Which story leads?**~~ **Settled (2026-10-28):** lead with the mechanism ("pressure comes from speed through
   the arc, not tight corners"), make the Combine verdict the second act (get-off carries over; bend drills don't),
   and close on the drill-design implication. The null is acknowledged in §5 with its power stated, and is not the
   headline. N1 writes this up as the thesis paragraph.
2. **Which track**, once N6 confirms the options.
3. **Is X1 (projected score) in or out?** It's the largest single piece of remaining work and the highest-variance:
   if the only real Combine signal is the 10-yd split, the projection is close to "a sprint test in a trench coat."
   Worth building anyway in my view, because it's the direct answer to the competition prompt — but it's the one item
   I'd cut first if NOW runs long.

## Risk register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| The bend null is read as "no finding" | Medium | High | Reframe as mechanism + drill-design recommendation (L1); the null is the *reason* the recommendation exists |
| The arc-speed lead evaporates under pre-registration (N5) | **High** | Medium | Expected. The story doesn't depend on it — it's upside only |
| n = 30 kills every player-level inference | Medium | High | X2 shrinkage; lean on xP (reliability 0.98) over realized pressure (0.77) |
| Pocket proxy doesn't hold out (N2) | Low | **Very high** | Find out in week 1, not week 9 — this is why N2 is first |
| Notebook assembly compresses into late December | Medium | High | Hard Dec 15 draft gate |
| Figures stay EDA-grade — competent, forgettable | **High** | High | N8 slate + the 3-hero cut; "no caption needed" test on a cold reader |
| Limitations section written last, reads as an apology | Medium | Medium | N9 drafts it first, in week 1, before the findings are final |
| The null absorbs more of the page than it's worth | Medium | Medium | §5 is budgeted at one subsection and two figures; enforced at the Dec 15 read |
