"""Frame- and snap-level rush features measured against a pocket proxy.

Coordinates per snap: depth d (yd into the backfield past the LOS, + toward the QB), inside offset (yd toward the
ball from the rusher's own alignment), heading phi (0 = straight upfield, +90 = straight inside).
Lateral acceleration = s * dphi/dt (+ when turning inside). Writes cache/eda_frames.parquet and cache/eda_snaps.parquet.
"""
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

from common import CACHE, DT, END_EVENTS, FIELD_MID, KEY, POCKET_DEPTH, POCKET_INSIDE, edge_rush_snaps, load, write

LANDMARKS = (1.5, 2.0, 2.5)
TURN_RATE = 20.0    # deg/s inside, the "loose" turn from feasibility round 2
S_FLOOR = 3.0

r = edge_rush_snaps()
fr = load("pass_rush_frames").merge(r[KEY + ["los", "play_direction", "time_to_pressure"]], on=KEY)
fr = fr.sort_values(KEY + ["time"]).reset_index(drop=True)


def snap_frames(k: tuple, g: pd.DataFrame) -> pd.DataFrame | None:
    ev = g.event.values
    sn = np.flatnonzero(ev == "ball_snap")
    if not len(sn) or len(g) < 8:
        return None
    i0 = sn[0]
    left = g.play_direction.iat[0] == "left"
    los = g.los.iat[0]
    d = (g.x.values - los) if left else (los - g.x.values)
    yn = (53.3 - g.y.values) if left else g.y.values
    dirn = (g.dir.values + 180) % 360 if left else g.dir.values
    side = 1.0 if yn[i0] <= FIELD_MID else -1.0
    s = g.s.values
    inside = (yn - yn[i0]) * side
    phi = np.degrees(np.unwrap(np.arctan2(np.cos(np.radians(dirn)) * side, -np.sin(np.radians(dirn)))))
    w = savgol_filter(phi, 5, 2, deriv=1, delta=DT)
    v_up, v_in = s * np.cos(np.radians(phi)), s * np.sin(np.radians(phi))
    to_p = np.c_[POCKET_DEPTH - d, POCKET_INSIDE - inside]
    dist = np.hypot(*to_p.T)
    close = (v_up * to_p[:, 0] + v_in * to_p[:, 1]) / np.maximum(dist, 1e-6)
    aim = np.degrees(np.arctan2(to_p[:, 1], to_p[:, 0]))       # bearing to the pocket in the same phi convention
    t = (np.arange(len(g)) - i0) * DT
    ends = [t[i] for i in np.flatnonzero(pd.Series(ev).isin(END_EVENTS).values) if i > i0]
    t_end = min(ends) if ends else t[-1]
    return pd.DataFrame({
        "t": t, "d": d, "inside": inside, "s": s, "a": g.a.values, "phi": phi, "w": w,
        "alat": s * np.radians(w), "kappa": np.radians(w) / np.maximum(s, 0.5), "dist_p": dist, "close_p": close,
        "aim_err": np.abs((phi - aim + 180) % 360 - 180), "t_end": t_end,
    }).iloc[i0:].assign(**dict(zip(KEY, k)))


F = pd.concat([snap_frames(k, g) for k, g in fr.groupby(KEY, sort=False)], ignore_index=True)
F = F.merge(r[KEY + ["time_to_pressure"]], on=KEY)
F["t_stop"] = F.t_end.where(F.time_to_pressure.isna(), np.minimum(F.t_end, F.time_to_pressure))
F["t"] = F.t.round(1)
F.to_parquet(CACHE / "eda_frames.parquet")


def window_feats(g: pd.DataFrame, T: float) -> dict:
    """Features using only frames in [0, T] (no information from after the landmark)."""
    w = g[g.t <= T + 1e-9]
    at = w.iloc[-1]
    turn = w[(w.d > 0) & (w.s >= S_FLOOR) & (w.w >= TURN_RATE)]
    out = {"dist_p": at.dist_p, "close_p": at.close_p, "depth": at.d, "speed": at.s, "aim_err": at.aim_err,
           "turn_frames": len(turn)}
    past = w[(w.d > 0) & (w.s >= S_FLOOR)]
    if len(past) >= 3:
        out["bend_p90"] = float(np.quantile(past.alat.clip(lower=0), .9))
    if len(turn) >= 3:
        k = turn.kappa.idxmax()
        pre = w.loc[:k]
        out.update({"tight_kappa": float(turn.kappa.quantile(.9)), "turn_speed": float(turn.s.mean()),
                    "speed_loss": float(pre.s.max() - w.loc[k, "s"]), "turn_deg": float(turn.w.sum() * DT)})
    return out


rows = []
for k, g in F.groupby(KEY, sort=False):
    g = g.reset_index(drop=True)
    base = dict(zip(KEY, k))
    stop = g.t_stop.iat[0]
    base.update({"t_stop": stop, "t_end": g.t_end.iat[0],
                 "speed_0p5": g.s.iat[5] if len(g) > 5 else np.nan,
                 "dist_0p5": float(np.hypot(g.d.iat[5] - g.d.iat[0], g.inside.iat[5] - g.inside.iat[0]))
                 if len(g) > 5 else np.nan,
                 "inside_1s": g.inside.iat[10] if len(g) > 10 else np.nan,
                 "depth_1s": g.d.iat[10] if len(g) > 10 else np.nan})
    # whole-rush version (uses frames up to the stop, so it can see the pressure itself)
    base.update({f"full_{c}": v for c, v in window_feats(g, stop).items()})
    for T in LANDMARKS:
        if stop > T and len(g) > int(T / DT):
            base.update({f"L{T}_{c}": v for c, v in window_feats(g, T).items()})
    rows.append(base)
S = pd.DataFrame(rows)

ctx = ["down", "yards_to_go", "quarter", "pass_result", "player_get_off", "time_to_pressure", "pressure",
       "unblocked_pressure", "sack", "nfl_position", "display_name", "draft_year", "season"]
S = S.merge(r[KEY + ctx], on=KEY)
pa = load("pass_rush_frames", ["game_id", "play_id", "event"])
pa = pa[pa.event.isin(["play_action", "autoevent_playaction"])].drop_duplicates(["game_id", "play_id"])
S["play_action"] = S.set_index(["game_id", "play_id"]).index.isin(pa.set_index(["game_id", "play_id"]).index)
# "unclean" flags from the outline (heuristics, not exclusions yet)
S["flag_quick"] = S.t_end < 2.0
S["flag_inside_move"] = (S.inside_1s > 2.0) & (S.depth_1s < 1.5)   # stunt / twist / inside counter
S["flag_no_cross"] = S.depth_1s < 0
S.to_parquet(CACHE / "eda_snaps.parquet")

lines = ["# Feature build summary\n",
         f"- Snaps: {len(S):,} ({S.nfl_id.nunique()} DE/OLB); frames: {len(F):,}",
         f"- Pressure rate: {S.pressure.mean():.1%}; play action: {S.play_action.mean():.1%}"]
for T in LANDMARKS:
    alive = S[f"L{T}_dist_p"].notna()
    lines.append(f"- Alive at {T} s: {alive.sum():,} snaps ({alive.mean():.0%}); pressure after {T} s among them: "
                 f"{S.loc[alive, 'pressure'].mean():.1%}")
for f in ["flag_quick", "flag_inside_move", "flag_no_cross"]:
    lines.append(f"- {f}: {S[f].mean():.1%} of snaps; pressure rate {S.loc[S[f], 'pressure'].mean():.1%} "
                 f"vs {S.loc[~S[f], 'pressure'].mean():.1%}")
write("01_features.md", "\n".join(lines) + "\n")
