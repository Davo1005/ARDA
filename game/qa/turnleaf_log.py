"""Inspect the field journal from all public stories, including filter changes and exits."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from turnleaf_story import Entrance,paths,go,slug,SECTORS
from turnleaf_story_cards import selection

BLOCK="""()=>{
    const panel=document.getElementById('field-journal');
    const log=document.getElementById('crew-log');
    const title=log.querySelector('strong');
    const picture=log.querySelector('svg');
    const frame=panel.getBoundingClientRect();
    const inside=el=>{
        const r=el.getBoundingClientRect();
        return r.width>0 && r.top>=frame.top && r.bottom<=frame.bottom+.5 &&
          r.left>=frame.left && r.right<=frame.right+.5;
    };
    return {picture:picture.outerHTML, width:panel.clientWidth, height:panel.clientHeight,
        overflow:panel.scrollWidth-panel.clientWidth, title:title.textContent,
        visible:inside(title)&&inside(picture), role:log.querySelector('small').textContent,
        message:log.querySelector('p').textContent,
        steps:[...log.querySelectorAll('li')].reverse().map(el=>({
            n:el.value, choice:el.querySelector('b').textContent,
            destination:el.querySelector('span').textContent
        }))};
}"""


def journey(browser,url,folder,world,cases):
    t=Entrance(browser,url,world,folder,'canvas',False)
    p=t.page
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    saved=t.snap('start',(1180,800))
    log=p.locator('#crew-log')
    panel=p.locator('#field-journal')
    menu=p.locator('#journal-filter')
    branches=[]
    for case in cases:
        go(t,case)
        t.snap('fourth')
        t.tap('journal-toggle')
        log.wait_for(state='visible')
        view=p.evaluate(BLOCK)
        assert view['visible'] and view['overflow']==0,(world,view['title'])
        assert [row['n'] for row in view['steps']]==[1,2,3,4]
        assert [row['choice'] for row in view['steps']]==[case['launch'],*case['answers']],case
        assert all(row['destination'] for row in view['steps']) and view['title']==view['steps'][-1]['destination']
        if not branches:
            key=slug(SECTORS[world]['name'])
            filename=key+'.jpg'
            panel.screenshot(path=folder/filename,quality=89)
            view.update(file=filename,photo=sha256((folder/filename).read_bytes()).hexdigest())
            for item in ('remaining','landmarks','walks','album','postcard','all'):
                menu.select_option(item)
                assert log.is_visible()==(item=='all')
                assert p.locator('#journal-instruction').count()==1
            assert p.evaluate(BLOCK)==view_without_photo(view)
        else:
            assert view.pop('picture')==branches[0]['picture']
            assert view['message']==branches[0]['message']
        view.update(id=case['id'],branch=case['branch'])
        branches.append(view)
        t.tap('journal-toggle')
        t.press('frontline')
        assert t.snap('returned')['pose']==saved['pose']
        t.tap('journal-toggle')
        assert not log.is_visible() and p.locator('.journal-header #journal-instruction').is_visible()
        t.tap('journal-toggle')
    assert not errors,errors
    p.close()
    return branches


def view_without_photo(view):
    return {k:v for k,v in view.items() if k not in ('file','photo')}


def run(url,folder,resume):
    folder.mkdir(exist_ok=True,parents=True)
    chosen=selection()
    results={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world,rows in paths().items():
            selected=chosen[world]
            cases={selected['branch']:selected}
            for case in rows:
                cases.setdefault(case['branch'],case)
            path=folder/(world+'.json')
            if not resume or not path.exists():
                checked=journey(browser,url,folder,world,list(cases.values()))
                path.write_bytes((json.dumps(checked,indent=2)+'\n').encode())
            results[world]=json.loads(path.read_bytes())
            print(world,len(results[world]),flush=True)
    assert len(results)==24 and sum(map(len,results.values()))==35
    assert len({r[0]['picture'] for r in results.values()})==24
    assert len({r[0]['message'] for r in results.values()})==24
    (folder/'entries.json').write_bytes((json.dumps(results,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--folder',type=Path,default=Path('.local-check/turnleaf-log'))
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    run(args.url.rstrip('/'),args.folder,args.resume)
