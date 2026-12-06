# Spurs Intelligence v4.0
Independent football analytics prototype, not affiliated with Tottenham Hotspur FC.

## Run (Windows PowerShell)
```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```
Live season data is retrieved on demand from https://fantasy.premierleague.com/api/bootstrap-static/ and player history from element-summary. Internet access required; no bundled real dataset. Cache lasts 30 minutes. API is public-facing but undocumented; availability and fields can change. Check provider terms before redistribution or public deployment. Fantasy assists are not necessarily official assists. No actual transfer fees, pressure events or pass coordinates are inferred. Markov and graph examples are synthetic. Rankings use cohort-relative percentiles; PCA and distances use standardized season rates. No predictive validation. Tonali is selected only if present in the feed. Tests use synthetic inputs.

## V3 tactical modules
- First Team photo gallery: 36 user-supplied portraits, matched using filename strings, never used as evidence of squad membership. For private local use; confirm image rights before public distribution. Images excluded from git by default.
- Optimal XI: confirm exact eligible roles manually. FPL broad positions are insufficient for detailed roles. The Hungarian algorithm maximizes sum of weighted league-cohort midrank percentiles per role, with each player used once. Missing metrics are not imputed. No automatic claims about injuries, pressing or precise position performance. Formation ranking is exploratory and not a causal prediction.
- Historical formations: on demand, retrieves StatsBomb open data Premier League 2015/16 (competition 2, season 27). Match sample may be incomplete; exact starting roles from Starting XI events. Source: https://github.com/statsbomb/open-data ; review terms and attribution requirements before redistribution. Current season FPL data is separate. Network access required, historical requests may fail. No live data bundled.
- Run with `py -m pip install -r requirements.txt` then `py -m streamlit run app.py` from this folder. 

## v3.1
Fixed history-tab variable collision. Current roster excludes explicit user correction (Cristian Romero) and separates unavailable registrations and portrait archive matches at other clubs. FPL status is not proof of departure.

## v4.0 — visual refresh
New navy/lilywhite editorial masthead, supplied portrait feature, season overview with exposure and positional distribution, responsive first-team cards grouped by position, consistent Plotly chart styling and an updated tactical pitch. The source and interpretation of statistics, manual eligibility constraints, historical sample and archive exclusions are unchanged. Hero photos are archival, not a claim of membership. Images remain excluded from git. Use the same Windows commands above.

## v4.1 — portrait matching
The private ZIP contains 36 supplied images in `assets/players/`. Public GitHub clones omit them; copy your authorized local images into that directory. Restart Streamlit after copying. The First Team page includes a portrait coverage diagnostic showing the feed name and matched filename. Explicit name aliases (including Solanke-Mitchell), normalization, and duplicate filename handling improve matching without claiming a transfer or using face recognition. Unmatched records keep initials. The live feed may use additional names; check the diagnostic and add specific aliases if needed.
