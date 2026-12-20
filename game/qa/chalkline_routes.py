"""Replay both clinic firing directions and compare individual damage recipients."""
from argparse import ArgumentParser
from pathlib import Path
import glasswing_routes as routes


def capture(before, after, scratch):
    scratch.mkdir(parents=True, exist_ok=True)
    for module in (routes, routes.g, routes.w, routes.n, routes.b, routes.f):
        module.WORK, module.SEALED = scratch, scratch/'sealed'
        module.TAGS = {'before': 'Fairlead', 'after': 'Chalkline'}
    for tag, pub in zip(routes.TAGS, (before, after)):
        routes.capture(pub.resolve(), tag)
        print(tag, 'ready', flush=True)


def compare(scratch, output):
    editions = {}
    proofs = {}
    for tag, release in (('before', 'Fairlead'), ('after', 'Chalkline')):
        sealed = scratch/'sealed'
        records = {}
        for key in sorted(routes.f.baseline()):
            get = routes.gz if key.endswith('.gz') else routes.read
            records[key] = get(sealed/(tag+'-'+key))
        for key in ('lines', 'parcel', 'direct', 'supplement', 'post', 'first', 'glass', 'xyz', 'torso'):
            records[key] = routes.read(scratch/(tag+'-'+key+'.json'))
        master = records['cerulean.json']
        assert (master['samples'], master['routeCount']) == (27519, 32)
        revision, server = master['mapRevision'], master['serverSha256']
        background = records['lines']['background']
        assert set(background) == {'raw', 'failed', 'decoded'}
        lamp = background['raw']['placedLampDigest']
        for view in background.values():
            assert view.pop('placedLampDigest') == lamp
        assert records['cerulean-openings.json']['race'].pop('mapRevision') == revision
        for obj in records.values():
            for field, value in [('release', release), ('mapRevision', revision), ('revision', revision),
                                 ('server', server), ('assembly', server), ('serverSha256', server)]:
                if field in obj:
                    assert obj.pop(field) == value, field
        editions[tag] = dict(server=server, revision=revision, lamp=lamp)
        proofs[tag] = {key:routes.receipt(value) for key,value in records.items()}
    assert proofs['before'] == proofs['after']
    assert editions['before']['lamp'] != editions['after']['lamp']
    lines = records['lines']
    assert lines['total']['clear'] == 94668 and lines['complete']['clearHits'] == 0
    assert lines['remaining'] == 1150 and not lines['violations']
    stats = {}
    nearby = []
    for key in ('direct', 'supplement', 'post', 'glass'):
        hit = intercepted = missed = 0
        for row in records[key]['attacks']:
            for mode in ('duel','occupied'):
                assert row[mode]['acceptedShots'] == 2
                for team,other in (('cyan','amber'), ('amber','cyan')):
                    recipient = row[mode][team+'Recipient']
                    if not recipient:
                        missed += 1
                    elif recipient != row[other]['id']:
                        intercepted += 1
                    else:
                        hit += 1
                        if key in ('supplement','post'):
                            nearby.append([key,row['label'],row['tick'],mode,row[team]['id'],recipient])
        stats[key] = dict(intended=hit, intercepted=intercepted, missed=missed)
    assert len(nearby) == 224 and stats['direct']['intercepted'] == 8
    report = dict(editions=editions, matched=proofs['after'], positions=master['samples'],
                  clear=lines['total']['clear'], unmarked=lines['remaining'],
                  attempts=stats, nearby=nearby)
    routes.save(output, report)
    print('Matching 27,519 positions and 224 nearby hits',stats)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--compare-only', action='store_true')
    args = parser.parse_args()
    if not args.compare_only:
        capture(args.before, args.after, args.scratch.resolve())
    compare(args.scratch, args.scratch/'comparison.json')
