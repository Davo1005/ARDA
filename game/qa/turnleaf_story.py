"""Replay all 256 fourth story actions through the released public controls."""
import argparse
from pathlib import Path

from gatefold_story import Entrance, SECTORS, STAGES, slug, digest
from waystitch_story import read, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/turnleaf/story'
PRIOR=ROOT.parents[1]/'storyglass'
SCRATCH=Path('.local-check/turnleaf-story')
DEFAULT={'before':'http://127.0.0.1:5081','after':'http://127.0.0.1:7321'}
MODES=('webgl','canvas')
ACTION="""()=>({
    branches:Object.fromEntries(Array.from(document.querySelectorAll('.story-actions button'))
      .filter(b=>b.offsetWidth).map(b=>[b.id.replace('inspect-',''),b.innerText])),
    clue:document.querySelector('#inspect-arrival-text').textContent
})"""


def paths():
    depths=read(PRIOR/'checks/depth.json')['rows']
    main=read(PRIOR/'story/manifest.json')
    openers={(item['world'],item['branch']):item for item in main if item['stage']==1}
    routes={k:[] for k in SECTORS}
    for i,r in enumerate(depths):
        origin=openers[r['world'],r['branch']]
        for j,(key,label) in enumerate(r['branches'].items()):
            routes[r['world']].append(dict(id=f'{i:03}-{j}',source=i,index=j,branch=r['branch'],
               answers=[r['first'],r['second'],label],launch=origin['label'],key=key))
    assert len(depths)==124 and all(routes.values()) and sum(map(len,routes.values()))==256
    return routes


def go(t,r):
    t.press(r['branch'])
    visits=[]
    for text in r['answers']:
        view=t.page.evaluate(ACTION)
        visits.append(view)
        assert list(view['branches'].values()).count(text)==1,(r,view)
        t.press(next(b for b,v in view['branches'].items() if v==text))
    return visits


def play(browser,url,folder,world,mode,rows):
    t=Entrance(browser,url,world,folder,mode,True)
    home=t.snap('entry',(568,320))
    runs={}
    for path in rows:
        tag=path['id']
        trail=go(t,path)
        row=t.snap(tag)
        bad=bool(row['overlap'] or row['small'] or row['missed'] or row['cut'] or row['clipped']
             or row['keyboard'] or any(row['overflow']) or not row['hint'] or not row['readable'] or not row['centre'])
        if bad or not row['branches']:
            print(mode,world,tag,row['clue'][:46],row['branches'],row['missed'],row['small'],row['overlap'],row['overflow'],row['clipped'],flush=True)
        if mode=='webgl' or bad:
            photo=folder/(tag+'.jpg')
            t.page.screenshot(path=photo,quality=87)
            row['photo']=digest(photo)
        t.press('frontline')
        back=t.snap(tag+'-back')
        assert back['entrance'] and back['pose']==home['pose'],(tag,back)
        runs[tag]=dict(path=path,trail=trail,stop=row,home=back)
    t.finish()
    data=dict(world=world,mode=mode,revision=t.revision,entry=home,runs=runs)
    write(folder/(t.key+'.json'),data)
    print(mode,t.key,len(runs),'checked',flush=True)
    return data


def batches(routes):
    result=[[],[]]
    weights=[0,0]
    for world in sorted(routes,key=lambda k:-len(routes[k])):
        i=weights.index(min(weights))
        result[i].append(world)
        weights[i]+=len(routes[world])
    return result


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('side',choices=STAGES)
    p.add_argument('--mode',choices=MODES,default='webgl')
    p.add_argument('--url')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    p.add_argument('--batch',type=int,choices=(0,1))
    p.add_argument('--sectors',choices=SECTORS,nargs='+')
    p.add_argument('--resume',action='store_true')
    args=p.parse_args()
    folder=args.folder/args.side/args.mode
    folder.mkdir(parents=True,exist_ok=True)
    routes=paths()
    worlds=args.sectors or (batches(routes)[args.batch] if args.batch is not None else list(routes))
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world in worlds:
            if args.resume and (folder/(slug(SECTORS[world]['name'])+'.json')).exists():
                continue
            play(browser,args.url or DEFAULT[args.side],folder,world,args.mode,routes[world])
