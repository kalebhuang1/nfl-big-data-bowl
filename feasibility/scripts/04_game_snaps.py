"""Section 4: edge rusher identification, pass-rush snap definitions, outcome coverage, tracking match, preseason."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import CACHE, FEAS, GT_FILES, PASS_RESULTS, load, md_table, write

pp = load("player_play")
pl = load("players", ["nfl_id", "display_name", "nfl_position", "draft_year"])
games = load("games")
pp = pp.merge(pl, on="nfl_id", how="left").merge(games[["game_id", "season", "season_type", "week"]], on="game_id",
                                                  how="left")
FRONT = ["DE", "OLB", "DT", "NT"]
out = ["## 4. Game pass-rush snaps\n",
       f"player_play has {len(pp):,} rows, all for the {pp.nfl_id.nunique()} cohort players "
       "(it is not a full-roster file: only cohort players appear). Seasons/types: "
       f"{pp.drop_duplicates('game_id').groupby(['season', 'season_type']).size().to_dict()} games.\n"]

# --- edge identification -----------------------------------------------------------------
xt = pd.crosstab(pp.nfl_position, pp.lined_up_position.fillna("NA"))
xt = xt.loc[[p for p in FRONT + ["ILB", "MLB", "SS", "CB", "FS"] if p in xt.index]]
xt = xt.loc[:, xt.sum() > 0]
players_by_pos = pl[pl.nfl_position.isin(FRONT)].nfl_position.value_counts()
out += ["### Who lines up on the edge\n",
        f"Cohort players by nfl_position: {players_by_pos.to_dict()} (no ILB/MLB edge candidates of note).\n",
        "Row counts, nfl_position × lined_up_position (all plays, before filtering):\n", md_table(xt), "\n",
        "`EDGE` is an explicit alignment label and is the edge alignment. The `OLB` *alignment* label is used "
        "almost entirely for off-ball defenders (safeties/CBs), not for edge rushers.\n"]

# --- pass-rush snap definitions -------------------------------------------------------------
pp["is_pass"] = pp.pass_result.isin(PASS_RESULTS)
pp["nullified"] = pp.play_nullified_by_penalty.eq("Y")
base = pp[pp.is_pass & ~pp.nullified & pp.nfl_position.isin(FRONT)].copy()
base["def_a"] = base.player_get_off.notna()
base["def_b"] = base.lined_up_position.eq("EDGE")
base["def_c"] = base.blitzing.eq(True)

n_null = int((pp.is_pass & pp.nullified & pp.nfl_position.isin(FRONT)).sum())
cnt = pd.DataFrame({
    d: base[base[d]].groupby("nfl_position").size() for d in ["def_a", "def_b", "def_c"]
}).fillna(0).astype(int)
cnt.loc["total"] = cnt.sum()
ov = base.groupby(["def_a", "def_b", "def_c"]).size().rename("rows").reset_index()
pr_a, pr_b, pr_c = base.def_a, base.def_b, base.def_c
overlap = pd.DataFrame({
    "set": ["(a) only", "(b) only", "(a) ∩ (b)", "(a) ∪ (b)", "Jaccard (a),(b)",
            "(a) ∩ (c)", "(c) not (a)", "(a) not (c)"],
    "rows": [int((pr_a & ~pr_b).sum()), int((~pr_a & pr_b).sum()), int((pr_a & pr_b).sum()),
             int((pr_a | pr_b).sum()), f"{(pr_a & pr_b).sum() / (pr_a | pr_b).sum():.2f}",
             int((pr_a & pr_c).sum()), int((pr_c & ~pr_a).sum()), int((pr_a & ~pr_c).sum())],
})
# what does player_get_off look like when the player dropped into coverage?
drop = base[base.blitzing.eq(False)]
out += ["### Pass-rush snap definitions\n",
        "Universe: cohort DE/OLB/DT/NT rows on pass plays (pass_result in C, I, S, IN, R), "
        f"excluding play_nullified_by_penalty == 'Y' ({n_null:,} rows removed).\n",
        "- (a) pass play & `player_get_off` not null\n",
        "- (b) pass play & `lined_up_position == 'EDGE'`\n",
        "- (c) *(added)* pass play & `blitzing == True`. For DL, `blitzing` is True/False on ~94% of pass-play rows "
        "and False marks dropping into coverage, so it reads as \"rushed the passer\".\n",
        "Rows (player-snaps) by definition:\n", md_table(cnt), "\n",
        "Overlap:\n", md_table(overlap, index=False), "\n",
        f"Rows where the player dropped into coverage (`blitzing == False`): {len(drop):,}; "
        f"{drop.player_get_off.notna().mean():.0%} of those still have a `player_get_off`, so (a) includes some "
        "non-rush snaps.\n"]

# Recommended working definition for the rest of the report
base["edge_share"] = base.groupby("nfl_id").def_b.transform("mean")
base["rush"] = base.def_a & ~base.blitzing.eq(False)
rush = base[base.rush].copy()
rush.to_parquet(CACHE / "pass_rush_snaps.parquet")
out += ["**Working definition used below:** (a) minus snaps flagged `blitzing == False` "
        f"→ {len(rush):,} player-snaps. Saved to `cache/pass_rush_snaps.parquet`.\n"]

# --- distribution per player ---------------------------------------------------------------------
per = rush.groupby(["nfl_id", "nfl_position"]).size().rename("snaps").reset_index()
per_edge = base[base.def_b & base.rush].groupby("nfl_id").size()
desc = per.groupby("nfl_position").snaps.describe(percentiles=[.25, .5, .75]).round(0)
thr = pd.DataFrame({f"≥{t}": per.groupby("nfl_position").snaps.apply(lambda s: int((s >= t).sum()))
                    for t in [1, 50, 100, 200, 400]})
out += ["### Pass-rush snaps per player (working definition, all seasons pooled)\n",
        md_table(desc), "\n", "Players at or above each snap threshold:\n", md_table(thr), "\n"]

fig, axs = plt.subplots(1, 2, figsize=(12, 4), constrained_layout=True)
bins = np.arange(0, per.snaps.max() + 50, 50)
for p in FRONT:
    s = per[per.nfl_position == p].snaps
    if len(s):
        axs[0].hist(s, bins=bins, alpha=.55, label=f"{p} (n={len(s)})")
axs[0].set_xlabel("pass-rush snaps per player (2023–25 pooled)"); axs[0].set_ylabel("players"); axs[0].legend()
axs[0].set_title("Pass-rush snaps per player")
for t in [50, 100, 200]:
    axs[0].axvline(t, color="k", lw=.6, ls=":")
es = base[base.rush].groupby(["nfl_id", "nfl_position"]).def_b.mean().reset_index()
for p in FRONT:
    s = es[es.nfl_position == p].def_b
    if len(s):
        axs[1].hist(s, bins=np.linspace(0, 1, 21), alpha=.55, label=p)
axs[1].set_xlabel("share of a player's pass-rush snaps aligned at EDGE"); axs[1].legend()
axs[1].set_title("How 'edge' is each player?")
fig.savefig(FEAS / "fig4_snaps_per_player.png", dpi=110)
plt.close(fig)
edge_mix = es.assign(mostly_edge=es.def_b >= .5).groupby("nfl_position").mostly_edge.agg(["sum", "count"])
out += ["![snaps](fig4_snaps_per_player.png)\n",
        "Players whose pass-rush snaps are ≥ 50% from the EDGE alignment:\n",
        md_table(edge_mix.rename(columns={"sum": "mostly_edge", "count": "players"})), "\n"]

# --- outcome coverage -------------------------------------------------------------------------------
oc = ["time_to_pressure", "quick_pressure", "sack", "time_to_qb_hurry", "unblocked_pressure", "player_get_off"]
cov = rush.groupby("nfl_position")[oc].apply(lambda d: d.notna().mean())
cov.loc["all"] = rush[oc].notna().mean()
pressure = rush.time_to_pressure.notna()
out += ["### Outcome columns on pass-rush snaps (share non-null)\n", md_table(cov, floatfmt=".3f"), "\n",
        "Interpretation: `time_to_pressure` is non-null **only when that player generated a pressure** "
        f"(pressure rate = {pressure.mean():.1%} of pass-rush snaps), so null means \"no pressure\", not missing. "
        "`quick_pressure` is only filled on pressure snaps; `time_to_qb_hurry` equals `time_to_pressure` wherever "
        f"both exist. `sack` is 0/0.5/1 on {rush.sack.notna().mean():.0%} of snaps. Pressures per player: "
        f"median {rush.groupby('nfl_id').time_to_pressure.count().median():.0f}.\n"]

# --- tracking match ----------------------------------------------------------------------------------
keys = []
snap_plays = set()
events = []
for f in GT_FILES:
    gt = load(f, ["game_id", "play_id", "nfl_id", "event", "time"])
    k = gt.groupby(["game_id", "play_id", "nfl_id"]).agg(frames=("time", "size"), t0=("time", "min"))
    keys.append(k)
    ev = gt[gt.event.notna()]
    events.append(ev.event.value_counts().rename(f))
    snap_plays |= set(map(tuple, ev.loc[ev.event == "ball_snap", ["game_id", "play_id"]].drop_duplicates().values))
    del gt
trk = pd.concat(keys)
ev_tbl = pd.concat(events, axis=1).fillna(0).astype(int)
rk = rush.set_index(["game_id", "play_id", "nfl_id"]).index
has_trk = rk.isin(trk.index)
has_snap = pd.Index(list(zip(rush.game_id, rush.play_id))).isin(pd.Index(list(snap_plays)))
match = rush.assign(has_tracking=has_trk, has_ball_snap=has_snap)
mt = match.groupby("season_type")[["has_tracking", "has_ball_snap"]].mean()
mt.loc["all"] = match[["has_tracking", "has_ball_snap"]].mean()
miss = match[~match.has_tracking]
out += ["### Do pass-rush snaps have tracking?\n",
        "Event labels present in game tracking (rows):\n", md_table(ev_tbl), "\n",
        "Share of pass-rush snaps with frames for that (game_id, play_id, nfl_id), and with a `ball_snap` event on the play:\n",
        md_table(mt, floatfmt=".3f"), "\n",
        f"Missing tracking: {len(miss):,} snaps across {miss.game_id.nunique()} games "
        f"(by season_type {miss.season_type.value_counts().to_dict()}).\n"]

# tracked plays vs player_play: also the reverse direction
pp_keys = pp.set_index(["game_id", "play_id", "nfl_id"]).index
trk_in_pp = trk.index.isin(pp_keys).mean()
out += [f"Reverse check: {trk_in_pp:.1%} of tracked (game, play, player) tuples appear in player_play.\n"]

# --- preseason -----------------------------------------------------------------------------------------
tg = trk.reset_index().groupby("game_id").t0.min().rename("first_frame").reset_index()
not_in = tg[~tg.game_id.isin(games.game_id)]
tg = tg.merge(games[["game_id", "season", "season_type"]], on="game_id", how="left")
st = tg.groupby(["season", "season_type"], dropna=False).agg(games=("game_id", "size"),
                                                           first=("first_frame", "min"), last=("first_frame", "max"))
out += ["### Preseason / unmatched games\n",
        f"Tracked games: {len(tg)}; tracked game_ids not in games.csv: **{len(not_in)}**"
        + (f" (dates {not_in.first_frame.min()[:10]} to {not_in.first_frame.max()[:10]})" if len(not_in) else "")
        + ".\n",
        "games.csv already contains preseason (`season_type == 'PRE'`). Tracked games by type:\n",
        md_table(st), "\n",
        f"Pass-rush snaps by season_type: {rush.season_type.value_counts().to_dict()}. Preseason snaps are kept in the "
        "counts above; drop them if starters' preseason usage is a concern.\n"]
write("s4_snaps.md", "\n".join(out))

# cache tracking frames for every tracked front-7 pass-rush snap (used by Sections 5–7 and later modelling)
want = rush[["game_id", "play_id", "nfl_id"]].drop_duplicates()
parts = []
for f in GT_FILES:
    gt = load(f)
    parts.append(gt.merge(want, on=["game_id", "play_id", "nfl_id"]))
pd.concat(parts, ignore_index=True).to_parquet(CACHE / "pass_rush_frames.parquet")
