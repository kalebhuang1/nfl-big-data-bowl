"""Why doesn't Combine bend predict game bend, and which alternative definitions might?

1. Operating regime: turn radius R = s / omega and speed on turning frames, games vs each drill.
2. Game "capacity" metrics per player (upper envelope instead of average, speed at drill-like radii, speed cost of
   turning) and their split-half reliability.
3. Combine candidates (bend, speed in arc, min speed in arc, top speed, speed cost of turning, 10-yd, 40) vs game
   targets, raw and with Combine weight partialled out.
Turning frames: games = past the LOS, s >= 3 yd/s, inside turn rate >= 20 deg/s, within 2.5 s of the snap;
drills = s >= 2 yd/s, |turn rate| >= 20 deg/s.
"""
import numpy as np
import pandas as pd
from scipy import stats
from scipy.signal import savgol_filter

from common import CACHE, DT, load, md, write

MIN_SNAPS = 100
DRILLS = {"RUN_THE_HOOP_DRILL": "hoop", "PASS_RUSH_DRILL": "pass_rush_drill", "BODY_CONTROL_DRILL": "body_control"}
R_BAND = (3.0, 8.0)     # yd: drill-like radii (hoop ~1.3, pass rush drill ~4.6)

# --- game turning frames ------------------------------------------------------------------------------------------
F = load("eda_frames", ["game_id", "play_id", "nfl_id", "t", "d", "s", "w", "alat", "kappa", "t_stop"])
S = load("eda_snaps", ["game_id", "play_id", "nfl_id", "pressure"])
keep = S.groupby("nfl_id").size().loc[lambda v: v >= MIN_SNAPS].index
F = F[F.nfl_id.isin(keep) & (F.t <= np.minimum(F.t_stop, 2.5) + 1e-9)]
past = F[(F.d > 0) & (F.s >= 3)].copy()
turn = past[past.w >= 20].copy()
turn["R"] = turn.s / np.radians(turn.w)


def slope(g: pd.DataFrame) -> float:
    """Speed lost per unit of curvature (yd/s per rad/yd); smaller = keeps speed when turning harder."""
    return -np.polyfit(g.kappa, g.s, 1)[0] if len(g) >= 30 else np.nan


def game_metrics(fr: pd.DataFrame, tu: pd.DataFrame) -> pd.DataFrame:
    band = tu[tu.R.between(*R_BAND)]
    return pd.DataFrame({
        "alat_p95_all": fr.groupby("nfl_id").alat.quantile(.95),
        "alat_p99_all": fr.groupby("nfl_id").alat.quantile(.99),
        "turn_speed_all": tu.groupby("nfl_id").s.mean(),
        "speed_in_R_band": band.groupby("nfl_id").s.mean(),
        "speed_in_R_band_p90": band.groupby("nfl_id").s.quantile(.9),
        "speed_cost_of_turning": tu.groupby("nfl_id")[["kappa", "s"]].apply(slope),
        "top_speed_2p5s": fr.groupby("nfl_id").s.quantile(.99),
    })


G = game_metrics(past, turn)
G["pressure_rate"] = S[S.nfl_id.isin(keep)].groupby("nfl_id").pressure.mean()
P0 = pd.read_csv(CACHE.parent / "eda" / "out" / "players.csv", index_col=0)
G = G.join(P0[["game_bend", "game_turn_speed", "getoff_speed", "getoff_adj", "peak_xp", "combine_weight"]])

# split-half reliability of the new game metrics (odd / even rushes)
snap_no = S.sort_values(["game_id", "play_id"]).assign(h=lambda d: d.groupby("nfl_id").cumcount() % 2)
past = past.merge(snap_no[["game_id", "play_id", "nfl_id", "h"]], on=["game_id", "play_id", "nfl_id"])
turn = turn.merge(snap_no[["game_id", "play_id", "nfl_id", "h"]], on=["game_id", "play_id", "nfl_id"])
halves = [game_metrics(past[past.h == k], turn[turn.h == k]) for k in (0, 1)]
rel = pd.Series({c: (lambda r: 2 * r / (1 + r))(halves[0][c].corr(halves[1][c])) for c in halves[0].columns},
                name="reliability")

# --- Combine drills -----------------------------------------------------------------------------------------------
ct = load("combine_tracking")
ct = ct[ct.drill_name.isin(DRILLS) & ct.entity_type.eq("PLAYER")].sort_values(["event_id", "time"])
rows, regime = [], []
for (eid, pid, yr, drill), g in ct.groupby(["event_id", "nfl_id", "draft_year", "drill_name"]):
    if len(g) < 7:
        continue
    w = np.abs(savgol_filter(np.degrees(np.unwrap(np.radians(g.dir.values))), 5, 2, deriv=1, delta=DT))
    s = g.s.values
    m = (s >= 2) & (w >= 20)
    if m.sum() < 5:
        continue
    k = np.radians(w[m]) / s[m]
    regime.append(pd.DataFrame({"drill": DRILLS[drill], "R": 1 / k, "s": s[m]}))
    rows.append({"nfl_id": pid, "draft_year": yr, "drill": DRILLS[drill],
                 "bend": np.quantile(s[m] * np.radians(w[m]), .9), "arc_speed": s[m].mean(), "arc_min": s[m].min(),
                 "top_speed": s.max(), "speed_cost": -np.polyfit(k, s[m], 1)[0]})
A = pd.DataFrame(rows)
CF = ["bend", "arc_speed", "arc_min", "top_speed", "speed_cost"]
for c in CF:
    A[c] = A.groupby(["draft_year", "drill"])[c].transform(lambda v: (v - v.mean()) / v.std())
C = A.groupby(["nfl_id", "drill"])[CF].mean().unstack()
C.columns = [f"{d}:{c}" for c, d in C.columns]
for c in CF:
    C[f"composite:{c}"] = C.filter(like=f":{c}").mean(axis=1)
C = C.join(P0[["ten_yd_split_z", "forty_z"]])

regime = pd.concat(regime + [pd.DataFrame({"drill": "games", "R": turn.R, "s": turn.s})], ignore_index=True)
regime.to_parquet(CACHE / "eda_turn_regimes.parquet")
reg_tbl = regime.groupby("drill").agg(frames=("s", "size"), median_radius_yd=("R", "median"),
                                      median_speed=("s", "median"), speed_p90=("s", lambda v: v.quantile(.9)))
reg_tbl["median_alat"] = regime.assign(a=regime.s ** 2 / regime.R).groupby("drill").a.median()

# --- correlations -------------------------------------------------------------------------------------------------
P = G.join(C, how="left")
TARGETS = ["game_bend", "game_turn_speed", "alat_p95_all", "speed_in_R_band", "speed_cost_of_turning",
           "top_speed_2p5s", "getoff_speed", "getoff_adj", "peak_xp"]


def corr(x, y, partial_weight=False):
    d = P[[x, y, "combine_weight"]].dropna()
    if len(d) < 10:
        return np.nan, np.nan, len(d)
    if partial_weight:
        for c in (x, y):
            d[c] = d[c] - np.polyval(np.polyfit(d.combine_weight, d[c], 1), d.combine_weight)
    r, p = stats.pearsonr(d[x], d[y])
    return r, p, len(d)


cands = [c for c in C.columns]
R = pd.DataFrame([{"combine": x, "game": y, **dict(zip(["r", "p", "n"], corr(x, y))),
                   "r_wt_adj": corr(x, y, True)[0]} for x in cands for y in TARGETS])
R.to_csv(CACHE.parent / "eda" / "out" / "workaround_corrs.csv", index=False)
top = R.reindex(R.r.abs().sort_values(ascending=False).index).head(15)
heat = R.pivot(index="combine", columns="game", values="r").loc[cands, TARGETS]

lines = ["# Bend workarounds\n",
         f"Players: {len(G)} DE/OLB with ≥ {MIN_SNAPS} rushes. {len(cands) * len(TARGETS)} combine × game tests in "
         f"total, so about {0.05 * len(cands) * len(TARGETS):.0f} would hit p < 0.05 by chance; |r| ≥ 0.36 is "
         "needed for p < 0.05 at n = 30.\n",
         "## 1. Turning regimes: games vs. drills\n", md(reg_tbl, floatfmt=".2f"), "\n",
         "## 2. New game metrics: reliability (split-half, Spearman-Brown)\n", md(rel.to_frame(), floatfmt=".2f"), "\n",
         "Correlations among game metrics:\n",
         md(G[["game_bend", "alat_p95_all", "game_turn_speed", "speed_in_R_band", "speed_cost_of_turning",
               "top_speed_2p5s", "getoff_speed", "peak_xp", "pressure_rate"]].corr(), floatfmt=".2f"), "\n",
         "## 3. Combine candidate × game target (Pearson r)\n", md(heat, floatfmt=".2f"), "\n",
         "Strongest 15 pairs (r_wt_adj = both sides adjusted for Combine weight):\n",
         md(top, index=False, floatfmt=".2f"), "\n"]
write("07_bend_workarounds.md", "\n".join(lines))
G.join(C).to_csv(CACHE.parent / "eda" / "out" / "players_workarounds.csv")
