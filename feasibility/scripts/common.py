"""Shared paths and loaders for the feasibility scripts (reads only the parquet cache)."""
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "cache"
FEAS = ROOT / "feasibility"
OUT = FEAS / "out"          # machine-written tables that report.md is built from
OUT.mkdir(parents=True, exist_ok=True)

GT_FILES = ["game_tracking_2023", "game_tracking_2024", "game_tracking_2025"]
PASS_RESULTS = ["C", "I", "S", "IN", "R"]
HOOP = "RUN_THE_HOOP_DRILL"


def load(name: str, columns=None) -> pd.DataFrame:
    return pd.read_parquet(CACHE / f"{name}.parquet", columns=columns)


def load_game_tracking(columns=None, filters=None) -> pd.DataFrame:
    parts = []
    for f in GT_FILES:
        d = pd.read_parquet(CACHE / f"{f}.parquet", columns=columns, filters=filters)
        d["src"] = f[-4:]
        parts.append(d)
    return pd.concat(parts, ignore_index=True)


def md_table(df: pd.DataFrame, index: bool = True, floatfmt: str = ".2f") -> str:
    return df.to_markdown(index=index, floatfmt=floatfmt)


def write(name: str, text: str) -> None:
    (OUT / name).write_text(text)
    print(text)


def los_x(play_direction: pd.Series, yardline_side: pd.Series, yardline_number: pd.Series,
          possession_team: pd.Series) -> pd.Series:
    """Absolute NGS x of the line of scrimmage (field x runs 0-120, end zones 0-10 and 110-120)."""
    own_half = yardline_side.eq(possession_team)
    right = play_direction.eq("right")
    x = pd.Series(110.0 - yardline_number, index=yardline_number.index)
    x[own_half == right] = (10.0 + yardline_number)[own_half == right]
    x[yardline_number.eq(50)] = 60.0
    return x
