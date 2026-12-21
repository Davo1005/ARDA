"""Exercise the deferred lobby preview after travel, interruption, resize and drawing failures."""
from argparse import ArgumentParser
import json

from echofoil_draw import sync_playwright,write
from echofoil_draw_rose import ROOT

HOOK="""async()=>{
 const {ArenaView}=await import('/arena.js');
 const view=ArenaView.prototype,render=view.render,open=view.setArena;
 window.rows=[]; window.ready=[]; window.fail=false;
 const fetchOriginal=window.fetch;
 window.fetch=async function(input,init){
    const answer=await fetchOriginal.call(this,input,init);
    if(input==='/api/arena?world=tokyo' && window.hold){
       window.hold=false;
       await new Promise(resolve=>{window.release=resolve});
       window.aborted=init.signal.aborted;
    }
    return answer;
 };
 window.snap=()=>{
     const canvas=document.querySelector('.stage-viewport');
     return {hidden:canvas.hidden,width:canvas.width,height:canvas.height,active:document.activeElement.id,
       status:document.querySelector('.stage-status').textContent,
       label:canvas.getAttribute('aria-label'),visible:!document.hidden,focused:document.hasFocus()};
 };
 view.setArena=function(layout,...args){
     const done=open.call(this,layout,...args);
     if(this.canvas.classList.contains('stage-viewport'))done.then(()=>ready.push(layout.world));
     return done;
 };
 view.render=function(...args){
    if(!this.canvas.classList.contains('stage-viewport'))return render.apply(this,args);
    const row={open:document.getElementById('inspect-panel').open,
        key:document.getElementById('inspect-lobby').dataset.worldKey,world:this.world,
        fail:window.fail,mode:this.depot?'webgl':'canvas'};
    rows.push(row);
    if(fail){window.fail=false;throw Error('Controlled preview failure')}
    return render.apply(this,args);
 };
 window.outfit=()=>document.getElementById('outfit').dispatchEvent(new Event('change'));
 window.pick=key=>{
    const select=document.querySelector('#world');
    select.value=key;
    if(!select.value)throw Error('Missing lobby key '+key);
    select.dispatchEvent(new Event('change',{bubbles:true}));
 };
}"""
TICKS="async()=>{for(let n=0;n<3;n++)await new Promise(done=>requestAnimationFrame(done));}"


def probe(browser,url,mode):
    page=browser.new_page(viewport={'width':1120,'height':790},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'/?world=seoul',wait_until='domcontentloaded')
    page.bring_to_front()
    page.locator('#arda-intro-skip').press('Enter')
    page.wait_for_function("!document.querySelector('#inspect-lobby').disabled && !document.querySelector('.stage-viewport').hidden")
    page.evaluate(TICKS)
    page.evaluate(HOOK)
    stats={}
    def snap(name):
        page.evaluate(TICKS)
        data=stats[name]=page.evaluate('({...snap(),history:rows.splice(0)})')
        assert data['visible'] and data['focused'] and all(not r['open'] and r['world']==r['key']and r['mode']==mode for r in data['history']),data
        print(mode,name,len(data['history']),data['hidden'],data['width'],data['label'],flush=True)
        return data
    def enter():
        page.locator('#inspect-lobby').click()
        page.wait_for_function("!document.querySelector('#inspect-magnify').disabled && document.querySelector('#inspect-panel').open")
    def close():
        page.locator('#inspect-close').click()
        page.wait_for_function("!document.querySelector('#inspect-panel').open")
    def pick(key):
        page.evaluate('k=>pick(k)',key)
    enter()
    page.set_viewport_size(dict(width=940,height=700))
    page.evaluate('outfit();outfit()')
    assert not snap('resizedOpen')['history']
    page.evaluate("document.getElementById('inspect-close').click();document.getElementById('inspect-lobby').click()")
    page.wait_for_function("!document.querySelector('#inspect-magnify').disabled")
    assert not snap('reopened')['history']
    close()
    restored=snap('resizedReturn')
    assert restored['history'] and restored['width']==940 and restored['active']=='inspect-lobby'
    enter()
    page.evaluate("outfit();window.hold=true;pick('tokyo')")
    page.wait_for_function("!!window.release")
    pick('yerevan')
    page.evaluate("window.release()")
    assert page.evaluate("window.aborted")
    assert snap('withoutPreview')['hidden']
    close()
    assert not snap('cancelled')['history']
    pick('seoul')
    page.wait_for_function("!document.querySelector('.stage-viewport').hidden")
    assert snap('reselected')['history']
    enter()
    pick('tokyo')
    page.wait_for_function("ready.at(-1)==='tokyo'")
    assert not snap('changedOpen')['history']
    close()
    fresh=snap('changedReturn')
    assert fresh['history'] and all(r['world']=='tokyo' for r in fresh['history'])
    enter()
    page.evaluate('outfit();window.fail=true')
    close()
    failed=snap('failedDraw')
    assert failed['hidden'] and failed['status']=='World preview unavailable.'
    pick('seoul')
    page.wait_for_function("!document.querySelector('.stage-viewport').hidden")
    restored=snap('recovered')
    assert restored['history'] and not restored['status']
    assert not errors,errors
    page.close()
    return dict(cancelled=True,checks=stats)

def verify(result):
    assert set(result)=={'webgl','canvas'}
    for mode,test in result.items():
        assert test['cancelled']
        steps=test['checks']
        assert len(steps)==10
        for row in steps.values():
            assert row['visible'] and row['focused']
            for draw in row['history']:
                assert draw['mode']==mode and not draw['open'] and draw['world']==draw['key']
        for name in ('resizedOpen','reopened','withoutPreview','cancelled','changedOpen'):
            assert not steps[name]['history']
        assert steps['cancelled']['hidden']
        assert steps['resizedReturn']['width']==940 and steps['resizedReturn']['active']=='inspect-lobby'
        assert steps['failedDraw']['hidden'] and steps['failedDraw']['status']=='World preview unavailable.'
        for label,key in [('reselected','seoul'),('changedReturn','tokyo'),('recovered','seoul')]:
            assert not steps[label]['hidden'] and not steps[label]['status']
            assert steps[label]['history'] and all(row['world']==key for row in steps[label]['history'])
    print('Verified both lobby render paths and 20 lifecycle checks')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--url',help='Collect a new report from this candidate.')
    args=p.parse_args()
    path=ROOT/'lobby.json'
    if args.url:
        result={}
        with sync_playwright() as pw:
            for mode in ('webgl','canvas'):
                options=['--mute-audio']+(['--disable-webgl']if mode=='canvas'else [])
                with pw.chromium.launch(channel='chrome',args=options)as browser:
                    result[mode]=probe(browser,args.url.rstrip('/'),mode)
        verify(result)
        ROOT.mkdir(exist_ok=True,parents=True)
        write(path,result)
    verify(json.loads(path.read_bytes()))
