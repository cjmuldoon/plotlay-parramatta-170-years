"""Every contest in the NSW seat of Parramatta, 1856 to 2023, from Plotlay's election archive: candidates, votes,
party families, votes cast and enrolment. Writes parramatta_candidates.csv (one row a candidate), parramatta_contests.csv
(one row a contest) and parramatta_families.csv (votes by family per contest, for the stacked chart)."""
import sys, glob, pandas as pd
from families import family, FAMILIES
A = 'archive/nsw'
SEAT = 'Parramatta'
el = pd.read_csv(f'{A}/elections.csv.gz', dtype=str).query("house=='lower'").drop_duplicates('election_id')
se = pd.read_csv(f'{A}/seats.csv.gz', dtype=str, low_memory=False).query("house=='lower' and seat==@SEAT")
cands = []
for f in glob.glob(f'{A}/candidates/*.csv.gz'):
    c = pd.read_csv(f, dtype=str); c = c[(c.house == 'lower') & (c.seat == SEAT)]
    if len(c): cands.append(c)
ca = pd.concat(cands).merge(el[['election_id', 'kind', 'date']], on='election_id')
ca['votes'] = pd.to_numeric(ca.votes, errors='coerce')
ca['year'] = ca.date.str[:4].astype(int)
out = []
for eid, g in ca.groupby('election_id'):
    g = g.copy()
    # 1920 to 1925: three members by proportional representation; the archive lists each party group's total and its candidates
    grp = g[g.candidate.isna()]
    note = ''
    if len(grp):
        g = g[g.candidate.notna()]; note = 'three members, proportional representation (candidates first preferences)'
    # 1913: a first count and a second ballot are both listed; the first count (all candidates) is kept
    if g.candidate.duplicated().any():
        first = g[~g.elected.eq('y')].drop_duplicates('candidate'); second = g[g.elected.eq('y')]
        won = set(second.candidate); g = first.assign(elected=first.candidate.map(lambda c: 'y' if c in won else '')); note = 'decided at a second ballot; first count shown'
    if eid == 'nsw-2011' and not g.elected.eq('y').any():
        g.loc[g.votes.idxmax(), 'elected'] = 'y'
    g['family'] = [family(p, y) for p, y in zip(g.party, g.year)]
    g['note'] = note
    out.append(g)
C = pd.concat(out).sort_values(['date', 'votes'], ascending=[True, False])
C['contest'] = [d[:4] + (' by' if k == 'by-election' else '') for d, k in zip(C.date, C.kind)]
C[['election_id', 'date', 'contest', 'kind', 'candidate', 'party', 'family', 'votes', 'elected', 'note']].to_csv('parramatta_candidates.csv', index=False)
for c in ['enrolment', 'ballots', 'formal', 'informal', 'turnout_pct', 'vacancies']: se[c] = pd.to_numeric(se[c], errors='coerce')
rows = []
for eid, g in C.groupby('election_id', sort=False):
    s = se[se.election_id == eid]; s = s.iloc[0] if len(s) else None
    w = g[g.elected.eq('y')]
    n = len(g); unopp = n == 1 or g.votes.isna().all()
    vv = g.votes.dropna().sort_values(ascending=False)
    vac = int(s.vacancies) if s is not None and pd.notna(s.vacancies) else 1
    margin = round((vv.iloc[vac - 1] - vv.iloc[vac]) / vv.sum() * 100, 1) if len(vv) > vac and vac == 1 else None
    cast = s.ballots if s is not None and pd.notna(s.ballots) else (g.votes.sum() if vac == 1 and not unopp else None)
    rows.append(dict(election_id=eid, date=g.date.iloc[0], year=int(g.year.iloc[0]), contest=g.contest.iloc[0], kind=g.kind.iloc[0], members=vac,
                     candidates=n, unopposed='yes' if unopp else '', winners='; '.join(w.candidate), winner_family=family(w.party.iloc[0], g.year.iloc[0]) if len(w) else '',
                     votes_cast=None if unopp or pd.isna(cast) else int(cast), turnout_pct=None if s is None or pd.isna(s.turnout_pct) else s.turnout_pct,
                     margin_pct=margin, note=g.note.iloc[0]))
K = pd.DataFrame(rows).sort_values('date')
# held: the run of consecutive contests won by the same family
K.to_csv('parramatta_contests.csv', index=False)
F = C.groupby(['date', 'contest', 'family'], sort=False).votes.sum().reset_index()
F['family'] = pd.Categorical(F.family, FAMILIES, ordered=True)
F = F.sort_values(['date', 'family'])
F = F.merge(K[['contest', 'votes_cast']], on='contest', how='left')  # (the line under the columns: ballots cast)
F.to_csv('parramatta_families.csv', index=False)
print(len(K), 'contests;', (K.kind == 'general').sum(), 'general;', (K.kind != 'general').sum(), 'by-elections;', (K.unopposed == 'yes').sum(), 'unopposed;', len(C), 'candidacies')
print(K[['contest', 'candidates', 'winners', 'winner_family', 'votes_cast', 'margin_pct']].to_string(index=False))
