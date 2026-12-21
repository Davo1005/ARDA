"""Use the advertised number keys at four story entrances and compare with Enter."""
import argparse
from pathlib import Path
from storyglass_story import DEFAULT, Entrance, SCRATCH, STAGES

KEYS=('cinder-library','cloudbell-conservatory','saffron-tideworks','salt-archive')


def play(browser,url,folder,world):
    t=Entrance(browser,url,world,folder,'canvas',False)
    p=t.page
    t.snap('entry',(900,640))
    p.keyboard.press('n')
    t.snap('north')
    for slot in ('1','2','3'):
        t.press('thread')
        before=t.snap(slot+'-opening')
        assert before['focus']=='inspect-view' and '1–3' in before['clue']
        p.keyboard.press('f')
        t.snap(slot+'-full')
        p.keyboard.press('z')
        t.snap(slot+'-zoom')
        p.keyboard.press('z')
        t.snap(slot+'-reset')
        p.keyboard.press('Escape' if slot=='1' else 'f')
        normal=t.snap(slot+'-normal')
        assert 'inspect-frontline' in normal['controls'],(world,slot,normal)
        p.keyboard.press(slot)
        choice=t.snap(slot+'-choice')
        assert 'inspect-frontline' in choice['controls'],(world,slot,choice)
        t.press('frontline')
        t.snap(slot+'-return')
    data=t.report()
    print(t.key,[data['rows'][s+'-choice']['clue'][:50] for s in ('1','2','3')],flush=True)
    return data


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    out=args.folder/args.side/'keys'
    out.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world in KEYS:
            play(browser,args.url or DEFAULT[args.side],out,world)
