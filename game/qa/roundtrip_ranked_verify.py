"""Offline verification for a natural three-round 5v5 draw and lobby return."""
import json
from pathlib import Path
from hashlib import sha256
HERE=Path('game/verification/arda-worlds/roundtrip/ranked')

def verify(data,folder=HERE):
    assert data['allSameIds'] and data['rounds']==4 and data['matches']==2
    assert data['casualSlots']==[19,18]
    summary=[]
    for name,row in data['steps'].items():
        assert sha256((folder/(name+'.jpg')).read_bytes()).hexdigest()==row['photo']
        casual=name=='casual'
        finished=name.startswith('round')
        index=int(name[-1]) if not casual else 0
        final=finished and index==3
        number=index if finished else index%3+1
        count=2 if casual else 10
        history=number if finished else number-1
        assert len(row['seats'])==count
        assert len(row['hud'])==2
        if finished:
            card,play,score,arena=(row['geometry'][k] for k in ('card','play','score','arena'))
            assert arena[0]<=card[0]<=play[0]<play[2]<=card[2]<=arena[2]
            assert score[3]<card[1]<=play[1]<play[3]<=card[3]<=arena[3]
        assert sum(s['team']=='cyan' for s in row['seats'])==count//2
        for s in row['seats']:
            assert s['mode']==('casual' if casual else 'ranked')
            assert s['phase']==('finished' if finished else 'playing')
            assert s['round']==number and s['history']==history
            assert s['matchCompleted']==final and s['current']!=casual
            assert s['ranked']==(None if casual else 'finished' if final else 'playing')
            assert s['winner'] is None and s['matchWinner'] is None
            assert s['active']==s['size']*2==count and s['bots']==0
            assert s['scores']==s['wins']=={'cyan':0,'amber':0}
            assert s['rating']==1000
            if finished:
                assert 88000<s['ms']<92000
            if index==3 or casual:
                assert s['last']=={'outcome':'draw','delta':0,'before':1000,'after':1000,'current':final}
                assert s['passXP']==25
            else:
                assert s['last'] is None and s['passXP']==0
        for hud,rating in zip(row['hud'],row['rating'],strict=True):
            assert hud['series-round']==(None if casual else str(number))
            assert hud['human-count']==str(count) and hud['bot-count']=='0'
            assert hud['match-game-mode']==('Casual Team PvP' if casual else 'Ranked 5v5')
            assert rating==('Draw · Web rating 1000 → 1000 (0)' if final else '')
            assert hud['series-result']==('Series drawn' if final else None)
            assert ('Series drawn' in hud['announcer'])==final
            if finished:
                assert hud['phase-title']=='Round drawn' and hud['clock']=='0:00'
                assert hud['focus']=='restart' and len(hud['history'])==history
                assert hud['restart-label']==('Play again' if final else 'Next round')
                assert hud['control-hint']==('Select Play again to start a new match.' if final else
                                              'Select Next round to continue the series.')
            else:
                assert not hud['restart-label'] and hud['phase-title'] is None
                assert hud['use-device']=='Fire'
                assert hud['clock'] in ('1:28','1:29','1:30')
        sample=row['seats'][0]
        durations=[s['ms'] for s in row['seats']]
        summary.append(dict(stage=name,players=count,round=number,elapsedMs=[min(durations),max(durations)] if finished else None,
                            restart=row['hud'][0]['restart-label'],complete=sample['matchCompleted'],
                            status=sample['ranked'],rating=sample['rating'],xp=sample['passXP']))
    assert set(data['steps'])=={'round1','round2','round3','new1','new2','new3','casual'}
    return summary

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    from argparse import ArgumentParser
    args=ArgumentParser()
    args.add_argument('folder',nargs='?',type=Path,default=HERE)
    root=args.parse_args().folder
    summary=verify(json.loads((root/'report.json').read_bytes()),root)
    assert summary==json.loads((root/'summary.json').read_bytes())
    print('Verified 10 distinct seats, 3 drawn rounds, ranked replay and return to 1v1 Casual.')
