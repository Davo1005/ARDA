"""Run the actual launcher in a clean, disposable checkout. Requires psutil and Playwright."""
from argparse import ArgumentParser
from contextlib import contextmanager, suppress
from hashlib import sha256
import json
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from urllib.request import build_opener, ProxyHandler

sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_web_package import environment
import transit_return

PROJECT=Path('game/work/full-game/PrismYard.Server')
PRICES=Path('finance/shop-usd-v1.json')
LAUNCHER=Path('tools/run_local.py')
DATABASES=['economy.sqlite3','economy.ranked.sqlite3','economy.sqlite3.moderation.sqlite3']
SCENE=Path('wwwroot/assets/worlds/lisbon/scene.js')
HTTP=build_opener(ProxyHandler({}))


def get(url):
    with HTTP.open(url,timeout=5) as response:
        return response.read()


def git(repo,*args):
    return subprocess.check_output(['git',*args],cwd=repo)


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def occupied(port):
    with socket.socket() as sock:
        return sock.connect_ex(('127.0.0.1',port))==0


def stores(work):
    return dict(Ranked__StorePath=str(work/'external-ranked.db'),
                Moderation__StorePath=str(work/'external-moderation.db'))


@contextmanager
def serve(repo,work,profile,overrides,preview=False):
    import psutil
    env=environment(work)
    env.update(overrides)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    assert port not in (5080,5081)
    url='http://127.0.0.1:'+str(port)
    command=[sys.executable,'-I','-B',str(LAUNCHER),'--port',str(port)]
    if profile is not None:
        command+=['--data-dir',str(profile)]
    if preview:
        command+=['--city-draft','lisbon']
    with (work/'trial.log').open('wb') as log:
        proc=psutil.Popen(command,cwd=repo,env=env,stdout=log,stderr=subprocess.STDOUT)
        try:
            deadline=time.monotonic()+100
            while proc.poll() is None and time.monotonic()<deadline:
                if occupied(port):
                    # Only send accounts to the test child we just started.
                    servers=[p for p in proc.children(recursive=True)
                             if p.name().lower() in ('prismyard.server.exe','prismyard.server','dotnet','dotnet.exe')
                             and any(c.status==psutil.CONN_LISTEN and c.laddr==('127.0.0.1',port)
                                     for c in p.net_connections(kind='tcp'))]
                    if servers:
                        assert json.loads(get(url+'/health'))=={'status':'ok'}
                        yield url
                        break
                time.sleep(.2)
            else:
                log.flush()
                print((work/'trial.log').read_text('utf8',errors='replace')[-1300:])
                raise RuntimeError('Temporary launcher failed to listen.')
        finally:
            # Stop only this launcher's descendants. Let dotnet run return so Python
            # cleans up the temporary preview and the SQLite library link.
            if proc.poll() is None:
                children=proc.children(recursive=True)
                for child in reversed(children):
                    with suppress(psutil.NoSuchProcess):
                        if child.name().lower() in ('prismyard.server.exe','prismyard.server'):
                            child.terminate()
                try:
                    proc.wait(timeout=8)
                except psutil.TimeoutExpired:
                    for child in reversed(children):
                        with suppress(psutil.NoSuchProcess):
                            child.terminate()
                    proc.terminate()
                    proc.wait(timeout=8)
            assert not occupied(port)
            for path in {'TMPDIR','TEMP','TMP'}:
                assert not list(Path(env[path]).glob('arda-game-*'))



def house(browser,url,revision):
    from base64 import b64decode
    from frontline_render_check import OPEN
    from prismline_art import LOAD
    page=browser.new_page(viewport=dict(width=960,height=540))
    page.goto(url+'/health')
    page.evaluate(OPEN)
    load=LOAD.replace('640px;height:360px','960px;height:540px').replace('view.art.skyline','view.art?.skyline')
    assert page.evaluate(load,'lisbon')==revision
    # Compare the same facade from a fixed inspection camera above the square.
    data=page.evaluate("""()=>{
      const p={id:'inspection',x:10,y:4.8,z:23.5,yaw:0};
      const model=view.scene.meshes.find(m=>m.id==='lisbon-casa-do-azulejo-interior');
      if(!model || !model.faces.length) throw Error('Missing furnished house');
      view.render(p,[],p.yaw,4500,false);
      if(view.depot.gl.getError()) throw Error('Failed house frame');
      return view.canvas.toDataURL('image/jpeg',.88).split(',')[1];
    }""")
    page.close()
    return b64decode(data)


def inspect(url,out,label):
    from playwright.sync_api import sync_playwright
    from city_draft_previews import capture
    worlds=json.loads(get(url+'/api/worlds'))['worlds']
    versions={w['key']:w['mapRevision'] for w in worlds}
    assert len(versions)==len(worlds)==24
    arena=json.loads(get(url+'/api/arena?world=lisbon'))
    assert arena['world']=='lisbon' and arena['mapRevision']==versions['lisbon']
    scene=sha256(get(url+'/assets/worlds/lisbon/scene.js')).hexdigest()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        _,title=capture(browser,url,'lisbon')
        assert title=='Explore Lisbon'
        image=house(browser,url,arena['mapRevision'])
    (out/(label+'.jpg')).write_bytes(image)
    return dict(worlds=versions,scene=scene,image=sha256(image).hexdigest())


def profiles(folder):
    assert all((folder/name).stat().st_size>0 for name in DATABASES)
    assert (folder/'social.json.avatars').is_dir()
    return {file.relative_to(folder):digest(file) for file in folder.rglob('*') if file.is_file()}


def run(repo,out):
    assert not git(repo,'status','--porcelain'), 'Use a clean checkout'
    out.mkdir(parents=True,exist_ok=False)
    source=git(repo,'rev-parse','HEAD').decode().strip()
    hashes={f.as_posix():digest(repo/f) for f in (LAUNCHER,PRICES,PROJECT/SCENE)}
    result=dict(source=source,hashes=hashes,launches={})
    with TemporaryDirectory(prefix='arda-transit-') as tmp:
        work=Path(tmp)
        print('Checking default profile',flush=True)
        with serve(repo,work,None,{}) as url:
            catalog=json.loads(get(url+'/api/worlds'))['worlds']
            result['defaultWorlds']={row['key']:row['mapRevision'] for row in catalog}
        default=work/'sandbox/LOCALAPPDATA/ARDA/local-game'
        initial=profiles(default)
        overrides=stores(work)
        overrides.update({'Identity__Mail__AllowedRecipient':'elsewhere@example.invalid',
                          'Identity__Mail__RestrictedOrigin':'https://example.invalid',
                          'Moderation:OwnerProfileId':'missing',
                          'Kestrel__Endpoints__Other__Url':'http://127.0.0.1:0',
                          'CheckoutPricingFile':str(work/'missing.json')})
        main,trial=work/'Local data',work/'Saved house'
        for label in ('before','preview','after'):
            print('Checking',label,flush=True)
            saved=label=='preview'
            profile=trial if saved else main
            with serve(repo,work,profile,overrides,saved) as url:
                row=inspect(url,out,label)
                if saved:
                    row['saved']=sha256(get(url+'/assets/worlds/lisbon/saved-house.js')).hexdigest()
                if label=='after':
                    result['room']=transit_return.run(url,out)
                result['launches'][label]=row
            state=profiles(profile)
            if label=='before':
                baseline=state
            if saved:
                assert profiles(main)==baseline
                preview=state
            if label=='after':
                assert profiles(trial)==preview
            assert profiles(default)==initial
            assert not list(work.glob('external-*'))
            assert all(digest(repo/name)==stamp for name,stamp in hashes.items())
            assert not git(repo,'status','--porcelain')
        before,saved,after=(result['launches'][key] for key in ('before','preview','after'))
        assert result['defaultWorlds']==before['worlds']==after['worlds'] and before['scene']==after['scene']==hashes[(PROJECT/SCENE).as_posix()]
        assert {key for key in before['worlds'] if before['worlds'][key]!=saved['worlds'][key]}=={'lisbon'}
        assert saved['scene']!=before['scene'] and saved['image'] not in (before['image'],after['image'])
        result.update(stores=DATABASES,externalWrites=0,otherProfileUnchanged=True,clean=True)
    (out/'transfer.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('checkout',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.checkout.resolve()):
        parser.error('Enable assertions and choose a new output folder outside the trial checkout.')
    run(args.checkout.resolve(),args.out.resolve())
