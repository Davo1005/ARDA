"""Compare Cinder Library and Saffron Tideworks players before and after Bookcloth.

Replay the complete stationary controls and both native and displayed positions.
Pilot mode injects only one local art module and must not be used for release proof.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from lantern_readability import PROBE, stats, trials
from skiff_readability import load, sample, scene, static_cases, write

MAPS = {
    'cinder': ('cinder-library', 'vellum.js'),
    'saffron': ('saffron-tideworks', 'tideprint.js')
}
EDGES = {
    'cinder': {(15,-100),(14,-50),(94,-50),(13,0)},
    'saffron': {(100,-50),(97,450),(98,450)}
}


def cases(leaf, level, phase, stage):
    root = leaf/level/'sealed'
    path = root/f'{phase}-{level}-readability.json'
    moving = load(path)
    poses, labels = moving['poses'], moving['labels']
    assert sum(k['victim']=='c5' for k in labels.values()) == (36 if level=='cinder' else 90)
    inputs = [path]
    if stage == 'fixed':
        if level == 'cinder':
            inputs.append(root/f'{phase}-cinder-static.json')
            control = load(inputs[-1])
            assert control['revision']==moving['revision']
            queries, groups = trials(control)
        else:
            queries, groups = static_cases()
            assert len(queries)==113
    elif stage == 'team':
        assert level=='saffron'
        queries, groups = {}, {}
        for key,p in poses.items():
            if '/SS/' not in key or labels[key]['offsetMm'] not in (0,300,350,400):
                continue
            assert labels[key]['victim']=='c5'
            for mode in ('full','a3','a5','duel'):
                actors = [a for a in p['actors'] if (a['id']=='c5' if mode=='duel' else a['id']!=mode)]
                queries[key+'/'+mode]={**p,'actors':actors}
                groups[key+'/'+mode]=mode
        assert len(queries)==80
    else:
        queries, groups = {}, {}
        for key,p in poses.items():
            row = labels[key]
            edge = (row['aim'],row['offsetMm']) in EDGES[level]
            groups[key] = 'damage' if row['victim']=='c5' else 'edge' if edge else 'other'
            assert (not edge or row['victim'] is None) and len(p['actors'])==15
            queries[key]=p if stage=='native' else {
                **p, 'actors':[p['presented'] if a['id']=='c5' else a for a in p['actors']]}
        assert list(groups.values()).count('edge') == (16 if level=='cinder' else 6)
    return moving['revision'], queries, groups, {p.name:sha(p.read_bytes()) for p in inputs}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def capture(args, browser, level, stage):
    rev, queries, groups, files = cases(args.native, level, args.phase, stage)
    if args.phase == 'after':
        _, original, original_groups, _ = cases(args.native, level, 'before', stage)
        assert original == queries and original_groups == groups, 'The native shots or poses changed'
    world, filename = MAPS[level]
    page, revision = scene(browser,args.url,world,partial=True)
    assert revision==rev
    if args.override:
        assert args.phase=='before'
        module = Path(args.override)/world/filename
        intercepts=[]
        source=module.read_bytes()
        def replace(route):
            intercepts.append(route.request.url)
            route.fulfill(body=source,content_type='text/javascript')
        page.route('**/'+filename+'*',replace)
        page.reload()
        from lampline_check import OPEN
        assert page.evaluate(OPEN.replace('gyumri', world))==rev
        assert len(intercepts)==1
        files[filename]=sha(source)
    page.evaluate(PROBE.replace('![0,14].includes(others.length)', '![0,13,14].includes(others.length)'))
    if args.pilot:
        assert stage in ('native','delayed')
        queries = {k:p for k,p in queries.items() if groups[k] in ('edge','damage')}
        groups = {k:groups[k] for k in queries}
    rows = sample(page, queries, [], {})
    page.close()
    return dict(revision=rev, files=files, chrome=browser.version,
                counts=stats(rows,groups), groups=groups, rows=rows)


def comparison(old, new, pilot):
    """Separate silhouette losses from a different backdrop under the same pixels."""
    if not pilot:
        assert old['groups'] == new['groups']
    fields = ('n','b','rgb','bodyRGB','propRGB','strong')
    changes = []
    totals = dict(rows=0, alphaChanges=0, bodyChanges=0, rgbChanges=0, partialLosses=0,
                  hidden=0, bodyHidden=0, colourHidden=0, bodyColourHidden=0)
    for mode, readings in new['rows'].items():
        for key, row in readings.items():
            source = old['rows'][mode][key]
            totals['rows'] += 1
            if source==row:
                continue
            # The sparse arrays contain the full RGBA difference and body-only
            # difference for every surviving target sample in raster order.
            def mask(r, column):
                return {p[0]:p[column] for p in r['pixels'] if p[column]}
            a,b = mask(source,1),mask(row,1)
            c,d = mask(source,2),mask(row,2)
            totals['alphaChanges'] += (a!=b)
            totals['bodyChanges'] += (c!=d)
            totals['rgbChanges'] += [p[3:] for p in source['pixels']] != [p[3:] for p in row['pixels']]
            totals['partialLosses'] += bool(a.keys()-b.keys() or c.keys()-d.keys())
            for counter,metric in zip(('hidden','bodyHidden','colourHidden','bodyColourHidden'),fields[:4]):
                totals[counter] += bool(source[metric] and not row[metric])
            changes.append(dict(mode=mode,key=key,group=new['groups'][key],
                                before=[source[f] for f in fields],after=[row[f] for f in fields],
                                deltaAlpha=sum(b.values())-sum(a.values()),
                                deltaBodyAlpha=sum(d.values())-sum(c.values()),
                                peakRGB=[source['peak'],row['peak']],
                                lost=sorted(a.keys()-b.keys()),gained=sorted(b.keys()-a.keys()),
                                bodyLost=sorted(c.keys()-d.keys()),bodyGained=sorted(d.keys()-c.keys())))
    return dict(before=old['revision'],after=new['revision'],metrics=fields,totals=totals,
                changed=changes,beforeCounts=old['counts'],afterCounts=new['counts'])


def run(args):
    if args.phase=='after':
        assert args.compare and not args.override and not args.pilot
    args.output.mkdir(parents=True,exist_ok=True)
    if args.pilot:
        args.stages = [stage for stage in args.stages if stage in ('native', 'delayed')]
        assert args.stages, 'Pilot requires a native or delayed pass'
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for level in args.maps:
            for stage in args.stages:
                if level=='cinder' and stage=='team':
                    continue
                d = capture(args, browser, level, stage)
                name = f'{level}-{stage}.json.gz'
                if args.compare:
                    before=json.loads(gzip.decompress((args.compare/name).read_bytes()))
                    summary=comparison(before,d,args.pilot)
                    write(args.output/f'{level}-{stage}-comparison.json',summary)
                    print(level,stage,summary['totals'],flush=True)
                raw=json.dumps(d, separators=(',',':')).encode()
                (args.output/name).write_bytes(gzip.compress(raw,mtime=0))
                print(level,stage,len(d['groups'])*2,'done',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('native',type=Path)
    parser.add_argument('phase',choices=('before','after'))
    parser.add_argument('output',type=Path)
    parser.add_argument('--maps',nargs='+',choices=MAPS,default=list(MAPS))
    parser.add_argument('--stages',nargs='+',choices=('native','delayed','fixed','team'),
                        default=['native','delayed','fixed','team'])
    parser.add_argument('--compare',type=Path)
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--override',type=Path)
    run(parser.parse_args())
