#!/usr/bin/env python3
"""When each token of the list first showed up on it, and what it was worth at that moment: read from the history the robots of the site write
(branch nexora-radar-state: radar/top10.json and radar/base.json, one commit every few minutes). Nothing is estimated.
   python3 entries.py CLONE_OF_THE_BRANCH → data/entries.json          (git clone --filter=blob:none --no-checkout --single-branch -b nexora-radar-state URL CLONE)"""
import json, os, subprocess, sys, time
R, HERE = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
def git(*a, inp=None): return subprocess.run(['git', '-C', R, *a], input=inp, capture_output=True, text=True).stdout
def blobs(f, L):          # the file in each of these commits, fetched all at once
    ids = git('rev-parse', *[f'{h}:{f}' for h, _ in L]).split(); git('fetch', '-q', 'origin', '--no-tags', '--no-write-fetch-head', '--filter=blob:none', '--stdin', inp='\n'.join(set(ids)) + '\n')
    for (h, c), b in zip(L, ids):
        try: yield c, json.loads(git('cat-file', 'blob', b))
        except ValueError: pass
row = lambda d: {t['token']: t for t in d.get('list', [])}
def first(f, step=2700):
    L = sorted(((h, int(c)) for h, c in (l.split() for l in git('log', '--format=%H %ct', '--', f).splitlines())), key=lambda q: q[1]); pick, last = [], 0
    for h, c in L:
        if c - last >= step: pick.append((h, c)); last = c
    seen, prev = {}, 0
    for c, d in blobs(f, pick):
        for k in row(d): seen.setdefault(k, (prev, c))
        prev = c
    # the exact commit: every one between the last read without the token and the first with it
    need = sorted({(h, c) for a, b in seen.values() for h, c in L if a < c <= b}, key=lambda q: q[1]); out = {}
    for c, d in blobs(f, need):
        for k, t in row(d).items():
            if k not in out and t.get('px') and t.get('fdv'): out[k] = {'sym': t['sym'], 'at': c, 'px': t['px'], 'fdv': t['fdv'], 'in': t.get('in')}
    print(f, len(L), 'commits,', len(pick), '+', len(need), 'read,', len(out), 'tokens', flush=True); return out
f = sys.argv[2]; json.dump(first(f), open(f'{HERE}/data/entries-{os.path.basename(f)}', 'w'), indent=0)
