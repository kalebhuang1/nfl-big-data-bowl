"""Link A at the snap level: do tighter / faster turns go with pressure?

Circularity: getting to the QB requires turning toward him, so bend measured over the whole rush partly *is* the
pressure. The landmark design measures features only in [0, T] on rushes still alive at T (no pressure, pass, sack
or scramble yet) and asks whether they predict pressure after T.
Reported per feature: pooled r with pressure, within-player r (feature and outcome demeaned by player), AUC, and a
linear-probability coefficient (pressure percentage points per SD) with player fixed effects, down / distance /
play-action controls and player-clustered standard errors.
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.metrics import roc_auc_score

from common import KEY, load, md, rush_sustained, write

S = load("eda_snaps")
S["y"] = S.pressure.astype(int)
FEATS = {
    "bend_p90": "bend: 90th pct lateral accel (yd/s²)",
    "tight_kappa": "turn tightness: 90th pct curvature",
    "turn_speed": "speed through the turn",
    "speed_loss": "speed lost into the tightest point",
    "turn_deg": "degrees turned inside",
    "dist_p": "distance to pocket proxy at T",
    "close_p": "closing speed toward pocket at T",
    "depth": "depth past LOS at T",
    "aim_err": "heading error vs pocket at T (deg)",
}
GETOFF = {"speed_0p5": "get-off: speed at 0.5 s", "player_get_off": "get-off: player_get_off (s)"}


def assoc(d: pd.DataFrame, col: str) -> dict:
    d = d[[col, "y", "nfl_id", "down", "yards_to_go", "play_action"]].dropna()
    if len(d) < 200 or d.y.sum() < 20:
        return {}
    z = (d[col] - d[col].mean()) / d[col].std()
    wf = z - z.groupby(d.nfl_id).transform("mean")
    wy = d.y - d.y.groupby(d.nfl_id).transform("mean")
    m = fe_ols("y ~ z", d.assign(z=z))
    lo, hi = 100 * m.conf_int().loc["z"]
    return {"snaps": len(d), "pressure": d.y.mean(), "r": np.corrcoef(z, d.y)[0, 1],
            "r_within": np.corrcoef(wf, wy)[0, 1], "AUC": roc_auc_score(d.y, d[col]),
            "pp_per_SD": 100 * m.params["z"], "pp_95": f"{lo:+.1f} to {hi:+.1f}", "p": m.pvalues["z"]}


def fe_ols(formula: str, d: pd.DataFrame):
    """Linear probability model with player fixed effects + context, SEs clustered by player."""
    d = d.assign(play_action=d.play_action.astype(int))
    return smf.ols(f"{formula} + C(nfl_id) + C(down) + yards_to_go + play_action", data=d).fit(
        cov_type="cluster", cov_kwds={"groups": d.nfl_id.astype("category").cat.codes})


def table(prefix: str, rows: pd.DataFrame, feats: dict) -> pd.DataFrame:
    out = []
    for c, label in feats.items():
        col = f"{prefix}{c}" if prefix and c not in GETOFF else c
        if col in rows:
            out.append({"feature": label, **assoc(rows, col)})
    return pd.DataFrame(out).dropna(subset=["r"])


lines = ["# Link A, snap level: turning and pressure\n",
         "r = correlation with pressure (0/1). r_within = same after removing each player's average (so it compares a "
         "rusher's own good and bad snaps). pp_per_SD = change in pressure probability (percentage points) per 1 SD of "
         "the feature, from a linear model with player fixed effects + down, distance and play action, SEs clustered "
         "by player. AUC 0.5 = no signal (below 0.5 = higher values mean *less* pressure).\n"]

full = table("full_", S, FEATS)
lines += ["## A. Naive: features over the whole rush (circular)\n",
          "Uses frames up to the pressure itself, so it is inflated by construction.\n",
          md(full, index=False, floatfmt=".3f"), "\n"]

res = {}
for T in (1.5, 2.0, 2.5):
    alive = S[S[f"L{T}_dist_p"].notna()]
    res[T] = table(f"L{T}_", alive, {**FEATS, **GETOFF})
    lines += [f"## B. Landmark T = {T} s (features from [0, {T}], pressure after {T} s)\n",
              f"{len(alive):,} rushes alive at {T} s; {alive.pressure.mean():.1%} end in pressure.\n",
              md(res[T], index=False, floatfmt=".3f"), "\n"]

# turn present vs not, and "tight without losing speed" at T = 2.0
T = 2.0
a = S[S[f"L{T}_dist_p"].notna()].copy()
a["turned"] = a[f"L{T}_turn_frames"] >= 3
tp = a.groupby("turned").agg(snaps=("y", "size"), pressure=("y", "mean"))
t = a[a.turned].copy()
t["tightness"] = pd.qcut(t[f"L{T}_tight_kappa"], 3, labels=["wide", "mid", "tight"])
t["speed kept"] = pd.qcut(t[f"L{T}_speed_loss"].rank(method="first"), 3, labels=["kept most", "mid", "lost most"])
grid = t.pivot_table(index="tightness", columns="speed kept", values="y", aggfunc="mean", observed=False)
gridn = t.pivot_table(index="tightness", columns="speed kept", values="y", aggfunc="size", observed=False)
lines += [f"## C. Tight turn without losing speed (T = {T} s)\n",
          "Pressure rate by whether a ≥ 0.3 s inside turn (≥ 20°/s at ≥ 3 yd/s past the LOS) happened by T:\n",
          md(tp, floatfmt=".3f"), "\n",
          "Among rushes with a turn: pressure rate after T, by turn tightness × speed lost (terciles):\n",
          md(grid, floatfmt=".3f"), "\n", "Snaps per cell:\n", md(gridn, floatfmt=".0f"), "\n"]

# interaction model: does tightness pay off more when speed is kept?
m = fe_ols("y ~ zk * zl", t.assign(
    zk=(t[f"L{T}_tight_kappa"] - t[f"L{T}_tight_kappa"].mean()) / t[f"L{T}_tight_kappa"].std(),
    zl=(t[f"L{T}_speed_loss"] - t[f"L{T}_speed_loss"].mean()) / t[f"L{T}_speed_loss"].std()))
co = pd.DataFrame({"pp": 100 * m.params, "p": m.pvalues}).loc[["zk", "zl", "zk:zl"]]
co.index = ["tightness (per SD)", "speed lost (per SD)", "tightness × speed lost"]
lines += ["Linear probability model, turn snaps only, player FE + controls (pp = percentage points per SD):\n", md(co, floatfmt=".3f"), "\n"]

# get-off × bend: are they separate?
lines += ["## D. Are get-off and bend separate on a snap?\n"]
cc = a[["speed_0p5", "player_get_off", f"L{T}_bend_p90", f"L{T}_tight_kappa", f"L{T}_turn_speed",
        f"L{T}_dist_p"]].corr(method="spearman")
lines += ["Spearman correlations among snap features (alive at 2.0 s):\n", md(cc, floatfmt=".2f"), "\n"]

# sustained speed (the Edge Speed Score component): defined on every rush, so no selection on reaching the corner
a = a.merge(rush_sustained(), on=KEY, how="left")
sus = pd.DataFrame([
    {"feature": "sustained speed (0.5-2.0 s), every rush", **assoc(a, "sustained_speed")},
    {"feature": "sustained speed, rushes with no turn by 2.0 s", **assoc(a[~a.turned], "sustained_speed")},
    {"feature": "get-off (speed at 0.5 s), every rush", **assoc(a, "speed_0p5")},
    {"feature": "turn speed, rushes with a turn only", **assoc(a, f"L{T}_turn_speed")}])
lines += ["## E. Sustained speed (T = 2.0 s)\n",
          "Same model as B. Turn speed exists only on rushes where the rusher reached the corner; sustained speed "
          "uses every rush alive at 2.0 s.\n", md(sus, index=False, floatfmt=".3f"), "\n"]
write("02_link_a_snaps.md", "\n".join(lines))
