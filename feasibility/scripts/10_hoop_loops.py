"""Round 2, task 1: hoop reliability from the figure-8 (clockwise loop vs counter-clockwise loop).

Lateral acceleration = s * |d(dir)/dt| (dir unwrapped, Savitzky-Golay smoothed). Combine metrics are z-scored within
draft year before any correlation. No combine-vs-game or outcome analysis.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

from common import FEAS, HOOP, load, md_table, write

DT = 0.1
W_THR = 45.0     # deg/s: a frame is "turning" above this heading rate
S_FLOOR = 2.0    # yd/s: hoop apex speeds are ~2.2-2.4 yd/s, so the outline's 3 yd/s floor is too high here
S_OUTLINE = 3.0

ct = load("combine_tracking")
h = ct[(ct.drill_name == HOOP) & (ct.entity_type == "PLAYER")].sort_values(["event_id", "time"])


def omega(dirs: np.ndarray) -> np.ndarray:
    return savgol_filter(np.degrees(np.unwrap(np.radians(dirs))), 5, 2, deriv=1, delta=DT)


def runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """Contiguous True runs as (start, end_inclusive)."""
    d = np.diff(np.r_[0, mask.astype(int), 0])
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def loop_features(s, w, i0, i1) -> dict:
    seg_s, seg_w = s[i0:i1 + 1], np.abs(w[i0:i1 + 1])
    a = seg_s * np.radians(seg_w)
    turn = float(seg_w.sum() * DT)
    drop = float(seg_s[0] - seg_s.min())
    fast = seg_s >= S_FLOOR
    return {
        "p90_alat": float(np.quantile(a[fast], .9)) if fast.sum() >= 3 else np.nan,
        "mean_speed": float(seg_s.mean()),
        "entry_speed": float(seg_s[0]),
        "min_speed": float(seg_s.min()),
        "speed_drop": drop,
        "drop_per_100deg": 100 * drop / turn,
        "loop_time": (i1 - i0 + 1) * DT,
        "turn_deg": turn,
        "share_frames_below_3": float(np.mean(seg_s < S_OUTLINE)),
        "p90_alat_floor3": float(np.quantile(a[seg_s >= S_OUTLINE], .9)) if (seg_s >= S_OUTLINE).sum() >= 3 else np.nan,
    }


rows = []
for eid, g in h.groupby("event_id", sort=False):
    s, w = g.s.values, omega(g.dir.values)
    cw = [r for r in runs((w > W_THR) & (s > 1)) if r[1] - r[0] >= 4]
    if not cw:
        continue
    cw = max(cw, key=lambda r: r[1] - r[0])                       # the full right-hoop loop
    ccw = [r for r in runs((w < -W_THR) & (s > 1)) if r[0] > cw[1] and r[1] - r[0] >= 4]
    if not ccw:
        continue
    ccw = max(ccw, key=lambda r: r[1] - r[0])                     # the left-hoop loop after the crossover
    base = {"event_id": eid, "nfl_id": g.nfl_id.iloc[0], "draft_year": g.draft_year.iloc[0]}
    rows.append({**base, "loop": "cw", **loop_features(s, w, *cw)})
    rows.append({**base, "loop": "ccw", **loop_features(s, w, *ccw)})

L = pd.DataFrame(rows)
n_att = h.event_id.nunique()
n_ok = L.event_id.nunique()
FEATS = ["p90_alat", "mean_speed", "speed_drop", "drop_per_100deg", "loop_time", "entry_speed"]

# one value per player x loop (mean over attempts), then z-score within draft year x loop
P = L.groupby(["nfl_id", "draft_year", "loop"])[FEATS].mean().reset_index()
Z = P.copy()
for f in FEATS:
    Z[f] = P.groupby(["draft_year", "loop"])[f].transform(lambda v: (v - v.mean()) / v.std())
zw = Z.pivot_table(index="nfl_id", columns="loop", values=FEATS)

res = []
for f in FEATS:
    pair = zw[f].dropna()
    r = pair.cw.corr(pair.ccw)
    sb = 2 * r / (1 + r) if r > -1 else np.nan
    # between-player spread: pooled within-year SD / mean, on the full-attempt value (mean of the two loops)
    full = P.groupby(["nfl_id", "draft_year"])[f].mean().reset_index()
    by = full.groupby("draft_year")[f]
    spread = float(np.sqrt((by.var() * (by.count() - 1)).sum() / (by.count() - 1).sum()) / full[f].mean())
    res.append({"feature": f, "players": len(pair), "r_cw_ccw": r, "spearman_brown": sb,
                "between_sd_pct_mean": spread, "cw_mean": P[P.loop == "cw"][f].mean(),
                "ccw_mean": P[P.loop == "ccw"][f].mean()})
R = pd.DataFrame(res)

# Secondary check: attempt-to-attempt retest on the clockwise loop (only players with 2 attempts)
LZ = L.copy()
for f in FEATS:
    LZ[f] = L.groupby(["draft_year", "loop"])[f].transform(lambda v: (v - v.mean()) / v.std())
two = LZ[LZ.loop.eq("cw") & LZ.nfl_id.isin(LZ[LZ.loop.eq("cw")].nfl_id.value_counts()[lambda v: v >= 2].index)]
two = two.sort_values(["nfl_id", "event_id"]).groupby("nfl_id").head(2)
two["k"] = two.groupby("nfl_id").cumcount()
rt = two.pivot(index="nfl_id", columns="k", values=FEATS)
R["retest_r_cw (n)"] = [f"{rt[f][0].corr(rt[f][1]):.2f} ({len(rt)})" for f in FEATS]
R["flag"] = np.where(R.between_sd_pct_mean < .10, "spread<10% ", "") + np.where(R.spearman_brown < .6, "rel<0.6", "")
R["flag"] = R.flag.str.strip().replace("", "ok")

fig, ax = plt.subplots(figsize=(6.4, 4.6), constrained_layout=True)
ax.axvspan(0, .10, color="tab:red", alpha=.08)
ax.axhspan(-1, .6, color="tab:red", alpha=.08)
for i, (_, r) in enumerate(R.sort_values("spearman_brown").iterrows()):
    ax.scatter(r.between_sd_pct_mean, r.spearman_brown, s=40, color="tab:blue")
    ax.annotate(r.feature, (r.between_sd_pct_mean, r.spearman_brown), xytext=(6, -10 if i % 2 else 4),
                textcoords="offset points", fontsize=8)
ax.set_xlabel("between-player SD as % of mean (within draft year)")
ax.set_ylabel("Spearman-Brown reliability (cw vs ccw loop)")
ax.set_xlim(0, max(.45, R.between_sd_pct_mean.max() * 1.15)); ax.set_ylim(min(-.2, R.spearman_brown.min() - .1), 1)
ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
ax.set_title("Hoop loop features: spread vs reliability\n(shaded = fails a threshold)")
fig.savefig(FEAS / "fig9a_hoop_loop_reliability.png", dpi=110)
plt.close(fig)

fmt = R.assign(between_sd_pct_mean=R.between_sd_pct_mean.map("{:.1%}".format))
desc = L.groupby("loop")[["turn_deg", "loop_time", "entry_speed", "min_speed", "share_frames_below_3"]].median()
floor3 = L.groupby("loop").p90_alat_floor3.apply(lambda v: v.notna().mean())
out = ["### 9.1 Hoop reliability from the figure-8\n",
       f"Each attempt was split into its clockwise loop (the right hoop: the longest run of frames turning clockwise "
       f"faster than {W_THR:.0f}°/s) and its counter-clockwise loop (the longest counter-clockwise run after the "
       "crossover; the short counter-clockwise arc right after the start is not used). "
       f"Both loops were found in {n_ok} of {n_att} attempts. Values are averaged over attempts for the "
       f"{P.nfl_id.nunique()} players, z-scored within draft year and loop direction, then the clockwise value is "
       "correlated with the counter-clockwise value across players. Spearman-Brown steps that up to the reliability of "
       "a full attempt (both loops).\n",
       "Loop shape (medians):\n", md_table(desc), "\n",
       "**The two loops are not the same task.** The clockwise loop is a full turn at low speed; the "
       "counter-clockwise loop after the crossover is a shorter, faster arc that feeds the exit sprint (the rest of "
       "the left hoop is run while still accelerating from the start). So cw vs ccw is closer to a two-drill "
       "comparison than a true split-half, and will understate reliability. The last column adds the "
       "attempt-to-attempt retest of the clockwise loop for the players who ran the hoop twice.\n",
       f"**Speed floor:** a median {desc.loc['cw', 'share_frames_below_3']:.0%} of clockwise-loop frames, including "
       "the apex, are below the outline's 3 yd/s floor. With that floor the clockwise p90 can still be computed for "
       f"{floor3['cw']:.0%} of loops, but only from the entry and exit frames, so it no longer describes the turn. "
       f"The hoop therefore uses a {S_FLOOR:.0f} yd/s floor.\n",
       "Feature definitions: p90_alat = 90th percentile of s·|dψ/dt| over loop frames with s ≥ 2; speed_drop = entry "
       "speed − minimum speed; drop_per_100deg = speed_drop per 100° of heading change in the loop; loop_time = loop "
       "duration (s).\n",
       md_table(fmt, index=False, floatfmt=".2f"), "\n",
       "![hoop loop reliability](fig9a_hoop_loop_reliability.png)\n"]
write("s9a_hoop_loops.md", "\n".join(out))
