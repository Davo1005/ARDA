"""Check native firearm rules and both peers' browser recordings from each trusted ZIP."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

QA = Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
import trigger_room
import verify_web_package as web

BASE = QA.parent/'verification/arda-worlds'
OUT = BASE/'lastseat/fire'
SOURCES = {'player':'portable.json','server':'verification.json'}


def read(file):
    return json.loads(file.read_bytes())


def prepare(folder, label, reference, work):
    from dispatch_stage import reopen
    from trigger_upgrade import extract
    assert read(folder/'verification.json')==reference
    app = work/'extracted'
    if label=='player':
        extract(folder/'verification.json',app)
    else:
        reopen(folder,work)
    assert web.hashes(app)[web.DLL]==reference['serverSha256']
    return app


def capture(folder, label, reference, work):
    app = prepare(folder,label,reference,work)
    original = web.hashes(app)
    env = web.environment(work)
    config = work/'NuGet.Config'
    config.write_text('<configuration><packageSources><clear/></packageSources></configuration>')
    subprocess.run(['dotnet','build',str(QA/'TriggerChecks'),'-c','Release',
                    '--artifacts-path',str(work/'art'),'-o',str(work/'bin'),
                    '-p:GameDir='+str(app),'-p:RestoreConfigFile='+str(config),
                    '--disable-build-servers'],env=env,check=True)
    subprocess.run(['dotnet',str(work/'bin/BotNavigationChecks.dll'),str(app),str(work/'combat.json')],
                   check=True,env=env)
    with web.local_game(work,app,env) as server:
        for delay in (0,100):
            args = SimpleNamespace(out=work/'live',side='after',delay=delay,
                                   url='http://127.0.0.1:'+str(server.port))
            trigger_room.verify_round(trigger_room.capture(args))
    assert original==web.hashes(app)


def pack(work, label, reference, dest):
    native = read(work/'combat.json')
    original = read(BASE/'trigger/combat/combat.json')
    assert native==dict(original,assembly=reference['serverSha256'])
    browser = {}
    for delay in ('0','100'):
        path = work/'live/after'/delay
        data = read(path/'round.json')
        trigger_room.verify_round(data)
        browser[delay] = data
        for name in data['pictures']:
            assert name in ('automatic','single')
            copyfile(path/(name+'.jpg'),dest/(label+'-'+name+'.jpg'))
    payload = dict(archive=reference['sha256'], native=native, browser=browser)
    encoded = json.dumps(payload,separators=(',',':')).encode()
    (dest/(label+'.json.gz')).write_bytes(gzip.compress(encoded,mtime=0))


def verify(path):
    for label, filename in SOURCES.items():
        reference = read(BASE/'dispatchcheck/package'/filename)
        record = json.loads(gzip.decompress((path/(label+'.json.gz')).read_bytes()))
        assert record['archive']==reference['sha256']
        original = read(BASE/'trigger/combat/combat.json')
        assert record['native']==dict(original,assembly=reference['serverSha256'])
        assert set(record['browser'])=={'0','100'}
        for delay, data in record['browser'].items():
            assert not data['before'] and data['delay']==int(delay)
            assert data['player']['revision']==reference['worlds']['tokyo']
            scores = trigger_room.verify_round(data)
            assert scores['profiles']==(17 if delay=='0' else 2)
            assert set(data['pictures'])==({'automatic','single'} if delay=='0' else set())
            for name, expected in data['pictures'].items():
                assert expected==sha256((path/(label+'-'+name+'.jpg')).read_bytes()).hexdigest()
            print(label,delay,'ms delay, matched',scores['paired'],'states and',
                  len(scores['accepted']),'accepted shots.')


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--player',type=Path,help='Folder with the local ZIP and verification.json')
    parser.add_argument('--server',type=Path,help='Folder with the internal ZIP and verification.json')
    parser.add_argument('--out',type=Path,help='New recording folder for a live rehearsal')
    args = parser.parse_args()
    if not __debug__ or sum(bool(v) for v in vars(args).values()) not in (0,3):
        parser.error('Enable assertions and provide all three paths for a new recording')
    if args.out:
        args.out.mkdir(parents=True,exist_ok=False)
        for key, filename in SOURCES.items():
            with TemporaryDirectory() as folder:
                work = Path(folder).resolve()
                reference = read(BASE/'dispatchcheck/package'/filename)
                capture(getattr(args,key).resolve(),key,reference,work)
                pack(work,key,reference,args.out)
    verify(args.out or OUT)
