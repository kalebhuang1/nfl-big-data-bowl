"""Build cache/ from the raw Kaggle CSVs (raw files are never modified). Run once before eda/.

1. Stream every raw CSV into a typed parquet file.
2. cache/pass_rush_snaps.parquet: cohort DL rows on pass plays (pass_result in C, I, S, IN, R), not nullified by
   penalty, with a player_get_off, minus coverage drops (blitzing == False). Joined to players and games.
3. cache/pass_rush_frames.parquet: the game-tracking frames for those snaps.
"""
from pathlib import Path
import time

import pandas as pd
import pyarrow as pa
import pyarrow.csv as pcsv
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "nfl-big-data-bowl-2027"
CACHE = ROOT / "cache"
CACHE.mkdir(exist_ok=True)

GT_FILES = ["game_tracking_2023", "game_tracking_2024", "game_tracking_2025"]
PASS_RESULTS = ["C", "I", "S", "IN", "R"]
FRONT = ["DE", "OLB", "DT", "NT"]
NULLS = ["NA", ""]

# Force types we care about so chunks don't disagree on inferred types.
FORCED = {
    "combine_tracking.csv": {"event_id": pa.string(), "nfl_id": pa.int64(), "attempt": pa.int64(),
                             "time": pa.string(), "drill_type": pa.string(), "drill_name": pa.string(),
                             "entity_type": pa.string()},
    "game_tracking": {"game_id": pa.int64(), "play_id": pa.int64(), "nfl_id": pa.int64(),
                      "time": pa.string(), "x": pa.float64(), "y": pa.float64(), "s": pa.float64(),
                      "a": pa.float64(), "dis": pa.float64(), "o": pa.float64(), "dir": pa.float64(),
                      "event": pa.string()},
    "player_play.csv": {"game_clock": pa.string(), "pass_result": pa.string(), "lined_up_position": pa.string(),
                        "play_nullified_by_penalty": pa.string(), "route_ran": pa.string(),
                        "coverage_assignment": pa.string(), "coverage_assignment_at_snap": pa.string(),
                        "team_coverage_man_zone": pa.string(), "team_coverage_type": pa.string(),
                        "offense_formation": pa.string(), "receiver_alignment": pa.string(),
                        "pass_length": pa.float64(), "penalty_yards": pa.float64(),
                        "player_get_off": pa.float64(), "time_to_pressure": pa.float64(),
                        "time_to_qb_hurry": pa.float64(), "time_to_pressure_allowed": pa.float64(),
                        "peak_pressure_probability_allowed": pa.float64(), "dropback_duration": pa.float64(),
                        "separation_at_pass_forward": pa.float64(), "cushion": pa.float64(),
                        "expected_yards_after_catch": pa.float64(), "rec_yards": pa.float64(),
                        "rush_yards": pa.float64(), "yards_after_catch": pa.float64()},
}


def convert(csv_path: Path) -> None:
    key = "game_tracking" if csv_path.name.startswith("game_tracking") else csv_path.name
    conv = pcsv.ConvertOptions(null_values=NULLS, strings_can_be_null=True, column_types=FORCED.get(key, {}))
    out = CACHE / (csv_path.stem + ".parquet")
    t0 = time.time()
    reader = pcsv.open_csv(csv_path, read_options=pcsv.ReadOptions(block_size=64 << 20), convert_options=conv)
    writer, n = None, 0
    for batch in reader:
        if writer is None:
            writer = pq.ParquetWriter(out, batch.schema, compression="zstd")
        writer.write_batch(batch)
        n += batch.num_rows
    writer.close()
    print(f"{csv_path.name}: {n:,} rows -> {out.name} ({time.time() - t0:.1f}s)")


for p in sorted(RAW.glob("*.csv")):
    convert(p)

pp = pd.read_parquet(CACHE / "player_play.parquet")
pl = pd.read_parquet(CACHE / "players.parquet", columns=["nfl_id", "display_name", "nfl_position", "draft_year"])
games = pd.read_parquet(CACHE / "games.parquet", columns=["game_id", "season", "season_type", "week"])
pp = pp.merge(pl, on="nfl_id", how="left").merge(games, on="game_id", how="left")
rush = pp[pp.pass_result.isin(PASS_RESULTS) & ~pp.play_nullified_by_penalty.eq("Y") & pp.nfl_position.isin(FRONT)
          & pp.player_get_off.notna() & ~pp.blitzing.eq(False)]
rush.to_parquet(CACHE / "pass_rush_snaps.parquet")
print(f"pass_rush_snaps: {len(rush):,} rows")

want = rush[["game_id", "play_id", "nfl_id"]].drop_duplicates()
frames = pd.concat([pd.read_parquet(CACHE / f"{f}.parquet").merge(want, on=["game_id", "play_id", "nfl_id"])
                    for f in GT_FILES], ignore_index=True)
frames.to_parquet(CACHE / "pass_rush_frames.parquet")
print(f"pass_rush_frames: {len(frames):,} rows")
