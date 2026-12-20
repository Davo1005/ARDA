"""Pair Fifthnote and Kilnmark. Preserve the gate and the occupied firing line."""
import json
from pathlib import Path
from sys import argv

from frontline_render_check import write
from goldspoke_checks import paired
from moonwake_regression import fields, digest
from wheeltrack_checks import manifest, summarise
from rimshift_checks import summarise as pursuit


def depth(before, after):
    assert before['floor'] == after['floor']
    assert before['results'] == after['results']
    result = {}
    for site,rows in before['results'].items():
        samples = [s for row in rows for s in row['samples']]
        hidden = sum(s['visible']==0 for s in samples)
        complete = sum(s['visible']==s['silhouette'] for s in samples)
        assert all(len(s['visibleHash'])==len(s['fullHash'])==64 for s in samples)
        result[site] = dict(tests=len(samples), hidden=hidden, complete=complete,
                            partial=len(samples)-hidden-complete)
    return dict(places=result, masks=digest(before['results']), floor=digest(before['floor']),
                floorPoints=len(before['floor']))


def interception(read):
    before,after = [read(e+'-kiln') for e in ('before','after')]
    assert before['poses']==after['poses'] and before['labels']==after['labels']
    masks = after['masks']
    assert len(masks) == len(before['masks']) == 2042
    groups = {}
    for key,s in masks.items():
        prior = before['masks'][key]
        assert all(prior[k]==s[k] for k in ('bodyHash','unobstructed','body','box','alpha')),key
        assert bool(prior['onBody']) == bool(s['onBody']), key
        site = after['labels'][key]['site']
        r = groups.setdefault(site,dict(total=0,visible=0,onBody=0,colourDifferences=0))
        r['total'] += 1
        r['visible'] += s['body'] > 0
        r['onBody'] += s['onBody'] > 0
        r['colourDifferences'] += prior['colourDeltaHash'] != s['colourDeltaHash']
    rows = {}
    for pair in ('c1A-a6B','c1B-a6A'):
        series = {}
        for slot,recipient in [('occupied/a2','a2'),('occupied/a6','a2'),('without-a2/a6','a6')]:
            names = [f'{pair}/c1/{slot}/{i}' for i in range(29,39)]
            assert all(after['labels'][name]['recipient']==recipient for name in names)
            series[slot] = [masks[name]['onBody'] for name in names]
        for tick,victim in ((28,None),(39,'a6'),(40,'a6'),(41,None)):
            assert after['labels'][f'{pair}/c1/occupied/a6/{tick}']['recipient'] == victim
        rows[pair] = series
    old,new = [read(e+'-corner') for e in ('before','after')]
    assert old['rows'] == new['rows'] and old['geometry'] == new['geometry']
    assert old['restoredAlpha'] and new['restoredAlpha']
    return dict(groups=groups, poses=after['poses'], counters=rows,
                samplesSha256=digest(masks), beforeSha256=digest(before['masks']),
                cabinet=fields(new,'geometry','fields','rows'))


def verify(root,before,after,glaze):
    def read(stem):
        return json.loads((root/(stem+'.json')).read_bytes())
    report = paired(root,before,after,{'seoul','rio-de-janeiro'})
    a,b = manifest(before), manifest(after)
    changes = sorted(k for k in a.keys() | b.keys() if a.get(k)!=b.get(k))
    assert changes and all(k.startswith(('assets/worlds/seoul/','assets/worlds/rio-de-janeiro/')) for k in changes)
    report['client'] = dict(changed=changes, before=digest(a), after=digest(b))
    for stem,records,fn in [('motion','visits',summarise),('chase','runs',pursuit)]:
        earlier,later = [read(e+'-'+stem) for e in ('before','after')]
        assert earlier[records] == later[records]
        assert not any(not r.get('arrived',True) for r in later[records])
        report[stem]=fn(later[records])
    native = {}
    for world,prefix,poses,n,source in [
        ('rio-de-janeiro','','workshop',792,root/'native/sealed'),
        ('seoul','glaze-','glaze-local',600,glaze),
    ]:
        published = json.loads((source/'comparison.json').read_bytes())
        revisions=report['stations']['revisions'][world]
        arms = [read(prefix+'damage')]
        if world=='seoul':
            arms.append(read('glaze-west'))
        shots = published['exposure']['roomShots']
        assert sum(v['accepted'] for v in shots.values()) == 7808
        assert published['routeCount'] == 32 and len(published['publications'])==2
        entry = native[world] = fields(published,'routeCount','samples','arrivalFirsts','equalities','patrolLegs')
        entry['roomShots'] = shots
        entry['encounters'] = {}
        sight = read(prefix+'sight')
        assert [sight['priorRevision'],sight['revision']] == revisions
        assert sight['samples']==92160 and not any(sight[k] for k in (
            'screened','exposed','positionChanges','relocatedSamples'))
        entry['sight'] = sight
        for stage,rev,release in zip(('before','after'),revisions,published['publications'],strict=True):
            server = report['files'][stage]['serverSha256']
            assert release['serverSha256']==server and release['mapRevision']==rev and release['world']==world
            assert read(stage+'-motion')['assembly'] == read(stage+'-chase')['assembly'] == server
            assert read(stage+'-'+poses)['revision']==rev
            assert all(d[stage]['serverSha256']==server and d[stage]['mapRevision']==rev for d in arms)
            rooms=read(stage+'-'+prefix+'encounters')
            assert rooms['serverSha256']==server and len(rooms['observations'])==4
            samples=rooms['observations']
            assert {(r['mode'],r['sample']) for r in samples} == {
                (mode,i) for mode in ('classic','gun-game') for i in (1,2)}
            assert all(r['MapRevision']==rev and r['snapshots'] and r['deviceUsers'] and r['botToBotImpacts']
                       for r in samples)
            entry['encounters'][stage]=[fields(s,'mode','sample','snapshots','deviceUsers','botToBotImpacts')
                                       for s in samples]
            if world=='seoul':
                assert all(read(stage+'-'+f)['revision']==rev for f in ('equipment','kiln','corner'))
            else:
                assert read(stage+'-shelter')['revision']==rev
        entry['damage'] = []
        for d in arms:
            assert d['world']==world and d['comparison']['passed'] and len(d['aims'])==109
            assert d['before']['damage']==d['after']['damage'] and d['before']['fixtures']==d['after']['fixtures']
            entry['damage'].append(dict(shots=d['after']['acceptedShots'], hits=digest(d['after']['damage']),
                fixtures=[fields(r,'fixture','acceptedShots','damagingShots','interveningHits')
                          for r in d['after']['fixtures']]))
        entry['local'] = depth(read('before-'+poses), read('after-'+poses))
        assert sum(s['tests'] for s in entry['local']['places'].values())==n
        if world=='seoul':
            entry['parked'] = published['parkedAmber2']
            entry['firstExchange'] = interception(read)
        else:
            for key in ('shelters','motion'):
                trials = read('before-shelter')[key]
                assert trials==read('after-shelter')[key] and len(trials)==8
                entry[key]=digest(trials)
    report['combat']=native
    return report


if __name__=='__main__':
    root, before, after, glaze = map(Path,argv[1:])
    result=verify(root,before,after,glaze)
    out=root/'verified'
    out.mkdir(parents=True,exist_ok=True)
    write(out/'regression.json',result)
    print(result['combat']['seoul']['firstExchange']['groups'])
