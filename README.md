# NFL Big Data Bowl 2027

**Question:** Can Combine tracking show which edge rushers can turn toward the quarterback without losing speed,
separately from how fast they get off the ball? And does that ability carry over to NFL games and lead to faster
pressure? Full outline: [`Plans/outline_2026-10-16.pdf`](Plans/outline_2026-10-16.pdf).

**Current status:** EDA done; project notes (what we built, key numbers, caveats) are in [`eda/report.md`](eda/report.md).

## Layout

| Path | What |
|---|---|
| `pipeline/build_cache.py` | Raw CSVs → `cache/*.parquet`, plus the pass-rush snap and frame tables |
| `eda/01_features.py` | Frame and snap features against a pocket proxy (the QB isn't tracked) |
| `eda/02_link_a_snaps.py` | Rush-level: speed and turning vs. later pressure (landmark design) |
| `eda/03_xp_frames.py` | First expected-pressure model (fixed QB spot) and the turning → xP test |
| `eda/04_ghost_qb.py` | Ghost QB (leakage-safe QB location) and the **official xP** (ghost QB + STRAIN-style inputs) |
| `eda/05_strain.py` | STRAIN (Nguyen et al. 2023) without a tracked QB; xP / STRAIN / Edge Speed Score compared |
| `eda/06_player_combine.py` | Player-level and Combine → game correlations |
| `eda/07_bend_workarounds.py` | Why Combine bend fails; alternative bend / speed definitions |
| `eda/08_speed_score.py` | Edge Speed Score: get-off + sustained speed, adjusted for down and distance |
| `eda/09_figures.py` | All figures, each built to stand alone |
| `eda/10_combine_link.py` | Combine → games: vs. draft position, mediation through game movement |
| `eda/11_chips_and_film.py` | TE chip and stunt detection, robustness to play type, film charting list of fast vs. slow pairs |
| `eda/12_rush_video.py` | Animated single-rush clips (path with speed, acceleration and xP), alone or two rushes on one clock |
| `eda/report.md`, `eda/out/`, `eda/fig/` | Project notes, full tables, figures |
| `Plans/` | Project plan (`plan.md`) and the outline PDF |
| `Literature/Examples/` | Past Big Data Bowl winners and the STRAIN paper |
| `notes/data_facts.md` | Data quirks and measurement conventions carried over from feasibility |

## Getting the data

The competition data is not stored in this repo (it's too large, and Kaggle's rules restrict redistribution).
Download it yourself:

1. Accept the competition rules on Kaggle: https://www.kaggle.com/competitions/nfl-big-data-bowl-2027
2. Set up the Kaggle API (`pip install kaggle`, then put your API token in `~/.kaggle/kaggle.json`)
3. From the repo root, run:

   ```bash
   kaggle competitions download -c nfl-big-data-bowl-2027
   unzip nfl-big-data-bowl-2027.zip -d nfl-big-data-bowl-2027/
   ```

`nfl-big-data-bowl-2027/`, `cache/`, `data/`, `*.zip`, `*.csv` and `*.parquet` are gitignored, so nothing you download
will be committed by accident.

## Running

```bash
python pipeline/build_cache.py          # once, ~10 min
cd eda && for f in [0-9][0-9]_*.py; do python "$f"; done   # ~6 min
```

Needs pandas, pyarrow, numpy, scipy, statsmodels, scikit-learn, lightgbm, matplotlib.
