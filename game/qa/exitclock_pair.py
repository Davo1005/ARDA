"""Repeat the two previously timed-out weapon rooms one at a time."""
from argparse import ArgumentParser
import asyncio
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import remainder_handoff as handoff
import remainder_rooms as rooms

# The old logs recorded how many paired states had completed before the timeout.
STEPS={19:44,34:56}


async def play(w,url,tls,cookies,revision,events):
    trials=[]
    for slot in STEPS:
        hooks=handoff.callbacks(w,url,tls,events)
        trials.append(await rooms.exercise(w,url,tls,cookies,revision,slot,*hooks))
    return trials


def run(source):
    import crossing_wss as w
    receipt=json.loads((w.ROOT/'mapretry/internal-server.json').read_bytes())
    assert receipt==json.loads((source/'verification.json').read_bytes()) and receipt['internalOnly']
    events=[]
    with TemporaryDirectory() as tmp,w.mailbox() as sink:
        work=Path(tmp)
        w.dispatch_stage.reopen(source,work)
        app=work/'extracted'
        initial=w.package.hashes(app)
        env=w.package.environment(work)
        tls=w.private_tls(work,env)
        with w.package.local_game(work,app,env,local_smtp_port=sink.server_address[1],tls_context=tls) as server:
            url=f'https://{w.ADDRESS}:{server.port}'
            server.connect()
            assert server.sock.getpeername()[0]==w.ADDRESS and server.sock.getpeercert()
            users=[w.Account(),w.Account()]
            cookies=[user.enter(url,tls,sink,kind) for user,kind in zip(users,('link','code'))]
            assert users[0].profile!=users[1].profile and sink.messages.empty()
            rows=asyncio.run(play(w,url,tls,cookies,receipt['worlds']['gyumri'],events))
        assert initial==w.package.hashes(app)
    return dict(commit=receipt['commit'],sha256=receipt['sha256'],world='gyumri',
                trials=rows,loopbackOnly=True,installationUnchanged=True,returns=events)


def verify(data,full):
    handoff.verify(full)
    assert data['loopbackOnly'] and data['installationUnchanged']
    assert all(data[k]==full[k] for k in ('world','commit','sha256'))
    assert [r['slot'] for r in data['trials']]==list(STEPS)
    assert len(data['returns'])==8
    fields=('capacity','durationMs','before','returned','settled','checkedBoth','unchangedSeat','rotated')
    timings={}
    for trial in data['trials']:
        rooms.verify_row(trial,hook=True,after=True)
        slot=trial['slot']
        group=[r for r in data['returns'] if r['slot']==slot]
        assert len(group)==4 and sum(r['delayed'] for r in group)==1
        for team in ('cyan','amber'):
            for stage in ('pending','spent'):
                record,=[r for r in group if r['team']==team and r['stage']==stage]
                ref,=[r for r in full['returns'] if (r['slot'],r['team'],r['stage'])==(slot,team,stage)]
                assert all(record[key]==ref[key] for key in fields)
                assert 0<=record['heldMs']<=record['returnMs']<=record['stableMs']
                assert record['stableMs']>=record['remainingMs']+170
                if stage=='pending':
                    assert 0<=record['heldMs']<record['remainingMs']<=record['durationMs']
                    assert (record['returnMs']>=record['remainingMs'])==record['delayed']
        parallel,=[r for r in full['trials'] if r['slot']==slot]
        rows=trial['timeline']
        for a,b in zip(rows,parallel['timeline'],strict=True):
            assert a[0]==b[0] and a[3:]==b[3:]
        i=STEPS[slot]
        assert rows[i][0]=='shot' and rows[i][5]==rows[i-1][5]+1
        timings[slot]=[[t[i][seat]-t[i-1][seat] for seat in (1,2)] for t in [rows,parallel['timeline']]]
    return timings


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.source.resolve()):
        parser.error('Use assertions and a new file outside the package.')
    report=run(args.source.resolve())
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Verified individual rooms',list(STEPS))
