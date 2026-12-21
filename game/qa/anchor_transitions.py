"""Offline verification of one private HTTPS crouch/reload seat return."""


def verify_transitions(row):
    """Check both clients across page replacement, using only redacted evidence."""
    if not __debug__:
        raise AssertionError('Enable Python assertions')
    assert row['team'] in ('amber','cyan')
    assert row['interrupted']==[11,24,0] and row['completed']==[12,23,1]
    timing=row['timing']
    assert set(timing)=={'actor','observer','returned','peer'}
    assert row['framesBefore']==timing['actor']['frames']>0
    assert row['framesAfter']==timing['returned']['frames']>0
    # crouching, reloading, accepted shots, loaded, reserve, completed reloads
    start=[[False,False,0,12,24,0],[True,False,0,12,24,0],
           [True,False,1,11,24,0],[True,True,1,11,24,0]]
    end=[[False,False,1,11,24,0],[False,True,1,11,24,0],[False,False,1,12,23,1]]
    # pagehide -> leaveRoom clears input before closing the socket. One 50 ms
    # server tick can land between that neutral input and the held-seat state.
    # Accept only this stance change after BOTH live checks, never an early
    # release, ammunition change, reload completion or lingering active seat.
    peer=timing['peer']['states']
    assert peer[:len(start)]==timing['observer']['states']
    departure=[]
    if len(peer)==len(start)+len(end)+2:
        released,held=peer[len(start):len(start)+2]
        assert released['serverMs']>=max(timing[k]['serverMs'] for k in ('actor','observer'))
        assert 0<=held['serverMs']-released['serverMs']<=50
        departure=[[False,True,1,11,24,0]]
    for label,poses in [('actor',start),('observer',start),('returned',end),
                        ('peer',start+departure+[None]+end)]:
        trace=timing[label]
        assert [s['pose'] for s in trace['states']]==poses
        assert trace['frames']>0 and trace['maxGapMs']>=0 and trace['errors']==0
        assert trace['reloadMs']==row['reloadMs']==1200
        assert trace['crouching']==trace['reloading']==(label in ('actor','observer'))
        # serverMs shares the room clock. atMs belongs to one document and
        # resets when the actor reloads the page.
        for field in ('atMs','serverMs'):
            stamps=[s[field] for s in trace['states']]+[trace[field]]
            assert stamps==sorted(stamps) and stamps[0]>=0
        events=[e['event'] for e in trace['events']]
        stamps=[e['atMs'] for e in trace['events']]+[trace['atMs']]
        assert stamps==sorted(stamps)
        if label=='actor':
            assert not {'neutral','keyup-KeyC','blur','hidden'}.intersection(events)
            assert 'crouch' in events and 'pulse' in events and events.index('crouch')<events.index('pulse')
            expected=['keydown-KeyC','keydown-Space','pulse','keydown-KeyR','reload']
        elif label=='returned':
            expected=['keydown-KeyR','reload']
        else:
            assert not events
            continue
        assert [e for e in events if e.startswith('keydown-') or e in ('pulse','reload')]==expected


def verify_stall(report):
    """Check a deliberately stalled tab, separately from all successful matches."""
    if not __debug__:
        raise AssertionError('Enable Python assertions')
    assert report['synthetic'] and not report['releaseEvidence'] and report['loopbackOnly']
    assert report['blockMs']>=report['requestedBlockMs']==580 and report['team'] in ('cyan','amber')
    live=report['atLiveCheck']
    assert set(live) in ({'actor'},{'actor','observer'})
    for role in ('actor','observer'):
        trace=report[role]
        assert trace['reloading'] and not trace['crouching'] and trace['errors']==0
        assert [s['pose'] for s in trace['states']]==[
            [False,False,0,12,24,0],[True,False,0,12,24,0],[True,False,1,11,24,0],
            [True,True,1,11,24,0],[False,True,1,11,24,0]]
        if role in live:
            q=live[role]
            assert q['reloading'] and q['errors']==0
            assert trace['states'][:len(q['states'])]==q['states']
            assert q['crouching']==q['states'][-1]['pose'][0]
    actor=report['actor']
    assert actor['maxGapMs']>=500
    events=[e['event'] for e in actor['events']]
    assert not {'keyup-KeyC','blur','hidden'}.intersection(events)
    assert events.index('keydown-KeyC')<events.index('crouch')<events.index('pulse')
    assert events.index('pulse')<events.index('keydown-KeyR')<events.index('reload')<events.index('neutral')
