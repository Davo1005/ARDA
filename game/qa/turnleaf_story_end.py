"""Retry failed branches and follow replays and optional continuations to their endings."""
import argparse
from pathlib import Path

from turnleaf_story import ACTION, DEFAULT, MODES, SCRATCH, STAGES, Entrance, go, paths

# Actions continue after the fourth screen. Save the indicated outcome once it opens.
ENDINGS={
    '019-2':('First harvest','Replay|Seeds|Pear|Retry|Plum|Retry|Cherry|Draw water|Replay|Again|Cherry|Draw water|Map'),
    '029-2':('First pollen','Replay|Again|Down|Middle|Retry|Left|Retry|Right|Again'),
    '055-0':('Signal received','Replay|Two|Replay|Three|Replay|Three|Again'),
    '063-0':('Home port','Replay|Signal|One|Retry|Three|Retry|Two|Sail|Retry|Go dark|Replay|Signal|Two|Go dark|Again'),
    '068-0':('Fresh air','Pump|Pump|Pump|Lock|Bleed|Bleed|Lock|Replay|Again'),
    '080-1':('Stalled car','Watch again|Find cases|Check lens')
}


def crew_log(t):
    panel=t.page.locator('#crew-log')
    if not panel.count():
        return None
    t.tap('journal-toggle')
    panel.wait_for(state='visible')
    values=panel.evaluate("""node=>({
        filter:document.getElementById('journal-filter').value,
        heading:node.querySelector('strong').innerText,
        rows:Array.from(node.querySelectorAll('li'),el=>[el.value,el.querySelector('b').innerText,
            el.querySelector('span').innerText])
    })""")
    t.tap('journal-toggle')
    return values


def run(browser,url,folder,world,mode,action):
    t=Entrance(browser,url,world,folder,mode,True)
    t.snap('origin',(568,320))
    trail=go(t,action)
    caption,sequence=ENDINGS[action['id']]
    t.snap('fourth')
    for i,label in enumerate(sequence.split('|')):
        options=t.page.evaluate(ACTION)['branches']
        assert label in options.values(),(world,i,label,options)
        t.press(next(k for k,v in options.items() if v==label))
        step=f'{i:02}-{label}'
        r=t.snap(step)
        if not t.cards and r['clue'].startswith(caption+' · '):
            t.save(step,caption)
            t.snap('saved')
        if r['overlap'] or r['missed'] or r['small'] or r['clipped'] or not r['hint'] or not r['centre']:
            print('issue',world,i,r['clue'],r['overflow'],r['missed'],r['small'],flush=True)
    assert len(t.cards)==1
    recent=crew_log(t)
    t.press('frontline')
    home=t.snap('home')
    if recent:
        recent['trail']=trail
        recent['cleared']=t.page.evaluate("""()=>{
            const log=document.querySelector('#crew-log');
            return log.hidden&&!log.querySelector('li');
        }""")
        home['recent']=recent
    data=t.report()
    print(mode,t.key,caption,sequence,flush=True)
    return data


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('side',choices=STAGES)
    p.add_argument('--mode',choices=MODES,default='webgl')
    p.add_argument('--url')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    p.add_argument('--resume',action='store_true')
    args=p.parse_args()
    folder=args.folder/args.side/('end-'+args.mode)
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world,jobs in paths().items():
            for job in jobs:
                if job['id'] not in ENDINGS or (args.resume and (folder/(world+'.json')).exists()):
                    continue
                run(browser,args.url or DEFAULT[args.side],folder,world,args.mode,job)
