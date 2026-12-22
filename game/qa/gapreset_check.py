"""Verify recovery through delayed state delivery on the Map retry package."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import exitclock_check as previous
import gapreset_drive as drive
import gapreset_fire as fire
import gapreset_scope as scope
import mapretry_check as package
import relaykeys_check as suite

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/gapreset'
FILES={'GameRoom.cs','Player.cs','wwwroot/client.js','wwwroot/held-trigger.js','wwwroot/movement-stance.js'}


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def samples():
    for kind in ('scope','fire','drive'):
        for row in read(kind+'/summary')['rows']:
            a=row['actor']
            if kind=='scope':
                gap=row['gap']['duration']
                queued=row['gap']['delivered']
            elif kind=='fire':
                gap=a['flush']-a['block']
                queued=a['replayed']
            else:
                gap=a['end']-a['begin']
                queued=a['buffered']
            names=list(row['images'])
            stages={'scope':['before','restored','fresh'],'fire':['delayed','returned','fresh'],
                    'drive':['moving','stopped','fresh']}
            paths=[kind+'/'+next(n for n in names if n.endswith('-'+s+'.webp')) for s in stages[kind]]
            yield dict(team=row['team'],mode=row.get('mode',kind),ms=gap,queued=queued,paths=paths)


def check(port=None):
    previous.check(port)
    player=package.read('player')
    sources=read('sources')
    assert sources['commit']==player['commit']==previous.REV
    assert set(sources['files'])==FILES
    for name,digest in sources['files'].items():
        assert sha256((previous.GAME/name).read_bytes()).hexdigest()==digest
    assert suite.world_results(read('worlds'),player)==suite.world_results(package.read('worlds'),player)
    browsers=set()
    for kind,module in [('drive',drive),('scope',scope),('fire',fire)]:
        report=read(kind+'/summary')
        package.match(report,player)
        if 'inventorySha256' in report:
            assert report['inventorySha256']==player['inventorySha256']
        browsers.add(report['chrome'])
        assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|G[RSF]-[0-9a-f]{8}',json.dumps(report),re.I)
        print(kind,module.verify(report,ROOT/kind))
    assert len(browsers)==1
    html=(ROOT/'index.html').read_text('utf8')
    payload=re.search(r'<script id="samples" type="application/json">([^<]+)</script>',html)
    assert payload and json.loads(payload[1])==list(samples())
    print('Verified 12 interrupted controls and 36 captures. Fresh input required on both teams.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
