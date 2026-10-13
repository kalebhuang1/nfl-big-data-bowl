"""Round 2, task 2: curved DL/LB drills (coverage + within-drill reliability of lateral accel) and 40-yd get-off.

Reliability only: no drill is correlated with the hoop, with game data, or with any outcome.
Combine metrics are z-scored within draft year before correlating attempts.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

from common import FEAS, HOOP, load, md_table, write

DT = 0.1
W_THR, S_FLOOR = 45.0, 2.0
CURVED_DEG = 90.0  # a drill counts as curved if its median attempt has a sustained turn of >= 90 degrees at speed

ct = load("combine_tracking")
ct = ct[ct.entity_type == "PLAYER"].sort_values(["event_id", "time"])
pl = load("players", ["nfl_id", "nfl_position"])
ct = ct.merge(pl, on="nfl_id", how="left")
EDGE = ["DE", "OLB"]


def runs(mask):
    d = np.diff(np.r_[0, mask.astype(int), 0])
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def icc1(a: np.ndarray, b: np.ndarray) -> float:
    x = np.c_[a, b]
    n, k = x.shape
    msr = k * ((x.mean(1) - x.mean()) ** 2).sum() / (n - 1)
    msw = ((x - x.mean(1, keepdims=True)) ** 2).sum() / (n * (k - 1))
    return (msr - msw) / (msr + (k - 1) * msw)


def retest(df: pd.DataFrame, col: str) -> dict:
    """First two attempts per player, z-scored within draft year; Pearson r and ICC(1,1)."""
    d = df.dropna(subset=[col]).copy()
    d["z"] = d.groupby("draft_year")[col].transform(lambda v: (v - v.mean()) / v.std())
    d = d.sort_values(["nfl_id", "time0"]).groupby("nfl_id").head(2)
    d["k"] = d.groupby("nfl_id").cumcount()
    w = d.pivot(index="nfl_id", columns="k", values="z")
    w = w.dropna() if 1 in w.columns else w.iloc[0:0]
    if len(w) < 5:
        return {"retest_n": len(w), "retest_r": np.nan, "ICC(1,1)": np.nan}
    return {"retest_n": len(w), "retest_r": w[0].corr(w[1]), "ICC(1,1)": icc1(w[0].values, w[1].values)}


# ---- curved-path search over DL / LB drills -------------------------------------------------------------
rows = []
front = ct[ct.drill_type.isin(["SKILL_DRILLS_DL", "SKILL_DRILLS_LB"])]
for eid, g in front.groupby("event_id", sort=False):
    s = g.s.values
    w = savgol_filter(np.degrees(np.unwrap(np.radians(g.dir.values))), 5, 2, deriv=1, delta=DT) if len(g) >= 5 else np.zeros(len(g))
    best, best_sign = 0.0, 0
    for sign in (1, -1):
        for i0, i1 in runs((sign * w > W_THR) & (s >= S_FLOOR)):
            turn = np.abs(w[i0:i1 + 1]).sum() * DT
            if turn > best:
                best, best_sign = turn, sign
    a = s * np.radians(np.abs(w))
    fast = (s >= S_FLOOR) & (np.abs(w) > W_THR)
    rows.append({"event_id": eid, "drill_type": g.drill_type.iloc[0], "drill_name": g.drill_name.iloc[0],
                 "nfl_id": g.nfl_id.iloc[0], "draft_year": g.draft_year.iloc[0], "time0": g.time.iloc[0],
                 "nfl_position": g.nfl_position.iloc[0], "sustained_turn_deg": best, "turn_sign": best_sign,
                 "p90_alat": float(np.quantile(a[fast], .9)) if fast.sum() >= 3 else np.nan})
A = pd.DataFrame(rows)

drills = A.groupby(["drill_type", "drill_name"]).agg(
    attempts=("event_id", "size"), players=("nfl_id", "nunique"),
    edge_players=("nfl_id", lambda v: A.loc[v.index][A.loc[v.index].nfl_position.isin(EDGE)].nfl_id.nunique()),
    median_sustained_turn=("sustained_turn_deg", "median"),
    share_attempts_turn90=("sustained_turn_deg", lambda v: (v >= CURVED_DEG).mean()),
    alat_computable=("p90_alat", lambda v: v.notna().mean()))
drills["curved"] = drills.median_sustained_turn >= CURVED_DEG
curved = drills[drills.curved].index

rel_rows = []
for dt, dn in curved:
    d = A[(A.drill_type == dt) & (A.drill_name == dn)]
    apg = d.groupby("nfl_id").size()
    same_dir = d.sort_values("time0").groupby("nfl_id").turn_sign.apply(lambda v: v.iloc[0] == v.iloc[1] if len(v) > 1 else np.nan).dropna()
    rel_rows.append({"drill_type": dt.replace("SKILL_DRILLS_", ""), "drill": dn, "players": d.nfl_id.nunique(),
                     "draft_years": ",".join(map(str, sorted(d.draft_year.unique()))),
                     "edge_players": d[d.nfl_position.isin(EDGE)].nfl_id.nunique(),
                     "attempts/player": " · ".join(f"{k}:{v}" for k, v in apg.value_counts().sort_index().items()),
                     **retest(d, "p90_alat"),
                     "retest pairs turning same way": f"{same_dir.mean():.0%}" if len(same_dir) else "–"})
REL = pd.DataFrame(rel_rows)

# What do the curved DL drills actually look like? (4 attempts each, heading arrows every 0.5 s)
show = [(dt, dn) for dt, dn in curved if dt == "SKILL_DRILLS_DL" and dn != HOOP]
fig, axs = plt.subplots(len(show), 4, figsize=(15, 3.6 * len(show)), constrained_layout=True, squeeze=False)
for r, (dt, dn) in enumerate(show):
    d = ct[(ct.drill_type == dt) & (ct.drill_name == dn)]
    for c, eid in enumerate(d.event_id.unique()[:4]):
        g = d[d.event_id == eid]
        ax = axs[r, c]
        sc = ax.scatter(g.x, g.y, c=g.s, s=8, cmap="viridis", vmin=0, vmax=8)
        ax.plot(g.x.iloc[0], g.y.iloc[0], "^", color="crimson")
        q = g.iloc[::5]
        ax.quiver(q.x, q.y, np.sin(np.radians(q.dir)), np.cos(np.radians(q.dir)), scale=25, width=.004)
        ax.set_aspect("equal"); ax.set_title(dn if c == 0 else "", fontsize=8, loc="left")
fig.colorbar(sc, ax=axs, label="speed (yd/s)", shrink=.6)
fig.savefig(FEAS / "fig9b_curved_drills.png", dpi=90)
plt.close(fig)

# ---- 40-yard dash get-off ------------------------------------------------------------------------------------
f40 = ct[ct.drill_name == "FORTY_YARD_DASH"]
gro = []
for eid, g in f40.groupby("event_id", sort=False):
    s, x, y = g.s.values, g.x.values, g.y.values
    row = {"event_id": eid, "nfl_id": g.nfl_id.iloc[0], "draft_year": g.draft_year.iloc[0], "time0": g.time.iloc[0],
           "nfl_position": g.nfl_position.iloc[0], "first_s": s[0]}
    above = np.flatnonzero(s >= 1.0)
    if s[0] >= 1.0 or not len(above):          # already past the anchor in the first frame -> onset not observed
        gro.append(row)
        continue
    i = above[0]
    frac = (1.0 - s[i - 1]) / (s[i] - s[i - 1])  # interpolate the s = 1 yd/s crossing
    t = np.arange(len(s)) * DT
    t0 = t[i - 1] + frac * DT
    tt = np.arange(t0, t0 + 0.5 + 1e-9, 0.01)
    if tt[-1] > t[-1]:
        gro.append(row)
        continue
    xi, yi = np.interp(tt, t, x), np.interp(tt, t, y)
    acc = np.gradient(savgol_filter(s, 5, 2), DT)
    win = (t >= t0) & (t <= t0 + 0.5)
    row.update({"dist_0p5": float(np.hypot(xi[-1] - xi[0], yi[-1] - yi[0])),
                "speed_0p5": float(np.interp(t0 + 0.5, t, s)),
                "peak_accel": float(acc[win].max()), "peak_a_col": float(g.a.values[win].max())})
    gro.append(row)
G = pd.DataFrame(gro)
cr = load("combine_results", ["nfl_id", "ten_yd_split", "forty"])
g_rows = []
for label, sub in [("DE/OLB", G[G.nfl_position.isin(EDGE)]), ("all positions", G)]:
    for col in ["dist_0p5", "speed_0p5", "peak_accel", "peak_a_col"]:
        sd = sub.dropna(subset=[col])
        g_rows.append({"group": label, "metric": col, "players_with_metric": sd.nfl_id.nunique(),
                       "mean": sd[col].mean(),
                       "between_sd_pct_mean": sd.groupby("nfl_id")[col].mean().std() / sd[col].mean(),
                       **retest(sub, col)})
GR = pd.DataFrame(g_rows)
edge_ids = set(pl[pl.nfl_position.isin(EDGE)].nfl_id)
cov40 = {
    "DE/OLB in cohort": len(edge_ids),
    "DE/OLB with 40 tracking": G[G.nfl_position.isin(EDGE)].nfl_id.nunique(),
    "DE/OLB with 2+ tracked 40s": int((G[G.nfl_position.isin(EDGE)].groupby("nfl_id").size() >= 2).sum()),
    "DE/OLB with official ten_yd_split": int(cr[cr.nfl_id.isin(edge_ids)].ten_yd_split.notna().sum()),
    "40 attempts (all) whose first frame is already ≥ 1 yd/s (onset not seen)": f"{(G.first_s >= 1).mean():.1%}",
}

fmt = lambda df, cols: df.assign(**{c: df[c].map("{:.1%}".format) for c in cols})
out = ["### 9.2 Other combine drills\n",
       "**Curved DL/LB drills.** For every attempt, the longest stretch of continuous turning in one direction faster "
       f"than {W_THR:.0f}°/s at s ≥ {S_FLOOR:.0f} yd/s was found. A drill counts as curved if its median attempt "
       f"turns at least {CURVED_DEG:.0f}° in one such stretch.\n",
       md_table(fmt(drills.reset_index(), ["share_attempts_turn90", "alat_computable"]).set_index(["drill_type", "drill_name"])
                .sort_values("median_sustained_turn", ascending=False), floatfmt=".1f"), "\n",
       f"Curved drills other than the hoop: {', '.join(f'`{d}`' for _, d in curved if d != HOOP) or 'none'}.\n",
       "![curved drills](fig9b_curved_drills.png)\n",
       "Visual check of the plots above:\n",
       "- `BACK_PEDAL_AND_REACT` (DL) is a genuine arc: a U-turn of roughly 3 yd radius at about 4 yd/s, wider and "
       "faster than the hoop.\n",
       "- `SHORT_ZONE_BREAK_FLAT_WHEEL` is a genuine large-radius wheel, but only 20 players ran it.\n",
       "- `FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION` is mostly sharp direction changes plus a final break, so it "
       "is not a bend drill.\n",
       "- The two LB drills have 4 players each.\n",
       "Reliability of p90 lateral acceleration within each curved drill. This uses the first two attempts per "
       "player, z-scored within draft year. For comparison, the hoop row uses the same whole-attempt definition "
       "(turning frames at s ≥ 2 anywhere in the attempt), so it differs from the clockwise-loop value in 9.1.\n",
       md_table(REL, index=False), "\n",
       "Apart from the hoop (10 repeaters) and the DL back-pedal drill (3), every curved drill was run once per "
       "player, so reliability cannot be estimated for them. The hoop's \"same way\" share is low because this "
       "generic definition picks whichever single-direction stretch is longest. The hoop's 2 yd/s floor sometimes "
       "splits the slow clockwise apex, so that stretch is not always the clockwise loop.\n",
       "**40-yard dash get-off.** The tracked 40 starts with the player already moving (first-frame speed median "
       f"{G.first_s.median():.2f} yd/s), so the start is anchored at the interpolated moment speed reaches 1 yd/s. "
       "Get-off = distance covered and speed in the next 0.5 s, and peak acceleration in that window "
       "(from smoothed speed, and from the NGS `a` column).\n",
       md_table(pd.Series(cov40).rename("value").to_frame()), "\n",
       md_table(fmt(GR, ["between_sd_pct_mean"]), index=False), "\n"]
write("s9b_drills.md", "\n".join(out))
