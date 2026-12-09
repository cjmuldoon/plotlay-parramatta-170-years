"""Plotlay's election archive read into three tables across every jurisdiction, each row with its jurisdiction (jur):
elections, seat results and candidates. Every column as text. load() reads archive/<jur>/elections.csv.gz, seats.csv.gz and candidates/*.csv.gz."""
import os, glob, pandas as pd
A = 'archive'
JURS = ['fed', 'nsw', 'vic', 'qld', 'sa', 'wa', 'tas', 'nt', 'act']
def load(base=A):
    se, el, ca = [], [], []
    for j in JURS:
        el.append(pd.read_csv(f'{base}/{j}/elections.csv.gz', dtype=str).assign(jur=j))
        se.append(pd.read_csv(f'{base}/{j}/seats.csv.gz', dtype=str, low_memory=False).assign(jur=j))
        ca += [pd.read_csv(f, dtype=str, low_memory=False).assign(jur=j) for f in sorted(glob.glob(f'{base}/{j}/candidates/*.csv.gz'))]
    se, ca = pd.concat(se, ignore_index=True), pd.concat(ca, ignore_index=True)
    return se, pd.concat(el, ignore_index=True), ca
