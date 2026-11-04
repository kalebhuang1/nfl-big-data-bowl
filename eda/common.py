"""Shared paths, loaders and conventions for the correlation EDA (reads only the parquet cache)."""
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache"
EDA = ROOT / "eda"
OUT = EDA / "out"           # machine-written tables
FIG = EDA / "fig"
OUT.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)

DT = 0.1
FIELD_MID = 53.3 / 2
KEY = ["game_id", "play_id", "nfl_id"]

# Pocket proxy (the QB is never tracked). Calibrated on pressure snaps, where the rusher is within ~2 yd of the QB
# at time_to_pressure: median depth 7.25 yd behind the LOS, median 3.7 yd inside the rusher's own alignment.
POCKET_DEPTH = 7.25
POCKET_INSIDE = 3.7

# Events that end the rush (ball out, QB down, or QB running).
END_EVENTS = {"pass_forward", "pass_shovel", "qb_sack", "qb_strip_sack", "run", "tackle", "handoff", "fumble",
              "lateral", "out_of_bounds", "autoevent_passinterrupted", "qb_slide"}


# The official expected-pressure model: ghost QB location + STRAIN-style inputs, season-held-out (built by 04).
OFFICIAL_XP = "ghost QB + STRAIN features"
# Player measures built on the ghost QB ignore frames after this (s): the median time to throw is 2.8 s, and later the
# real QB has often moved away from the pre-snap ghost QB, so a rusher can "reach" a spot the QB has left.
DEAD_AFTER = 3.0


def load(name: str, columns=None) -> pd.DataFrame:
    return pd.read_parquet(CACHE / f"{name}.parquet", columns=columns)


def write(name: str, text: str) -> None:
    (OUT / name).write_text(text)
    print(text)


def md(df: pd.DataFrame, index: bool = True, floatfmt: str = ".2f") -> str:
    return df.to_markdown(index=index, floatfmt=floatfmt)


def los_x(play_direction: pd.Series, yardline_side: pd.Series, yardline_number: pd.Series,
          possession_team: pd.Series) -> pd.Series:
    """Absolute NGS x of the line of scrimmage (field x runs 0-120, end zones 0-10 and 110-120)."""
    own_half = yardline_side.eq(possession_team)
    right = play_direction.eq("right")
    x = pd.Series(110.0 - yardline_number, index=yardline_number.index)
    x[own_half == right] = (10.0 + yardline_number)[own_half == right]
    x[yardline_number.eq(50)] = 60.0
    return x


def load_xp() -> pd.DataFrame:
    """Official frame-level xP: KEY, t, xp (frames from 0.5 s after the snap until the rush ends)."""
    return load("eda_xp_ghost", KEY + ["t", OFFICIAL_XP]).rename(columns={OFFICIAL_XP: "xp"})


def rush_sustained() -> pd.DataFrame:
    """Per-rush sustained speed: mean speed from 0.5 s to 2.0 s after the snap (or until the play ends / pressure),
    frames past the LOS only. Defined on every rush that lasts past ~0.8 s, so unlike turn speed it doesn't keep
    only the reps where the rusher already got to the corner."""
    f = load("eda_frames", KEY + ["t", "d", "s", "t_stop"])
    f = f[(f.t > 0.5) & (f.t <= 2.0 + 1e-9) & (f.t <= f.t_stop + 1e-9) & (f.d > 0)]
    g = f.groupby(KEY).s.agg(["mean", "size"])
    return g[g["size"] >= 3]["mean"].rename("sustained_speed").reset_index()


def rush_xp() -> pd.DataFrame:
    """Per-rush xP summaries from frames up to DEAD_AFTER: peak_xp = highest xP; xp_rise = largest gain in xP over
    any 1.0 s window (how quickly he becomes a threat; xP before 0.5 s counts as 0)."""
    x = load_xp().query("t <= @DEAD_AFTER + 1e-9").sort_values(KEY + ["t"])
    x["rise"] = x.xp - x.groupby(KEY).xp.shift(int(round(1 / DT))).fillna(0)
    return x.groupby(KEY).agg(peak_xp=("xp", "max"), xp_rise=("rise", "max")).reset_index()


def edge_rush_snaps() -> pd.DataFrame:
    """Regular-season DE/OLB pass rushes from an EDGE alignment (built by pipeline/build_cache.py)."""
    r = load("pass_rush_snaps")
    r = r[(r.season_type == "REG") & r.lined_up_position.eq("EDGE") & r.nfl_position.isin(["DE", "OLB"])].copy()
    r["los"] = los_x(r.play_direction, r.yardline_side, r.yardline_number, r.possession_team)
    r["pressure"] = r.time_to_pressure.notna()
    return r
