"""Edge Speed Score: one number per rusher combining get-off and sustained speed.

Components (per rush): get-off = speed 0.5 s after the snap; sustained speed = mean speed from 0.5 to 2.0 s past the
LOS, on every rush (common.rush_sustained). Both are adjusted for down and distance first (common.rush_speed_adj). It replaced turn speed, which only exists on rushes where the rusher got
to the corner, i.e. mostly reps he was already winning; sustained speed scores better on every check. Each player mean is shrunk toward the group mean by its
sample size (empirical Bayes: shrunk = mean + (raw - mean) * n / (n + k), k = within-player variance / true
between-player variance), so low-snap players aren't ranked on noise. Score = 50 + 10 * z of the equal-weight
average of the two standardized components (50 = average of the 30 qualified players, 60 = one SD above).
Validated against expected pressure, realized pressure rate, and out-of-sample (score from odd rushes vs pressure
on even rushes).
"""
import numpy as np
import pandas as pd

from common import KEY, OUT, load, md, rush_speed_adj, rush_xp, write

MIN_SNAPS = 100
COMP = {"getoff": "getoff_adj", "sustain": "sustained_adj"}

S = load("eda_snaps")
S = S.merge(rush_xp(), on=KEY, how="left").merge(rush_speed_adj(), on=KEY, how="left").sort_values(["game_id", "play_id"])
S["half"] = S.groupby("nfl_id").cumcount() % 2
qual = S.groupby("nfl_id").size().loc[lambda v: v >= MIN_SNAPS].index


def shrunk(d: pd.DataFrame, col: str) -> pd.DataFrame:
    g = d.dropna(subset=[col]).groupby("nfl_id")[col].agg(["mean", "var", "size"])
    noise = g["var"].mean()
    true = max(g["mean"].var() - (g["var"] / g["size"]).mean(), 1e-9)
    k = noise / true
    grand = g["mean"].mean()
    return pd.DataFrame({"raw": g["mean"], "n": g["size"], "shrunk": grand + (g["mean"] - grand) * g["size"] /
                         (g["size"] + k), "k": k})


def score(d: pd.DataFrame, w_sus: float = 0.5) -> pd.DataFrame:
    parts = {c: shrunk(d, col) for c, col in COMP.items()}
    out = pd.DataFrame({f"{c}_{v}": p[v] for c, p in parts.items() for v in ("raw", "shrunk", "n")}).loc[
        lambda x: x.index.isin(qual)]
    z = {c: (out[f"{c}_shrunk"] - out[f"{c}_shrunk"].mean()) / out[f"{c}_shrunk"].std() for c in COMP}
    comb = (1 - w_sus) * z["getoff"] + w_sus * z["sustain"]
    out["score"] = 50 + 10 * (comb - comb.mean()) / comb.std()
    out.attrs["k"] = {c: p.k.iloc[0] for c, p in parts.items()}
    return out


Q = score(S)
outc = S[S.nfl_id.isin(qual)].groupby("nfl_id").agg(rushes=("pressure", "size"), pressure_rate=("pressure", "mean"),
                                                     peak_xp=("peak_xp", "mean"), xp_rise=("xp_rise", "mean"),
                                                     name=("display_name", "first"),
                                                     pos=("nfl_position", "first"))
Q = Q.join(outc)

# validation: which mix tracks outcomes best (in-sample) and does the score hold out of sample?
val = []
for label, w in [("get-off only", 0.0), ("2:1 get-off", 1 / 3), ("equal (Edge Speed Score)", 0.5),
                 ("2:1 sustained speed", 2 / 3), ("sustained speed only", 1.0)]:
    q = score(S, w).join(outc)
    odd = score(S[S.half == 0], w).score
    even = S[(S.half == 1) & S.nfl_id.isin(qual)].groupby("nfl_id").agg(pr=("pressure", "mean"), xp=("xp_rise", "mean"))
    e = even.join(odd, how="inner")
    val.append({"weighting": label, "r with xP rise": q.score.corr(q.xp_rise),
                "r with pressure rate": q.score.corr(q.pressure_rate),
                "out-of-sample r with pressure rate": e.score.corr(e.pr),
                "out-of-sample r with xP rise": e.score.corr(e.xp)})
val = pd.DataFrame(val)
halves = [score(S[S.half == h]).score for h in (0, 1)]
r_half = halves[0].corr(halves[1])
rel = 2 * r_half / (1 + r_half)

pl = load("players", ["nfl_id", "draft_year", "draft_round", "draft_overall_pick"]).set_index("nfl_id")
Q = Q.join(pl).sort_values("score", ascending=False)
Q["rank"] = range(1, len(Q) + 1)
Q["xp_rank"] = Q.peak_xp.rank(ascending=False, method="min").astype(int)
Q["rise_rank"] = Q.xp_rise.rank(ascending=False, method="min").astype(int)
Q["pr_rank"] = Q.pressure_rate.rank(ascending=False, method="min").astype(int)
Q.to_csv(OUT / "speed_score.csv")

board = Q.assign(drafted=lambda d: d.draft_year.astype(str) + np.where(
    d.draft_round.notna(), " R" + d.draft_round.fillna(0).astype(int).astype(str), " UDFA"))[
    ["rank", "name", "pos", "drafted", "rushes", "score", "getoff_raw", "sustain_raw", "peak_xp", "xp_rank",
     "xp_rise", "rise_rank", "pressure_rate", "pr_rank"]]
lines = ["# Edge Speed Score\n",
         f"{len(Q)} DE/OLB with ≥ {MIN_SNAPS} rushes. Shrinkage strength k (rushes of 'prior' weight): "
         + ", ".join(f"{c} {v:.0f}" for c, v in Q.attrs.get("k", score(S).attrs["k"]).items())
         + f". Split-half reliability of the score: {rel:.2f}.\n",
         "## Which weighting? (r across players; out-of-sample = score from odd rushes vs outcome on even rushes)\n",
         md(val, index=False, floatfmt=".2f"), "\n",
         "## Leaderboard\n", md(board, index=False, floatfmt=".2f"), "\n"]
write("08_speed_score.md", "\n".join(lines))
