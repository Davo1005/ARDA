"""Validate two three-round results, a sweep and restored ranked profiles without a server."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile

ROOT=Path('game/verification/arda-worlds/continuity/ranked')
SCRATCH=Path('.local-check/continuity-final/ranked')
TEAMS=('cyan','amber')
# Each series lists the expected round winners. A draw gives neither team a win.
EXPECTED=(('split',('cyan','amber','cyan')),('margin',('amber',None,None)),('sweep',('amber','amber')))
WINNERS=('cyan','amber','amber')
PROFILES=10


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def personal(team,count):
    rating=1000
    last=None
    for winner in WINNERS[:count]:
        result='win' if team==winner else 'loss'
        delta=20 if team==winner else -20
        last=dict(outcome=result,before=rating,after=rating+delta,delta=delta)
        rating+=delta
    return rating,last


def verify_views(views,number,wins,score,history,complete,round_winner,match_winner,count,xp):
    ended=len(history)==number
    for side,hud in zip(TEAMS,views,strict=True):
        assert hud['match-game-mode']=='Ranked 5v5'
        assert hud['human-count']=='10' and hud['bot-count']=='0'
        assert hud['series-round']==str(number) and hud['history']==history[::-1]
        assert hud['loadout-xp']==str(xp[side])
        assert all(hud[team+'-score']==str(score[team]) for team in TEAMS)
        if not ended:
            assert hud['focus']=='arena-view' and hud['use-device']=='Fire'
            assert hud['restart-label'] is None and hud['series-result'] is None and not hud['rating']
            assert '12/12 +24' in hud['reload-device']
            continue
        assert hud['focus']=='restart'
        assert hud['restart-label']==('Play again' if complete else 'Next round')
        assert hud['control-hint']==('Select Play again to start a new match.' if complete else
                                     'Select Next round to continue the series.')
        assert hud['phase-title']==(round_winner.title()+' wins!' if round_winner else 'Round drawn')
        assert hud['phase-detail']==f"Final score · Cyan {score['cyan']} — {score['amber']} Amber"
        assert f"Series wins. Cyan {wins['cyan']}, Amber {wins['amber']}." in hud['announcer']
        if not round_winner:
            assert hud['clock']=='0:00'
        card,play,arena,board,rating=(hud['geometry'][k] for k in ('card','play','arena','score','rating'))
        assert arena[0]<=card[0]<=play[0]<play[2]<=card[2]<=arena[2]
        assert board[3]<card[1]<=play[1]<play[3]<=card[3]<=arena[3]
        if complete:
            result=match_winner.title()+' wins the series!'
            assert hud['series-result']==result and result in hud['announcer']
            value,last=personal(side,count)
            status,delta=('Victory','+20') if match_winner==side else ('Defeat','−20')
            assert hud['rating']==f"{status} · Web rating {last['before']} → {value} ({delta})"
            assert card[1]<rating[1]<rating[3]<play[1]
        else:
            assert not hud['series-result'] and not hud['rating']


def inspect(data):
    teams=tuple(s['team'] for s in data['steps']['split1start']['seats'])
    assert len(teams)==PROFILES and teams[:2]==TEAMS and all(teams.count(t)==5 for t in TEAMS)
    summaries=[]
    xp=dict.fromkeys(TEAMS,0)
    labels=[]
    draws=[]
    count=0
    for key,rounds in (*EXPECTED,('replay',(None,))):
        history=[]
        wins=dict.fromkeys(TEAMS,0)
        for number,round_winner in enumerate(rounds,1):
            for ended in (False,True):
                if key=='replay' and ended:
                    break
                label='replay' if key=='replay' else f"{key}{number}"+('' if ended else 'start')
                labels.append((label,count+1))
                step=data['steps'][label]
                complete=ended and number==len(rounds)
                score=dict.fromkeys(TEAMS,0)
                if ended:
                    if round_winner:
                        wins[round_winner]+=1
                        xp[round_winner]+=3
                        score[round_winner]=3
                    else:
                        elapsed=[s['ms'] for s in step['seats']]
                        assert min(elapsed)>88000 and max(elapsed)<92000
                        draws.append([min(elapsed),max(elapsed)])
                    title='Winner: '+round_winner.title() if round_winner else 'Round drawn'
                    history.append(f"Round {number} · Cyan {score['cyan']} – Amber {score['amber']} · {title}")
                match_winner=WINNERS[count] if complete else None
                if complete:
                    count+=1
                for seat,team in zip(step['seats'],teams,strict=True):
                    assert seat['team']==team and seat['active']==10 and seat['bots']==0
                    assert seat['mode']=='ranked' and seat['size']==5 and seat['current']
                    assert seat['phase']==('finished' if ended else 'playing')
                    assert seat['round']==number and seat['history']==len(history)
                    assert seat['scores']==score and seat['wins']==wins
                    assert seat['matchCompleted']==complete and seat['matchWinner']==match_winner
                    assert seat['winner']==(match_winner if 2 in wins.values() else None)
                    assert seat['ranked']==('finished' if complete else 'playing')
                    value,last=personal(team,count)
                    assert seat['passXP']==25*count and seat['rating']==value
                    assert seat['last']==(dict(last,current=complete) if last else None)
                verify_views(step['views'],number,wins,score,history,complete,round_winner,match_winner,count,xp)
                if complete:
                    summaries.append(dict(series=key,rounds=number,wins=wins.copy(),winner=match_winner,
                                          finalRound=round_winner,ratings={t:personal(t,count)[0] for t in TEAMS},
                                          passXP=25*count))
    assert set(data['steps'])==set(label for label,_ in labels)
    # The first WebSocket message at each phase boundary must agree across all ten
    # profiles, including the slot, cooldown, sequence and ammo of each player.
    edges=data['edges']
    assert len(edges)==PROFILES and all(len(rows)==len(labels) for rows in edges)
    for i,(label,match) in enumerate(labels):
        first=edges[0][i]
        assert first['id']==i//2+1 and first['match']==match
        assert first['phase']==('finished' if i%2 else 'playing') and first['mode']=='ranked'
        for rows in edges:
            assert {k:v for k,v in first.items() if k!='now'}=={k:v for k,v in rows[i].items() if k!='now'}
        for seat,team in enumerate(teams):
            seen_team,slot,ready,pulses,loaded,*_=first['players'][seat]
            assert seen_team==team and slot==19
            prev=0 if i==0 else edges[0][i-1]['players'][seat][3]
            fired=9 if i%2 and seat<2 and first['scores'][team]==3 else 0
            assert loaded==12-fired and pulses==prev+fired,(label,seat,pulses,loaded)
            if not i%2:
                assert ready
    for person,team in zip(data['reloaded'],teams,strict=True):
        rating,last=personal(team,count)
        assert person==dict(last,rating=rating,xp=75)
    return dict(matches=summaries,checkpoints=len(labels),drawsMs=draws,roster=PROFILES,
                reloaded=len(data['reloaded']),shots=sum(x[3] for x in edges[0][-1]['players']))


def check_return(data):
    assert data['leaderRestored'] and data['result']=='Amber wins the series!'
    assert data['rating']=='Victory · Web rating 1000 → 1020 (+20)'
    assert set(data['steps'])=={'point','held','keyboard','early','returned','continued','won'}
    attempts=dict(point=0,held=0,keyboard=0,early=1,returned=1,continued=2,won=2)
    for stage,item in data['steps'].items():
        held=stage in ('held','keyboard','early')
        first=stage not in ('continued','won')
        host,witness,hud=item['host'],item['witness'],item['hud']
        assert host['restarts']==0 and witness['restarts']==attempts[stage]
        assert host==dict(witness,restarts=0)
        assert host['sameMatch'] and host['sameRound']==first
        assert host['number']==(1 if first else 2)
        assert host['leader']!=held and host['active']==10-int(held) and host['held']==int(held)
        assert host['phase']==('playing' if stage=='continued' else 'finished')
        assert host['score']==dict(cyan=0,amber=0 if stage=='continued' else 3)
        assert host['wins']==dict(cyan=0,amber=host['history'])
        assert host['history']==(2 if stage=='won' else 1)
        assert host['completed']==(stage=='won')
        assert hud['blocked']==held
        if held:
            assert hud['action']=='Waiting for return' and 'disconnected' in hud['hint']
        else:
            assert hud['action']=={'won':'Play again','continued':None}.get(stage,'Next round')
    assert len(data['seats'])==10 and data['seats'][1]['team']=='amber'
    assert sum(s['team']=='cyan' for s in data['seats'])==5
    for s in data['seats']:
        assert s['phase']=='finished' and s['matchWinner']=='amber' and s['matchCompleted']
        assert s['size']==5 and s['active']==10 and s['bots']==0 and s['mode']=='ranked'
        assert s['passXP']==25 and s['current']
        delta=20 if s['team']=='amber' else -20
        assert s['rating']==1000+delta
        assert s['last']==dict(current=True,outcome='win' if delta>0 else 'loss',
                               before=1000,after=1000+delta,delta=delta)


def report(out):
    current=out/'seats.json.gz'
    original=out/'baseline.json.gz'
    raw=out/'return.json'
    data=json.loads(gzip.decompress(current.read_bytes()))
    before=json.loads(gzip.decompress(original.read_bytes()))
    returned=json.loads(raw.read_bytes())
    check_return(returned)
    assert (returned['server'],returned['client'])==(data['server'],data['client'])
    results=inspect(data)
    baseline=inspect(before)
    assert results==dict(baseline,drawsMs=results['drawsMs'])
    # Clocks and browser positions can vary. Preserve every personal result and
    # every score, history entry, action label, focus target and announcement.
    for key,step in data['steps'].items():
        for field,omit in [('seats',{'ms'}),('views',{'timer','clock','geometry','pulse-status'})]:
            for a,b in zip(step[field],before['steps'][key][field],strict=True):
                assert {k:v for k,v in a.items() if k not in omit}=={k:v for k,v in b.items() if k not in omit},key
    assert set(data['pictures'])=={f'{key}-{team}.jpg' for key in ('split2','split3','margin3','sweep2') for team in TEAMS}
    assert set(before['pictures'])=={f'before-margin3-{team}.jpg' for team in TEAMS}
    photos={**data['pictures'],**before['pictures']}
    for name,expected in photos.items():
        assert digest(out/name)==expected
    return dict(**results,server=data['server'],client=data['client'],seats=digest(current),photos=photos,
                baseline=dict(server=before['server'],client=before['client'],drawsMs=baseline['drawsMs'],
                              seats=digest(original),matchingCheckpoints=len(data['steps'])),
                reconnect=dict(evidence=digest(raw),leaderRestored=True,profiles=len(returned['seats']),
                               result=returned['result'],rating=returned['rating']))


def pack(source,out):
    out.mkdir(parents=True,exist_ok=True)
    for subfolder,filename in (('before','baseline.json.gz'),('after','seats.json.gz')):
        location=source/subfolder
        data=json.loads((location/'capture.json').read_bytes())
        # Keep full roster positions at transitions. Trim redundant fields in the UI samples.
        for step in data['steps'].values():
            step.pop('players',None)
            for seat in step['seats']:
                seat.pop('sequence',None)
            for view in step['views']:
                view.pop('fixedText',None)
        inspect(data)
        archived={}
        for name,h in data['pictures'].items():
            assert Path(name).name==name and name.endswith('.jpg')
            if subfolder=='before' and not name.startswith('margin3-'):
                continue
            dest='before-'+name if subfolder=='before' else name
            archived[dest]=h
            copyfile(location/name,out/dest)
        data['pictures']=archived
        raw=json.dumps(data,separators=(',',':'),ensure_ascii=False).encode()
        (out/filename).write_bytes(gzip.compress(raw,mtime=0))
    copyfile(source/'return.json',out/'return.json')
    (out/'report.json').write_bytes((json.dumps(report(out),indent=2,ensure_ascii=False)+'\n').encode())


def verify(out=ROOT):
    result=report(out)
    assert result==json.loads((out/'report.json').read_bytes())
    print('Verified both 10-profile series runs, saved ratings and a separate ranked reconnect with an early restart.')
    return result


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=['verify','pack'],nargs='?',default='verify')
    parser.add_argument('--source',type=Path,default=SCRATCH)
    parser.add_argument('--archive',type=Path,default=ROOT)
    args=parser.parse_args()
    if args.task=='pack':
        pack(args.source,args.archive)
    verify(args.archive)
