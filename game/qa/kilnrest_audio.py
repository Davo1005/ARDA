"""Check silent lobby visits, saved audio, cleanup and the next match gesture."""
from argparse import ArgumentParser
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/kilnrest'
CASES=[(False,False),(True,False),(False,True),(True,True)]


def check(browser,url,keyboard,bed,steps):
    from frontline_audio_check import OBSERVE
    page=browser.new_page(viewport=dict(width=1120,height=790),has_touch=not keyboard)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(12000)
    if bed or steps:
        page.add_init_script("localStorage.setItem('arda.sector-audio.v1',JSON.stringify("+
                             json.dumps(dict(bed=bed,steps=steps))+"))")
    page.goto(url.rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').press('Enter')
    page.evaluate(OBSERVE)
    page.evaluate('performance.setResourceTimingBufferSize(4096)')
    def press(selector):
        ctl=page.locator(selector)
        if keyboard:
            ctl.press('Enter')
        else:
            ctl.tap()
    press('#inspect-lobby')
    page.wait_for_function('window.mix && walkView?.world==="seoul"')
    if bed or steps:
        page.wait_for_function('mix.game.context?.state==="running" && mix.game.cues && mix.game.longEmitterCues')
    info=page.evaluate("""()=>({bed:mix.bed,steps:mix.steps,context:!!mix.game.context,
        playing:mix.sources.length>0,
        indexes:performance.getEntriesByType('resource').filter(r=>r.name.includes('/assets/audio/') && r.name.endsWith('/cues.json')).length})""")
    press('#inspect-close')
    assert page.evaluate('!mix.scene && !mix.sources.length && !mix.strikes.size && !mix.nodes.length')
    # Exercise the original join gesture without sending a form or creating a room.
    if not bed and not steps:
        page.evaluate("""()=>{
            const join=document.querySelector('#join');
            join.disabled=false;
            join.addEventListener('click',e=>e.preventDefault(),{once:true,capture:true});
        }""")
        press('#join')
        page.wait_for_function('mix.game.context?.state==="running" && mix.game.cues && mix.game.longEmitterCues')
    assert not errors,errors
    page.close()
    return dict(keyboard=keyboard,**info)


def verify(rows):
    for stage,values in rows.items():
        assert [(v['keyboard'],v['bed'],v['steps']) for v in values]==[(k,b,s) for k in (True,False) for b,s in CASES]
        for v in values:
            context=stage=='before' or v['bed'] or v['steps']
            assert v['context']==context and v['playing']==v['bed'],v
            assert v['indexes']==(2 if context else 0),v


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=('capture','verify'))
    ap.add_argument('--before',default='http://127.0.0.1:5081')
    ap.add_argument('--after',default='http://127.0.0.1:7303')
    args=ap.parse_args()
    path=ROOT/'audio.json'
    if args.task=='capture':
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            rows={stage:[check(browser,getattr(args,stage),k,b,s) for k in (True,False) for b,s in CASES]
                  for stage in ('before','after')}
        print(rows)
        verify(rows)
        path.write_bytes((json.dumps(rows,indent=2)+'\n').encode())
    verify(json.loads(path.read_bytes()))
    print('Both gestures and all four preference combinations verified.')
