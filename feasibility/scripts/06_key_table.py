"""Section 6: the key sample-size table (combine hoop / 3-cone tracking × game pass-rush snaps)."""
import pandas as pd

from common import CACHE, HOOP, load, md_table, write

pl = load("players", ["nfl_id", "display_name", "nfl_position", "draft_year"])
ct = load("combine_tracking", ["event_id", "nfl_id", "drill_name", "entity_type"])
ct = ct[ct.entity_type == "PLAYER"].drop_duplicates("event_id")
rush = pd.read_parquet(CACHE / "pass_rush_snaps.parquet")

hoop_n = ct[ct.drill_name == HOOP].groupby("nfl_id").size()
cone_n = ct[ct.drill_name == "THREE_CONE_DRILL"].groupby("nfl_id").size()
snaps = rush.groupby("nfl_id").size()
snaps_reg = rush[rush.season_type != "PRE"].groupby("nfl_id").size()
snaps_edge = rush[rush.lined_up_position.eq("EDGE")].groupby("nfl_id").size()

p = pl.set_index("nfl_id")
p["hoop"] = hoop_n.reindex(p.index).fillna(0).astype(int)
p["cone"] = cone_n.reindex(p.index).fillna(0).astype(int)
p["snaps"] = snaps.reindex(p.index).fillna(0).astype(int)
p["snaps_reg"] = snaps_reg.reindex(p.index).fillna(0).astype(int)
p["snaps_edge"] = snaps_edge.reindex(p.index).fillna(0).astype(int)
p.reset_index().to_parquet(CACHE / "player_sample_flags.parquet")


def row(d: pd.DataFrame) -> dict:
    return {
        "players": len(d),
        "any hoop": int((d.hoop >= 1).sum()),
        "2+ hoop": int((d.hoop >= 2).sum()),
        "50+ snaps": int((d.snaps >= 50).sum()),
        "100+ snaps": int((d.snaps >= 100).sum()),
        "200+ snaps": int((d.snaps >= 200).sum()),
        "**hoop & 100+**": int(((d.hoop >= 1) & (d.snaps >= 100)).sum()),
        "hoop & 50+": int(((d.hoop >= 1) & (d.snaps >= 50)).sum()),
        "hoop & 200+": int(((d.hoop >= 1) & (d.snaps >= 200)).sum()),
        "hoop & 100+ (no preseason)": int(((d.hoop >= 1) & (d.snaps_reg >= 100)).sum()),
        "hoop & 100+ EDGE-aligned": int(((d.hoop >= 1) & (d.snaps_edge >= 100)).sum()),
        "2+ hoop & 100+": int(((d.hoop >= 2) & (d.snaps >= 100)).sum()),
        "any 3-cone trk": int((d.cone >= 1).sum()),
        "3-cone & 100+": int(((d.cone >= 1) & (d.snaps >= 100)).sum()),
        "hoop & 3-cone & 100+": int(((d.hoop >= 1) & (d.cone >= 1) & (d.snaps >= 100)).sum()),
    }


tables = []
for label, positions in [("DE/OLB", ["DE", "OLB"]), ("DE/OLB/DT", ["DE", "OLB", "DT"]),
                         ("DE/OLB/DT/NT", ["DE", "OLB", "DT", "NT"])]:
    d = p[p.nfl_position.isin(positions)]
    rows = {str(y): row(d[d.draft_year == y]) for y in sorted(d.draft_year.unique())}
    rows["pooled"] = row(d)
    tables.append((label, pd.DataFrame(rows)))

# Who is in the main intersection (DE/OLB, hoop & 100+)?
core = p[p.nfl_position.isin(["DE", "OLB"]) & (p.hoop >= 1) & (p.snaps >= 100)].sort_values("snaps", ascending=False)
core_list = core[["display_name", "nfl_position", "draft_year", "hoop", "snaps", "snaps_reg", "snaps_edge"]]

# Why do DE/OLB fall out?
de = p[p.nfl_position.isin(["DE", "OLB"])]
loss = pd.Series({
    "DE/OLB in cohort": len(de),
    "no hoop tracking": int((de.hoop == 0).sum()),
    "  of which < 100 snaps anyway": int(((de.hoop == 0) & (de.snaps < 100)).sum()),
    "hoop but < 100 snaps": int(((de.hoop >= 1) & (de.snaps < 100)).sum()),
    "hoop & 100+": int(((de.hoop >= 1) & (de.snaps >= 100)).sum()),
})

out = ["## 6. Key table: who has combine tracking AND enough game pass-rush snaps\n",
       "Positions are `players.nfl_position`. Snaps use the Section 4 working definition (pass play, not nullified, "
       "`player_get_off` present, not flagged as dropping into coverage), 2023–25 pooled including preseason unless "
       "noted. \"EDGE-aligned\" counts only snaps with `lined_up_position == 'EDGE'`.\n",
       *[f"**{label}**\n\n{md_table(t)}\n" for label, t in tables],
       "### Where DE/OLB players drop out\n", md_table(loss.rename("players").to_frame()), "\n",
       f"### The {len(core)} DE/OLB in the main intersection (hoop & 100+ snaps)\n",
       md_table(core_list, index=False), "\n"]
write("s6_key_table.md", "\n".join(out))
