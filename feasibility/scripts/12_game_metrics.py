"""Round 2, task 3: can each outline game metric be computed on rush snaps, and is it reliable within player?

Rush snap: DE/OLB, pass play, lined_up_position == EDGE, not nullified. Regular season by default.
Window: ball_snap until the earliest of time_to_pressure, pass_forward/shovel, sack/tackle event, or snap + 2.5 s.
No metric is related to pressure or any outcome here.
"""
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

from common import CACHE, GT_FILES, PASS_RESULTS, load, los_x, md_table, write

DT = 0.1
CAP = 25            # frames = 2.5 s
S_FLOOR = 3.0       # outline speed floor for curvature
TURN_RATE = 45.0    # deg/s toward the inside
MIN_TURN_FRAMES = 3
MAX_START_PHI = 60.0  # heading at turn start must still be mostly upfield (0 = straight upfield, 90 = straight inside)
FIELD_MID = 53.3 / 2
END_PASS = {"pass_forward", "pass_shovel"}
END_SACK = {"qb_sack", "qb_strip_sack", "tackle"}

pp = load("player_play")
pl = load("players", ["nfl_id", "display_name", "nfl_position", "draft_year"])
games = load("games", ["game_id", "season_type"])
pp = pp.merge(pl, on="nfl_id").merge(games, on="game_id")
rush = pp[pp.nfl_position.isin(["DE", "OLB"]) & pp.pass_result.isin(PASS_RESULTS)
          & pp.lined_up_position.eq("EDGE") & ~pp.play_nullified_by_penalty.eq("Y")].copy()
rush["los"] = los_x(rush.play_direction, rush.yardline_side, rush.yardline_number, rush.possession_team)
key = ["game_id", "play_id", "nfl_id"]

fr = pd.concat([load(f).merge(rush[key], on=key) for f in GT_FILES], ignore_index=True)
fr = fr.sort_values(key + ["time"])
meta = rush.set_index(key)[["play_direction", "los", "time_to_pressure", "player_get_off"]]


def unwrap_deg(a):
    return np.degrees(np.unwrap(np.radians(a)))


def snap_metrics(k, g, turn_rate: float = TURN_RATE) -> dict:
    m = meta.loc[k]
    ev = g.event.values
    snaps = np.flatnonzero(ev == "ball_snap")
    out = {"has_snap": len(snaps) > 0}
    if not len(snaps):
        return out
    i0 = snaps[0]
    n = len(g)
    ends = {"cap_2.5s": i0 + CAP, "end_of_tracking": n - 1}
    if pd.notna(m.time_to_pressure):
        ends["pressure"] = i0 + int(round(m.time_to_pressure / DT))
    for name, evs in [("pass", END_PASS), ("sack_tackle", END_SACK)]:
        hit = [i for i in np.flatnonzero(pd.Series(ev).isin(evs).values) if i > i0]
        if hit:
            ends[name] = hit[0]
    reason = min(ends, key=ends.get)
    i1 = min(ends[reason], n - 1)
    out.update({"cutoff": reason, "window_s": (i1 - i0) * DT})

    left = m.play_direction == "left"
    xn = (m.los - g.x.values) if left else (g.x.values - m.los)
    yn = (53.3 - g.y.values) if left else g.y.values
    dirn = (g.dir.values + 180) % 360 if left else g.dir.values
    on = (g.o.values + 180) % 360 if left else g.o.values
    s = g.s.values
    side = 1.0 if yn[i0] <= FIELD_MID else -1.0          # inside = toward field centre (validated vs cohort centres)

    def phi(angle):                                        # 0 = straight upfield (-x), +90 = straight inside
        up, ins = -np.sin(np.radians(angle)), np.cos(np.radians(angle)) * side
        return unwrap_deg(np.degrees(np.arctan2(ins, up)))

    ph = phi(dirn)
    w = savgol_filter(ph, 5, 2, deriv=1, delta=DT) if n >= 5 else np.zeros(n)

    # get-off (does not need a turn)
    out["getoff_col"] = m.player_get_off
    if i0 + 5 <= i1:
        out["dist_0p5"] = float(np.hypot(g.x.values[i0 + 5] - g.x.values[i0], g.y.values[i0 + 5] - g.y.values[i0]))
        out["speed_0p5"] = float(s[i0 + 5])

    # turn window: first run past the LOS, before the cutoff, turning inside fast enough at speed
    idx = np.arange(n)
    past = (idx > i0) & (idx <= i1) & (xn < 0)
    out["crossed_los"] = bool(past.any())
    cand = past & (w >= turn_rate) & (s >= S_FLOOR)
    d = np.diff(np.r_[0, cand.astype(int), 0])
    starts, stops = np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1
    runs_ = [(a, b) for a, b in zip(starts, stops) if b - a + 1 >= MIN_TURN_FRAMES]
    out["any_turn_run"] = bool(runs_)
    runs_ = [(a, b) for a, b in runs_ if ph[a] <= MAX_START_PHI]
    if not runs_:
        return out
    a, b = runs_[0]
    seg = slice(a, b + 1)
    kappa = np.radians(w[seg]) / s[seg]
    apex = a + int(np.argmax(kappa))
    alat = s[seg] * np.radians(w[seg])
    rot = ph[apex] - ph[a]
    out.update({
        "turn": True,
        "bend_p90_alat": float(np.quantile(alat, .9)),
        "speed_drop": float(s[a] - s[apex]),
        "drop_per_100deg": float(100 * (s[a] - s[apex]) / rot) if rot >= 10 else np.nan,
        "t_snap_to_turn": (a - i0) * DT,
        "t_turn_to_apex": (apex - a) * DT,
        "phi_start": float(ph[a]),
    })
    if apex + 5 <= i1:
        po = phi(on)
        gap = (po[apex:apex + 6] - ph[apex:apex + 6] + 180) % 360 - 180
        out.update({"flatten_dheading": float(ph[apex + 5] - ph[apex]), "o_minus_dir": float(np.mean(gap))})
    return out


def coverage_grid(k, g) -> dict:
    """Does any >= 0.3 s inside-turn run exist past the LOS, for several (cap, rate, floor) choices?"""
    m = meta.loc[k]
    sn = np.flatnonzero(g.event.values == "ball_snap")
    if not len(sn):
        return {}
    i0, left = sn[0], m.play_direction == "left"
    xn = (m.los - g.x.values) if left else (g.x.values - m.los)
    yn = (53.3 - g.y.values) if left else g.y.values
    dirn = (g.dir.values + 180) % 360 if left else g.dir.values
    side = 1.0 if yn[i0] <= FIELD_MID else -1.0
    ph = unwrap_deg(np.degrees(np.arctan2(np.cos(np.radians(dirn)) * side, -np.sin(np.radians(dirn)))))
    w = savgol_filter(ph, 5, 2, deriv=1, delta=DT) if len(g) >= 5 else np.zeros(len(g))
    s = g.s.values
    out = {}
    for cap in (2.5, 4.0):
        seg = slice(i0, min(i0 + int(cap / DT), len(g)))
        for rate in (20, 30, 45):
            for fl in (2, 3):
                c = (w[seg] >= rate) & (s[seg] >= fl) & (xn[seg] < 0)
                d = np.diff(np.r_[0, c.astype(int), 0])
                out[(cap, rate, fl)] = bool(((np.flatnonzero(d == -1) - np.flatnonzero(d == 1)) >= 3).any())
    return out


groups = list(fr.groupby(key, sort=False))
RATES = {"strict": TURN_RATE, "loose": 20.0}
Ms = {}
for name, rate in RATES.items():
    rows = [{"game_id": k[0], "play_id": k[1], "nfl_id": k[2], **snap_metrics(k, g, rate)} for k, g in groups]
    Ms[name] = pd.DataFrame(rows).merge(rush[key + ["season_type", "draft_year"]], on=key, how="right")
    Ms[name].to_parquet(CACHE / f"game_metrics_round2_{name}.parquet")
M = Ms["strict"]

reg_keys = set(map(tuple, rush.loc[rush.season_type == "REG", key].values))
grid = pd.DataFrame([coverage_grid(k, g) for k, g in groups if k in reg_keys])
grid = pd.DataFrame([(*c, grid[c].mean()) for c in grid.columns],
                    columns=["cap_s", "turn_rate_deg_s", "speed_floor", "share"])
grid = grid.assign(window=lambda d: d.cap_s.map("{:.1f} s cap".format) + ", " + d.turn_rate_deg_s.map("{:.0f}°/s".format)).pivot_table(index="window", columns="speed_floor", values="share", sort=False)
grid.columns = [f"floor {c:.0f} yd/s" for c in grid.columns]

# ---------------------------------------------------------------------------------------------------------------
REG = M[M.season_type == "REG"].copy()
for c in ["crossed_los", "any_turn_run", "turn", "has_snap"]:
    REG[c] = REG[c].astype("boolean").fillna(False).astype(bool)
counts = M.groupby("season_type").agg(rush_snaps=("nfl_id", "size"), players=("nfl_id", "nunique"))
METRICS = {
    "get-off: player_get_off": "getoff_col",
    "get-off: distance at 0.5 s": "dist_0p5",
    "get-off: speed at 0.5 s": "speed_0p5",
    "bend: p90 lateral accel in turn": "bend_p90_alat",
    "speed retention: drop turn start→apex": "speed_drop",
    "speed retention: drop per 100°": "drop_per_100deg",
    "phase: snap → turn start": "t_snap_to_turn",
    "phase: turn start → apex": "t_turn_to_apex",
    "flatten: heading change 0.5 s after apex": "flatten_dheading",
    "flatten: o − dir gap after apex": "o_minus_dir",
}
snaps_per = REG.groupby("nfl_id").size()
big = snaps_per[snaps_per >= 100].index


def reliability(REG: pd.DataFrame) -> pd.DataFrame:
  res = []
  for label, col in METRICS.items():
    ok = REG[col].notna() if col in REG else pd.Series(False, index=REG.index)
    d = REG[ok & REG.nfl_id.isin(big)].sort_values(["game_id", "play_id"])
    d = d.assign(half=d.groupby("nfl_id").cumcount() % 2)
    hm = d.groupby(["nfl_id", "half"])[col].mean().unstack().dropna()
    r = hm[0].corr(hm[1]) if len(hm) >= 5 else np.nan
    per_player = d.groupby("nfl_id")[col].mean()
    res.append({"metric": label, "computable_share": ok.mean(), "players_100plus": len(hm),
                "median_snaps_used": int(d.groupby("nfl_id").size().median()) if len(d) else 0,
                "split_half_r": r, "spearman_brown": 2 * r / (1 + r) if pd.notna(r) else np.nan,
                "snap_mean": REG.loc[ok, col].mean(), "snap_sd": REG.loc[ok, col].std(),
                "between_player_sd": per_player.std()})
  return pd.DataFrame(res)


# o - dir has a fixed per-player offset even in fast running; estimate it and test the baseline-corrected gap
fast = fr[fr.s > 4].assign(gap=lambda d: (d.o - d.dir + 180) % 360 - 180)
base_off = fast.groupby("nfl_id").gap.median()
fs = fast.sort_values(["game_id", "play_id"]).assign(h=lambda d: d.groupby("nfl_id").cumcount() % 2)
bh = fs.groupby(["nfl_id", "h"]).gap.median().unstack().dropna()
offset_r = bh[0].corr(bh[1])
METRICS["flatten: o − dir gap, baseline-corrected"] = "o_minus_dir_corr"


def add_corrected(R_: pd.DataFrame) -> pd.DataFrame:
    R_ = R_.merge(side_tbl, on=key, how="left")
    R_["o_minus_dir_corr"] = R_.o_minus_dir - R_.side * R_.nfl_id.map(base_off)
    return R_


# side of each snap (+1 if inside is +y in normalised coords) so the raw offset can be put in the metric's sign
sn = fr[fr.event.eq("ball_snap")].drop_duplicates(key).merge(rush[key + ["play_direction"]], on=key)
yn0 = np.where(sn.play_direction.eq("left"), 53.3 - sn.y, sn.y)
side_tbl = sn[key].assign(side=np.where(yn0 <= FIELD_MID, 1.0, -1.0))
REG = add_corrected(REG)

RES = reliability(REG)
REG_loose = Ms["loose"][Ms["loose"].season_type == "REG"].copy()
for c in ["turn"]:
    REG_loose[c] = REG_loose[c].astype("boolean").fillna(False).astype(bool)
TURN_METRICS = ["bend_p90_alat", "speed_drop", "drop_per_100deg", "t_snap_to_turn", "t_turn_to_apex",
                "flatten_dheading", "o_minus_dir", "o_minus_dir_corr"]
REG_loose = add_corrected(REG_loose)
RES_loose = reliability(REG_loose)
RES_loose = RES_loose[RES_loose.metric.isin([l for l, c in METRICS.items() if c in TURN_METRICS])]

cut = REG.cutoff.value_counts(normalize=True)
funnel = pd.Series({
    "REG rush snaps": len(REG),
    "with ball_snap frame": int(REG.has_snap.sum()),
    "rusher crosses LOS before cutoff": int(REG.crossed_los.sum()),
    "any inside-turn run (≥ 45°/s, s ≥ 3, ≥ 0.3 s) before cutoff": int(REG.any_turn_run.sum()),
    "…that starts from a mostly-upfield heading (turn window found)": int(REG.turn.sum()),
    "…with ≥ 0.5 s of frames after the apex (flatten computable)": int(REG.flatten_dheading.notna().sum()),
})
flags = pd.read_parquet(CACHE / "player_sample_flags.parquet").set_index("nfl_id")
hoopers = flags.index[flags.hoop >= 1]
def turn_players(R):
    n = R[R.turn].groupby("nfl_id").size()
    return int((n >= 100).sum()), int(((n >= 100) & n.index.isin(hoopers)).sum()), int((n >= 50).sum()), \
        int(((n >= 50) & n.index.isin(hoopers)).sum())


pc = pd.Series({
    "DE/OLB with 100+ REG EDGE rush snaps": len(big),
    "…of whom have hoop tracking": int(pd.Index(big).isin(hoopers).sum()),
    "…with 100+ REG snaps that have a turn window": int((REG[REG.turn].groupby("nfl_id").size() >= 100).sum()),
    "…and have hoop tracking": int(((REG[REG.turn].groupby("nfl_id").size() >= 100)
                                     & REG[REG.turn].groupby("nfl_id").size().index.isin(hoopers)).sum()),
})

fmt = RES.assign(computable_share=RES.computable_share.map("{:.0%}".format))
fmt_loose = RES_loose.assign(computable_share=RES_loose.computable_share.map("{:.0%}".format))
tp = pd.DataFrame({name: turn_players(R) for name, R in [("strict (45°/s)", REG), ("loose (20°/s)", REG_loose)]},
                  index=["players with 100+ turn snaps", "…with hoop tracking", "players with 50+ turn snaps",
                         "…with hoop tracking"])
out = ["### 9.3 Game metric measurability\n",
       "Rush snaps = DE/OLB, pass play, `lined_up_position == 'EDGE'`, not nullified. Regular season unless noted. "
       "Each snap's window runs from `ball_snap` to the earliest of `time_to_pressure`, `pass_forward`/`pass_shovel`, "
       "a `qb_sack`/`qb_strip_sack`/`tackle` event, or 2.5 s. Plays are normalised so the offence moves toward +x "
       "with the LOS at x = 0. Heading φ is measured from straight upfield (0°) toward the inside (+90°). "
       "**Inside** = toward the middle of the field: no ball is tracked, but on the 4,505 EDGE snaps where a cohort "
       "center gives the ball's y, this rule picks the ball's side 99.3% of the time.\n",
       "Rush snaps by season type:\n", md_table(counts), "\n",
       "Window cutoff reason (REG):\n",
       md_table(cut.rename("share").map("{:.1%}".format).to_frame()), "\n",
       f"Median window {REG.window_s.median():.1f} s.\n",
       "**Turn window.** A turn is the first run, past the LOS and before the cutoff, of at least 0.3 s where the "
       f"heading rotates inside at ≥ {TURN_RATE:.0f}°/s with s ≥ {S_FLOOR:.0f} yd/s, starting from a heading within "
       f"{MAX_START_PHI:.0f}° of straight upfield. Apex = the frame of highest curvature in that run.\n",
       md_table(funnel.rename("snaps").to_frame()), "\n",
       "Metric coverage (share of REG rush snaps) and split-half reliability (odd vs even computable snaps, DE/OLB "
       "with 100+ REG rush snaps):\n",
       md_table(fmt, index=False), "\n",
       "Players available:\n", md_table(pc.rename("players").to_frame()), "\n",
       "**Turn-window sensitivity.** Typical rushes rotate slowly: the median heading rate never exceeds about 15°/s "
       "in the first 3 s, so a 45°/s threshold only catches sharp corners. Share of REG rush snaps with any ≥ 0.3 s "
       "inside-turn run past the LOS, by cap, turn-rate threshold and speed floor (the 4 s cap is shown only for "
       "comparison; the convention is 2.5 s):\n",
       md_table(grid.map("{:.0%}".format)), "\n",
       "Turn-dependent metrics with a loose 20°/s threshold (same floor, cap and everything else):\n",
       md_table(fmt_loose, index=False), "\n",
       "Players with enough turn snaps:\n", md_table(tp), "\n",
       "**Caution on o − dir.** Even in fast running (s > 4 yd/s) each player has a fixed o − dir offset: player "
       f"medians range {base_off.min():.0f}° to {base_off.max():.0f}° (SD {base_off.std():.1f}°), and that offset is "
       f"itself perfectly repeatable (split-half r = {offset_r:.2f}, {len(bh)} players). It may come from how the "
       "sensor sits on the pads or from running style; the data cannot tell which. The \"baseline-corrected\" rows "
       "subtract each player's fast-running offset (signed toward the inside). Reliability barely changes "
       f"({RES_loose.set_index('metric').loc['flatten: o − dir gap after apex', 'spearman_brown']:.2f} raw vs "
       f"{RES_loose.set_index('metric').loc['flatten: o − dir gap, baseline-corrected', 'spearman_brown']:.2f} "
       "corrected, loose window), so the after-apex gap holds player-level signal beyond the offset. Two caveats: "
       "the snap-level SD is large (about 38°), and the outline's meaning of `o` (shoulder turn) is not verified "
       "anywhere in the data.\n"]
write("s9c_game.md", "\n".join(out))
