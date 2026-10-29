"""Chips, stunts, scrambles and a film charting list.

Film review showed single plays are shaped by things tracking can only partly see (TE/RB chips, stunts, QB movement).
This script
1. detects TE chips where the TE is a tracked cohort player: a TE lined up within 4 yd of the edge rusher at the snap
   who comes within 1.0 yd of him in the first 2.0 s (RBs are essentially never tracked, so RB chips are invisible);
2. detects stunts where the adjacent DL teammate is tracked: the nearest tracked teammate within 4.5 yd at the snap,
   the two swap lateral order in the first 2.5 s, and the teammate moves 1+ yd outward;
3. re-runs the speed -> pressure landmark model on chip-free / stunt-free / scramble-free subsets;
4. builds a film charting list: fast vs slow edge rushes in the SAME game and situation (formation, down group) on
   clean-looking dropbacks (no play action, no scramble, QB held the ball 3+ s, no confirmed chip or stunt), plays
   where tracking could rule out a stunt / chip first, with blank columns to fill in from film.
   Fast / slow = top / bottom 20% of speed through the turn (first 2.0 s).
Writes cache/eda_chips.parquet, cache/eda_stunts.parquet, out/11_chips_and_film.md, out/film_shortlist.csv.
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from common import CACHE, FIELD_MID, KEY, OUT, edge_rush_snaps, load, md, write

r = edge_rush_snaps()
roster = load("player_play", KEY + ["team_abbr"]).merge(load("players")[["nfl_id", "nfl_position", "display_name"]],
                                                       on="nfl_id")
tes = r[KEY + ["possession_team"]].merge(roster[roster.nfl_position.eq("TE")],
                                         left_on=["game_id", "play_id", "possession_team"],
                                         right_on=["game_id", "play_id", "team_abbr"], suffixes=("", "_te"))


def snap_window(df: pd.DataFrame, frames: int = 20) -> pd.DataFrame:
    """Frames 0..frames after the ball_snap event for each (game, play, player)."""
    df = df.sort_values(KEY + ["time"])
    df["k"] = df.groupby(KEY).cumcount()
    df = df.join(df[df.event.eq("ball_snap")].groupby(KEY).k.min().rename("k0"), on=KEY).dropna(subset=["k0"])
    df["k"] = df.k - df.k0
    return df[df.k.between(0, frames)]


parts = []
for yr in (2023, 2024, 2025):
    gt = load(f"game_tracking_{yr}", KEY + ["time", "x", "y", "event"]).merge(
        tes[["game_id", "play_id"]].drop_duplicates(), on=["game_id", "play_id"])
    gt = snap_window(gt)[KEY + ["k", "x", "y"]]
    e = gt.merge(tes[KEY].drop_duplicates(), on=KEY)
    o = gt.merge(tes[["game_id", "play_id", "nfl_id_te"]].drop_duplicates(),
                 left_on=["game_id", "play_id", "nfl_id"], right_on=["game_id", "play_id", "nfl_id_te"]).drop(
        columns="nfl_id")
    j = e.merge(o, on=["game_id", "play_id", "k"], suffixes=("", "_te"))
    j["dist"] = np.hypot(j.x - j.x_te, j.y - j.y_te)
    parts.append(j.groupby(KEY + ["nfl_id_te"]).dist.agg(d0="first", dmin="min").reset_index())
CH = pd.concat(parts)
CH = CH[CH.d0 < 4].sort_values("dmin").drop_duplicates(KEY)
CH["chip"] = CH.dmin < 1.0
CH.to_parquet(CACHE / "eda_chips.parquet")

# --- stunts: edge and adjacent tracked DL teammate swap lanes, teammate moves outward ---
dl = load("pass_rush_snaps", KEY + ["team_abbr", "season_type"]).query("season_type == 'REG'")
mates = r[KEY + ["team_abbr"]].merge(dl[KEY + ["team_abbr"]], on=["game_id", "play_id", "team_abbr"],
                                     suffixes=("", "_tm")).query("nfl_id != nfl_id_tm")
Y = snap_window(load("pass_rush_frames", KEY + ["time", "y", "event"]).merge(
    mates[["game_id", "play_id"]].drop_duplicates(), on=["game_id", "play_id"]), 25)[KEY + ["k", "y"]]
j = Y.merge(mates, on=KEY).merge(Y.rename(columns={"nfl_id": "nfl_id_tm", "y": "y_tm"}),
                                 on=["game_id", "play_id", "nfl_id_tm", "k"]).sort_values(KEY + ["nfl_id_tm", "k"])
j["gap"] = j.y - j.y_tm
g0 = j.groupby(KEY + ["nfl_id_tm"]).gap.transform("first")
j["swapped"] = np.sign(g0) * j.gap < -0.3
j["tm_out"] = np.sign(g0) * (j.y_tm - j.groupby(KEY + ["nfl_id_tm"]).y_tm.transform("first"))
ST = j.groupby(KEY + ["nfl_id_tm"]).agg(gap0=("gap", lambda v: abs(v.iloc[0])), swapped=("swapped", "any"),
                                        tm_out=("tm_out", "max")).reset_index()
ST = ST[ST.gap0 < 4.5].sort_values("gap0").drop_duplicates(KEY)
ST["stunt"] = ST.swapped & (ST.tm_out > 1.0)
ST.to_parquet(CACHE / "eda_stunts.parquet")

S = load("eda_snaps").drop(columns=["season", "pass_result", "quarter", "down", "yards_to_go"], errors="ignore").merge(
    r[KEY + ["pass_result", "offense_formation", "receiver_alignment", "possession_team", "team_abbr", "quarter",
             "game_clock", "down", "yards_to_go", "play_description", "play_direction"]], on=KEY)
S = S.merge(CH[KEY + ["chip"]], on=KEY, how="left").merge(ST[KEY + ["stunt"]], on=KEY, how="left").merge(load("games")[["game_id", "season", "week"]], on="game_id")
S["y"] = S.pressure.astype(int)
S["play_action"] = S.play_action.astype(int)
S["chip_status"] = S.chip.map({True: "TE chip", False: "TE, no chip"}).fillna(
    pd.Series(np.where(S.offense_formation.eq("EMPTY"), "empty (no back)", "unknown"), index=S.index))
S["stunt_status"] = S.stunt.map({True: "stunt", False: "no stunt"}).fillna("unknown")

# --- robustness: does turn speed still predict pressure without chips / scrambles? ---
A = S[S["L2.0_dist_p"].notna()]


def fit(d: pd.DataFrame, x: str, extra: str = "") -> dict:
    d = d.dropna(subset=[x]).assign(z=lambda q: (q[x] - q[x].mean()) / q[x].std())
    m = smf.ols(f"y ~ z{extra} + C(nfl_id) + C(down) + yards_to_go + play_action", d).fit(
        cov_type="cluster", cov_kwds={"groups": d.nfl_id.astype("category").cat.codes})
    lo, hi = 100 * m.conf_int().loc["z"]
    return {"rushes": len(d), "pressure": d.y.mean(), "pp per SD": 100 * m.params["z"],
            "95% CI": f"{lo:+.1f} to {hi:+.1f}", "p": m.pvalues["z"]}


rows = []
for lab, d, extra in [("all rushes (current)", A, ""), ("+ control for TE chip status", A, " + C(chip_status)"),
                      ("no scrambles", A[A.pass_result.ne("R")], ""),
                      ("TE next to him, chipped", A[A.chip.eq(True)], ""),
                      ("TE next to him, not chipped", A[A.chip.eq(False)], ""),
                      ("empty formation (no back to chip)", A[A.offense_formation.eq("EMPTY")], ""),
                      ("DL partner tracked, stunt", A[A.stunt.eq(True)], ""),
                      ("DL partner tracked, no stunt", A[A.stunt.eq(False)], ""),
                      ("verified one-on-one: no stunt, no known chip", A[A.stunt.eq(False) & A.chip.ne(True)], ""),
                      ("all except confirmed stunts / chips", A[A.stunt.ne(True) & A.chip.ne(True)], "")]:
    for x, xl in [("L2.0_turn_speed", "speed through the turn"), ("L2.0_speed", "speed at 2.0 s")]:
        rows.append({"sample": lab, "feature": xl, **fit(d, x, extra)})
R = pd.DataFrame(rows)
AGG = dict(rushes=("y", "size"), pressure=("y", "mean"), getoff=("speed_0p5", "mean"),
           turn_speed=("L2.0_turn_speed", "mean"), speed_2s=("L2.0_speed", "mean"))
chips = S[S.chip.notna()].groupby("chip").agg(**AGG)
stunts = S[S.stunt.notna()].groupby("stunt").agg(**AGG)

# --- film shortlist: fast vs slow in the same game and situation ---
t = S[(S["L2.0_turn_frames"] >= 3) & S["L2.0_turn_speed"].notna()].copy()
q = t["L2.0_turn_speed"].quantile([0.2, 0.8])
t["kind"] = np.select([t["L2.0_turn_speed"] >= q[0.8], t["L2.0_turn_speed"] <= q[0.2]], ["fast", "slow"], "")
clean = t[t.kind.ne("") & t.play_action.eq(0) & t.pass_result.ne("R") & (t.t_end >= 3.0) & t.chip.ne(True)
          & t.stunt.ne(True) & t.offense_formation.isin(["SHOTGUN", "EMPTY"])].copy()
clean["situation"] = np.select([clean.down.ge(3) & clean.yards_to_go.ge(5), clean.down.eq(2) & clean.yards_to_go.ge(7)],
                               ["3rd/4th & 5+", "2nd & 7+"], "early down")
# which side of the formation (from the offense's view) the rusher lined up on; "inside" points toward the ball
y0 = load("pass_rush_frames", KEY + ["y", "event"]).query("event == 'ball_snap'").drop_duplicates(KEY)
clean = clean.merge(y0[KEY + ["y"]].rename(columns={"y": "y_snap"}), on=KEY, how="left")
yn = np.where(clean.play_direction.eq("left"), 53.3 - clean.y_snap, clean.y_snap)
clean["side"] = np.where(yn <= FIELD_MID, "offense's right", "offense's left")
clean["outcome"] = np.where(clean.sack.fillna(0).astype(bool), "sack",
                            np.where(clean.pressure, "pressure", "no pressure"))
pairs = clean.merge(clean, on=["game_id", "situation", "offense_formation"], suffixes=("_f", "_s"))
pairs = pairs[pairs.kind_f.eq("fast") & pairs.kind_s.eq("slow")]
# rank by how much tracking can vouch for both rushes (stunt / chip ruled out), then by the contrast in outcomes
pairs["checked"] = sum(pairs[f"{c}_{k}"].isin(["TE, no chip", "empty (no back)", "no stunt"]).astype(int)
                       for c in ["chip_status", "stunt_status"] for k in "fs")
pairs["score"] = 2 * pairs.checked + pairs.pressure_f.astype(int) + (~pairs.pressure_s).astype(int)
games = pairs.groupby("game_id").agg(pairs=("score", "size"), best=("score", "max"), total=("score", "sum"))
top = games[games.pairs >= 2].sort_values(["best", "total"], ascending=False).head(8).index
cols = ["season", "week", "team_abbr", "possession_team", "quarter", "game_clock", "down", "yards_to_go",
        "offense_formation", "kind", "display_name", "side", "L2.0_turn_speed", "speed_0p5", "t_end", "outcome",
        "chip_status", "stunt_status", "play_description", "game_id", "play_id", "nfl_id"]
used = pd.concat([pairs[pairs.game_id.isin(top)][[f"{c}_f" for c in ["play_id", "nfl_id"]]].set_axis(
    ["play_id", "nfl_id"], axis=1), pairs[pairs.game_id.isin(top)][["play_id_s", "nfl_id_s"]].set_axis(
    ["play_id", "nfl_id"], axis=1)]).drop_duplicates()
SL = clean[clean.game_id.isin(top)].merge(used, on=["play_id", "nfl_id"])[cols]
SL["game_rank"] = SL.game_id.map({g: i + 1 for i, g in enumerate(top)})
SL = SL.sort_values(["game_rank", "quarter", "game_clock"], ascending=[True, True, False]).rename(
    columns={"L2.0_turn_speed": "turn_speed", "possession_team": "offense", "team_abbr": "defense"})
for c in ["film: chipped?", "film: stunt?", "film: QB moved?", "film: clean one-on-one?", "film: notes"]:
    SL[c] = ""
SL.to_csv(OUT / "film_shortlist.csv", index=False)

lines = ["# Chips, scrambles and the film shortlist\n",
         f"TE chip = a tracked TE lined up within 4 yd of the edge rusher who comes within 1.0 yd of him in the first "
         f"2.0 s. Detectable on {S.chip.notna().sum():,} rushes ({S.chip.notna().mean():.0%}); chips found on "
         f"{int(S.chip.sum()):,}. RBs are not tracked, so RB chips are invisible.\n",
         "## Chipped vs not (rushes with a tracked TE next to the rusher)\n", md(chips, floatfmt=".3f"), "\n",
         f"Stunt = the edge and the adjacent tracked DL teammate swap lanes and the teammate moves 1+ yd outward. "
         f"Checkable on {S.stunt.notna().sum():,} rushes ({S.stunt.notna().mean():.0%}).\n",
         "## Stunt vs not (rushes with a tracked DL teammate next to the rusher)\n", md(stunts, floatfmt=".3f"), "\n",
         "## Does speed still predict pressure? (landmark T = 2.0 s, player FE)\n", md(R, index=False, floatfmt=".3f"),
         "\n", "## Film shortlist\n",
         f"Fast = top 20% speed through the turn (≥ {q[0.8]:.2f} yd/s), slow = bottom 20% (≤ {q[0.2]:.2f}). Clean = "
         "shotgun or empty, no play action, no scramble, QB held the ball 3+ s, no confirmed TE chip or stunt. "
         "Pairs share a game, formation and situation; games where tracking can rule out stunts / chips come first. "
         "Charting sheet with blank film columns: `out/film_shortlist.csv`.\n"]
for g in top:
    d = SL[SL.game_id.eq(g)]
    h = d.iloc[0]
    teams = sorted({h.defense, h.offense})
    lines.append(f"### {h.season} Week {h.week}: {teams[0]} vs {teams[1]}\n")
    lines.append(md(d[["quarter", "game_clock", "down", "yards_to_go", "offense_formation", "kind", "display_name",
                       "defense", "side", "turn_speed", "outcome", "chip_status", "stunt_status"]], index=False))
    lines.append("\n")
write("11_chips_and_film.md", "\n".join(lines))
