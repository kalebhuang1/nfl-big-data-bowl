"""Section 3: hoop geometry sanity check, lateral-acceleration agreement, test-retest."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.signal import savgol_filter

from common import FEAS, HOOP, OUT, load, md_table, write

DT = 0.1
OMEGA_THR = 60.0   # deg/s; frames turning faster than this are "in a lobe"
S_MIN = 2.0        # yd/s, per the plan

ct = load("combine_tracking")
h = ct[(ct.drill_name == HOOP) & (ct.entity_type == "PLAYER")].sort_values(["event_id", "time"]).reset_index(drop=True)
pl = load("players", ["nfl_id", "display_name", "nfl_position"])


def fit_circle(x, y):
    """Kasa algebraic fit, refined by geometric least squares. Returns xc, yc, R, rms residual (yd)."""
    A = np.c_[2 * x, 2 * y, np.ones_like(x)]
    b = x ** 2 + y ** 2
    xc, yc, c = np.linalg.lstsq(A, b, rcond=None)[0]
    r0 = np.sqrt(c + xc ** 2 + yc ** 2)
    res = least_squares(lambda p: np.hypot(x - p[0], y - p[1]) - p[2], [xc, yc, r0])
    xc, yc, r = res.x
    return xc, yc, r, float(np.sqrt(np.mean(res.fun ** 2)))


def omega_deg(dirs: np.ndarray, window: int = 5) -> np.ndarray:
    """Signed heading rate (deg/s) from NGS dir (clockwise-positive), unwrapped + Savitzky-Golay smoothed."""
    psi = np.degrees(np.unwrap(np.radians(dirs)))
    return savgol_filter(psi, window, 2, deriv=1, delta=DT)


def kin_alat(x, y):
    """Lateral accel from positions only: |v x a| / |v| with SG-smoothed derivatives."""
    vx, vy = savgol_filter(x, 7, 2, deriv=1, delta=DT), savgol_filter(y, 7, 2, deriv=1, delta=DT)
    ax, ay = savgol_filter(x, 7, 2, deriv=2, delta=DT), savgol_filter(y, 7, 2, deriv=2, delta=DT)
    v = np.hypot(vx, vy)
    return np.abs(vx * ay - vy * ax) / np.maximum(v, 0.5)


att_rows, frame_parts = [], []
for eid, g in h.groupby("event_id", sort=False):
    x, y, s, d = g.x.values, g.y.values, g.s.values, g.dir.values
    w = omega_deg(d)
    fast = s > S_MIN
    # (1) single circle to all s > 2 frames, as specified in the plan
    _, _, r1, rms1 = fit_circle(x[fast], y[fast])
    row = {"event_id": eid, "nfl_id": g.nfl_id.iloc[0], "draft_year": g.draft_year.iloc[0],
           "attempt": g.attempt.iloc[0], "frames": len(g), "R_single": r1, "rms_single": rms1}
    # (2) one circle per lobe: clockwise (omega > 0) and counter-clockwise (omega < 0) turning frames
    lobe = np.full(len(g), "", dtype=object)
    core = np.zeros(len(g), dtype=bool)
    for name, mask in [("cw", fast & (w > OMEGA_THR)), ("ccw", fast & (w < -OMEGA_THR))]:
        lobe[mask] = name
        if mask.any():
            core |= mask & (np.abs(w) >= 0.8 * np.abs(w[mask]).max())
        row[f"n_{name}"] = int(mask.sum())
        row[f"turn_{name}_deg"] = float(np.abs(w[mask]).sum() * DT)
        if mask.sum() >= 6:
            xc, yc, r, rms = fit_circle(x[mask], y[mask])
            row.update({f"R_{name}": r, f"rms_{name}": rms, f"xc_{name}": xc, f"yc_{name}": yc,
                        f"vmin_{name}": float(s[mask].min()), f"vmean_{name}": float(s[mask].mean())})
    att_rows.append(row)
    frame_parts.append(pd.DataFrame({"event_id": eid, "s": s, "omega": w, "lobe": lobe, "core": core,
                                     "a_kin": kin_alat(x, y), "a_col": g.a.values}))

att = pd.DataFrame(att_rows).merge(pl, on="nfl_id", how="left")
fr = pd.concat(frame_parts, ignore_index=True)

# Lateral acceleration, two (+1) ways, per frame
R_lookup = att.set_index("event_id")[["R_cw", "R_ccw"]]
fr = fr.join(R_lookup, on="event_id")
fr["R_lobe"] = np.where(fr.lobe == "cw", fr.R_cw, np.where(fr.lobe == "ccw", fr.R_ccw, np.nan))
R_fixed = float(np.nanmedian(np.r_[att.R_cw, att.R_ccw]))
fr["a_circle"] = fr.s ** 2 / fr.R_lobe                       # (a) s^2 / fitted R (per attempt & lobe)
fr["a_circle_fixed"] = np.where(fr.lobe != "", fr.s ** 2 / R_fixed, np.nan)  # (a') s^2 / pooled R
fr["a_heading"] = fr.s * np.abs(np.radians(fr.omega))        # (b) s * dpsi/dt
moving = fr.s > 1.0

# Frame-level agreement inside lobes
inl = fr[fr.lobe != ""]
cor = fr[fr.core]
frame_agree = pd.DataFrame({
    "pair": ["(a) s²/R_fit vs (b) s·dψ/dt — all lobe frames", "(a) vs (b) — apex frames only",
             "(a) vs kinematic |v×a|/|v| — all lobe frames", "(b) vs kinematic — all lobe frames",
             "(b) vs NGS `a` column — apex frames"],
    "pearson_r": [inl.a_circle.corr(inl.a_heading), cor.a_circle.corr(cor.a_heading),
                  inl.a_circle.corr(inl.a_kin), inl.a_heading.corr(inl.a_kin), cor.a_heading.corr(cor.a_col)],
    "median_ratio": [np.median(inl.a_heading / inl.a_circle), np.median(cor.a_heading / cor.a_circle),
                     np.median(inl.a_kin / inl.a_circle), np.median(inl.a_kin / inl.a_heading),
                     np.median(cor.a_col / cor.a_heading)],
})
inst_R = pd.Series({"apex": np.median(cor.s / np.radians(cor.omega.abs())),
                    "entry/exit": np.median(inl[~inl.core].s / np.radians(inl[~inl.core].omega.abs()))})

# Attempt-level p90 (frames with s > 1 for (b); lobe frames for (a))
p90 = pd.DataFrame({
    "p90_a": fr[fr.lobe != ""].groupby("event_id").a_circle.quantile(0.9),
    "p90_a_core": fr[fr.core].groupby("event_id").a_circle.quantile(0.9),
    "p90_a_fixed": fr[fr.lobe != ""].groupby("event_id").a_circle_fixed.quantile(0.9),
    "p90_b": fr[moving].groupby("event_id").a_heading.quantile(0.9),
    "p90_kin": fr[moving].groupby("event_id").a_kin.quantile(0.9),
    "p90_b_cw": fr[fr.lobe == "cw"].groupby("event_id").a_heading.quantile(0.9),
    "p90_b_ccw": fr[fr.lobe == "ccw"].groupby("event_id").a_heading.quantile(0.9),
})
att = att.merge(p90, left_on="event_id", right_index=True)
att.to_parquet(OUT.parent.parent / "cache" / "hoop_attempts.parquet")

att_agree = pd.DataFrame({
    "pair": ["p90 (a) vs (b)", "p90 (a) apex-only vs (b)", "p90 (a') fixed R vs (b)", "p90 (b) vs kinematic", "p90 (a) vs (a')"],
    "pearson_r": [att.p90_a.corr(att.p90_b), att.p90_a_core.corr(att.p90_b), att.p90_a_fixed.corr(att.p90_b), att.p90_b.corr(att.p90_kin),
                  att.p90_a.corr(att.p90_a_fixed)],
    "spearman_rho": [att.p90_a.corr(att.p90_b, "spearman"), att.p90_a_core.corr(att.p90_b, "spearman"),
                     att.p90_a_fixed.corr(att.p90_b, "spearman"),
                     att.p90_b.corr(att.p90_kin, "spearman"), att.p90_a.corr(att.p90_a_fixed, "spearman")],
})


# Test-retest ------------------------------------------------------------------------
def icc(wide: np.ndarray) -> dict:
    """ICC(1,1) one-way random and ICC(3,1) two-way consistency for an n x k array."""
    n, k = wide.shape
    gm = wide.mean()
    msr = k * ((wide.mean(1) - gm) ** 2).sum() / (n - 1)
    msc = n * ((wide.mean(0) - gm) ** 2).sum() / (k - 1)
    sst = ((wide - gm) ** 2).sum()
    msw = (sst - msr * (n - 1)) / (n * (k - 1))
    mse = (sst - msr * (n - 1) - msc * (k - 1)) / ((n - 1) * (k - 1))
    return {"ICC(1,1)": (msr - msw) / (msr + (k - 1) * msw), "ICC(3,1)": (msr - mse) / (msr + (k - 1) * mse)}


def fisher_ci(r, n):
    z, se = np.arctanh(r), 1 / np.sqrt(n - 3)
    return np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)


rr = []
two = att[att.nfl_id.isin(att.nfl_id.value_counts()[lambda v: v >= 2].index)].sort_values(["nfl_id", "attempt"])
for col in ["p90_a", "p90_a_core", "p90_a_fixed", "p90_b", "p90_kin", "vmean_cw", "vmean_ccw"]:
    wide = two.groupby("nfl_id")[col].apply(lambda v: v.values[:2]).pipe(lambda s: np.vstack(s.values))
    r = np.corrcoef(wide[:, 0], wide[:, 1])[0, 1]
    lo, hi = fisher_ci(r, len(wide))
    rr.append({"metric": col, "n_players": len(wide), "pearson_r": r, "r_95ci": f"[{lo:.2f}, {hi:.2f}]",
               **icc(wide), "mean_abs_diff": np.abs(wide[:, 0] - wide[:, 1]).mean()})
retest = pd.DataFrame(rr)

# Within-attempt split-half (cw lobe vs ccw lobe) over all attempts, as a bigger-n reliability proxy
sh = att.dropna(subset=["p90_b_cw", "p90_b_ccw"])
r_sh = sh.p90_b_cw.corr(sh.p90_b_ccw)
sb = 2 * r_sh / (1 + r_sh)
lo, hi = fisher_ci(r_sh, len(sh))

# Between-player vs within-player share of variance in p90_b (ICC over all attempts with 1+ obs is undefined; use 2+)
# ------------------------------------------------------------------------------------------
# Figures
rng = np.random.default_rng(7)
pick = rng.choice(att.event_id.values, 6, replace=False)
fig, axs = plt.subplots(2, 3, figsize=(13, 7.5), constrained_layout=True)
for ax, eid in zip(axs.flat, pick):
    g = h[h.event_id == eid]
    a = att.set_index("event_id").loc[eid]
    sc = ax.scatter(g.x, g.y, c=g.s, cmap="viridis", vmin=0, vmax=7, s=14)
    ax.plot(g.x.iloc[0], g.y.iloc[0], marker="^", color="crimson", ms=9, label="start")
    ax.plot(g.x.iloc[-1], g.y.iloc[-1], marker="s", color="black", ms=7, label="end")
    for lb, col in [("cw", "tab:red"), ("ccw", "tab:blue")]:
        if not np.isnan(a[f"R_{lb}"]):
            ax.add_patch(plt.Circle((a[f"xc_{lb}"], a[f"yc_{lb}"]), a[f"R_{lb}"], fill=False, ls="--", color=col, lw=1))
    ax.set_aspect("equal")
    ax.set_title(f"{a.display_name} ({a.nfl_position}, {a.draft_year}) att {a.attempt}\n"
                 f"R_cw={a.R_cw:.2f}  R_ccw={a.R_ccw:.2f} yd", fontsize=9)
    ax.set_xlabel("x (yd)"); ax.set_ylabel("y (yd)")
axs.flat[0].legend(fontsize=7, loc="lower right")
fig.colorbar(sc, ax=axs, label="speed s (yd/s)", shrink=0.8)
fig.suptitle("RUN_THE_HOOP_DRILL: 6 random attempts (dashed = per-lobe fitted circles; red cw, blue ccw)")
fig.savefig(FEAS / "fig3a_hoop_paths.png", dpi=110)
plt.close(fig)

fig, axs = plt.subplots(1, 3, figsize=(15, 4.3), constrained_layout=True)
rb = np.linspace(0, 9, 73)
axs[0].hist(att.R_single.clip(upper=8.9), bins=rb, alpha=.6, label="single circle (all s>2; >9 yd clipped)")
axs[0].hist(att.R_cw, bins=rb, alpha=.6, label="cw lobe")
axs[0].hist(att.R_ccw, bins=rb, alpha=.6, label="ccw lobe")
axs[0].set_xlabel("fitted radius (yd)"); axs[0].legend(fontsize=8); axs[0].set_title("Fitted radius per attempt")
axs[1].hist(att.rms_single, bins=25, alpha=.6, label="single circle")
axs[1].hist(np.r_[att.rms_cw, att.rms_ccw], bins=25, alpha=.6, label="per lobe")
axs[1].set_xlabel("RMS radial residual (yd)"); axs[1].legend(fontsize=8); axs[1].set_title("Circle-fit residual")
axs[2].scatter(att.p90_a, att.p90_b, s=14)
lim = [min(att.p90_a.min(), att.p90_b.min()) * .95, max(att.p90_a.max(), att.p90_b.max()) * 1.05]
axs[2].plot(lim, lim, "k--", lw=.8)
axs[2].set_xlabel("p90 a_lat, (a) s²/R_fit (yd/s²)"); axs[2].set_ylabel("p90 a_lat, (b) s·dψ/dt (yd/s²)")
axs[2].set_title(f"Attempt-level agreement (r = {att.p90_a.corr(att.p90_b):.2f})")
fig.savefig(FEAS / "fig3b_hoop_radius_alat.png", dpi=110)
plt.close(fig)

fig, ax = plt.subplots(figsize=(5.2, 4.8), constrained_layout=True)
for nid, g in two.groupby("nfl_id"):
    ax.plot([1, 2], g.p90_b.values[:2], marker="o", alpha=.8, label=g.display_name.iloc[0])
ax.set_xticks([1, 2], ["attempt A", "attempt B"]); ax.set_ylabel("p90 a_lat (b) (yd/s²)")
ax.set_title(f"Hoop test-retest, n = {two.nfl_id.nunique()} players"); ax.legend(fontsize=6.5, ncol=2)
fig.savefig(FEAS / "fig3c_hoop_retest.png", dpi=110)
plt.close(fig)

# ------------------------------------------------------------------------------------------
desc = lambda c: att[c].describe()[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]]
geo = pd.DataFrame({c: desc(c) for c in ["R_single", "rms_single", "R_cw", "rms_cw", "R_ccw", "rms_ccw",
                                         "turn_cw_deg", "turn_ccw_deg", "vmin_cw", "vmin_ccw"]}).T
by_year = att.groupby("draft_year")[["R_cw", "R_ccw", "xc_cw", "yc_cw", "xc_ccw", "yc_ccw"]].median()
cv_cw, cv_ccw = att.R_cw.std() / att.R_cw.mean(), att.R_ccw.std() / att.R_ccw.mean()
both_dirs = int(((att.turn_cw_deg > 90) & (att.turn_ccw_deg > 90)).sum())
lat_desc = att[["p90_a", "p90_a_core", "p90_a_fixed", "p90_b", "p90_kin"]].describe().T

out = ["## 3. Hoop geometry sanity check\n",
       "![hoop paths](fig3a_hoop_paths.png)\n",
       "**The hoop drill is a figure-8, not a single circle.** Players start near the left hoop, run a clockwise loop "
       "around the right hoop, cross back, run a counter-clockwise loop around the left hoop, then sprint out "
       "(peak speed is on that exit straight, not in the turns). A single circle fitted to all s > 2 frames is "
       "therefore a poor model; frames were instead split into lobes by the sign of the smoothed heading rate "
       f"(|dψ/dt| > {OMEGA_THR:.0f}°/s, s > {S_MIN} yd/s) and a circle fitted to each lobe.\n",
       f"- Attempts with > 90° of fast turning (s > 2, |dψ/dt| > 60°/s) in **both** directions: {both_dirs} / {len(att)}\n",
       "### Fitted radius and residual (yd)\n", md_table(geo), "\n",
       f"- Coefficient of variation of R across attempts: cw {cv_cw:.1%}, ccw {cv_ccw:.1%}. "
       f"Pooled median lobe R = **{R_fixed:.2f} yd**.\n",
       "- Median fitted centres and radius by combine year (checks whether the course moved):\n",
       md_table(by_year), "\n",
       "![radius and agreement](fig3b_hoop_radius_alat.png)\n",
       "### Lateral acceleration two ways\n",
       "(a) s² / R (R fitted per attempt and lobe, lobe frames only); (a′) s² / pooled R; "
       "(b) s · dψ/dt with dir unwrapped and Savitzky-Golay smoothed (window 5, ~0.5 s); "
       "plus a position-only check |v×a|/|v| from smoothed x,y derivatives.\n",
       "Frame-level, inside lobes (apex = frames turning at >= 80% of that lobe's peak rate):\n",
       md_table(frame_agree, index=False), "\n",
       f"Median instantaneous radius s / |dψ/dt|: apex {inst_R['apex']:.2f} yd vs entry/exit "
       f"{inst_R['entry/exit']:.2f} yd (fitted circle {R_fixed:.2f} yd). Players do not run a constant-radius arc: the "
       "path is close to the fitted circle only at the apex, and is much straighter on entry/exit, which is also where "
       "they are fastest. s²/R_fit therefore overstates lateral acceleration on entry/exit, and those frames dominate "
       "its 90th percentile. The ccw lobe is also a worse circle (it is stitched from the start arc and the final arc; "
       "see rms_ccw), which inflates (a) further there.\n",
       "Attempt-level 90th percentile:\n", md_table(att_agree, index=False), "\n",
       "Distribution of attempt p90 (yd/s²):\n", md_table(lat_desc), "\n",
       "### Combine-year effect\n",
       "2023–24 combine positions are stored on a 1/30-yd (0.1 ft) grid; 2025 positions are full precision, which "
       "suggests the 2025 tracking was processed differently. Hoop metrics by year:\n",
       md_table(att.groupby("draft_year")[["p90_b", "p90_kin", "p90_a", "vmin_cw", "vmin_ccw", "R_cw"]].mean().T),
       "\n",
       f"p90 (b) is {att[att.draft_year < 2025].p90_b.mean() - att[att.draft_year == 2025].p90_b.mean():.2f} yd/s² "
       f"lower in 2025, about one between-player SD ({att.p90_b.std():.2f}). Standardise hoop metrics within draft "
       "year before pooling.\n",
       "### Test-retest\n",
       md_table(retest, index=False), "\n",
       f"Within-attempt split-half (p90 (b) in cw lobe vs ccw lobe, n = {len(sh)} attempts): r = {r_sh:.2f} "
       f"[{lo:.2f}, {hi:.2f}], Spearman-Brown full-attempt reliability ≈ {sb:.2f}. Mean cw − ccw difference "
       f"= {(sh.p90_b_cw - sh.p90_b_ccw).mean():.2f} yd/s².\n",
       "![retest](fig3c_hoop_retest.png)\n"]
write("s3_hoop.md", "\n".join(out))
