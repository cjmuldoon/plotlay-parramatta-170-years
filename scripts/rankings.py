# Rankings across Plotlay's election archive (lower houses, single-member seats):
#   longest held  - the longest unbroken run of one party family winning a seat at general elections (years)
#   closest/widest - two-candidate results only: the final two-candidate count where given, or a contest of exactly two
#   most candidates - candidates in one contest
import sys, pandas as pd
sys.path.insert(0, '.')
from families import family
from fillwin import fill_winners
from load_archive import load
se, el, ca = load()
PLACE = {'fed': 'Federal', 'nsw': 'NSW', 'vic': 'Victoria', 'qld': 'Queensland', 'wa': 'WA', 'sa': 'SA', 'tas': 'Tasmania', 'nt': 'NT', 'act': 'ACT'}
el = el[el.house == 'lower'][['election_id', 'kind', 'date']].drop_duplicates('election_id')
se = se[(se.house == 'lower')].merge(el, on='election_id')
se = se[(se.vacancies.fillna(1).astype(float) <= 1)]
se['year'] = se.date.str[:4].astype(int); se['place'] = se.jur.map(PLACE)
# (responsible government: the Legislative Assemblies from 1856; earlier rows are Legislative Council elections)
se = se[se.year >= 1856]
se, _ = fill_winners(se)
# (an election still being counted, with no winners recorded yet, is left out: Victoria 2026 at the time of writing)
done_e = se.groupby('election_id').winner.apply(lambda w: w.notna().any())
se = se[se.election_id.isin(done_e[done_e].index)]
# each jurisdiction's general elections in order: a run breaks when the seat misses one
order = {pl: {e: i for i, e in enumerate(d.sort_values('date').election_id.unique())} for pl, d in se[se.kind == 'general'].groupby('place')}
se['family'] = [family(p, y) if isinstance(p, str) else 'No party label' for p, y in zip(se.winner_party, se.year)]
out = []
# longest held
g = se[se.kind == 'general'].sort_values('date')
runs = []
for (pl, seat), d in g.groupby(['place', 'seat']):
    fam = None; start = None; n = 0; prev = None; pi = None
    rows = list(d.drop_duplicates('election_id').itertuples())
    for i, r in enumerate(rows + [None]):
        f = r.family if r is not None else None
        k = order[pl][r.election_id] if r is not None else None
        gap = r is not None and pi is not None and k != pi + 1
        if f != fam or gap or f in ('No party label', 'Other', 'Independent'):
            if fam and fam not in ('No party label', 'Other', 'Independent') and n >= 2:
                lost = r.year if (r is not None and not gap) else None
                gone = r is None or gap
                runs.append((pl, seat, fam, start, prev, n, lost, gap if r is not None else False))
            fam, start, n = f, (r.year if r is not None else None), 0
        n += 1; prev = r.year if r is not None else prev; pi = k
runs = pd.DataFrame(runs, columns=['place', 'seat', 'family', 'first_win', 'last_win', 'wins', 'lost_in', 'ended_by_gap'])
# (still held only when the run reaches the jurisdiction's latest general election)
latest = {pl: max(o, key=o.get) for pl, o in order.items()}
last_year = {pl: int(se[se.election_id == e].year.iloc[0]) for pl, e in latest.items()}
runs['years'] = runs.last_win - runs.first_win
top = runs.sort_values(['years', 'wins'], ascending=False).head(10)
for r in top.itertuples():
    out.append(dict(ranking='Longest held by one party family', place=r.place, seat=r.seat, year=f'{r.first_win} to {r.last_win}', detail=f'{r.family}: {r.wins} general elections in a row' + (f', lost {int(r.lost_in)}' if not pd.isna(r.lost_in) else ', unbroken at the last counted election' if r.last_win == last_year[r.place] else ', until the seat was abolished or renamed'), value=r.years))
# two-candidate results
two = []
cc = ca[ca.house == 'lower'].copy(); cc['votes'] = pd.to_numeric(cc.votes, errors='coerce')
n = cc.groupby(['election_id', 'seat']).size().rename('ncand')
PRIM = {k: dict(zip(d.candidate, d.votes)) for k, d in cc.groupby(['election_id', 'seat'])}
def ok_prim(eid, seat, fin):
    # (preferences only add: a finalist's final count is at least their first preferences)
    p = PRIM.get((eid, seat), {})
    return all(not (nm in p and pd.notna(p[nm]) and v < p[nm]) for nm, v in fin.items())
for r in se.itertuples():
    a, b = pd.to_numeric(r.tcp1_votes, errors='coerce'), pd.to_numeric(r.tcp2_votes, errors='coerce')
    prim = cc[(cc.election_id == r.election_id) & (cc.seat == r.seat)].set_index('candidate').votes if False else None
    if a > 0 and b > 0 and a != b and r.tcp1_name != r.tcp2_name and (pd.isna(r.formal) or (a + b <= float(r.formal) * 1.001 and a + b >= 0.6 * float(r.formal))) and ok_prim(r.election_id, r.seat, {r.tcp1_name: a, r.tcp2_name: b}): two.append((r.election_id, r.seat, r.place, r.year, r.kind, r.winner, max(a, b), min(a, b), r.tcp1_name if a >= b else r.tcp2_name, r.tcp2_name if a >= b else r.tcp1_name, 'final count'))
done = {(x[0], x[1]) for x in two}
for (eid, seat), d in cc.groupby(['election_id', 'seat']):
    if (eid, seat) in done or len(d) != 2 or d.votes.isna().any() or (d.votes <= 0).any(): continue
    d = d.sort_values('votes', ascending=False)
    m = se[(se.election_id == eid) & (se.seat == seat)]
    if m.empty: continue
    m = m.iloc[0]
    two.append((eid, seat, m.place, m.year, m.kind, m.winner, d.votes.iloc[0], d.votes.iloc[1], d.candidate.iloc[0], d.candidate.iloc[1], 'two candidates'))
two = pd.DataFrame(two, columns=['election_id', 'seat', 'place', 'year', 'kind', 'winner', 'w', 'l', 'wname', 'lname', 'basis'])
two['gap'] = two.w - two.l; two['share'] = 100 * two.w / (two.w + two.l)
for r in two.sort_values(['gap', 'year']).head(10).itertuples():
    out.append(dict(ranking='Closest results (votes between the final two)', place=r.place, seat=r.seat, year=str(r.year) + (' by-election' if r.kind != 'general' else ''), detail=f'{r.wname} {int(r.w):,} to {r.lname} {int(r.l):,} ({r.basis})', value=int(r.gap)))
for r in two.sort_values('share', ascending=False).head(10).itertuples():
    out.append(dict(ranking='Widest results (winner’s share of the final two)', place=r.place, seat=r.seat, year=str(r.year) + (' by-election' if r.kind != 'general' else ''), detail=f'{r.wname} {int(r.w):,} to {r.lname} {int(r.l):,} ({r.basis})', value=round(r.share, 1)))
# most candidates
m = n.reset_index().merge(se[['election_id', 'seat', 'place', 'year', 'kind', 'winner']], on=['election_id', 'seat'])
for r in m.sort_values(['ncand', 'year'], ascending=[False, True]).head(10).itertuples():
    out.append(dict(ranking='Most candidates in one contest', place=r.place, seat=r.seat, year=str(r.year) + (' by-election' if r.kind != 'general' else ''), detail=f'won by {r.winner}', value=int(r.ncand)))
import re
def nm(x):
    # ("KANIS, Jennifer" in some returns: Jennifer Kanis)
    return re.sub(r'\b([A-Z][A-Z\'-]+), ([A-Z][a-z][\w\' -]*)', lambda m: f"{m.group(2)} {m.group(1).title()}", x)
for d in out: d['detail'] = nm(d['detail'])
two.to_csv('two_candidate_results.csv', index=False)
o = pd.DataFrame(out); o.to_csv('rankings.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 80)
print(o.to_string())
print('two-candidate results:', len(two), (two.basis == 'final count').sum())
