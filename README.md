# NFL Big Data Bowl 2027

## Getting the data

The competition data is not stored in this repo (it's too large, and Kaggle's rules restrict redistribution). Download it yourself:

1. Accept the competition rules on Kaggle: https://www.kaggle.com/competitions/nfl-big-data-bowl-2027
2. Set up the Kaggle API (`pip install kaggle`, then put your API token in `~/.kaggle/kaggle.json`)
3. From the repo root, run:

   ```bash
   kaggle competitions download -c nfl-big-data-bowl-2027
   unzip nfl-big-data-bowl-2027.zip -d nfl-big-data-bowl-2027/
   ```

`nfl-big-data-bowl-2027/`, `data/`, `*.zip` and `*.csv` are gitignored, so nothing you download will be committed by accident.
