"""Round 2: coverage of the remaining outline inputs (counts only; nothing is related to anything)."""
import pandas as pd

from common import CACHE, load, md_table, write

flags = pd.read_parquet(CACHE / "player_sample_flags.parquet")
gm = pd.read_parquet(CACHE / "game_metrics_round2_loose.parquet")
cr = load("combine_results")
ct = load("combine_tracking", ["event_id", "nfl_id", "drill_name", "entity_type"])
ct = ct[ct.entity_type == "PLAYER"].drop_duplicates("event_id")

de = flags[flags.nfl_position.isin(["DE", "OLB"])].set_index("nfl_id")
reg = gm[gm.season_type == "REG"]
reg_snaps = reg.groupby("nfl_id").size()
turn_snaps = reg[reg.turn.astype("boolean").fillna(False).astype(bool)].groupby("nfl_id").size()
de["reg_edge_snaps"] = reg_snaps.reindex(de.index).fillna(0).astype(int)
de["turn_snaps"] = turn_snaps.reindex(de.index).fillna(0).astype(int)
de = de.join(cr.set_index("nfl_id"), rsuffix="_cr")
for drill, col in [("THREE_CONE_DRILL", "cone_trk"), ("SHORT_SHUTTLE", "shuttle_trk")]:
    de[col] = de.index.isin(ct[ct.drill_name == drill].nfl_id)

groups = {
    "all DE/OLB": de,
    "hoop & 100+ REG EDGE snaps (Link B pool)": de[(de.hoop >= 1) & (de.reg_edge_snaps >= 100)],
    "hoop & 50+ turn snaps (loose window)": de[(de.hoop >= 1) & (de.turn_snaps >= 50)],
}
cols = {"official three_cone": "three_cone", "official short_shuttle": "short_shuttle",
        "official three_cone AND short_shuttle": None, "ten_yd_split": "ten_yd_split",
        "combine_weight": "combine_weight", "arm_length": "arm_length", "wing_span": "wing_span",
        "hand_size": "hand_size", "3-cone tracking": "cone_trk", "shuttle tracking": "shuttle_trk"}
tab = {}
for g, d in groups.items():
    row = {"players": len(d)}
    for label, c in cols.items():
        if c is None:
            row[label] = int((d.three_cone.notna() & d.short_shuttle.notna()).sum())
        elif d[c].dtype == bool:
            row[label] = int(d[c].sum())
        else:
            row[label] = int(d[c].notna().sum())
    tab[g] = row
T = pd.DataFrame(tab)

games_cols = list(load("games").columns)
ct_cols = list(load("combine_tracking").columns)
out = ["### 9.4 Coverage of the remaining outline inputs\n",
       "These are counts only. \"Link B pool\" = DE/OLB with hoop tracking and 100+ regular-season EDGE rush snaps; "
       "\"turn snaps\" use the loose (20°/s) window from 9.3.\n",
       md_table(T), "\n",
       f"- `games.csv` columns: {', '.join(games_cols)}. There is no stadium, roof or surface field, so ground friction "
       "cannot be estimated from the competition data.\n",
       f"- Combine tracking columns: {', '.join(ct_cols)}. There is no orientation (`o`), as the outline expects.\n"]
write("s9d_inputs.md", "\n".join(out))
