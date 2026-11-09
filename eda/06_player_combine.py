"""Player-level correlations: Combine drills -> game traits -> pressure (the outline's correlation list).

Combine bend per attempt = 90th pct of s * |dphi/dt| over frames with s >= 2 yd/s and |dphi/dt| >= 20 deg/s, z-scored
within draft year and drill, averaged over attempts. Composite = mean of the available drill z-scores.
Game traits are per-player means over regular-season EDGE rushes (bend/turn speed from the [0, 2.0 s] window).
Outcomes: realized pressure rate, and mean peak xP per rush (official xP from 04: ghost QB + STRAIN features; less noisy than realized pressures).
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from scipy.signal import savgol_filter

from common import DT, KEY, OUT, load, md, rush_speed_adj, rush_sustained, rush_xp, write

MIN_SNAPS = 100
DRILLS = {"RUN_THE_HOOP_DRILL": "hoop", "PASS_RUSH_DRILL": "pass_rush_drill", "BODY_CONTROL_DRILL": "body_control"}

# --- Combine -----------------------------------------------------------------------------------------------------
ct = load("combine_tracking")
ct = ct[ct.drill_name.isin(DRILLS) & ct.entity_type.eq("PLAYER")].sort_values(["event_id", "time"])


def drill_bend(g: pd.DataFrame) -> pd.Series:
    """Bend (p90 lateral accel) plus exploratory speed-in-arc features, over turning frames."""
    w = np.abs(savgol_filter(np.degrees(np.unwrap(np.radians(g.dir.values))), 5, 2, deriv=1, delta=DT)) \
        if len(g) >= 7 else np.zeros(len(g))
    s = g.s.values
    m = (s >= 2) & (w >= 20)
    if m.sum() < 3:
        return pd.Series({"bend": np.nan, "arc_speed": np.nan, "arc_min": np.nan})
    return pd.Series({"bend": np.quantile((s * np.radians(w))[m], .9), "arc_speed": s[m].mean(), "arc_min": s[m].min()})


att = ct.groupby(["event_id", "nfl_id", "draft_year", "drill_name"]).apply(drill_bend, include_groups=False)
att = att.reset_index().dropna(subset=["bend"])
for c in ["bend", "arc_speed", "arc_min"]:
    att[c] = att.groupby(["draft_year", "drill_name"])[c].transform(lambda v: (v - v.mean()) / v.std())
C = att.groupby(["nfl_id", "drill_name"]).bend.mean().unstack().rename(columns=DRILLS)
C["combine_bend"] = C.mean(axis=1)
ARC = att.groupby(["nfl_id", "drill_name"])[["arc_speed", "arc_min"]].mean().unstack()
ARC.columns = [f"{DRILLS[d]}_{c}" for c, d in ARC.columns]
ARC["combine_arc_speed"] = ARC.filter(like="_arc_speed").mean(axis=1)
C = C.join(ARC)
cr = load("combine_results", ["nfl_id", "draft_year", "ten_yd_split", "forty", "combine_weight"])
for c in ["ten_yd_split", "forty"]:
    cr[c + "_z"] = -cr.groupby("draft_year")[c].transform(lambda v: (v - v.mean()) / v.std())   # + = faster
C = C.join(cr.set_index("nfl_id")[["ten_yd_split_z", "forty_z", "combine_weight"]], how="outer")

# all-DL sanity check against feasibility's edge_drills.md (hoop vs pass rush drill r = 0.42, 109 players)
both = C[["hoop", "pass_rush_drill", "body_control"]]
drill_r = both.corr(min_periods=20)
drill_n = both.notna().astype(int).T @ both.notna().astype(int)

# --- Game --------------------------------------------------------------------------------------------------------
S = load("eda_snaps")
S = S.merge(rush_xp(), on=KEY, how="left").merge(rush_sustained(), on=KEY, how="left").merge(
    rush_speed_adj(), on=KEY, how="left")
T = "L2.0_"
G_ALL = S.groupby("nfl_id").agg(snaps=("pressure", "size"), pressure_rate=("pressure", "mean"),
                            peak_xp=("peak_xp", "mean"), xp_rise=("xp_rise", "mean"),
                            getoff_speed=("speed_0p5", "mean"), sustained_speed=("sustained_speed", "mean"),
                            getoff_adj=("getoff_adj", "mean"), sustained_adj=("sustained_adj", "mean"),
                            getoff_time=("player_get_off", "mean"), game_bend=(T + "bend_p90", "mean"),
                            game_turn_speed=(T + "turn_speed", "mean"), game_tightness=(T + "tight_kappa", "mean"),
                            turn_share=(T + "turn_frames", lambda v: (v >= 3).mean()),
                            name=("display_name", "first"), pos=("nfl_position", "first"))
G = G_ALL[G_ALL.snaps >= MIN_SNAPS]


def split_half(col: str, snap_col: str) -> float:
    d = S[S.nfl_id.isin(G.index) & S[snap_col].notna()].sort_values(["game_id", "play_id"])
    d = d.assign(h=d.groupby("nfl_id").cumcount() % 2)
    hm = d.groupby(["nfl_id", "h"])[snap_col].mean().unstack().dropna()
    r = hm[0].corr(hm[1])
    return 2 * r / (1 + r)


S["L2.0_turned"] = (S[T + "turn_frames"] >= 3).where(S[T + "turn_frames"].notna())
rel = pd.Series({"pressure rate": split_half("pressure_rate", "pressure"),
                 "mean peak xP (≤ 3 s)": split_half("peak_xp", "peak_xp"),
                 "mean xP rise (≤ 3 s)": split_half("xp_rise", "xp_rise"),
                 "get-off speed at 0.5 s": split_half("getoff_speed", "speed_0p5"),
                 "sustained speed (0.5–2.0 s)": split_half("sustained_speed", "sustained_speed"),
                 "game bend (p90 lateral accel, ≤ 2 s)": split_half("game_bend", T + "bend_p90"),
                 "speed through turn (≤ 2 s)": split_half("game_turn_speed", T + "turn_speed"),
                 "turn tightness (≤ 2 s)": split_half("game_tightness", T + "tight_kappa"),
                 "share of rushes with a turn by 2 s": split_half("turn_share", "L2.0_turned")},
                name="reliability (split-half, Spearman-Brown)")

P = G.join(C, how="left")


def corr(x: str, y: str, P: pd.DataFrame = P) -> dict:
    d = P[[x, y]].dropna()
    n = len(d)
    if n < 8:
        return {"n": n}
    r = d[x].corr(d[y])
    rho, p_rho = stats.spearmanr(d[x], d[y])
    zc = np.arctanh(r)
    se = 1 / np.sqrt(n - 3)
    return {"n": n, "r": r, "95% CI": f"{np.tanh(zc - 1.96 * se):+.2f} to {np.tanh(zc + 1.96 * se):+.2f}",
            "p": stats.pearsonr(d[x], d[y])[1], "spearman": rho}


PAIRS = [
    ("Outline: drill lateral accel → game curve accel", "hoop", "game_bend"),
    ("", "pass_rush_drill", "game_bend"),
    ("", "body_control", "game_bend"),
    ("", "combine_bend", "game_bend"),
    ("", "combine_bend", "game_turn_speed"),
    ("Outline: 10-yd split → game get-off", "ten_yd_split_z", "getoff_speed"),
    ("", "forty_z", "getoff_speed"),
    ("Outline: get-off → curve speed (game)", "getoff_speed", "game_turn_speed"),
    ("", "getoff_speed", "game_bend"),
    ("Separate traits at the Combine?", "ten_yd_split_z", "combine_bend"),
    ("Link A, player level", "getoff_speed", "pressure_rate"),
    ("", "game_bend", "pressure_rate"),
    ("", "game_turn_speed", "pressure_rate"),
    ("", "game_tightness", "pressure_rate"),
    ("", "getoff_speed", "peak_xp"),
    ("", "game_bend", "peak_xp"),
    ("", "game_turn_speed", "peak_xp"),
    ("Combine straight to outcome", "combine_bend", "pressure_rate"),
    ("", "combine_bend", "peak_xp"),
    ("", "ten_yd_split_z", "pressure_rate"),
    ("", "ten_yd_split_z", "peak_xp"),
]
R = pd.DataFrame([{"group": g, "x": x, "y": y, **corr(x, y)} for g, x, y in PAIRS])

# sensitivity: 50+ rushes instead of 100+
P50 = G_ALL[G_ALL.snaps >= 50].join(C, how="left")
R50 = pd.DataFrame([{"x": x, "y": y, **corr(x, y, P50)} for _, x, y in PAIRS[:9]])

# "separately from get-off": standardized betas with both in the model
part = []
for y in ["peak_xp", "pressure_rate"]:
    for x in ["game_bend", "game_turn_speed"]:
        d = P[[y, x, "getoff_speed"]].dropna()
        d = (d - d.mean()) / d.std()
        m = smf.ols(f"{y} ~ {x} + getoff_speed", data=d).fit()
        part.append({"outcome": y, "turn trait": x, "β turn trait": m.params[x], "p turn": m.pvalues[x],
                     "β get-off": m.params["getoff_speed"], "p get-off": m.pvalues["getoff_speed"], "n": len(d)})
part = pd.DataFrame(part)
# exploratory: in games speed through the turn matters, so score the drills by speed in the arc too
EXPL = [(x, y) for x in ARC.columns for y in ["game_turn_speed", "game_bend", "getoff_speed", "peak_xp"]]
RX = pd.DataFrame([{"x": x, "y": y, **corr(x, y)} for x, y in EXPL])
wt = P[["game_bend", "game_turn_speed", "getoff_speed", "combine_bend"]].corrwith(P.combine_weight)

lines = ["# Player-level and Combine correlations\n",
         f"Players: DE/OLB with ≥ {MIN_SNAPS} regular-season EDGE rushes → **{len(G)}**. Of these, with hoop "
         f"{P.hoop.notna().sum()}, pass rush drill {P.pass_rush_drill.notna().sum()}, body control "
         f"{P.body_control.notna().sum()}, any bend drill {P.combine_bend.notna().sum()}, 10-yd split "
         f"{P.ten_yd_split_z.notna().sum()}. Combine speed scores are signed so + = faster.\n",
         "## Combine drills agree with each other? (all players who ran both, mostly DL)\n",
         md(drill_r, floatfmt=".2f"), "\n", "Players per pair:\n", md(drill_n, floatfmt=".0f"), "\n",
         "## How repeatable are the game-side player numbers?\n", md(rel.to_frame(), floatfmt=".2f"), "\n",
         "## Correlations\n", md(R, index=False, floatfmt=".2f"), "\n",
         f"Sensitivity, ≥ 50 rushes ({len(P50)} players):\n", md(R50, index=False, floatfmt=".2f"), "\n",
         "## Does the turn trait matter separately from get-off? (standardized betas, both in one model)\n",
         md(part, index=False, floatfmt=".3f"), "\n",
         f"## Exploratory: Combine speed-in-arc features ({len(RX)} tests, so expect ~{0.05 * len(RX):.0f} p < 0.05 "
         "by chance)\n", md(RX.drop(columns=["95% CI"]), index=False, floatfmt=".2f"), "\n",
         "Correlation with Combine weight: " + ", ".join(f"{k} {v:+.2f}" for k, v in wt.items()) + "\n"]
write("06_player_combine.md", "\n".join(lines))
P.to_csv(OUT / "players.csv")
