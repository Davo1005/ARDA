"""Check saved house previews against their source and open each in Explore."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import run_local as launcher


def read(path):
    return json.loads(path.read_bytes())


def preview(name,entry,integrated,browser,out):
    from verify_web_package import environment,local_game
    city=entry['city']
    with TemporaryDirectory(prefix='arda-preview-') as tmp:
        work=Path(tmp)
        project=launcher.prepare_preview(name,entry,integrated,work)
        assert (work/launcher.PRICING).is_file()
        for path,hashes in entry['files'].items():
            if 'preview' in hashes:
                assert launcher.checksum((project/path).with_name('saved-house.js'))==hashes['draft']
                assert launcher.checksum(project/path)==hashes['preview']
            else:
                assert launcher.checksum(project/path)==hashes['draft']
        # Compile the temporary project using the launcher's Debug configuration.
        # Keep the same working directory and wwwroot as dotnet run.
        subprocess.run(['dotnet','build','PrismYard.Server.csproj','--nologo',
                        '-p:TreatWarningsAsErrors=true','--verbosity','quiet'],cwd=project,check=True)
        for suffix in ('.dll','.deps.json','.runtimeconfig.json'):
            file='PrismYard.Server'+suffix
            shutil.copyfile(project/'bin/Debug/net10.0'/file,project/file)
        with local_game(work,project,environment(work)) as server:
            url=f'http://127.0.0.1:{server.port}'
            def api(path):
                with urlopen(url+path,timeout=10) as response:
                    return json.load(response)
            assert api('/health')['status']=='ok'
            worlds=api('/api/worlds')['worlds']
            assert len(worlds)==24
            layout=api('/api/arena?world='+city)
            assert layout['world']==city
            assert layout['mapRevision']==next(w['mapRevision'] for w in worlds if w['key']==city)
            page=browser.new_page(viewport={'width':1024,'height':650})
            page.set_default_timeout(14000)
            errors=[]
            page.on('pageerror',lambda err:errors.append(str(err)[:100]))
            page.on('response',lambda r:errors.append(r.url.split('?')[0].split('/')[-1]) if r.status>=500 else None)
            try:
                page.goto(url+'/?world='+city,wait_until='domcontentloaded')
                page.locator('#arda-intro-skip').click()
                page.wait_for_function("city=>document.querySelector('#world').value===city",arg=city)
                page.locator('#inspect-lobby').click()
                page.wait_for_function("!document.querySelector('#inspect-postcard').disabled")
                view=page.locator('#inspect-view')
                view.wait_for(state='visible')
                page.wait_for_timeout(260)
                title=page.locator('#inspect-title').inner_text()
                image=view.screenshot(type='jpeg',quality=79)
                assert len(image)>2500 and title
                page.keyboard.press('Escape')
                page.locator('#inspect-panel').wait_for(state='hidden')
                assert not errors,errors
                (out/(name+'.jpg')).write_bytes(image)
            except Exception:
                print(name,errors,page.locator('#inspect-hint').text_content()[:100],flush=True)
                raise
            finally:
                page.context.close()
    return dict(city=city,files=len(entry['files']),title=title,
                revision=layout['mapRevision'],image=sha256(image).hexdigest())


def verify(report,out):
    """Verify the archived inputs, adapters and saved browser observations offline."""
    spec=read(launcher.DRAFTS/'manifest.json')
    entries=spec['drafts']
    selected={city:entries[key]['files'] for city,key in spec['integrated'].items()}
    assert set(report['previews'])==set(entries)
    paths=0
    for name,entry in entries.items():
        files=list(launcher.draft_files(name,entry,selected[entry['city']]))
        assert len(files)==len({p for p,_ in files})
        paths+=len(files)
        row=report['previews'][name]
        assert row['city']==entry['city'] and row['files']==len(entry['files'])
        assert row['title']=='Explore '+entry['city'].replace('-',' ').title().replace(' De ',' de ')
        assert len(row['revision'])==64 and int(row['revision'],16)>0
        image=(out/(name+'.jpg')).read_bytes()
        assert image[:2]==b'\xff\xd8' and sha256(image).hexdigest()==row['image']
    return dict(sets=len(entries),cities=len(selected),files=paths)


def run(out):
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True,exist_ok=False)
    spec=read(launcher.DRAFTS/'manifest.json')
    entries=spec['drafts']
    selected={city:entries[key]['files'] for city,key in spec['integrated'].items()}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        report=dict(chrome=browser.version,previews={})
        failed=[]
        for name,entry in entries.items():
            print('Checking',name,flush=True)
            try:
                report['previews'][name]=preview(name,entry,selected,browser,out)
            except Exception as err:
                print(name,type(err).__name__,flush=True)
                failed.append(name)
                continue
            (out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
        assert not failed, failed
        print(verify(report,out))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(launcher.DRAFTS):
        parser.error('Enable assertions and choose a new output directory outside the saved previews.')
    run(args.out.resolve())
