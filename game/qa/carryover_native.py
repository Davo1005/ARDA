"""Verify Ranked and Pass recovery across five isolated processes on the private server ZIP."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

QA = Path(__file__).resolve().parent
BASE = QA.parent/'verification/arda-worlds'
MANIFEST = BASE/'dispatchcheck/package/verification.json'
REPORT = BASE/'carryover/native/results.json'
STAGES = [('rating', 41), ('credit', 42), ('replay', 0), ('reward', 0), ('restart', 0)]


def read(path):
    return json.loads(path.read_bytes())


def scalar(db, sql):
    return db.execute(sql).fetchone()[0]


def snapshot(folder, name, status):
    # Inspect the durable state after each process exits, before recovery can run again.
    def connect(table):
        return sqlite3.connect((folder/table).as_uri()+'?mode=ro',uri=True)

    with closing(connect('ranked.sqlite3')) as ranked, closing(connect('economy.sqlite3')) as economy:
        for db in (ranked,economy):
            assert scalar(db,'PRAGMA integrity_check')=='ok'
        history=ranked.execute('SELECT match_id,result FROM ranked_matches ORDER BY rowid').fetchall()
        deliveries=dict(ranked.execute('SELECT match_id,delivered FROM ranked_pass_delivery'))
        assert len(history)==len(deliveries)>0
        assert set(deliveries)=={key for key,_ in history} and set(deliveries.values())<={0,1}
        pending=sum(value==0 for value in deliveries.values())
        winners=[]
        ratings={}
        for key,raw in history:
            result=json.loads(raw)
            assert result['MatchId']==key and len(result['Changes'])==10
            winners.append(result['Winner'])
            for change in result['Changes']:
                seat=change['ProfileId']
                assert change['Before']==ratings.get(seat,1000)
                ratings[seat]=change['After']
        standings=ranked.execute('SELECT profile_id,rating,last_result FROM ranked_profiles ORDER BY profile_id').fetchall()
        assert {key:value for key,value,_ in standings}==ratings
        assert all(json.loads(row[2])['MatchId']==history[-1][0] for row in standings)
        state=json.loads(scalar(economy,'SELECT state_json FROM economy_snapshot'))
        credits=list(state['webPassMatches'].values())
        assert all(len(games)==len(set(games)) and set(games)==set(deliveries) for games in credits)
        assert len(state['accounts'])==11 and all(row['balance']==0 for row in state['accounts'])
        assert len(state['receipts'])==len(state['items'])
        # Keep player identities and actual receipts in memory only to compare the final restart.
        row=dict(stage=name,exitCode=status,winners=winners,pending=pending,
                 ratings=dict(Counter(map(str,ratings.values()))),creditedPlayers=len(credits),
                 matchesPerPlayer=len(credits[0]) if credits else 0,rewards=len(state['items']))
        return row, (history,deliveries,standings,state)


def verify(data):
    manifest = read(MANIFEST)
    assert manifest['internalOnly']
    expected = []
    for (name,status), matches, pending, credits in zip(STAGES,[1,1,2,4,4],[1,1,0,0,0],[0,1,2,4,4],strict=True):
        ratings = {'1000':10} if matches==2 else {'980':5,'1020':5}
        expected.append(dict(stage=name,exitCode=status,winners=['cyan','amber',None,'cyan'][:matches],
                             pending=pending,ratings=ratings,creditedPlayers=10 if credits else 0,
                             matchesPerPlayer=credits,rewards=10 if credits==4 else 0))
    assert data==dict(archive=manifest['sha256'],server=manifest['serverSha256'],snapshots=expected)


def run(directory):
    sys.path.insert(0,str(QA))
    from dispatch_stage import reopen
    from verify_web_package import environment, hashes
    reference=read(MANIFEST)
    assert read(directory/'verification.json')==reference and reference['internalOnly']
    with TemporaryDirectory() as scratch:
        work=Path(scratch).resolve()
        record,_=reopen(directory,work)
        game=work/'extracted'
        before=hashes(game)
        env=environment(work)
        out=work/'bin'
        config=work/'NuGet.Config'
        config.write_text('<configuration><packageSources><clear/></packageSources></configuration>')
        subprocess.run(['dotnet','build',str(QA/'CarryoverChecks/CarryoverChecks.csproj'),
                        '-c','Release','--disable-build-servers','--artifacts-path',str(work/'art'),
                        '-o',str(out),'-p:GameDir='+str(game),'-p:RestoreConfigFile='+str(config)],
                       env=env,cwd=work,check=True)
        folder=work/'fixture'
        folder.mkdir()
        (folder/'carryover-fixture').touch()
        if sys.platform.startswith('linux'):
            import ctypes
            import ctypes.util
            library=ctypes.util.find_library('sqlite3')
            assert library
            handle=ctypes.CDLL(library)
            lib=next(row.split(maxsplit=5)[5] for row in Path('/proc/self/maps').read_text().splitlines()
                     if '/libsqlite3.so' in row)
            (out/'winsqlite3.dll').symlink_to(lib)
        data=dict(archive=record['sha256'],server=record['serverSha256'],snapshots=[])
        claimed=None
        for name,status in STAGES:
            process=subprocess.run(['dotnet',str(out/'BotNavigationChecks.dll'),record['serverSha256'],name],
                                   env=env,cwd=folder,timeout=60)
            assert process.returncode==status,(name, process.returncode)
            row,stored=snapshot(folder,name,process.returncode)
            if name=='reward':
                claimed=stored
            if name=='restart':
                assert stored==claimed
            print(name,len(row['winners']),'completed,',row['pending'],'pending,',row['rewards'],'rewards')
            data['snapshots'].append(row)
        assert hashes(game)==before
        return data


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path,help='Folder with trusted internal ZIP and original verification.json')
    parser.add_argument('--report',type=Path,default=REPORT)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    data=run(args.archive.resolve()) if args.archive else read(args.report)
    verify(data)
    if args.archive:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    print('Verified two interrupted deliveries, four match results, ten ratings and ten free rewards.')
