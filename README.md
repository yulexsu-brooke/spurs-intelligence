# Spurs Intelligence
Unofficial mathematical football analytics research prototype. No affiliation with Tottenham Hotspur FC. The default dataset is synthetic and uses fictional players. It cannot support real recruitment conclusions.

## Run
Python 3.10+:
```
python -m pip install -r requirements.txt
python -m streamlit run app.py
python -m pytest -q
```
## Data contract
Upload a CSV with `player,match,progression,retention,defending,creation`. One row per player-match. Use consistent definitions and comparable minutes (e.g. per-90 successful progressive actions, under-pressure pass completion percentage, defensive actions per 90, chances created per 90). The current model averages match rows equally; restrict to comparable playing time or implement minutes weighting. All features are higher-is-better. Percentiles depend on the comparison cohort. No missing-value imputation.

## Mathematics
- Empirical percentile ranks and weighted linear utility; weights are subjective and not calibrated predictions.
- Cosine similarity on percentile vectors (positive values can compress distances).
- PCA on standardized raw aggregates; report explained variance and loadings.
- IID bootstrap of match-level means; not a causal or predictive interval.
- Exhaustive pair optimization using maximum per-feature coverage; no actual tactical synergy implied.
- Spectral centrality of symmetrized passing adjacency, valid as a simple undirected proxy; disconnected or tied leading eigenspaces can be ambiguous.
- Markov expected threat: solve (I-P)V=r for a transient substochastic transition matrix. Reward is immediate scoring probability; omitted mass terminates possession. The example is illustrative, not fitted.

## Next: real data
Inspect https://github.com/statsbomb/open-data for available matches and data-use terms before downloading. Do not assume Tonali or recent Spurs matches are covered. Build a documented event-to-player-match ETL, include minutes, event coordinates, pressure labels, source match IDs and competition. Train xT on actual events and validate on held-out matches. Do not commit raw data unless redistribution is permitted. Never invent real player data or claim an official relationship.
