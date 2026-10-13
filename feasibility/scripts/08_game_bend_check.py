"""Extra check (not a model): does a game-side lateral-acceleration metric exist and behave like a player trait?

Per snap: p90 of s * |dpsi/dt| (same method (b) as the hoop) over frames from ball_snap to the pass/sack (<= 4 s)
with s > 2 yd/s. Per player: mean over snaps; odd/even split-half reliability.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

from common import CACHE, FEAS, md_table, write

rush = pd.read_parquet(CACHE / "pass_rush_snaps.parquet")
fr = pd.read_parquet(CACHE / "pass_rush_frames.parquet").sort_values(["game_id", "play_id", "nfl_id", "time"])
flags = pd.read_parquet(CACHE / "player_sample_flags.parquet").set_index("nfl_id")
hoop = pd.read_parquet(CACHE / "hoop_attempts.parquet")
key = ["game_id", "play_id", "nfl_id"]
END = {"pass_forward", "qb_sack", "qb_strip_sack", "pass_shovel", "run", "qb_slide", "fumble"}


def snap_metric(g: pd.DataFrame) -> float:
    ev = g.event.values
    snap = np.flatnonzero(ev == "ball_snap")
    if not len(snap):
        return np.nan
    i0 = snap[0]
    ends = [i for i in np.flatnonzero(pd.Series(ev).isin(END).values) if i > i0]
    i1 = min(ends[0] if ends else i0 + 40, i0 + 40)
    d = g.dir.values[i0:i1 + 1]
    s = g.s.values[i0:i1 + 1]
    if len(d) < 7:
        return np.nan
    w = np.abs(savgol_filter(np.unwrap(np.radians(d)), 5, 2, deriv=1, delta=0.1))
    a = (s * w)[s > 2]
    return float(np.quantile(a, .9)) if len(a) >= 5 else np.nan


m = fr.groupby(key, sort=False).apply(snap_metric, include_groups=False).rename("p90_alat").reset_index()
m = m.merge(rush[key + ["nfl_position", "time_to_pressure", "lined_up_position"]], on=key)
m = m.dropna(subset=["p90_alat"])
m["pressure"] = m.time_to_pressure.notna()
m.to_parquet(CACHE / "game_snap_alat.parquet")

# split-half reliability for DE/OLB with 100+ usable snaps
de = m[m.nfl_position.isin(["DE", "OLB"])].sort_values(key)
de["half"] = de.groupby("nfl_id").cumcount() % 2
ok = de.groupby("nfl_id").size()[lambda s: s >= 100].index
halves = de[de.nfl_id.isin(ok)].groupby(["nfl_id", "half"]).p90_alat.mean().unstack()
r = halves[0].corr(halves[1])
sb = 2 * r / (1 + r)
per = de[de.nfl_id.isin(ok)].groupby("nfl_id").p90_alat.agg(["mean", "std", "size"])
snap_sd, between_sd = de[de.nfl_id.isin(ok)].p90_alat.std(), per["mean"].std()

# pressure vs. snap metric (descriptive only)
q = pd.qcut(de.p90_alat, 5, labels=[f"Q{i}" for i in range(1, 6)])
pr = de.groupby(q, observed=True).agg(snaps=("pressure", "size"), pressure_rate=("pressure", "mean"),
                                       median_alat=("p90_alat", "median"))

fig, axs = plt.subplots(1, 2, figsize=(12, 4), constrained_layout=True)
axs[0].hist(de.p90_alat, bins=60, density=True, alpha=.6, label="game snaps (DE/OLB)")
axs[0].hist(hoop.p90_b, bins=20, density=True, alpha=.6, label="hoop attempts")
axs[0].set_xlabel("p90 lateral accel s·|dψ/dt| (yd/s²)"); axs[0].legend(); axs[0].set_title("Same metric, two settings")
axs[1].scatter(halves[0], halves[1], s=16)
lim = [halves.min().min() * .97, halves.max().max() * 1.03]
axs[1].plot(lim, lim, "k--", lw=.8)
axs[1].set_xlabel("player mean, odd snaps"); axs[1].set_ylabel("player mean, even snaps")
axs[1].set_title(f"Game split-half, {len(halves)} DE/OLB with 100+ snaps: r = {r:.2f}")
fig.savefig(FEAS / "fig8_game_alat.png", dpi=110)
plt.close(fig)

out = ["## 8. Extra check: is game bend a measurable player trait?\n",
       "Not a model — a descriptive check that the game-side metric exists and is stable. Per snap: 90th percentile "
       "of s·|dψ/dt| (hoop method (b)) from `ball_snap` to the pass/sack (≤ 4 s), frames with s > 2 yd/s.\n",
       f"- Usable snaps: {len(m):,} of {len(rush):,} pass-rush snaps.\n",
       f"- DE/OLB snap-level p90: median {de.p90_alat.median():.2f} yd/s² (IQR {de.p90_alat.quantile(.25):.2f}–"
       f"{de.p90_alat.quantile(.75):.2f}); hoop attempt p90 median {hoop.p90_b.median():.2f} "
       f"(IQR {hoop.p90_b.quantile(.25):.2f}–{hoop.p90_b.quantile(.75):.2f}).\n",
       f"- Split-half (odd vs even snaps), {len(halves)} DE/OLB with ≥ 100 usable snaps: r = {r:.2f}, "
       f"Spearman-Brown reliability of the full-sample player mean ≈ {sb:.2f}.\n",
       f"- Snap-to-snap SD {snap_sd:.2f} vs between-player SD of means {between_sd:.2f} yd/s².\n",
       "- Pressure rate by snap-level quintile of the metric (DE/OLB; descriptive, confounded by play length):\n",
       md_table(pr, floatfmt=".3f"), "\n",
       "![game alat](fig8_game_alat.png)\n"]
write("s8_game_bend.md", "\n".join(out))
