"""Stream every raw CSV into a typed parquet file in cache/ (raw CSVs are never modified).

Also writes feasibility/out/schema.md with the raw column names / inferred dtypes.
"""
from pathlib import Path
import time

import pyarrow as pa
import pyarrow.csv as pcsv
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "nfl-big-data-bowl-2027"
CACHE = ROOT / "cache"
OUT = ROOT / "feasibility" / "out"
CACHE.mkdir(exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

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


def convert(csv_path: Path) -> pa.Schema:
    key = "game_tracking" if csv_path.name.startswith("game_tracking") else csv_path.name
    conv = pcsv.ConvertOptions(null_values=NULLS, strings_can_be_null=True,
                               column_types=FORCED.get(key, {}))
    read = pcsv.ReadOptions(block_size=64 << 20)
    out = CACHE / (csv_path.stem + ".parquet")
    t0 = time.time()
    reader = pcsv.open_csv(csv_path, read_options=read, convert_options=conv)
    writer = None
    n = 0
    for batch in reader:
        if writer is None:
            writer = pq.ParquetWriter(out, batch.schema, compression="zstd")
        writer.write_batch(batch)
        n += batch.num_rows
    writer.close()
    print(f"{csv_path.name}: {n:,} rows -> {out.name} ({time.time() - t0:.1f}s)")
    return reader.schema, n


lines = ["# Raw schemas (pyarrow-inferred, NA treated as null)\n"]
for p in sorted(RAW.glob("*.csv")):
    schema, n = convert(p)
    lines.append(f"\n## {p.name} — {n:,} rows, {len(schema)} columns\n")
    lines.append("| # | column | dtype |\n|---|---|---|")
    for i, f in enumerate(schema):
        lines.append(f"| {i + 1} | `{f.name}` | {f.type} |")
(OUT / "schema.md").write_text("\n".join(lines) + "\n")
