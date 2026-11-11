"""Link B: does the Combine's 10-yd split reach game pressure, and does it add anything beyond draft position?

Edge rushers only (the 30 qualified players from 08; 21 have a 10-yd split).
1. Out-of-sample test vs. a draft-pick baseline: predict each player's game number from (a) draft pick only,
   (b) Combine only, (c) both, fitting on two draft classes and predicting the third (leave-one-draft-year-out).
   If (c) beats (a), the Combine carries information teams' draft decisions didn't fully price in.
2. Mediation: how much of the split's link to pressure runs through game movement (get-off, sustained speed).
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from common import OUT, load, md, write

rng = np.random.default_rng(0)

cr = load("combine_results").set_index("nfl_id")
P = pd.read_csv(OUT / "speed_score.csv").set_index("nfl_id")[
    ["name", "rushes", "score", "xp_rise", "pressure_rate", "draft_year", "draft_overall_pick"]].rename(
    columns={"score": "edge_speed_score"}).join(cr[["ten_yd_split", "combine_weight"]])
P["log_pick"] = np.log(P.draft_overall_pick)
P["burst"] = -P.ten_yd_split                       # sign flipped so higher = faster

lines = ["# Link B: Combine → games (edge rushers)\n",
         "burst = 10-yd split with the sign flipped (higher = faster). β = standardized coefficient. "
         "CIs are bootstrap 95%.\n"]

# --- 1. out-of-sample, leave one draft year out, pick vs Combine vs both ---
SETS = {"draft pick only": "log_pick", "Combine only": "burst + combine_weight",
        "pick + Combine": "log_pick + burst + combine_weight"}


def loyo(d: pd.DataFrame, y: str) -> dict:
    out = {}
    for name, rhs in SETS.items():
        pred = pd.Series(index=d.index, dtype=float)
        for yr in d.draft_year.unique():
            tr, te = d[d.draft_year != yr], d[d.draft_year == yr]
            pred[te.index] = smf.ols(f"{y} ~ {rhs}", tr).fit().predict(te)
        out[name] = np.corrcoef(pred, d[y])[0, 1]
    m = smf.ols(f"{y} ~ log_pick + burst + combine_weight", d).fit()
    out["burst β beyond pick"] = m.params["burst"] * d.burst.std() / d[y].std()
    out["p"] = m.pvalues["burst"]
    return out


D = P.dropna(subset=["burst", "combine_weight", "log_pick"])
T1 = pd.DataFrame([{"predicting": lab, "n": len(D), **loyo(D, y)} for y, lab in [
    ("edge_speed_score", "Edge Speed Score"), ("pressure_rate", "pressure rate"), ("xp_rise", "xP rise")]])
lines += ["## 1. Out of sample: draft pick vs Combine (leave one draft class out)\n",
          "Cells = r between predicted and actual for players in the held-out draft class.\n",
          md(T1, index=False), "\n",
          f"Draft pick vs 10-yd split across these players: r = {np.corrcoef(D.burst, -D.log_pick)[0, 1]:.2f} "
          f"(n = {len(D)}; positive = faster players drafted earlier).\n"]


# --- 2. mediation: does the Combine reach pressure *through* game movement? ---
def paths(d: pd.DataFrame, chain: list, ctrl: str) -> dict:
    """Standardized path coefficients for x -> m1 -> m2 -> y; each step controls all earlier links."""
    z = d.copy()
    for c in chain:
        z[c] = (z[c] - z[c].mean()) / z[c].std()
    co = {i: smf.ols(f"{chain[i]} ~ {' + '.join(chain[:i])}{ctrl}", z).fit().params for i in range(1, 4)}
    x, m1, m2, y = chain
    out = {"total": smf.ols(f"{y} ~ {x}{ctrl}", z).fit().params[x], "direct": co[3][x],
           "via get-off only": co[1][x] * co[3][m1], "via sustained speed only": co[2][x] * co[3][m2],
           "via get-off → sustained speed": co[1][x] * co[2][m1] * co[3][m2]}
    out["indirect"] = out["via get-off only"] + out["via sustained speed only"] + out["via get-off → sustained speed"]
    return out


def mediation(d: pd.DataFrame, chain: list, ctrl: str, n: int = 4000) -> pd.DataFrame:
    d = d.dropna(subset=chain).reset_index(drop=True)
    est = paths(d, chain, ctrl)
    boot = pd.DataFrame([paths(d.iloc[rng.integers(0, len(d), len(d))], chain, ctrl) for _ in range(n)])
    lo, hi = boot.quantile(0.025), boot.quantile(0.975)
    return pd.DataFrame({"estimate": est, "95% CI": {k: f"{lo[k]:+.2f} to {hi[k]:+.2f}" for k in est},
                         "share of total": {k: est[k] / est["total"] for k in est}}).assign(n=len(d))


E = pd.read_csv(OUT / "players.csv").set_index("nfl_id")
E["burst"] = E.ten_yd_split_z                     # already signed + = faster (06)
M_pr = mediation(E, ["burst", "getoff_adj", "sustained_adj", "pressure_rate"], " + combine_weight")
M_xp = mediation(E, ["burst", "getoff_adj", "sustained_adj", "xp_rise"], " + combine_weight")
lines += ["## 2. Mediation: does the 10-yd split reach pressure through game movement?\n",
          "Standardized effects (per SD of 10-yd speed). total = the 10-yd split's overall link to the outcome; "
          "indirect = the part that runs through game movement; direct = what's left. Bootstrap 95% CIs (players "
          "resampled). Get-off and sustained speed are adjusted for down and distance; weight is controlled.\n",
          "### 10-yd split → get-off → sustained speed → pressure rate\n", md(M_pr), "\n",
          "### Same path, ending in xP rise\n", md(M_xp), "\n"]
write("10_combine_link.md", "\n".join(lines))
