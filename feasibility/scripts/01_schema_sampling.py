"""Section 1: schema check against expected names + sampling-interval check for both tracking sources."""
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from common import CACHE, GT_FILES, OUT, load, md_table, write

# Columns the project plan relies on, by file.
EXPECTED = {
    "players": ["nfl_id", "display_name", "draft_year", "nfl_position"],
    "combine_results": ["draft_year", "nfl_id", "combine_position", "three_cone", "short_shuttle"],
    "combine_tracking": ["draft_year", "event_id", "nfl_id", "time", "drill_type", "drill_name", "attempt",
                         "x", "y", "s", "a", "dis", "dir"],
    "player_play": ["game_id", "play_id", "nfl_id", "team_abbr", "lined_up_position", "possession_team",
                    "play_direction", "yardline_side", "yardline_number", "pass_result",
                    "play_nullified_by_penalty", "player_get_off", "time_to_pressure", "quick_pressure",
                    "sack", "time_to_qb_hurry", "blitzing", "unblocked_pressure",
                    "home_team_win_probability_added", "visitor_team_win_probability_added"],
    "games": ["game_id", "season", "season_type", "week", "home_team_abbr", "visitor_team_abbr"],
    "game_tracking_2023": ["game_id", "play_id", "nfl_id", "time", "x", "y", "s", "a", "dis", "o", "dir", "event"],
}
EXPECTED["game_tracking_2024"] = EXPECTED["game_tracking_2025"] = EXPECTED["game_tracking_2023"]

rows = []
for name, cols in EXPECTED.items():
    actual = pq.read_schema(CACHE / f"{name}.parquet").names
    for c in cols:
        if c not in actual:
            close = [a for a in actual if a[:12] == c[:12]]
            rows.append({"file": name, "expected": c, "status": "MISSING", "actual_match": ", ".join(close)})
mismatch = pd.DataFrame(rows)

# Gap distribution helper ------------------------------------------------------------
def gap_summary(t: pd.Series, keys: list[pd.Series]) -> tuple[dict, pd.Series]:
    """t: datetime series already sorted within keys."""
    same = np.ones(len(t) - 1, dtype=bool)
    for k in keys:
        same &= (k.values[1:] == k.values[:-1])
    gaps = np.diff(t.values.astype("datetime64[ms]").astype(np.int64)) / 1000.0
    gaps = gaps[same]
    rounded = pd.Series(np.round(gaps, 2))
    summ = {
        "n_gaps": len(gaps),
        "median_s": float(np.median(gaps)),
        "n_not_0.1": int(np.sum(np.abs(gaps - 0.1) > 1e-6)),
        "share_not_0.1": float(np.mean(np.abs(gaps - 0.1) > 1e-6)),
        "share_0.0": float(np.mean(gaps == 0)),
        "share_>0.1": float(np.mean(gaps > 0.1 + 1e-6)),
        "share_<0.1_nonzero": float(np.mean((gaps > 0) & (gaps < 0.1 - 1e-6))),
        "max_s": float(gaps.max()),
    }
    return summ, rounded.value_counts().head(8)


schema_md = (OUT / "schema.md").read_text().replace("\n## ", "\n#### ").split("\n#### ")[1:]
details = ["<details><summary>" + blk.split("\n", 1)[0] + "</summary>\n\n" + blk.split("\n", 1)[1].strip() + "\n\n</details>\n"
           for blk in schema_md]
def fmt(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for c in df.columns:
        if c.startswith("share"):
            df[c] = df[c].map(lambda v: f"{v:.5%}")
        elif c.startswith(("n_", "dup")):
            df[c] = df[c].map(lambda v: f"{int(v):,}")
    return df


out = ["## 1. Schema check\n",
       "Actual column names and dtypes (pyarrow-inferred from the raw CSVs, `NA` read as null; click to expand):\n",
       *details,
       "### Expected columns not found under the expected name\n",
       md_table(mismatch, index=False) if len(mismatch) else "_none_", "\n"]

# Combine tracking: key = event_id
ct = load("combine_tracking", ["event_id", "entity_type", "time", "drill_name"])
ct = ct[ct.entity_type == "PLAYER"]
ct["t"] = pd.to_datetime(ct.time)
ct = ct.sort_values(["event_id", "t"], kind="stable")
c_sum, c_vc = gap_summary(ct.t, [ct.event_id])
dup = ct.duplicated(["event_id", "t"]).sum()

out += ["### Sampling interval\n",
        "**Combine tracking** (PLAYER rows, gaps within `event_id`)\n",
        md_table(fmt(pd.DataFrame([c_sum])), index=False), "\n",
        "Most common gaps (s):\n", md_table(c_vc.rename("count").to_frame()), "\n",
        f"Duplicate (event_id, time) rows: {dup}\n"]

# Game tracking: key = game_id, play_id, nfl_id
g_rows, g_vcs = [], []
for f in GT_FILES:
    gt = load(f, ["game_id", "play_id", "nfl_id", "time"])
    gt["t"] = pd.to_datetime(gt.time)
    gt = gt.sort_values(["game_id", "play_id", "nfl_id", "t"], kind="stable")
    s, vc = gap_summary(gt.t, [gt.game_id, gt.play_id, gt.nfl_id])
    s["file"] = f
    s["dup_rows"] = int(gt.duplicated(["game_id", "play_id", "nfl_id", "t"]).sum())
    g_rows.append(s)
    g_vcs.append(vc.rename(f))
    del gt
gdf = pd.DataFrame(g_rows).set_index("file")
out += ["\n**Game tracking** (gaps within `game_id, play_id, nfl_id`)\n",
        md_table(fmt(gdf)), "\n",
        "Most common gaps (s):\n", md_table(pd.concat(g_vcs, axis=1).fillna(0).astype(int)), "\n"]

write("s1_schema.md", "\n".join(out))
