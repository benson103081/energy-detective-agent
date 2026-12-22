"""Exploratory robustness checks. Never refit the primary experiment on test errors."""
import csv
from statistics import mean, median
from .analysis_energy import (metadata, number, read, save, valid, merge, exclusion,
                             injections, fit, detect, raw)
from .download import validate


def sites(times):
    """Same calendar window, first eligible education/office meter per site."""
    meta = metadata()
    clock = set(times)
    with (raw/'electricity.csv').open(encoding='utf-8-sig', newline='') as stream:
        rows = csv.reader(stream)
        header = next(rows)
        columns = {k: header.index(k) for k in sorted(meta.keys() & set(header))}
        # Keep only rows in the fixed period. Don't assume the file is sorted.
        selected = [r for r in rows if r[0] in clock]
    chosen, excluded = {}, {}
    for bid, col in columns.items():
        info = meta[bid]
        site = info['site_id']
        if site in chosen:
            continue
        grid = {}
        for row in selected:
            merge(grid, row[0], number(row[col]))
        y = [grid.get(t) for t in times]
        reason = exclusion(y)
        if reason:
            excluded[bid] = reason
            continue
        obs = y[1680:]
        b0, b1 = [fit(y, weekly)[0] for weekly in (False, True)]
        e0, e1 = [mean(abs(v-b[i]) for i,v in enumerate(obs) if v is not None)
                  for b in (b0,b1)]
        chosen[site] = dict(building=bid, usage=info['primaryspaceusage'],
                            n=len(valid(obs)), B0=e0, B1=e1,
                            improvement_pct=100*(1-e1/e0) if e0 else None)
    all_sites = {meta[k]['site_id'] for k in columns}
    return dict(selected=chosen, excluded=excluded, no_match=sorted(all_sites-chosen.keys()),
                sites=len(all_sites), eligible_columns=len(columns))


def sensitivity(y, seeds=range(100)):
    base = median(valid(y[:1344]))
    raw_test = y[1680:]
    # Same injection positions for every model and threshold.
    trials = [(seed,*injections(raw_test,base,seed)) for seed in seeds]
    result = []
    for weekly in (False,True):
        for quantile in (.90,.95,.975,.99,.995,1.0):
            b,q = fit(y,weekly,quantile)
            if q <= 0:
                raise ValueError('Zero threshold needs a verified meter resolution.')
            counts = []
            for seed,z,cases in trials:
                hits = prior = new = 0
                for c in cases:
                    idx = range(c['start'], c['start']+c['length'])
                    before = any(abs(raw_test[i]-b[i])>q for i in idx)
                    after = any(abs(z[i]-b[i])>q for i in idx)
                    hits += after
                    prior += before
                    new += after and not before
                counts.append(dict(seed=seed,n=len(cases),hits=hits,prior=prior,new=new))
            result.append(dict(model='B1' if weekly else 'B0',quantile=quantile,threshold=q,
                 original_events=len(detect(raw_test,b,q)), median_hits=median(c['hits'] for c in counts),
                 minimum=min(c['hits'] for c in counts),maximum=max(c['hits'] for c in counts),
                 median_new=median(c['new'] for c in counts),runs=counts))
    return result


def breakdown(records):
    totals = {}
    for mode in ('template','fixed','agent'):
        group = [r for r in records if r['mode']==mode]
        actions = [r for r in group if r['llm']]
        totals[mode] = dict(passed=sum(r['pass'] for r in group), trials=len(group),
            rule_checks=sum(len(r['rules']) for r in group),
            tool_calls=sum(len(r['tools'])+len(r.get('outside',{}).get('tools',[])) for r in group),
            model_calls=sum(len(r['llm']) for r in group),
            tokens=sum(l.get('tokens',0) for r in group for l in r['llm']),
            fallback=sum(any(l.get('fallback') for l in r['llm']) for r in group),
            mean_seconds=mean(r['sec'] for r in group),
            active_mean_seconds=mean(r['sec'] for r in actions) if actions else None,
            by_case=[sum(r['pass'] for r in group if r['case']==i) for i in range(1,11)])
    return totals


if __name__=='__main__':
    validate()
    sample = read('sample.json')
    extra = sites(sample['time'])
    extra['sensitivity'] = sensitivity(sample['y'])
    extra['agents'] = breakdown(read('cpu_runs.json'))
    save('robustness.json', extra)
    for s, r in extra['selected'].items():
        print(s,r)
    print('no match',extra['no_match'], 'sites',extra['sites'], 'columns',extra['eligible_columns'])
    for row in extra['sensitivity']:
        print(*list(row.values())[:-1],row['runs'][42])
    print(extra['agents'])
