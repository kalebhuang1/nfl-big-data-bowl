"""Strengthening Link B: does the Combine predict game speed, and does it add anything beyond draft position?

1. Bigger sample for get-off: every DL (edge + interior) with 50+ regular-season rushes, not just edges. Game get-off
   = mean speed 0.5 s after the snap. Reported with and without a weight control, with bootstrap 95% CIs.
2. Out-of-sample test vs. a draft-pick baseline: predict each player's game number from (a) draft pick only,
   (b) Combine only, (c) both, fitting on two draft classes and predicting the third (leave-one-draft-year-out).
   If (c) beats (a), the Combine carries information teams' draft decisions didn't fully price in.
Targets: game get-off and pressure rate (all DL), Edge Speed Score and xP rise (the 30 edges from 08).
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from common import KEY, OUT, load, md, write

MIN_RUSHES = 50
rng = np.random.default_rng(0)

# --- game get-off and pressure for every DL rush ---
snaps = load("pass_rush_snaps", KEY + ["lined_up_position", "season_type", "time_to_pressure"])
snaps = snaps[snaps.season_type.eq("REG")]
fr = load("pass_rush_frames", KEY + ["time", "s", "event"]).merge(snaps[KEY], on=KEY).sort_values(KEY + ["time"])
fr["i"] = fr.groupby(KEY).cumcount()
fr = fr.join(fr[fr.event.eq("ball_snap")].groupby(KEY).i.min().rename("i0"), on=KEY)
getoff = fr[fr.i == fr.i0 + 5].set_index(KEY).s.rename("getoff")
R = snaps.set_index(KEY).join(getoff, how="inner")
R["pressure"] = R.time_to_pressure.notna()
R["edge"] = R.lined_up_position.eq("EDGE")

cr = load("combine_results").set_index("nfl_id")
pl = load("players").set_index("nfl_id")
P = R.groupby("nfl_id").agg(rushes=("getoff", "size"), getoff=("getoff", "mean"), pressure_rate=("pressure", "mean"),
                            edge_share=("edge", "mean"))
P = P[P.rushes >= MIN_RUSHES].join(cr[["ten_yd_split", "forty", "vertical", "broad_jump", "combine_weight"]]).join(
    pl[["display_name", "draft_year", "draft_overall_pick"]])
P["group"] = np.where(P.edge_share >= 0.5, "edge", "interior")
P["log_pick"] = np.log(P.draft_overall_pick)
P["burst"] = -P.ten_yd_split                       # sign flipped so higher = faster
S = pd.read_csv(OUT / "speed_score.csv").set_index("nfl_id")[["score", "xp_rise"]].rename(
    columns={"score": "edge_speed_score"})
P = P.join(S)


def boot_r(x: pd.Series, y: pd.Series, n: int = 4000) -> tuple:
    x, y = x.values, y.values
    i = rng.integers(0, len(x), (n, len(x)))
    rs = np.array([np.corrcoef(x[k], y[k])[0, 1] for k in i])
    return np.corrcoef(x, y)[0, 1], *np.percentile(rs, [2.5, 97.5])


def partial(d: pd.DataFrame, y: str, x: str, ctrl: str) -> tuple:
    m = smf.ols(f"{y} ~ {x} + {ctrl}", d).fit()
    return m.params[x] * d[x].std() / d[y].std(), m.pvalues[x]


lines = ["# Link B, strengthened: Combine → games\n",
         f"DL with {MIN_RUSHES}+ regular-season rushes. burst = 10-yd split with the sign flipped (higher = faster). "
         "β = standardized coefficient. CIs are bootstrap 95%.\n"]

# --- 1. 10-yd split -> game get-off, edge / interior / all ---
rows = []
for lab, d in [("edge", P[P.group.eq("edge")]), ("interior", P[P.group.eq("interior")]), ("all DL", P)]:
    d = d.dropna(subset=["burst", "getoff", "combine_weight"])
    r, lo, hi = boot_r(d.burst, d.getoff)
    b, p = partial(d, "getoff", "burst", "combine_weight" + (" + C(group)" if lab == "all DL" else ""))
    rows.append({"sample": lab, "n": len(d), "r": r, "95% CI": f"{lo:.2f} to {hi:.2f}",
                 "β controlling weight": b, "p": p})
# pooled r is inflated by edges simply being faster than interior DL; center both within group
w = d[["burst", "getoff"]] - d.groupby("group")[["burst", "getoff"]].transform("mean")
r, lo, hi = boot_r(w.burst, w.getoff)
rows.append({"sample": "all DL, within group", "n": len(d), "r": r, "95% CI": f"{lo:.2f} to {hi:.2f}",
             "β controlling weight": b, "p": p})
T1 = pd.DataFrame(rows)
lines += ["## 1. 10-yd split → game get-off\n", md(T1, index=False), "\n"]

# --- 2. out-of-sample, leave one draft year out, pick vs Combine vs both ---
SETS = {"draft pick only": "log_pick", "Combine only": "burst + combine_weight",
        "pick + Combine": "log_pick + burst + combine_weight"}


def loyo(d: pd.DataFrame, y: str, extra: str = "") -> dict:
    out = {}
    sets = {"position only": "1", **SETS} if extra else SETS
    for name, rhs in sets.items():
        pred = pd.Series(index=d.index, dtype=float)
        for yr in d.draft_year.unique():
            tr, te = d[d.draft_year != yr], d[d.draft_year == yr]
            pred[te.index] = smf.ols(f"{y} ~ {rhs}{extra}", tr).fit().predict(te)
        out[name] = np.corrcoef(pred, d[y])[0, 1]
    m = smf.ols(f"{y} ~ log_pick + burst + combine_weight{extra}", d).fit()
    out["burst β beyond pick"] = m.params["burst"] * d.burst.std() / d[y].std()
    out["p"] = m.pvalues["burst"]
    return out


rows = []
for y, lab, d, extra in [("getoff", "game get-off (all DL)", P, " + C(group)"),
                         ("pressure_rate", "pressure rate (all DL)", P, " + C(group)"),
                         ("edge_speed_score", "Edge Speed Score (edges)", P[P.edge_speed_score.notna()], ""),
                         ("xp_rise", "xP rise (edges)", P[P.edge_speed_score.notna()], "")]:
    d = d.dropna(subset=[y, "burst", "combine_weight", "log_pick"])
    rows.append({"predicting": lab, "n": len(d), **loyo(d, y, extra)})
T2 = pd.DataFrame(rows)
lines += ["## 2. Out of sample: draft pick vs Combine (leave one draft class out)\n",
          "Cells = r between predicted and actual for players in the held-out draft class. Group (edge / interior) "
          "is included in every all-DL model.\n", md(T2, index=False), "\n"]

# --- draft pick vs burst: do teams already price it? ---
d = P.dropna(subset=["burst", "log_pick"])
lines += [f"Draft pick vs 10-yd split across these players: r = {np.corrcoef(d.burst, -d.log_pick)[0, 1]:.2f} "
          f"(n = {len(d)}; positive = faster players drafted earlier).\n"]

# --- 3. mediation: does the Combine reach pressure *through* game movement? ---
def paths(d: pd.DataFrame, chain: list, ctrl: str) -> dict:
    """Standardized path coefficients for a chain x -> m1 (-> m2) -> y; each step controls all earlier links."""
    z = d.copy()
    for c in chain:
        z[c] = (z[c] - z[c].mean()) / z[c].std()
    co = {}
    for i in range(1, len(chain)):
        co[i] = smf.ols(f"{chain[i]} ~ {' + '.join(chain[:i])}{ctrl}", z).fit().params
    x, y = chain[0], chain[-1]
    out = {"total": smf.ols(f"{y} ~ {x}{ctrl}", z).fit().params[x], "direct": co[len(chain) - 1][x]}
    if len(chain) == 3:
        out["indirect"] = co[1][x] * co[2][chain[1]]
    else:
        m1, m2 = chain[1], chain[2]
        out["via get-off only"] = co[1][x] * co[3][m1]
        out["via sustained speed only"] = co[2][x] * co[3][m2]
        out["via get-off → sustained speed"] = co[1][x] * co[2][m1] * co[3][m2]
        out["indirect"] = out["via get-off only"] + out["via sustained speed only"] + out["via get-off → sustained speed"]
    return out


def mediation(d: pd.DataFrame, chain: list, ctrl: str, n: int = 4000) -> pd.DataFrame:
    d = d.dropna(subset=chain).reset_index(drop=True)
    est = paths(d, chain, ctrl)
    boot = pd.DataFrame([paths(d.iloc[rng.integers(0, len(d), len(d))], chain, ctrl) for _ in range(n)])
    lo, hi = boot.quantile(0.025), boot.quantile(0.975)
    return pd.DataFrame({"estimate": est, "95% CI": {k: f"{lo[k]:+.2f} to {hi[k]:+.2f}" for k in est},
                         "share of total": {k: est[k] / est["total"] for k in est}}).assign(n=len(d))


M1 = mediation(P, ["burst", "getoff", "pressure_rate"], " + combine_weight + C(group)")
E = pd.read_csv(OUT / "players.csv").set_index("nfl_id")
E["burst"] = E.ten_yd_split_z                     # already signed + = faster (06)
M2 = mediation(E, ["burst", "getoff_adj", "sustained_adj", "xp_rise"], " + combine_weight")
lines += ["## 3. Mediation: does the 10-yd split reach pressure through game movement?\n",
          "Standardized effects (per SD of 10-yd speed). total = the 10-yd split's overall link to the outcome; "
          "indirect = the part that runs through game movement; direct = what's left. Bootstrap 95% CIs (players "
          "resampled).\n",
          "### All DL: 10-yd split → game get-off → pressure rate (controls weight, position group)\n",
          md(M1), "\n",
          "### Edges: 10-yd split → get-off → sustained speed (both adjusted for down and distance) → xP rise (controls weight)\n", md(M2), "\n"]
write("10_combine_link.md", "\n".join(lines))
P.to_csv(OUT / "combine_link_players.csv")
