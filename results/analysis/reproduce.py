"""Reproduce the headline numbers of the Uncertain Spaces study from the CSV files in data/.

Run from the results/ folder:  python3 analysis/reproduce.py
Needs Python 3.9+ and numpy (scipy optional, only for the Fisher test).
All gaps are in scan pixels (see README). "two" = the participant clicked "Two words".
"""
import csv, collections, numpy as np

D = 'data/'
items = {r['item']: r for r in csv.DictReader(open(D + 'items.csv'))}
people = {r['participant']: r for r in csv.DictReader(open(D + 'participants.csv'))}
resp = list(csv.DictReader(open(D + 'responses.csv')))
OA = [k for k, r in items.items() if r['case'] == 'or-aiin']
gap = {k: float(items[k]['gap_px']) for k in OA}
share = {k: float(items[k]['share_two']) for k in OA}
by_p = collections.defaultdict(list)
for a in resp:
    by_p[a['participant']].append(a)
first = lambda p: [a for a in by_p[p] if a['repeat'] == '0']
pct = lambda x: f'{100 * x:.1f}%'
logit = lambda p: np.log(p / (1 - p))

print(f'Participants (usable runs): {len(people)}; answers: {len(resp)}; '
      f'first showings: {sum(a["repeat"] == "0" for a in resp)}')
done = [p for p, r in people.items() if r['completed'] == '1']
print(f'Completed all 65 snippets: {len(done)}')

# 1. Clip level: how much of the clip-to-clip variation in the share answering "two" the gap explains
x = np.array([gap[k] for k in OA]); y = np.array([share[k] for k in OA])
pred = []
for i in range(len(OA)):                     # leave one clip out, fit a logistic curve (linear on the logit scale)
    m = np.arange(len(OA)) != i
    b = np.polyfit(x[m], logit(y[m]), 1)
    pred.append(1 / (1 + np.exp(-np.polyval(b, x[i]))))
pred = np.array(pred)
r2 = 1 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2)
b = np.polyfit(x, logit(y), 1); t50 = -b[1] / b[0]
print(f'\n[1] or·aiin, {len(OA)} clips: the plain gap explains {pct(r2)} of the clip-to-clip variation '
      f'in the share answering "two" (held out, leave-one-clip-out). Crowd 50% point: {t50:.1f} px')

# 2. Individual answers: one shared cut-off vs a personal cut-off (people who finished, or·aiin, first showings)
def best_t(xs, ys):
    """Cut-off t (say "two" if gap > t) that gets most of this person's answers right; ties -> the lowest such cut-off."""
    u = np.unique(xs); cand = np.concatenate(([u[0] - 1], (u[:-1] + u[1:]) / 2, [u[-1] + 1]))
    acc = np.array([np.mean((xs > t) == ys) for t in cand])
    best = np.flatnonzero(acc == acc.max())
    return cand[best[0]]
shared, personal = [], []
for p in done:
    A = [(gap[a['item']], a['answer'] == 'two') for a in first(p) if a['item'] in gap]
    xs = np.array([t[0] for t in A]); ys = np.array([t[1] for t in A])
    shared.append(np.mean((xs > t50) == ys))
    hit = 0
    for k in range(len(xs)):                 # personal cut-off fitted without the clip it predicts
        m = np.arange(len(xs)) != k
        hit += (xs[k] > best_t(xs[m], ys[m])) == ys[k]
    personal.append(hit / len(xs))
always_two = np.mean([a['answer'] == 'two' for p in done for a in first(p) if a['item'] in gap])
print(f'[2] {len(done)} people who finished, or·aiin first showings:')
print(f'    always guess "two": {pct(always_two)}')
print(f'    one shared cut-off at {t50:.1f} px: {pct(np.mean(shared))}')
print(f'    a personal cut-off per person (held out): {pct(np.mean(personal))}')

# 3. Ceiling: same answer when the same snippet came back (all usable runs that reached the repeats)
same = []
for p in people:
    seen = {}
    for a in by_p[p]:
        if a['repeat'] == '0': seen[a['item']] = a['answer']
        elif a['item'] in seen: same.append(seen[a['item']] == a['answer'])
print(f'[3] Repeated snippets answered the same way: {pct(np.mean(same))} ({sum(same)} of {len(same)})')

# 4. Transliterations vs the crowd majority (share "two" > 50%)
maj = {k: share[k] > 0.5 for k in OA}
done_first = {p: [a for a in first(p) if a['item'] in gap] for p in done}
def tak_report(keys, label):
    agree = {k: (items[k]['takahashi'] == 'space') == maj[k] for k in keys}
    unc = [k for k in keys if items[k]['zl_class'] == 'uncertain']
    rate = np.mean(list(agree.values()))
    ind = np.array([np.mean([(a['answer'] == 'two') == maj[a['item']] for a in done_first[p] if a['item'] in agree]) for p in done])
    print(f'    {label}: agrees with the crowd majority on {sum(agree.values())} of {len(keys)} clips ({pct(rate)}); '
          f'on ZL-uncertain clips {sum(agree[k] for k in unc)} of {len(unc)}; '
          f'matches the crowd more often than {pct(np.mean(ind < rate))} of the {len(done)} people who finished')
    return unc
print('\n[4] Takahashi (IT 2a, 1999) vs the crowd majority, or·aiin clips:')
tk_all = [k for k in OA if items[k]['takahashi'] in ('space', 'joined')]
# f31v.5: Takahashi reads ar.aiin, so the space call is at the same r-a junction, but the letters differ
tk_strict = [k for k in tk_all if k != 'or-aiin|f31v.5|w2']
unc = tak_report(tk_all, 'all 47 clips (f31v.5 read as ar.aiin)')
tak_report(tk_strict, '46 clips with identical letters')
try:
    from scipy.stats import fisher_exact
    t = [[sum(1 for k in unc if items[k]['takahashi'] == s and maj[k] == m) for m in (True, False)] for s in ('space', 'joined')]
    print(f'    Fisher exact test, 19 ZL-uncertain clips (Takahashi call x crowd majority): p = {fisher_exact(t)[1]:.4f}')
except ImportError:
    pass
zc = [k for k in OA if items[k]['zl_class'] in ('space', 'joined')]
zl_ag = [(items[k]['zl_class'] == 'space') == maj[k] for k in zc]
print(f'    For comparison, ZL agrees with the crowd majority on {sum(zl_ag)} of {len(zc)} or·aiin clips where ZL is certain ({pct(np.mean(zl_ag))})')

# 5. Wisdom of the crowd: majority of 5 random people vs ZL's certain labels (first showings, all usable runs)
rng = np.random.default_rng(1)
def crowd5(keys):
    ans = collections.defaultdict(list)
    for a in resp:
        if a['repeat'] == '0' and a['item'] in keys: ans[a['item']].append(a['answer'] == 'two')
    hits = [(rng.choice(np.array(ans[k]), 5, replace=False).sum() >= 3) == (items[k]['zl_class'] == 'space')
            for k in keys for _ in range(2000)]
    one = np.mean([np.mean(np.array(ans[k]) == (items[k]['zl_class'] == 'space')) for k in keys])
    return one, np.mean(hits)
cert_all = [k for k, r in items.items() if r['zl_class'] in ('space', 'joined')]
for keys, lab in [(cert_all, f'all {len(cert_all)} clips where ZL is certain (all four word pairs)'), (zc, f'the {len(zc)} certain or·aiin clips')]:
    one, five = crowd5(keys)
    print(f'[5] {lab}: one random person agrees with ZL {pct(one)}; the majority of 5 random people {pct(five)}')

# 6. Familiarity (0-6 = manuscript + EVA self-rating): low 0-2, middle 3, high 4-6; first showings, all usable runs
g = {p: r['familiarity_group'] for p, r in people.items()}
cnt = collections.Counter(g.values())
print(f'\n[6] Familiarity groups: low {cnt["low"]}, middle {cnt["middle"]}, high {cnt["high"]}')
def two_share(sel):
    out = {}
    for grp in ('low', 'middle', 'high'):
        v = [a['answer'] == 'two' for a in resp if a['repeat'] == '0' and g[a['participant']] == grp and sel(a['item'])]
        out[grp] = (np.mean(v), len(v))
    return out
for lab, sel in [('or·aiin, all 47 clips', lambda k: items[k]['case'] == 'or-aiin'),
                 ('dy·qo, ZL uncertain (2 clips)', lambda k: items[k]['case'] == 'dy-qo' and items[k]['zl_class'] == 'uncertain'),
                 ('ol·chedy', lambda k: items[k]['case'] == 'ol-chedy'), ('s·aiin', lambda k: items[k]['case'] == 's-aiin')]:
    s = two_share(sel)
    print(f'    {lab}: "two" low {pct(s["low"][0])} | middle {pct(s["middle"][0])} | high {pct(s["high"][0])} '
          f'(n answers {s["low"][1]}/{s["middle"][1]}/{s["high"][1]})')
