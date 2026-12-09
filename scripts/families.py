"""Party families: every party label in Plotlay's election archive grouped into the lineages people know, so a chart
across 170 years has a handful of colours. The grouping (stated on the showcase page):
  Labor                     Labor and Labour in every spelling and branch, Lang Labor, Queensland Labor
  Liberal and forerunners   Free Trade, Anti-Socialist, Liberal Reform, Commonwealth Liberal, Liberal (1909 to 1917),
                            Nationalist, National Labor (1916), the National parties of Queensland and SA (1917 to
                            1923), the Australian National League (SA), United Australia, the NSW Democratic Party of 1943 to
                            1945, Liberal, Liberal and Country League, Liberal National, Country Liberal (NT)
  Country and Nationals     Country, Farmers and Settlers, Victorian Farmers Union, Progressive (NSW 1920 to 1927),
                            Country Progressive, National Country, National, Nationals
  Protectionist             Protectionist (1887 to 1909), Barton's National Federal Party (1898) and the NSW
                            Progressive Party of 1901 to 1904
  Ministerial and Opposition  members grouped by support for the government, before parties
  No party label            contests before party labels were recorded
  Independent, Greens, Other
Only the first label is read where a multi-member seat lists several (they are listed winner by winner)."""
import re

FAMILIES = ['Labor', 'Liberal and forerunners', 'Country and Nationals', 'Protectionist', 'Ministerial and Opposition', 'Greens', 'Independent', 'Other', 'No party label']
COLOURS = {'Labor': '#d62828', 'Liberal and forerunners': '#1c4f9c', 'Country and Nationals': '#0f6b3a', 'Protectionist': '#d99a1e',
           'Ministerial and Opposition': '#9c8f78', 'Greens': '#6cc04a', 'Independent': '#8a8a8a', 'Other': '#8e5ba8', 'No party label': '#cfc8b8'}


def family(label, year=None):
    s = str(label or '').strip()
    s = s.split(';')[0].strip() if ';' in s and s.split(';')[0].strip() else s.replace(';', '').strip()
    l = s.lower()
    y = int(year) if year else 0
    if not l or l in ('nan', 'unknown', 'none') or 'pre-party' in l: return 'No party label'
    if re.search(r'democratic labo|d\.?l\.?p\b|anti-communist', l): return 'Other'
    if re.search(r'national labo', l): return 'Liberal and forerunners'
    if re.search(r'independent', l) and not re.search(r'independent (free trade|protectionist)', l): return 'Independent'
    if re.search(r'^ind\b|^ind\.', l): return 'Independent'
    if l in ('lab', 'cl'): return 'Labor'
    if l in ('grn', 'gns'): return 'Greens'
    if l in ('min', 'opp'): return 'Ministerial and Opposition'
    if l.startswith('uap'): return 'Liberal and forerunners'
    if l.startswith('group ') and ';' in str(label): return family(';'.join(p for p in str(label).split(';')[1:] if p.strip()), year)
    if re.search(r'labo|\balp\b', l): return 'Labor'
    if re.search(r'minister|opposition|government|anti-government', l): return 'Ministerial and Opposition'
    if re.search(r'protection', l): return 'Protectionist'
    if l.startswith('progressive') and y and y <= 1906: return 'Protectionist'
    if re.search(r'free trade|anti-socialist|liberal reform|commonwealth liberal|nationalist|united australia|\buap\b|liberal|\blcl\b|\blnp\b|\blp\b|\blib|country liberal|\bclp\b|national defence league|australian reform|people\'s party|^reform', l): return 'Liberal and forerunners'
    if l == 'democratic' and 1943 <= y <= 1945: return 'Liberal and forerunners'
    if re.search(r'^united$', l) and 1920 <= y <= 1932: return 'Liberal and forerunners'
    # (early labels with "national" in them that are not the Country party: Barton's National Federal Party of 1898,
    # the conservative National parties of Queensland and SA from 1917 and SA's Australian National League)
    if re.search(r'international|national education|national political league|young australia', l): return 'Other'
    if 'national federal' in l: return 'Protectionist'
    if 'australian national league' in l or (re.fullmatch(r'national( sa| qld)?', l) and 1916 <= y <= 1923): return 'Liberal and forerunners'
    if re.search(r'country|farmers|settlers|\bvfu\b|\bcpnp\b|national|\bnp\b|\bnats?\b|progressive', l): return 'Country and Nationals'
    if re.search(r'green', l): return 'Greens'
    return 'Other'


if __name__ == '__main__':
    import sys, pandas as pd
    se = pd.read_pickle(sys.argv[1]); el = pd.read_pickle(sys.argv[2])
    se = se[se.house == 'lower'].merge(el[['election_id', 'house', 'date']].drop_duplicates(['election_id', 'house']), on=['election_id', 'house'])
    se['year'] = se.date.str[:4].astype(int)
    se['fam'] = [family(p, y) for p, y in zip(se.winner_party, se.year)]
    t = se.groupby(['winner_party', 'fam'], dropna=False).agg(n=('seat', 'size'), y0=('year', 'min'), y1=('year', 'max')).reset_index().sort_values('n', ascending=False)
    pd.set_option('display.width', 200, 'display.max_rows', 500)
    print(se.fam.value_counts())
    print(t[t.fam == 'Other'].head(60).to_string(index=False))
