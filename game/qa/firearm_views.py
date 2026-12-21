"""Run only against a locally extracted ARDA package, with disposable profiles."""
from argparse import ArgumentParser
from base64 import b64decode
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from playwright.sync_api import sync_playwright
import verify_web_package as package
import stride_handling
import trigger_room


def photograph(browser,url,output):
    errors=[]
    pages=trigger_room.connect(browser,url,0,errors)
    p=pages[0]
    p.bring_to_front()
    p.wait_for_function('()=>window.current && current.weaponReady')
    if p.locator('#resume').is_visible():
        p.locator('#resume').click()
    p.set_viewport_size(dict(width=1600,height=900))
    canvas=p.locator('#arena-view')
    canvas.focus()
    results={}
    for slot in [19,33,27,23,18,22,31,24,20,21,25,26,28,29,30,32,34]:
        if slot!=p.evaluate('current.activeSlot'):
            p.locator('#loadout-toggle').click()
            p.locator(f'#loadout-options button[data-slot="{slot}"]').click()
        for page in pages:
            page.wait_for_function('s=>current.activeSlot===s && current.weaponReady',arg=slot,timeout=10000)
        p.wait_for_timeout(410)
        # Only the game canvas. Keep account UI, room names and browser chrome out of captures.
        data=canvas.evaluate("c=>c.toDataURL('image/webp',.94)")
        assert data.startswith('data:image/webp;base64,')
        picture=b64decode(data.split(',',1)[1])
        (output/f'{slot}.webp').write_bytes(picture)
        results[slot]=package.sha(picture)
    for page in pages:
        page.close()
    assert not errors,errors
    assert len(set(results.values()))==17
    return results


def handling(browser,url,reduced):
    raw=stride_handling.measure(browser,url,reduced=reduced)
    stats=stride_handling.compare(raw['rows'])
    assert stats['maxTipErrorPx']<.001
    assert stats['frameInvariant']==stats['durationScaled']==17
    assert not stats['staleShots'] and not stats['staleDry']
    assert stats['knivesUnchanged']==4
    assert all(n==(0 if reduced else 17) for n in stats['poseChanges'].values())
    return stats


def run(game,out,reference):
    assert (game/package.DLL).is_file() and (game/'wwwroot/loadout-view.js').is_file()
    out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        with package.local_game(work,game,package.environment(work)) as server:
            url='http://127.0.0.1:'+str(server.port)
            with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                report={'chrome':browser.version,'pictures':photograph(browser,url,out)}
                if not reference:
                    report['normal']=handling(browser,url,False)
                    report['reduced']=handling(browser,url,True)
                    assert report['normal']['rest']==report['reduced']['rest']
                    trace=trigger_room.run(browser,url,work)
                    report['room']=trigger_room.verify_round(trace)
    (out/'checks.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Verified',len(report['pictures']),'live game views')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('extracted',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--reference',action='store_true',help='Only capture comparison frames')
    args=parser.parse_args()
    package.require(__debug__,'Enable assertions')
    run(args.extracted.resolve(),args.output,args.reference)
