"""Verify every local firearm transfer, the offline model viewer and the installed player."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
import anchor_transitions
import beacon_check as beacon
import deckview_check as deck
import foyer_check as checks
import ratchet_check as ratchet
import remainder_handoff as handoff
import remainder_models as models
import remainder_rooms as rooms
import remainder_scope as scope
import remainder_trigger as trigger
import remainder_view as view
import sable_check as sable
import sidestep_check as shared

ROOT=beacon.ROOT.parent/'remainder'


def read(name):
    return beacon.read(name,ROOT)


def check_rooms(server):
    samples=read('rooms')
    assert samples['checkpoint']=='anchor'
    totals=rooms.verify(samples)
    assert totals['shots']==1332 and totals['partialReloads']==34
    result=read('handoff')
    assert result['commit']==server['commit'] and result['sha256']==server['sha256']
    handoff.verify(result)
    assert len(result['returns'])==68
    for original,trial in zip(samples['rows'],result['trials'],strict=True):
        assert all(original[k]==trial[k] for k in ('slot','weapon','capacity','cadenceMs','reloadMs'))
        assert original['timeline'][-1][5:8]==trial['timeline'][-1][5:8]
    checks.transport(server,'wss')
    full=read('wss')
    for trial in full['browser']+full['reload']:
        beacon.timeline(trial,server,True)
    print('Verified two 17-room runs, 68 seat returns and 6 full 8v8 inventories.')


def check_view(player):
    source=ROOT.parent/'ratchet/catalog/catalog.js'
    catalog=json.loads(source.read_text('utf8').strip().removeprefix('const catalog = ').removesuffix(';'))
    data=models.verify(ROOT/'models.js',player,catalog)
    for model,trial in zip(data['weapons'],read('handoff')['trials'],strict=True):
        assert model['key']==trial['weapon'] and model['slot']==trial['slot']
    before={}
    for row in read('handoff')['returns']:
        if row['stage']=='pending':
            before[row['slot']]=row['before'][2:4]+[row['durationMs'],row['capacity']]
    assert (ROOT/'ledger.js').read_text('utf8').strip()=='const transfers = '+json.dumps(before,separators=(',',':'))+';'
    report=read('viewer')
    view.verify(report)
    assert set(report['files'])=={'index.html','viewer.css','viewer.js','models.js','ledger.js'}
    for name,value in report['files'].items():
        assert sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==value
    print('Verified 187 distinct 3D views, 34 steep angles and 66 linked game photos.')


def check_game(player,server):
    for key,verify,total in [('scope',scope.verify,16),('trigger',trigger.verify,8),
                             ('auto',ratchet.verify_fire,12),('sound',ratchet.verify_sound,2)]:
        data=read(key+'/summary')
        shared.proof(data,player)
        verify(data)
        sable.images(data,key,total)
    deck.modes('after',player)
    deck.turns('after',player)
    deck.equipment(player)
    shared.movement(player,compare=False)
    checks.check_rejoin(player,'rejoin')
    current,baseline=read('https'),beacon.previous('https')
    assert current['sha256']==server['sha256']
    for report in (current,baseline):
        events=report['match'].pop('returns')
        assert sorted(row['team'] for row in events)==['amber','cyan']
        for row in events:
            anchor_transitions.verify_transitions(row)
    assert current==baseline
    current,baseline=read('worlds'),beacon.previous('worlds')
    for report in (current,baseline):
        assert report['result'].pop('runtimeSeconds')['total']>0
        assert report['columns'][-1]=='meshBuildMs'
        assert all(row.pop()>=0 for row in report['perWorld'])
    assert current==baseline
    for key in ('motion','cover'):
        assert read(key)==beacon.previous(key)
    print('Checked the AWP, AK-47, 21 slots on both teams, five modes, 384 pursuits and 24 maps.')


def run(port):
    beacon.run(port)
    player,server=beacon.previous('player'),beacon.previous('internal-server')
    shared.ROOT=checks.ROOT=deck.ROOT=ROOT
    shared.REV=checks.REV=beacon.anchor.REV
    checks.previous=beacon.previous
    check_rooms(server)
    check_view(player)
    check_game(player,server)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
