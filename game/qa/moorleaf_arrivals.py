"""Probe retained pins on compact atlas arrivals, independently of story openings."""
from argparse import ArgumentParser
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/moorleaf'
OUT=Path('.local-check/moorleaf-arrival')


def capture(browser,url,origin,targets,trial):
    from moorleaf_pin import Journal
    t=Journal(browser,url,origin,OUT)
    p=t.page
    if trial:
        p.add_style_tag(path=ROOT/'trial/toolbar.css')
    t.tap('inspect-story')
    caption=t.sample('open')['clue'].split(' · ')[0]
    t.save(origin+'.png',caption)
    t.pin(t.show_card(caption))
    rows=[]
    for key in targets:
        t.choose('all')
        t.tap('journal-atlas-open')
        p.locator('#atlas-world').select_option(key)
        t.tap('atlas-front')
        p.locator('#atlas-new').evaluate('img=>img.decode()')
        t.tap('atlas-visit')
        p.wait_for_function('w=>window.arena?.world===w',arg=key)
        t.tap('journal-toggle')
        t.choose('postcard')
        snap=t.probe()
        assert snap['count']==1 and snap['pin']['disabled'] and caption in snap['label']
        assert snap['scroll']==[0,0]
        page=t.sample('arrived')
        rows.append(dict(sector=key,sender=origin,available=snap['height'],
                         pinBottom=snap['pin']['edge'],visible=snap['pin']['visible'],
                         pictureBottom=snap['recent']['edge'],buttonCentre=snap['pin']['hit'],
                         hint=page['hint'],overflow=page['overflow']))
        t.tap('journal-city-return')
        p.wait_for_function('w=>window.arena?.world===w',arg=origin)
        t.tap('journal-toggle')
    t.finish()
    return rows


def verify(rows):
    keys=list(json.loads((ROOT/'atlas.json').read_bytes())['sectors'])
    assert len(rows)==len(keys)==24 and {r['sector'] for r in rows}==set(keys)
    for key in ['pinBottom','pictureBottom']:
        print(key, sum(r[key]<0 for r in rows),'clipped')
    print('Hidden centres',sum(not r['buttonCentre']for r in rows))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    parser.add_argument('--trial',action='store_true',help='Apply the archived CSS in the test page only')
    args=parser.parse_args()
    report=(ROOT/'trial' if args.trial else ROOT)/'arrivals.json'
    if args.url:
        from playwright.sync_api import sync_playwright
        OUT.mkdir(exist_ok=True,parents=True)
        keys=json.loads((ROOT/'atlas.json').read_bytes())['sectors']
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            rows=capture(browser,args.url,'harbor',[k for k in keys if k!='harbor'],args.trial)
            rows+=capture(browser,args.url,'depot',['harbor'],args.trial)
        verify(rows)
        report.write_bytes((json.dumps(rows,indent=2)+'\n').encode())
    else:
        verify(json.loads(report.read_bytes()))
