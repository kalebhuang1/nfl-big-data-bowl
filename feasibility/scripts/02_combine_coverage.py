"""Section 2: combine drill coverage, hoop-like drill search, hoop / 3-cone / shuttle coverage."""
import numpy as np
import pandas as pd

from common import HOOP, load, md_table, write

ct = load("combine_tracking")
ct = ct[ct.entity_type == "PLAYER"].sort_values(["event_id", "time"], kind="stable")
cr = load("combine_results")
pl = load("players", ["nfl_id", "nfl_position"])
pos = cr[["nfl_id", "combine_position"]].merge(pl, on="nfl_id", how="outer")
ct = ct.merge(pos, on="nfl_id", how="left")

out = ["## 2. Combine drill coverage\n"]

# --- full drill table ---------------------------------------------------------------
att = ct.groupby(["drill_type", "drill_name"]).agg(attempts=("event_id", "nunique"), players=("nfl_id", "nunique"))
bypos = (ct.drop_duplicates("event_id").groupby(["drill_type", "drill_name", "combine_position"]).nfl_id.nunique()
         .unstack(fill_value=0))
bypos.columns = [f"players_{c}" for c in bypos.columns]
tbl = att.join(bypos).fillna(0).astype(int)
out += ["### Every drill (attempts = distinct event_id; position columns = distinct players by combine_position)\n",
        md_table(tbl), "\n"]

# --- hoop / arc search ------------------------------------------------------------
hoop_names = sorted(n for n in ct.drill_name.unique() if "HOOP" in n.upper())


def turning(g: pd.DataFrame) -> pd.Series:
    """Heading change (deg) while moving; also share of moving frames turning > 90 deg/s."""
    g = g[g.s > 1.0]
    if len(g) < 5:
        return pd.Series({"abs_turn_deg": np.nan, "net_turn_deg": np.nan, "share_fast_turn": np.nan})
    psi = np.unwrap(np.radians(g.dir.values))
    d = np.degrees(np.diff(psi))
    return pd.Series({"abs_turn_deg": np.abs(d).sum(), "net_turn_deg": d.sum(),
                      "share_fast_turn": np.mean(np.abs(d) / 0.1 > 90)})


front7 = ct[ct.drill_type.isin(["SKILL_DRILLS_DL", "SKILL_DRILLS_LB"])]
tq = front7.groupby(["drill_type", "drill_name", "event_id"]).apply(turning, include_groups=False)
tq = tq.groupby(["drill_type", "drill_name"]).median().sort_values("abs_turn_deg", ascending=False)
out += ["### Hoop / arc drill search\n",
        f"Drill names containing 'HOOP' (case-insensitive): {', '.join(f'`{n}`' for n in hoop_names)}\n",
        "No DL/LB drill name contains CIRCLE, ARC, LOOP, BEND or similar. To catch arc drills with uninformative "
        "names, every DL/LB drill is ranked by how much it turns (median per attempt, frames with s > 1 yd/s):\n",
        md_table(tq, floatfmt=".1f"), "\n"]

# --- hoop details -------------------------------------------------------------------
h = ct[ct.drill_name == HOOP]
ha = h.groupby("event_id").agg(nfl_id=("nfl_id", "first"), draft_year=("draft_year", "first"),
                               frames=("x", "size"), nfl_position=("nfl_position", "first"),
                               combine_position=("combine_position", "first"))
per_player = ha.groupby("nfl_id").size()
out += ["### RUN_THE_HOOP_DRILL detail\n",
        f"- Attempts: {len(ha)}; players: {ha.nfl_id.nunique()}\n",
        "- Attempts per player:\n", md_table(per_player.value_counts().rename_axis("attempts").rename("players").to_frame()), "\n",
        "- Frames per attempt (10 Hz):\n", md_table(ha.frames.describe().to_frame().T, index=False, floatfmt=".1f"), "\n",
        "- Players by nfl_position x draft year:\n",
        md_table(ha.drop_duplicates("nfl_id").pivot_table(index="nfl_position", columns="draft_year", values="nfl_id",
                                                          aggfunc="count", fill_value=0, margins=True)), "\n",
        f"- combine_position of hoop runners: {ha.drop_duplicates('nfl_id').combine_position.value_counts().to_dict()}\n",
        "- Direction is **not** encoded in the drill name (only one hoop name exists). The path is a figure-8: "
        "every attempt contains one clockwise lobe and one counter-clockwise lobe, so each attempt measures both "
        "turn directions (verified per attempt in Section 3).\n"]

# --- 3-cone and shuttle ----------------------------------------------------------------
for drill, col in [("THREE_CONE_DRILL", "three_cone"), ("SHORT_SHUTTLE", "short_shuttle")]:
    d = ct[ct.drill_name == drill]
    da = d.groupby("event_id").agg(nfl_id=("nfl_id", "first"), frames=("x", "size"),
                                   nfl_position=("nfl_position", "first"), combine_position=("combine_position", "first"))
    trk = set(da.nfl_id)
    off = set(cr.loc[cr[col].notna(), "nfl_id"])
    both = trk & off
    by = (pd.DataFrame({"nfl_id": sorted(trk | off)}).merge(pos, on="nfl_id", how="left")
          .assign(tracking=lambda x: x.nfl_id.isin(trk), official=lambda x: x.nfl_id.isin(off)))
    by_pos = by.groupby("combine_position").agg(tracking=("tracking", "sum"), official=("official", "sum"),
                                                both=("nfl_id", lambda s: len(set(s) & both)))
    out += [f"### {drill} tracking coverage\n",
            f"- Attempts: {len(da)}; players with tracking: {len(trk)}; attempts per player: "
            f"{da.groupby('nfl_id').size().value_counts().sort_index().to_dict()}\n",
            f"- Frames per attempt: median {da.frames.median():.0f}, range {da.frames.min()}–{da.frames.max()}\n",
            f"- Official `{col}` time in combine_results: {len(off)} players. Tracking AND official: {len(both)}; "
            f"tracking only: {len(trk - off)}; official only: {len(off - trk)}\n",
            md_table(by_pos.astype(int)), "\n",
            "- Edge-relevant (DE/OLB/DT/NT) players with tracking: "
            f"{by[by.tracking & by.nfl_position.isin(['DE', 'OLB', 'DT', 'NT'])].nfl_position.value_counts().to_dict()}\n"]

# players who have any combine tracking vs. who are in combine_results
any_trk = set(ct.nfl_id)
out += [f"\n_Context_: {len(any_trk)} of {len(cr)} cohort players have any combine tracking.\n"]
write("s2_combine.md", "\n".join(out))
