"""One row per lower-house seat contest in Plotlay's election archive (general elections and by-elections, every
jurisdiction): date, seat, winner, winning party family. Writes every_contest.csv."""
import pandas as pd, numpy as np
from families import family
from fillwin import fill_winners
A = 'archive'
SH = {'fed': 'Federal', 'nsw': 'NSW', 'vic': 'Victoria', 'qld': 'Queensland', 'wa': 'WA', 'sa': 'SA', 'tas': 'Tasmania', 'act': 'ACT', 'nt': 'NT'}
out = []
for j, name in SH.items():
    el = pd.read_csv(f'{A}/{j}/elections.csv.gz', dtype=str).query("house=='lower'").drop_duplicates('election_id')
    se = pd.read_csv(f'{A}/{j}/seats.csv.gz', dtype=str, low_memory=False).query("house=='lower'").merge(el[['election_id', 'kind', 'date']], on='election_id')
    se = se[se.kind.isin(['general', 'by-election'])]
    se, nf = fill_winners(se)
    # (contests with no recorded winner are left out: an election still being counted, and gaps in old returns)
    se = se[se.winner.notna()]
    se['year'] = se.date.str[:4].astype(int)
    se['family'] = [family(p, y) for p, y in zip(se.winner_party, se.year)]
    se['place'] = name
    out.append(se[['place', 'election_id', 'kind', 'date', 'year', 'seat', 'winner', 'winner_party', 'family', 'enrolment', 'ballots', 'turnout_pct', 'margin_pct']])
E = pd.concat(out)
E['decimal_year'] = [round(int(d[:4]) + (int(d[5:7]) - 1) / 12 + (int(d[8:10]) - 1) / 365, 3) if len(d) >= 10 else int(d[:4]) + 0.5 for d in E.date]
E.to_csv('every_contest.csv', index=False)
print(len(E), E.groupby('place').size().to_dict(), E.kind.value_counts().to_dict(), E.year.min())
