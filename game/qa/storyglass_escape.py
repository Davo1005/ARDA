"""Exercise six keyboard restarts in each three-key story and check Escape priority."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright
from storyglass_story_keys import Entrance, KEYS


def trial(browser,url,world,mode,folder,baseline):
    t=Entrance(browser,url,world,folder,mode,False)
    page=t.page
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    panel=page.locator('#inspect-panel')
    panel.evaluate("""dialog=>{
        window.cancels=[];
        dialog.addEventListener('cancel',e=>window.cancels.push(e.cancelable));
    }""")
    t.snap('initial',(900,640))
    page.keyboard.press('n')
    home=t.snap('north')
    answers=[]
    for cycle in range(1,7):
        slot=str((cycle-1)%3+1)
        t.press('thread')
        saved=t.snap('start')
        assert saved['focus']=='inspect-view' and len(saved['branches'])==3
        for key in ('f','z','z'):
            page.keyboard.press(key)
            t.snap(key)
        assert panel.evaluate("d=>d.classList.contains('expanded-view')")
        page.keyboard.press('Escape')
        page.wait_for_timeout(70)
        if world==KEYS[0] and mode=='canvas' and cycle==3:
            page.screenshot(path=folder/('before.jpg' if baseline else 'after.jpg'),quality=88)
        if not panel.is_visible():
            assert baseline and cycle==3,(world,mode,cycle)
            assert page.evaluate('cancels')==[True,True,False]
            break
        now=t.snap('restored')
        assert not panel.evaluate("d=>d.classList.contains('expanded-view')")
        assert all(now[k]==saved[k] for k in ('clue','pose','branches','focus'))
        page.keyboard.press(slot)
        answer=t.snap('choice')
        assert 'inspect-frontline' in answer['controls'] and answer['clue']!=saved['clue']
        answers.append(answer['clue'].split(' · ')[0])
        t.press('frontline')
        assert t.snap('return')['pose']==home['pose']
    cancels=page.evaluate('cancels')
    if not baseline:
        assert len(answers)==6 and answers[:3]==answers[3:] and not cancels
        page.keyboard.press('f')
        page.keyboard.down('Escape')
        page.keyboard.down('Escape')
        page.keyboard.up('Escape')
        assert panel.is_visible() and not panel.evaluate("d=>d.classList.contains('expanded-view')")
        for button,target in [('journal-toggle','field-journal'),('station-walk-toggle','station-walk')]:
            t.tap(button)
            area=page.locator('#'+target)
            assert area.is_visible()
            page.locator('#inspect-view').focus()
            page.keyboard.press('Escape')
            assert not area.is_visible() and panel.is_visible()
        page.keyboard.press('Escape')
        panel.wait_for(state='hidden',timeout=2000)
    assert not errors,errors
    page.close()
    return dict(world=world,mode=mode,revision=t.revision,choices=answers,cancelable=cancels)


def run(browser,url,folder,baseline=False):
    url=url.rstrip('/')
    folder.mkdir(exist_ok=True,parents=True)
    with urlopen(url+'/client.js',timeout=10) as response:
        digest=sha256(response.read()).hexdigest()
    rows=[]
    for mode in ('canvas','webgl'):
        for key in KEYS:
            row=trial(browser,url,key,mode,folder,baseline)
            print(mode,key,len(row['choices']),flush=True)
            rows.append(row)
    name='before' if baseline else 'after'
    shot=sha256((folder/(name+'.jpg')).read_bytes()).hexdigest()
    report=dict(client=digest,photo=shot,rows=rows)
    (folder/(name+'.json')).write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--old',help='Optional build with the Chrome third-cancel failure')
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--folder',type=Path,default=Path('.local-check/storyglass-escape'))
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        if args.old:
            run(browser,args.old,args.folder,True)
        run(browser,args.url,args.folder)
