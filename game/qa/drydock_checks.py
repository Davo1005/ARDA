"""Compare Icebound and Drydock using each release's own published server and client."""
from hashlib import sha256
import json
from pathlib import Path
from sys import argv
from urllib.request import urlopen

from fanlight_checks import paired
from frontline_render_check import write
from keelturn_checks import sight
from moonwake_regression import digest, SUITES
from rimshift_checks import summarise as pursuit
from sailcloth_checks import BOTH, WORLD, circuits, encounters, panels, tours, walk
from wheeltrack_checks import manifest, summarise


# ArenaVersion.ComputeMapRevision pins historical arena.js for the other thirteen worlds.
SHARED = set('cape-town gyumri lisbon marrakesh melbourne montreal rio-de-janeiro seoul stockholm tokyo yerevan'.split())
SCRIPTS = ['arena.js','assets/worlds/cape-town/scene.js','assets/worlds/cape-town/rain.js']


def served(url, path):
    with urlopen(url.rstrip('/')+'/'+path,timeout=30) as response:
        return response.read()


def publications(folders, urls, result, prior):
    clients = [manifest(path) for path in folders]
    old,new = clients
    assert digest(old) == prior['client']['sha256']
    assert result['files']['before']['serverSha256'] == prior['files']['after']['serverSha256']
    changed = sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))
    assert set(changed) == {s+ext for s in SCRIPTS for ext in ('','.gz','.br')}, changed
    assert all(result['files'][s]['plates']==144 and result['files'][s]['plateManifestSha256']==
               prior['client']['plateManifestSha256'] for s in BOTH)
    client = result['client'] = dict(changes=changed,before=digest(old),after=digest(new),unchangedPlates=144)
    client['servedScripts'] = {}
    for tag,url,assets in zip(BOTH,urls,clients,strict=True):
        values = {s:sha256(served(url,s)).hexdigest() for s in SCRIPTS if s in assets}
        assert all(assets[k]==v for k,v in values.items())
        client['servedScripts'][tag] = values
    layouts = result['servedLayouts'] = {}
    for world,pair in result['stations']['revisions'].items():
        a,b = [json.loads(served(url,'api/arena?world='+world)) for url in urls]
        assert [a.pop('mapRevision'),b.pop('mapRevision')] == pair
        assert a==b and a['world']==world
        assert pair[0] == prior['stations']['revisions'][world][1]
        layouts[world] = digest(a)
    assert len(layouts)==24 and result['stations']['beforeSha256']==prior['stations']['afterSha256']


def movement(read, hashes, result, prior):
    """Use real binaries for all visits, chases and both assignments of every opening."""
    revisions = result['stations']['revisions']
    for field, key in [('motion','visits'),('chase','runs'),('edge','runs')]:
        a,b = [read(tag+'-'+field) for tag in BOTH]
        assert [a['assembly'],b['assembly']] == hashes and a[key]==b[key], field
        if field=='edge':
            assert [a['revision'],b['revision']] == revisions[WORLD]
            assert len(a[key])==160 and digest(a[key])==prior['lofts']['sha256']
            assert all(r['plans']==1 and not r['contacts'] and r['miss']<=.8 for r in a[key])
            result['fixedRateLofts'] = prior['lofts']
    visits = read('after-motion')['visits']
    chase = read('after-chase')['runs']
    assert len(visits)==2368 and len(chase)==384
    seats = {(world,team,slot) for world in revisions for team in ('cyan','amber') for slot in range(8)}
    for rows in (visits,chase):
        assert {(v['world'],v['team'],v['slot']) for v in rows}==seats
    assert all(r['arrived'] and r['miss']<=1.35 and 0<=r['acquired']<=r['tick'] for r in chase)
    for visit in visits:
        assert visit['plans']==1 and visit['missMetres']<=.8 and visit['sight']>0
    result['motion'] = summarise(visits)
    result['chase'] = pursuit(chase)
    assert result['motion']==prior['visits']['after'] and result['chase']==prior['pursuits']['after']
    logs = {tag+'-directions':read(tag+'-directions') for tag in BOTH}
    # Normalize only the verified version labels. Positions and per-tick rays stay untouched.
    for i,log in enumerate(logs.values()):
        for lane in log['recordings']:
            pair = revisions[lane['Key']]
            assert lane['MapRevision']==pair[i]
            lane['MapRevision']=pair[0]
    a,b = [log['turns'] for log in logs.values()]
    assert len(a)==1 and a==b
    t = a[0]
    assert (t['Key'],t['team'],t['slot'],t['target'])==('melbourne','amber',4,'frontline-deck')
    result['contactTraces'] = dict(count=len(a),sha256=digest(a),events=t['events'])
    result['movingSight']=sight(logs.__getitem__,hashes,{k:v[0] for k,v in revisions.items()})
    assert result['movingSight']==prior['movingSight']
    result['spindle'] = dict(visits=summarise([v for v in visits if v['world']==WORLD]),
                             chase=pursuit([v for v in chase if v['world']==WORLD]))


def compare(root,before,after,urls):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())

    history = Path(__file__).resolve().parents[1]/'verification/arda-worlds/icebound/checks/regression.json'
    prior = json.loads(history.read_bytes())
    result = paired(root,before,after,SHARED)
    publications((before,after),urls,result,prior)
    result['priorReportSha256'] = sha256(history.read_bytes()).hexdigest()
    hashes = [result['files'][tag]['serverSha256'] for tag in BOTH]
    rev = result['stations']['revisions'][WORLD]
    movement(read,hashes,result,prior)
    for suite in SUITES:
        race = read('after-'+suite)
        assert race['baseline']['geometrySha256']==race['candidate']['geometrySha256']
        for key,value in race['baseline'].items():
            if key.endswith('Centre'):
                assert value == race['candidate'][key]
    assert {k:v['outcomeSha256'] for k,v in result['races'].items()}==prior['raceHashByWorld']
    assert result['routesSha256']==prior['routesSha256']
    assert result['walkModulesSha256']==prior['walkModulesSha256']
    progress = read('progress')
    assert progress['total']==98 and len(progress['checkpoints'])==22 and digest(progress)==prior['progressSha256']
    result['walkProgress'] = dict(states=98,keys=22,harbour=progress['checkpoints'][WORLD],sha256=digest(progress))
    assert all(v['turnWithoutFootsteps'] for v in result['audio'].values())
    local = result['spindle']
    local.update(native=circuits(read,rev,hashes), rooms=encounters(read,rev,hashes),
                 harbour=walk(read), stories=tours(read), panels=panels(read,rev))
    local['cover'] = next(row for row in read('after-routes')['worlds'] if row['world']==WORLD)
    assert local['visits']['visits']==128 and local['cover']['coverCount']==2
    moving = local['moving'] = read('sight')
    assert [moving['priorRevision'],moving['revision']]==rev
    assert moving['samples']==92160 and moving['serverSha256']==hashes[1]
    assert not any(moving[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    assert moving['unchangedVisible']==sum(result['movingSight']['byLane'][WORLD+'/'+ab]['visible']
                                          for ab in ('AB','BA'))
    return result


if __name__ == '__main__':
    if not __debug__ or len(argv)!=6:
        raise SystemExit('Use Python with assertions. Pass scratch, before, after, old URL and new URL.')
    scratch, old, new = (Path(arg).resolve() for arg in argv[1:4])
    report=compare(scratch,old,new,argv[4:])
    output=scratch/'verified'
    output.mkdir(exist_ok=True)
    write(output/'regression.json',report)
    print('Passed paired 24-world checks, Spindle Quay, Harbour, saved settings and three stories.')
