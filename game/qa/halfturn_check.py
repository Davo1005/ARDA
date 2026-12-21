"""Audit recorded evidence for the two local Halfturn packages and the prior Pivot build."""
from argparse import ArgumentParser
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchor_rollback
import aperture_fallback as fallback
import aperture_interrupt as interrupt
import aperture_scene as scene
import beacon_rebuild
import halfturn_catalog as catalog
import pivot_check as pivot
import pivot_reload as reloads
import relaykeys_check as suite

ROOT=pivot.ROOT.parent/'halfturn'
REV='fc2404a5fbaae7ee53440ac6933dd08ef514478e'
PREVIOUS='04042da891f243c3836ca8c35e47a953a0d2bfea'


def read(name):
    return suite.game.beacon.read(name,ROOT)


def previous(name):
    return suite.game.beacon.read(name,ROOT.parent/'pivot')


def comparison(name):
    """Check both catalogues before comparing the gameplay part of a report.

    The shared renderer changes every map revision. Map keys, the other
    catalogue fields and all world-specific assets must still agree. Only
    project the old revision into the new namespace for legacy comparisons.
    """
    data=previous(name)
    if name not in ('ready/summary','delayed/summary','launch/summary','motion','cover'):
        return data
    old,new=previous('release')['worlds'],read('release')['worlds']
    current=read(name)
    if name=='cover':
        assert data['worlds']==old and current['worlds']==new
        return dict(data,worlds=new)
    if name in ('ready/summary','delayed/summary'):
        assert data['world']==current['world']=='depot'
        key,world='worldRevision','depot'
    else:
        key,world='mapRevision','gyumri'
    assert data[key]==old[world] and current[key]==new[world]
    return {**data,key:new[world]}


def signatures(run):
    for entry in run['entries']:
        for tag,pose in entry['poses'].items():
            yield (entry['slot'],tag,*(pose[k] for k in
                   ('scale','ids','area','bottom','clear','display','actual','expected')))


def compare(player, subjects=None):
    pivot.ROOT=ROOT
    for subject,checker in [('scene',scene),('reload',reloads),('fallback',fallback),('interrupt',interrupt)]:
        if subjects is not None and subject not in subjects:
            continue
        pair=[]
        for stage,build in [('start',previous('player')),('end',player)]:
            folder=subject+'-'+stage
            data=pivot.checked(folder,build)
            pair.append(data)
            opts={'warm_resident':stage=='end'} if checker is reloads else {}
            result=checker.verify(data,ROOT/folder,**opts)
            if checker is fallback:
                result=checker.stats(data)
                assert result['uploads']==(59214208 if stage=='start' else 0)
            print(folder,result)
        old,new=pair
        assert old['chrome']==new['chrome']
        if checker is fallback:
            for a,b in zip(old['runs'],new['runs'],strict=True):
                assert list(signatures(a))==list(signatures(b))
            continue
        assert old['world']==new['world']
        for a,b in zip(old['rows'],new['rows'],strict=True):
            assert a['team']==b['team']
            if checker is scene:
                assert all(a[k]==b[k] for k in ('renderer','images','ammo','sound','shots'))
            else:
                assert all(a[k]==b[k] for k in ('name','wire','cues'))
                assert a['peer']['wire']==b['peer']['wire']
                if checker is reloads:
                    assert {(r[1],r[2]) for r in a['hashes']}=={(r[1],r[2]) for r in b['hashes']}
                else:
                    assert {tuple(r) for r in a['hashes']}=={tuple(r) for r in b['hashes']}


def regressions(player):
    pivot.ROOT=ROOT
    pivot.previous=previous
    pivot.regressions(player)
    for name,test in [('scope',pivot.scope),('cache',pivot.cache)]:
        folder=name+'-end'
        new=pivot.checked(folder,player)
        old=previous(folder+'/summary')
        result=test.verify(new,ROOT/folder)
        print(folder,result)
        group='rows' if name=='scope' else 'cases'
        for a,b in zip(old[group],new[group],strict=True):
            if name=='cache':
                assert a['mode']==b['mode'] and a['tests']==b['tests']
            else:
                assert all(a[k]==b[k] for k in ('team','skin','rotate','states','sound','cues'))
                assert [s.get('image') for s in a['edges']]==[s.get('image') for s in b['edges']]


def run(port):
    game=suite.game
    shared=game.shared
    suite.ROOT=suite.combat.ROOT=shared.ROOT=game.ROOT=game.checks.ROOT=game.deck.ROOT=ROOT
    shared.REV=game.REV=game.checks.REV=REV
    suite.previous=suite.combat.previous=shared.previous=game.checks.previous=previous
    player,server=shared.release(port,predecessor=PREVIOUS,models=(),controls=catalog.FILES,
                                 expected_pins=67,renderer_update=True)
    pins=read('release')['changedFiles']
    old=previous('release')['changedFiles']
    assert not read('release')['serverChanges'] and set(old)<=set(pins)
    assert sorted(k for k in pins if pins[k]!=old.get(k))==catalog.FILES
    catalog.verify(read('catalog'),previous('player'),player,pins)
    compare(player)
    regressions(player)
    suite.previous=suite.combat.previous=game.checks.previous=comparison
    suite.shots(player)
    suite.combat.loadout(player)
    beacon_rebuild.verify(read('reproduced'),{'player':player,'internal-server':server})
    anchor_rollback.verify(read('recovery'),('pivot','halfturn'))
    for folder,name,package in [(ROOT/'baseline','pivot',previous('internal-server')),
                                (ROOT,'halfturn',server)]:
        game.ROOT=game.checks.ROOT=folder
        game.checks.REV=package['commit']
        game.check_rooms(package,checkpoint=name)
    game.check_game(player,server)
    baseline=suite.world_results(read('baseline/worlds'),previous('player'))
    assert baseline==suite.world_results(previous('worlds'),previous('player'))
    assert baseline==suite.world_results(read('worlds'),player)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if not __debug__ or args.port is not None and not 0<args.port<65536:
        parser.error('Use assertions and a valid loopback port.')
    run(args.port)
