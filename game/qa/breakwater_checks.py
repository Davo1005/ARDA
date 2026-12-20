"""Compare the Bluewake and Breakwater servers without switching an existing player."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from sys import argv
from urllib.request import urlopen

HISTORY = Path(__file__).resolve().parents[1] / 'verification/arda-worlds'
STAGES = ('before', 'after')


def digest(record):
    return sha256(json.dumps(record, separators=(',', ':'), sort_keys=True).encode()).hexdigest()


def read_history(label):
    return json.loads((HISTORY / label / 'checks/regression.json').read_bytes())


def motion_checks(root, folders, prior):
    def read(tag, label):
        row = json.loads((root / f'{tag}-{label}.json').read_bytes())
        assert row['assembly'] == hashes[tag], (tag, label, row['assembly'])
        return row

    hashes = {tag: sha256((p / 'PrismYard.Server.dll').read_bytes()).hexdigest()
              for tag,p in zip(STAGES,folders,strict=True)}
    assert hashes['before'] == prior['files']['after']['serverSha256']
    reference = read_history('keelturn')['spindle']['cadence']['afterSha256']
    changes, summary = {}, dict(serverSha256=hashes)
    for label,field,count,expected in (
        ('motion','visits',2368,prior['motion']['sha256']),
        ('chase','runs',384,prior['chase']['sha256']),
        ('edge','runs',160,reference),
        ('directions','turns',27,prior['contactTraces']['sha256'])):
        old, new = (read(tag,label)[field] for tag in STAGES)
        assert len(old) == len(new) == count and digest(old) == expected, label
        deltas = [dict(index=i,before=a,after=b) for i,(a,b) in enumerate(zip(old,new)) if a != b]
        if deltas:
            changes[label] = deltas
        summary[label] = dict(samples=count, beforeSha256=expected, afterSha256=digest(new), changed=len(deltas))
    view = [read(tag,'directions')['recordings'] for tag in STAGES]
    assert len(view[0]) == len(view[1]) == 48
    for a,b in zip(*view, strict=True):
        if a == b:
            continue
        assert (a['Key'],a['cyanAtA']) == (b['Key'],b['cyanAtA'])
        p,q = (b64decode(lane['xyz']) for lane in (a,b))
        x,y = (b64decode(lane['rays']) for lane in (a,b))
        changes.setdefault('movingSight',[]).append(dict(
            world=a['Key'],cyanAtA=a['cyanAtA'],revision=[a['MapRevision'],b['MapRevision']],
            changedPositions=sum(p[i:i+24]!=q[i:i+24] for i in range(0,len(p),24)),
            changedRays=sum((m^n).bit_count() for m,n in zip(x,y,strict=True))))
    summary['movingSight'] = dict(lanes=48, beforeSha256=digest(view[0]), afterSha256=digest(view[1]))
    summary['differences'] = changes
    (root/'motion-comparison.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    if changes:
        raise AssertionError(f"{[(k,len(v)) for k,v in changes.items()]} changed. See {root/'motion-comparison.json'}")
    print('Matched all fixed-rate lofts, direct visits, pursuits, contact paths and moving sight.')
    return summary


def complete(root, folders, urls, prior, proof):
    from fanlight_checks import paired
    from frontline_render_check import write
    from keelturn_checks import sight
    from moonwake_regression import SUITES
    from rimshift_checks import summarise as pursuit
    from sailcloth_checks import WORLD, circuits, encounters
    from wheeltrack_checks import manifest, summarise

    def read(key):
        return json.loads((root/(key+'.json')).read_bytes())

    result = paired(root,*folders,set())
    uploads = [manifest(p) for p in folders]
    assert uploads[0] == uploads[1] and digest(uploads[0]) == prior['client']['after']
    result['client'] = dict(sha256=digest(uploads[0]),files=len(uploads[0]),unchangedPhotos=144)
    hashes = [proof['serverSha256'][s] for s in STAGES]
    assert hashes[0] != hashes[1] and hashes == [result['files'][s]['serverSha256'] for s in STAGES]
    assert result['stations']['beforeSha256'] == result['stations']['afterSha256'] == prior['stations']['afterSha256']
    revisions = {k:v[0] for k,v in result['stations']['revisions'].items()}
    assert revisions == {k:v[1] for k,v in prior['stations']['revisions'].items()}
    for url in urls:
        for world,revision in revisions.items():
            with urlopen(url.rstrip('/') + '/api/arena?world=' + world,timeout=30) as res:
                assert json.load(res)['mapRevision'] == revision
    for field in ('routesSha256','visitHashByWorld','races','coverChecks','walkModulesSha256'):
        assert result[field] == prior[field], field
    for suite in SUITES:
        report = read('after-'+suite)
        for key,baseline in report['baseline'].items():
            if key != 'serverSha256':
                assert baseline == report['candidate'][key], (suite,key)
    assert all(s['turnWithoutFootsteps'] for s in result['audio'].values())
    progress = read('progress')
    assert digest(progress) == prior['walkProgress']['sha256'] and progress['total'] == 98
    result['walkProgress'] = dict(states=98,keys=len(progress['checkpoints']),
        harbour=progress['checkpoints'][WORLD],sha256=digest(progress))

    visits = read('after-motion')['visits']
    result['motion'] = summarise(visits)
    result['chase'] = pursuit(read('after-chase')['runs'])
    result['movingSight'] = sight(read,hashes,revisions)
    for field in ('motion','chase','movingSight'):
        assert result[field] == prior[field]
    edge = read('after-edge')
    assert edge['revision'] == read('before-edge')['revision'] == revisions[WORLD]
    base = {(v['target'],v['team'],v['slot']):v for v in visits if v['world']==WORLD}
    assert len(base) == 128
    checks = {}
    for hz in (20,30,40,50,60):
        checks[hz] = {}
        for target in ('sailmakers-loft','harbour-sail-repair-loft'):
            runs = [r for r in edge['runs'] if r['hz']==hz and r['target']==target]
            assert len(runs) == len({(r['team'],r['slot']) for r in runs}) == 16
            for r in runs:
                assert r['plans']==1 and not r['contacts'] and r['miss'] < .8
                if hz == 60:
                    v = base[target,r['team'],r['slot']]
                    assert r['traceSha256']==v['sha256'] and r['tick']==v['ticks']
            checks[hz][target] = dict(visits=len(runs), contacts=0, plans=len(runs), sha256=digest(runs),
                                      maxMissM=max(r['miss'] for r in runs))
    rev = [revisions[WORLD]]*2
    result['spindle'] = dict(lofts=checks, native=circuits(read,rev,hashes),
                             rooms=encounters(read,rev,hashes))
    assert result['spindle']['native'] == read_history('keelturn')['spindle']['native']
    result['traceComparison'] = proof
    result['referenceReports'] = {name:sha256((HISTORY/name/'checks/regression.json').read_bytes()).hexdigest()
                                  for name in ('bluewake','keelturn')}
    out = root/'verified'
    out.mkdir(exist_ok=True)
    write(out/'regression.json',result)
    print('Passed 24 worlds, Spindle Quay, live rooms, audio, guided routes and station controls.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    root = Path(argv[1])
    packages = [Path(s) for s in argv[2:4]]
    previous = read_history('bluewake')
    comparison = motion_checks(root,packages,previous)
    if argv[4:] != ['--motion']:
        assert len(argv)==6
        complete(root,packages,argv[4:],previous,comparison)
