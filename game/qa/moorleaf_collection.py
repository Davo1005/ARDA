"""Collect a first-stop postcard from each sector and reopen all 24 in a fresh browser process."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/moorleaf'
ALBUM=ROOT/'collection'


def read(file):
    return json.loads(file.read_bytes())


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


class Profile:
    # Share the actual IndexedDB database across the independently navigated pages.
    def __init__(self, pw, folder):
        self.context=pw.chromium.launch_persistent_context(folder,channel='chrome',
            viewport=dict(width=320,height=568),is_mobile=True,has_touch=True,
            reduced_motion='reduce',args=['--mute-audio'])

    def new_page(self, **options):
        return self.context.new_page()


def collect(pw,profile,url,out):
    from moorleaf_pin import Journal
    browser=Profile(pw,profile)
    sectors=read(ROOT/'atlas.json')['sectors']
    manifest=read(ROOT/'pin/manifest.json')
    runs=[]
    for world,item in zip(sectors,manifest,strict=True):
        t=Journal(browser,url,world,out)
        t.tap('inspect-story')
        story=t.sample('first')
        caption=story['clue'].split(' · ')[0]
        card=t.save(item['slug']+'.png',caption)
        pin=t.show_card(caption)
        assert pin['scroll']==[0,0] and pin['pin']['hit'] and pin['pin']['fit'],pin
        assert pin['count']==len(runs)
        result=t.pin(pin)
        assert result['done']['count']==len(runs)+1
        assert result['done']['button']=='Pinned'
        record=dict(name=t.name,slug=item['slug'],card=card,motif=pin['motif'],paths=pin['art'],
                    ink=pin['layers'][1]['color'],zoom=story['pose']['zoom'],number=len(runs)+1)
        assert card['exactFrame'] and card['frame']==story['frame']
        t.finish()
        runs.append(record)
        print(len(runs),record['slug'],flush=True)
    browser.context.close()
    return runs


def reopen(pw,profile,url,out,runs):
    from moorleaf_pin import Journal
    from playwright.sync_api import expect
    browser=Profile(pw,profile)
    t=Journal(browser,url,'harbor',out)
    t.tap('journal-toggle')
    t.choose('postcard')
    pins=t.page.locator('#journal-pins li')
    expect(pins).to_have_count(len(runs))
    for i,record in enumerate(reversed(runs),1):
        button=pins.nth(i-1).locator('button').first
        mark=button.locator('svg.postcard-mark')
        assert mark.get_attribute('data-motif')==record['motif']
        assert mark.locator('path').evaluate_all("p=>p.map(x=>x.getAttribute('d'))")==record['paths']
        t.export(record['card'],source=f'#journal-pins li:nth-child({i}) button:first-child')
        record['reopenedAt']=i
    t.finish()
    browser.context.close()


def verify(root):
    rows=read(root/'album.json')
    sectors=read(ROOT/'atlas.json')['sectors']
    assert len(rows)==len(sectors)==24
    assert len({r['motif'] for r in rows})==len({r['card']['sha256'] for r in rows})==24
    for i,(row,world) in enumerate(zip(rows,sectors,strict=True),1):
        c=row['card']
        assert row['number']==i and row['reopenedAt']==25-i
        assert c['world']==world and row['name']==sectors[world]['name']
        assert digest(root/c['file'])==c['sha256']
    print('24 first-stop PNGs, stamp designs and reload positions verified.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['collect','verify'])
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--scratch',type=Path,default=Path('.local-check/moorleaf-album'))
    args=parser.parse_args()
    if args.action=='collect':
        from playwright.sync_api import sync_playwright
        out=args.scratch
        out.mkdir(parents=True,exist_ok=True)
        with sync_playwright() as pw,TemporaryDirectory(prefix='arda-album-') as temp:
            runs=collect(pw,temp,args.url,out)
            reopen(pw,temp,args.url,out,runs)
        (out/'album.json').write_bytes((json.dumps(runs,indent=2,ensure_ascii=False)+'\n').encode())
        verify(out)
        ALBUM.mkdir(exist_ok=True)
        for file in ['album.json',*[r['card']['file'] for r in runs]]:
            shutil.copyfile(out/file,ALBUM/file)
    verify(ALBUM)
