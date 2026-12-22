"""Verify interrupted reloads, fresh transfers and cue timing in the two Map retry archives."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import mapretry_check as package
import newlife_check as previous
import ratchet_check as audio
import relaykeys_check as suite
import reloadcut_defeat as defeat
import reloadcut_round as restart
import city_draft_previews as previews

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/reloadcut'
FILES={'GameRoom.cs','GameRoom.LongAmmo.cs','Loadout.cs','Player.cs','wwwroot/client.js',
       'wwwroot/long-emitter-feedback.js','wwwroot/loadout-view.js','wwwroot/world-renderer.js',
       'wwwroot/game-audio.js','wwwroot/sector-audio.js'}


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def native(report,archives):
    player=package.read('player')
    assert set(archives)=={'player','internal-server'}
    digest=sha256((ROOT/'native.json').read_text('utf8').encode()).hexdigest()
    for key,trial in archives.items():
        receipt=package.read(key)
        assert trial==dict(commit=player['commit'],archive=receipt['sha256'],
                           inventory=receipt['inventorySha256'],files=receipt['files'],
                           server=report['serverSha256'],output=digest)
        assert report['serverSha256']==receipt['serverSha256']
        assert sorted(report['worlds'])==sorted(receipt['worlds']) and len(report['worlds'])==24
    # Use the measured paired-room profiles for the expected durations.
    paired=package.read('handoff')['trials']
    assert [r['slot'] for r in paired]==list(range(18,35))
    assert report['rows']==[dict(slot=r['slot'],ms=r['reloadMs'],restart=reset,offset=offset,
                                  pending=48 if offset<0 else 0,completed=48 if offset>=0 else 0)
                            for r in paired for reset in (False,True) for offset in (-1,0,1)]
    return len(report['rows'])*48


def samples():
    for r in read('defeat/summary')['rows']:
        a=r['actor']
        yield dict(team=r['team'],mode='defeat',slot=19,cut=a['reset'],duration=a['deadline'],
                   expired=a['expired'][1:3],end=a['events'][-1][2:4],
                   paths=[f"defeat/{r['team']}-{tag}.webp" for tag in ('during','reset','fresh')])
    for r in read('round/summary')['rows']:
        for c in r['cases']:
            s=c['stages']
            duration=s['during']['actor']['duration']
            origin=c['deadline']-duration
            yield dict(team=r['team'],mode=str(c['slot']),slot=c['slot'],
                       cut=c['actor']['first']-origin,duration=duration,
                       expired=s['expired']['actor']['mag'][2:4],end=s['fresh']['actor']['mag'][2:4],
                       paths=[f"round/{r['team']}-{c['slot']}-{tag}.webp" for tag in ('during','reset','fresh')])


def drafts():
    status=previews.verify(read('previews/summary'),ROOT/'previews')
    assert status==dict(sets=11,cities=9,files=54)
    history=read('previews/history')
    path=previews.launcher.DRAFTS/'manifest.json'
    assert sha256(path.read_bytes()).hexdigest()==history['revised']
    # Reverse only the launcher metadata changes. Draft digests, base digests
    # and the selected variant per city must match the original manifest.
    manifest=previews.read(path)
    for r in history['entries']:
        assert manifest['integrated'][r['city']]==r['selected']
        file=manifest['drafts'][r['selected']]['files'][r['path']]
        assert file['release']==r['release'] and re.fullmatch('[0-9a-f]{40}',r['historicalCommit'])
        file['release']=r['previous']
    assert len(history['entries'])==7
    for entry in manifest['drafts'].values():
        for item in entry['files'].values():
            item.pop('preview',None)
    encoded=(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n').encode()
    assert sha256(encoded).hexdigest()==history['original']
    return status


def check(port=None):
    previous.check(port)
    print('Saved house previews',drafts())
    player=package.read('player')
    sources=read('sources')
    assert sources['commit']==player['commit'] and set(sources['files'])==FILES
    for name,digest in sources['files'].items():
        assert sha256((previous.GAME/name).read_bytes()).hexdigest()==digest
    assert suite.world_results(read('worlds'),player)==suite.world_results(package.read('worlds'),player)
    print('Native reloads per archive',native(read('native'),read('pair')))
    browsers=set()
    for name,module in [('defeat',defeat),('round',restart)]:
        data=read(name+'/summary')
        package.match(data,player)
        browsers.add(data['chrome'])
        if 'inventorySha256' in data:
            assert data['inventorySha256']==player['inventorySha256']
        print(name,module.verify(data,ROOT/name))
    levels=read('levels')
    package.match(levels,player)
    assert browsers=={levels['chrome']}
    assert levels['world']=='yerevan' and not levels['reference']
    assert levels['sound']==[65,False,False,False] and all('images' not in r for r in levels['rows'])
    audio.verify_sound(levels)
    html=(ROOT/'index.html').read_text('utf8')
    payload=re.search(r'<script id="samples" type="application/json">([^<]+)</script>',html)
    rows=list(samples())
    assert payload and json.loads(payload[1])==rows and len(rows)==6
    assert all(0<r['cut']<r['duration'] for r in rows)
    assert {path for r in rows for path in r['paths']}=={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.webp')}
    print('Verified 6 interrupted reloads, 12 completion cues and both packages across 24 maps.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Enable assertions and use a valid loopback port.')
    check(args.port)
