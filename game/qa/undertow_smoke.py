"""Check Undertow and, optionally, a rebuilt publication or a running catalog."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'verification/arda-worlds/undertow'


def read(name):
    return json.loads((HERE/(name+'.json')).read_bytes())


def timing():
    record = read('timing')
    runs = record['runs']
    assert len(runs) == 16 and [r['label'] for r in runs] == record['order']
    for r in runs:
        assert len(r['batches']) == 130 and all(not row['allocated'] for row in r['batches'])
        assert r['server'] == read('regression/regression')['assemblies'][r['label']]
    for clock in (0,71,90,100,199,209):
        def cost(r):
            rows = [v for v in r['batches'] if v['east'] and v['cadence']==clock]
            assert len(rows) == 13
            return median(x['steer'] * 1e9 / x['n'] / r['frequency'] for x in rows)
        print(clock, 'steering ns per call', *[round(median(cost(r) for r in runs if r['label']==tag),2)
                                                      for tag in ('before','after')])


def verify():
    release = read('release')
    reports = read('regression/regression')
    quay = read('quay/release')
    viewer = read('viewer')
    old = read('../glasswing/release')
    assert len(release['worlds']) == 24 and release['worlds'] == old['worlds']
    assert not release['changedFiles'] and not release['changedWorlds']
    assert read('portable')['serverFiles'] == release['serverFiles']
    server = ROOT/'work/full-game/PrismYard.Server'
    for name, digest in release['serverFiles'].items():
        assert sha256((server/name).read_bytes()).hexdigest() == digest, name
    assert old['serverSha256'] == reports['assemblies']['before'] == read('checks/regression')['assembly']
    assert release['serverSha256'] == reports['assemblies']['after'] == quay['build']['server']
    assert reports['worlds'] == 24 and reports['guidedWalks'] == 22
    assert reports['motion']['visits'] == 2368 and not reports['motion']['wallContacts']
    assert reports['chase']['arrived'] == 384 and reports['chase']['pursuitContacts'] == 6
    assert reports['openings'] == 3072 and reports['sight']['samples'] == 2211840
    assert reports['salt']['shelf']['count'] == 256 and len(reports['salt']['orders']) == 6
    assert sum(c['identical'] for c in reports['intervals'].values()) == 38720
    for a in reports['audio'].values():
        assert a['defaults'] == dict(bed=False,steps=False) and a['persisted'] and not a['pageErrors']
    assert {r['input'] for r in read('live') if r['replayed'] and not r['browserErrors']} == {'keyboard','touch'}
    assert quay['arrivalMatches'] == {'eyelet':52,'keelson':72}
    for name,total,gains in [('primary',25600,0),('stress',2048,0),('probe',8640,52),
                             ('dense',25600,692),('near',25600,48)]:
        c = quay['controls'][name]
        assert c['visits'] == total and c['earlier'] == gains and not c['later']
        assert not c['addedByVisit'] and c['after'] == c['before'] == ({'40':520} if name=='near' else {})
    edges = read('boundary')
    assert edges['server'] == release['serverSha256']
    assert [t['spec'] for t in edges['traces']] == [[97,2,0,198,v] for v in (37,38,63,64)]
    assert [t['frames'][4]['contacts'] for t in edges['traces']] == [0,1,1,0]
    assert read('views/comparison')['experimentsOnly']
    assert [v['savedMs'] for v in read('loft/comparison')['visits']] == [344,344,0,345]
    for folder, count in [('loft',32),('views',16)]:
        report = read(folder+'/comparison')
        assert report['backgroundMatches'] == len(report['photographs']) == count
        assert sha256((HERE/folder/'frames.js').read_bytes()).hexdigest() == report['jsSha256']
        for r in report['photographs']:
            assert r['beforePixels'] > 0 and r['afterPixels'] > 0
            assert all((HERE/r[tag]).is_file() for tag in ('before','after'))
    for name, digest in viewer['files'].items():
        assert sha256((HERE/name).read_bytes()).hexdigest() == digest, name
    assert len(viewer['tests']) == 3 and all(v['pairs']==48 and not v['errors'] for v in viewer['tests'])
    salt = read('routes/comparison')
    assert salt['runs'] == 4032 and salt['examples']['60']['arrivals'] == [593,572,574]
    assert salt['revision'] == release['worlds']['salt-archive']
    assert salt['currentEntry']['side']['cases'] == 5608
    timing()
    print('24 worlds, 48 photo pairs and both sets of private A1 experiments verified.')
    return release


def native(path):
    import keelson_trace
    import undertow_quay
    tape = json.loads(gzip.decompress((HERE/'loft/after.json.gz').read_bytes()))
    with TemporaryDirectory() as scratch:
        folder = Path(scratch)
        with patch.object(undertow_quay, 'WORK', folder), patch.object(
                undertow_quay, 'clocks', lambda: [trace['spec'] for trace in tape['traces']]):
            undertow_quay.capture('rail',path)
        actual = json.loads((folder/'rail.json').read_bytes())
        assert actual == dict(tape, server=actual['server'])
        boundary = read('boundary')
        with patch.object(undertow_quay, 'WORK', folder), patch.object(
                undertow_quay, 'clocks', lambda: [t['spec'] for t in boundary['traces']]):
            undertow_quay.capture('boundary',path)
        current = json.loads((folder/'boundary.json').read_bytes())
        for sample, control in zip(current['traces'],boundary['traces'],strict=True):
            assert sample['spec'] == control['spec'] and sample['ms'] == control['ms']
            assert sample['frames'][205:212] == control['frames']
        keelson_trace.capture(path,folder,'repeat')
        for clock in keelson_trace.CLOCKS:
            current = json.loads((folder/f'repeat-{clock}.json').read_bytes())
            earlier = keelson_trace.load(keelson_trace.archive('after',clock))
            assert current == dict(earlier, server=actual['server'])
    print('Four photographed routes and all 1,457 previous C5 updates match, including 20,839 ms.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    parser.add_argument('--build',type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run with assertions enabled')
    release = verify()
    if args.url:
        url = args.url.rstrip('/') + '/'
        assert json.load(urlopen(url+'health',timeout=8))['status'] == 'ok'
        worlds = json.load(urlopen(url+'api/worlds',timeout=8))['worlds']
        assert {w['key']:w['mapRevision'] for w in worlds} == release['worlds']
        print('Running catalog matches. Use --build to distinguish servers with the same maps.')
    if args.build:
        native(args.build.resolve())
