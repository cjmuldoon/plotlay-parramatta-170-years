"""A seat whose winner is not recorded but whose final two-candidate count is: the winner read from that count."""
import pandas as pd


def fill_winners(se):
    se = se.copy()
    a, b = pd.to_numeric(se.tcp1_votes, errors='coerce'), pd.to_numeric(se.tcp2_votes, errors='coerce')
    miss = se.winner.isna() & a.notna() & b.notna() & (a != b) & se.tcp1_name.notna() & se.tcp2_name.notna()
    one = miss & (a > b)
    se.loc[one, 'winner'] = se.loc[one, 'tcp1_name']; se.loc[one, 'winner_party'] = se.loc[one, 'tcp1_party']
    two = miss & (b > a)
    se.loc[two, 'winner'] = se.loc[two, 'tcp2_name']; se.loc[two, 'winner_party'] = se.loc[two, 'tcp2_party']
    return se, int(miss.sum())
