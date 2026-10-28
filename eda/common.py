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


def edge_rush_snaps() -> pd.DataFrame:
    """Regular-season DE/OLB pass rushes from an EDGE alignment (built by pipeline/build_cache.py)."""
    r = load("pass_rush_snaps")
    r = r[(r.season_type == "REG") & r.lined_up_position.eq("EDGE") & r.nfl_position.isin(["DE", "OLB"])].copy()
    r["los"] = los_x(r.play_direction, r.yardline_side, r.yardline_number, r.possession_team)
    r["pressure"] = r.time_to_pressure.notna()
    return r
