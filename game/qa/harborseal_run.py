"""Windows loopback tests of the actual ZIP and source launchers with temporary profiles."""
from argparse import ArgumentParser
from contextlib import contextmanager, suppress
import json
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep

sys.path.insert(0,str(Path(__file__).resolve().parent))
import harborseal_account as accounts
import transit_return
from transit_launch import get, environment, digest

NORMAL=['economy.sqlite3','economy.ranked.sqlite3','economy.sqlite3.moderation.sqlite3']
PORTABLE=['economy.sqlite3','ranked.sqlite3','moderation.sqlite3']
OVERRIDES={'Kestrel__Endpoints__Other__Url':'http://127.0.0.1:0',
           'Identity__Mail__AllowedRecipient':'outside@example.invalid',
           'Identity__Mail__RestrictedOrigin':'https://example.invalid'}


@contextmanager
def launcher(folder,work,source,overrides):
    import psutil
    env=environment(work)
    env.update(overrides)
    with socket.socket() as free:
        free.bind(('127.0.0.1',0 if source else 5083))
        port=free.getsockname()[1]
    assert port not in (5080,5081)
    command=([sys.executable,'-I','-B','tools/run_local.py','--port',str(port)] if source else
             [env['ComSpec'],'/d','/c','Start-ARDA.cmd'])
    with (work/'startup.log').open('wb') as logs:
        process=psutil.Popen(command,cwd=folder,env=env,stdin=subprocess.DEVNULL,stdout=logs,stderr=subprocess.STDOUT)
        server=None
        try:
            deadline=monotonic()+90
            while process.poll() is None and monotonic()<deadline:
                for child in process.children(recursive=True):
                    with suppress(psutil.NoSuchProcess):
                        if child.name().lower()!=('prismyard.server.exe' if source else 'dotnet.exe'):
                            continue
                        bound=[c.laddr for c in child.net_connections('tcp') if c.status==psutil.CONN_LISTEN]
                        if bound:
                            server=child
                            assert len(bound)==1 and bound[0].ip=='127.0.0.1'
                            actual=bound[0].port
                            break
                if server:
                    url=f'http://127.0.0.1:{actual}'
                    assert json.loads(get(url+'/health'))=={'status':'ok'}
                    yield url,actual==port
                    return
                sleep(.2)
            raise RuntimeError('No listener found in the disposable launcher process tree')
        finally:
            if server and server.is_running():
                server.terminate()
            try:
                process.wait(timeout=8)
            except psutil.TimeoutExpired:
                for child in reversed(process.children(recursive=True)):
                    with suppress(psutil.NoSuchProcess):
                        child.terminate()
                process.terminate()
                process.wait(timeout=8)


def profile(work,source):
    folder=work/'sandbox/LOCALAPPDATA/ARDA'/('local-game' if source else 'portable-web')
    names=NORMAL if source else PORTABLE
    assert all((folder/name).stat().st_size>0 for name in names)
    assert (folder/'social.json.avatars').is_dir()
    return names


def mapping(url):
    versions={row['key']:row['mapRevision'] for row in json.loads(get(url+'/api/worlds'))['worlds']}
    assert len(versions)==24
    return versions


def before(folder,source):
    with TemporaryDirectory(prefix='ARDA old ') as tmp:
        work=Path(tmp)
        with launcher(folder,work,source,OVERRIDES) as (url,expected):
            assert not expected
            try:
                accounts.create(url)
            except RuntimeError as exc:
                if str(exc)!='Expected a single local verification letter':
                    raise
            else:
                raise AssertionError('Old launcher unexpectedly delivered the letter')
            return dict(expectedPort=expected,letter=False,stores=profile(work,source),worlds=mapping(url))


def exercise(old,new,source,out):
    result=dict(before=before(old,source),launches=[])
    worlds=result['before']['worlds']
    with TemporaryDirectory(prefix='ARDA trial ') as tmp:
        work=Path(tmp)
        # Share only this isolated profile across clean startup, upgrade,
        # restart and rollback. Reset simulated hosting settings for the old ZIP.
        for stage,folder,options in [('baseline',old,{}),('upgrade',new,OVERRIDES),
                                     ('restart',new,OVERRIDES),('rollback',old,{})]:
            print('source' if source else 'ZIP',stage,flush=True)
            with launcher(folder,work,source,options) as (url,expected):
                assert expected and mapping(url)==worlds
                if stage=='baseline':
                    original=accounts.create(url)
                if stage=='upgrade':
                    second=accounts.create(url)
                assert accounts.verify(url,original)
                if stage!='baseline':
                    assert accounts.verify(url,second)
                if not source and stage in ('baseline','upgrade'):
                    result[stage]=transit_return.run(url,out/stage)
                result['launches'].append(dict(stage=stage,expectedPort=expected,stores=profile(work,source),
                                               original=True,second=stage!='baseline'))
        if source:
            custom={'Ranked__StorePath':str(work/'ranked-custom.db'),
                    'Moderation__StorePath':str(work/'moderation-custom.db')}
            with launcher(new,work,True,{**OVERRIDES,**custom}) as (url,expected):
                assert expected and accounts.verify(url,original)
                assert all(Path(path).stat().st_size>0 for path in custom.values())
                result['customStores']=True
    return result


def run(old,new,previous_source,source,out):
    from verify_web_package import hashes
    out.mkdir(parents=True,exist_ok=False)
    before_files=[hashes(folder) for folder in (old,new)]
    report={'zip':exercise(old,new,False,out),'source':exercise(previous_source,source,True,out)}
    assert before_files==[hashes(folder) for folder in (old,new)]
    report['installationsUnchanged']=True
    report['scripts']={str(name):digest(new/name) for name in ('Start-ARDA.cmd','Start-ARDA.py')}
    report['sourceLauncher']=digest(source/'tools/run_local.py')
    (out/'launches.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('old_zip_folder','new_zip_folder','old_checkout','new_checkout','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or sys.platform!='win32' or args.out.exists():
        parser.error('Use Windows, enable assertions and give a new output path.')
    run(*(path.resolve() for path in vars(args).values()))
