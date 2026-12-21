"""Offline checks for native tab releases and fresh input on both teams."""


def verify(report):
    old=report['reference']
    assert type(old) is bool
    assert report['sound']==[65,False,False,False] and report['world']=='yerevan'
    assert sorted(t['team'] for t in report['rows'])==['amber','cyan']
    for team in report['rows']:
        assert set(team['images'])=={f"{team['team']}-{kind}-{frame}.png" for kind in ('auto','scope')
                                     for frame in ('held','return','repeat')}
        assert team['visibility']==[True,False,True,False] and team['sameSeats']
        assert [r['kind'] for r in team['rows']]==['auto','scope']
        for row in team['rows']:
            automatic=row['kind']=='auto'
            activation='Space' if automatic else 'Enter'
            assert not row['leaks']
            assert row['clicks']==[0,1]
            edges=row['edges']
            assert ['keydown',activation,False] in edges
            assert ['keydown',activation,True] in edges and ['keyup',activation,False] in edges
            assert edges.count(['resume',0])==int(old)
            if not automatic:
                assert ['mousedown','right'] in edges and ['mouseup','right'] in edges
            for stage in ('held','fresh'):
                state=row[stage]
                assert not state['released'] and not state['hidden'] and state['gain']==65
                assert state['running']==automatic and state['low']!=automatic and state['scoped']!=automatic
                assert state['slot']==(19 if automatic else 27)
            if automatic:
                assert row['held']['ammo'][2]>=2 and row['fresh']['ammo'][2]>row['released']['ammo'][2]
            assert row['hidden']['hidden'] and row['hidden']['gain']==0
            assert row['hidden']['released'] and row['returned']['released']
            assert not row['returned']['hidden'] and row['returned']['focus']=='resume'
            assert row['released']['released']!=old
            assert row['released']['focus']==('arena-view' if old else 'resume')
            for stage in ('hidden','returned','released'):
                state=row[stage]
                assert not state['scoped'] and not state['nodes']
                assert all(state[k]==v for k,v in row['stopped'].items())
                assert not state['low'] and not state['running']
