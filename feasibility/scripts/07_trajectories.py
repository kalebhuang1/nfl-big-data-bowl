"""Section 7: normalised trajectories of 10 pass-rush snaps for one high-snap edge rusher (+ LOS sanity check)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import CACHE, FEAS, load, los_x, md_table, write

rush = pd.read_parquet(CACHE / "pass_rush_snaps.parquet")
fr = pd.read_parquet(CACHE / "pass_rush_frames.parquet")
fr = fr.sort_values(["game_id", "play_id", "nfl_id", "time"]).reset_index(drop=True)

meta = rush[["game_id", "play_id", "nfl_id", "play_direction", "yardline_side", "yardline_number",
             "possession_team", "pass_result", "lined_up_position", "time_to_pressure", "display_name",
             "nfl_position"]].copy()
meta["los"] = los_x(meta.play_direction, meta.yardline_side, meta.yardline_number, meta.possession_team)
fr = fr.merge(meta, on=["game_id", "play_id", "nfl_id"])

# Normalise: offence always moves toward +x, LOS at x = 0, y flipped with x so the field is rotated, not mirrored
left = fr.play_direction.eq("left")
fr["xn"] = np.where(left, fr.los - fr.x, fr.x - fr.los)
fr["yn"] = np.where(left, 53.3 - fr.y, fr.y)

# Frames from ball_snap until the pass/sack/end, capped at 5 s
key = ["game_id", "play_id", "nfl_id"]
fr["fi"] = fr.groupby(key).cumcount()
snap_i = fr[fr.event.eq("ball_snap")].groupby(key).fi.min().rename("snap_i")
END = ["pass_forward", "qb_sack", "qb_strip_sack", "pass_shovel", "run", "qb_slide", "fumble"]
fr = fr.join(snap_i, on=key)
end_i = fr[fr.event.isin(END) & (fr.fi > fr.snap_i)].groupby(key).fi.min().rename("end_i")
fr = fr.join(end_i, on=key)
fr["end_i"] = fr.end_i.fillna(fr.snap_i + 50).clip(upper=fr.snap_i + 50)
seg = fr[(fr.fi >= fr.snap_i) & (fr.fi <= fr.end_i)]

# LOS sanity check: where are edge rushers at the snap in the normalised frame?
at_snap = seg[seg.fi == seg.snap_i]
chk = at_snap.groupby("lined_up_position").xn.describe(percentiles=[.05, .5, .95])[["count", "5%", "50%", "95%"]]
wrong_side = (at_snap.xn < 0).mean()

# Pick the highest-snap rusher who lines up mostly at EDGE
edge_share = rush.groupby("nfl_id").lined_up_position.apply(lambda s: s.eq("EDGE").mean())
cnt = rush.groupby("nfl_id").size()
flags = pd.read_parquet(CACHE / "player_sample_flags.parquet").set_index("nfl_id")
hooped = flags.index[flags.hoop >= 1]
cand = cnt[(edge_share.reindex(cnt.index) > .8) & cnt.index.isin(hooped)].sort_values(ascending=False)
pid = cand.index[0]
mine = seg[seg.nfl_id == pid]
plays = mine.drop_duplicates(["game_id", "play_id"])
rng = np.random.default_rng(3)
pick = plays.sample(10, random_state=rng.integers(1e9))[["game_id", "play_id"]]
sel = mine.merge(pick, on=["game_id", "play_id"])
name = sel.display_name.iloc[0]

fig, ax = plt.subplots(figsize=(8.5, 7), constrained_layout=True)
for (g, p), d in sel.groupby(["game_id", "play_id"]):
    ax.plot(d.yn, d.xn, color="0.75", lw=.8, zorder=1)
    sc = ax.scatter(d.yn, d.xn, c=d.s, cmap="viridis", vmin=0, vmax=9, s=12, zorder=2)
    ax.plot(d.yn.iloc[0], d.xn.iloc[0], "o", mfc="none", mec="crimson", ms=8, zorder=3)
    tag = "P" if d.time_to_pressure.notna().iloc[0] else ""
    ax.annotate(f"{d.pass_result.iloc[0]}{' ' + tag if tag else ''}", (d.yn.iloc[-1], d.xn.iloc[-1]), fontsize=7,
                xytext=(3, 3), textcoords="offset points")
ax.axhline(0, color="k", lw=1)
ax.text(ax.get_xlim()[0], 0.15, " line of scrimmage", fontsize=8, va="bottom")
ax.set_xlabel("y (yd, rotated with play direction)")
ax.set_ylabel("x relative to LOS (yd); offence moves up the page, rusher attacks downward")
ax.set_title(f"{name}: 10 random pass-rush snaps, ball_snap → pass/sack (≤ 5 s)\n"
             "o = position at snap; label = pass_result (P = credited pressure)")
ax.set_aspect("equal")
fig.colorbar(sc, ax=ax, label="speed s (yd/s)", shrink=.8)
fig.savefig(FEAS / "fig7_rush_trajectories.png", dpi=110)
plt.close(fig)

out = ["## 7. Example pass-rush trajectories\n",
       "Normalisation: LOS x from `player_play` (`yardline_side`, `yardline_number`, `possession_team`, "
       "`play_direction`), since game tracking has no ball. Plays moving left are rotated 180° so the offence always "
       "moves toward +x; LOS at x = 0. Frames run from `ball_snap` to the first pass/sack/run event (cap 5 s).\n",
       "LOS sanity check — rusher x relative to the computed LOS at the snap. With the offence moving toward +x the "
       "defence lines up at small positive x, so values should sit just above 0:\n",
       md_table(chk), "\n",
       f"Share of pass-rush snaps with the rusher on the defence's side of the computed LOS at the snap: "
       f"{(at_snap.xn > 0).mean():.1%}; more than 0.5 yd on the offence's side (a real LOS error): "
       f"{(at_snap.xn < -0.5).mean():.2%}.\n",
       f"![trajectories](fig7_rush_trajectories.png)\n",
       f"Player: **{name}** ({sel.nfl_position.iloc[0]}, {cnt[pid]} pass-rush snaps, "
       f"{edge_share[pid]:.0%} at EDGE), the highest-snap mostly-EDGE rusher who also has hoop tracking.\n"]
write("s7_traj.md", "\n".join(out))
