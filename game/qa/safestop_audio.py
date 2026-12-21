"""Safestop · trusted settings, disconnects and seat returns in isolated Chrome profiles."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import json
import secrets

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/safestop/audio'
WORK=Path('.local-check/safestop-final/audio')

OBSERVE="""() => {
  window.cues=[];
  addEventListener('prism:audio-cue',({detail:d})=>cues.push([d.cue,d.actorId===d.listenerId,d.volume]));
  window.WebSocket=class extends WebSocket {
    constructor(...args) {
      super(...args);
      this.addEventListener('message',event=>{
        const p=JSON.parse(event.data);
        if(p.type==='welcome'){window.peerSocket=this;window.seat=p.id;window.joins=(window.joins||0)+1}
        if(p.type!=='state'||p.phase!=='playing'||this!==window.peerSocket)return;
        window.mine=p.players.find(a=>a.id===window.seat);
        window.rival=p.players.find(a=>a.id!==window.seat);
      });
    }
  };
}"""

READ="""() => {
  const a=qaAudio,e=a.environment,get=id=>document.getElementById(id);
  return {
    ui:[+get('lobby-volume').value,get('lobby-mute').checked,get('sector-bed').checked,get('sector-steps').checked],
    manual:[+get('audio-volume').value,get('mute-audio').checked],
    actual:[Math.round(100*a.volume),a.muted,e.bed,e.steps],
    ctx:a.context?.state??'none',gain:a.master?Math.round(100*a.master.gain.value):null,
    loaded:!!a.cues&&!!a.longEmitterCues,bedSources:e.sources.length,steps:e.stride??0,
    nodes:e.nodes.length,voices:a.voices.size,cues:cues.slice()
  };
}"""


def ready(page):
    page.wait_for_function('window.mine && window.rival && !document.querySelector("#arena-view").hidden')
    page.locator('#arena-view').wait_for(state='visible')
    if page.locator('#resume').is_visible():
        page.locator('#resume').click()


def skip(page):
    if page.locator('#arda-intro-skip').is_visible():
        page.locator('#arda-intro-skip').click()


def open_page(browser,url,errors):
    from frontline_load_check import register
    p=browser.new_page(viewport={'width':1120,'height':750})
    p.set_default_timeout(12000)
    p.on('pageerror',lambda e:errors.append(type(e).__name__))
    p.add_init_script('('+OBSERVE+')()')
    def observe(route):
        r=route.fetch()
        body=r.text()
        anchor='const audio=new GameAudio();'
        assert body.count(anchor)==1
        body=body.replace(anchor,anchor+'window.qaAudio=audio;')
        route.fulfill(response=r,body=body)
    p.route('**/client.js*',observe)
    register(p,url)
    p.goto(url+'/?world=tokyo',wait_until='domcontentloaded')
    skip(p)
    p.wait_for_function('window.qaAudio && document.querySelector("#world").value==="tokyo"')
    return p


def enter(p,code,name):
    p.locator('[data-pane="play"]').click()
    p.locator('#player-name').fill(name)
    p.locator('#room-code').fill(code)
    p.locator('#team-size').select_option('1')
    p.locator('#join').click()


def shot(listener,shooter):
    listener.evaluate('cues.length=0')
    shooter.wait_for_function('mine.weaponReady&&!mine.longAmmo.reloading')
    before=shooter.evaluate('mine.pulseSequence')
    shooter.locator('#arena-view').focus()
    shooter.keyboard.press('Space')
    shooter.wait_for_function('()=>mine.pulseSequence>'+str(before))
    listener.wait_for_function('()=>rival.pulseSequence>'+str(before))
    listener.wait_for_timeout(160)
    return listener.evaluate(READ)


def reload_page(page):
    page.reload(wait_until='domcontentloaded')
    skip(page)
    page.locator('#reconnect-game').wait_for(state='visible')


def volume(p,selector,n):
    p.locator(selector).press('Home')
    for _ in range(n//10):
        p.keyboard.press('PageUp')
    assert p.locator(selector).input_value()==str(n)

def settings(page,bed,steps,muted=False,gain=40):
    p=page.locator
    p('[data-pane="settings"]').click()
    volume(page,'#lobby-volume',gain)
    p('#lobby-mute').set_checked(muted)
    p('#sector-bed').set_checked(bed)
    p('#sector-steps').set_checked(steps)


def walk(page,with_steps):
    canvas=page.locator('#arena-view')
    canvas.focus()
    start=page.evaluate('[mine.x,mine.z,qaAudio.environment.stride??0]')
    page.keyboard.down('w')
    try:
        page.wait_for_function('([x,z])=>Math.hypot(mine.x-x,mine.z-z)>1.9',arg=start,timeout=4200)
        if with_steps:
            page.wait_for_function('(n)=>qaAudio.environment.stride>n',arg=start[2],timeout=2000)
    finally:
        page.keyboard.up('w')
    page.wait_for_timeout(150)
    assert (page.evaluate('qaAudio.environment.stride??0')>start[2])==with_steps


def meter(page):
    # A parallel read-only analyser, attached only to this game's master gain.
    # Chrome is process-muted. The device and its volume are never queried.
    return page.evaluate("""async ()=>{
        const a=qaAudio;
        if(!a.master)return false;
        const tap=a.context.createAnalyser();
        tap.fftSize=4096;
        a.master.connect(tap);
        try{
          const samples=new Float32Array(tap.fftSize);
          await new Promise(resolve=>setTimeout(resolve,220));
          tap.getFloatTimeDomainData(samples);
          return samples.some(n=>Math.abs(n)>1e-6);
        }finally{a.master.disconnect(tap)}
    }""")


def collect(browser,url,side):
    errors=[]
    listener=open_page(browser,url,errors)
    speaker=open_page(browser,url,errors)
    listener.bring_to_front()
    pick=listener.locator
    rows={}
    def log(name,expected,bed=None,remote=None,page=listener):
        r=page.evaluate(READ)
        assert r['ui']==r['actual']==expected and r['manual']==expected[:2],(name,r)
        if r['ctx']!='none':
            assert r['gain']==(0 if expected[1] else expected[0]),(name,r)
        if bed is not None:
            assert r['bedSources']==(3 if bed else 0),(name,r)
        if remote is not None:
            assert [c for c in r['cues'] if c[0]=='pulse']==(
                [['pulse',False,expected[0]/100]] if remote else []),(name,r)
        del r['ui'],r['manual'],r['voices']
        rows[name]=r
        print(name,r['ctx'],r['bedSources'],r['steps'],flush=True)
        return r
    def photo(name,element):
        pick(element).screenshot(path=WORK/f'{side}-{name}.jpg',type='jpeg',quality=94)
    def join_again(key=False):
        if key:
            pick('#reconnect-game').press('Enter')
        else:
            pick('#reconnect-game').click()
        ready(listener)
        listener.wait_for_timeout(850)
    def cut():
        listener.evaluate("window.mine=null;window.rival=null;peerSocket.close()")
        pick('#reconnect-game').wait_for(state='visible')
        listener.wait_for_function("qaAudio.environment.nodes.length===0&&qaAudio.voices.size===0")
    default=[65,False,False,False]
    opted=[40,False,True,True]
    pick('[data-pane="settings"]').click()
    fresh=log('fresh',default,False)
    assert fresh['ctx']=='none'
    photo('initial','#panorama-settings')
    settings(listener,True,True)
    log('opted',opted)
    log('peerLobby',default,False,page=speaker)
    code='MIX-'+secrets.token_hex(4)
    enter(speaker,code,'Red')
    speaker.locator('#inspect-waiting').wait_for(state='visible')
    enter(listener,code,'Blue')
    ready(listener)
    ready(speaker)
    listener.wait_for_function('qaAudio.environment.sources.length===3&&qaAudio.longEmitterCues')
    log('peerMatch',default,False,page=speaker)
    shot(listener,speaker)
    log('joined',opted,True,True)
    walk(listener,True)
    log('walk',opted,True)
    cut()
    log('cut',opted,False)
    join_again()
    shot(listener,speaker)
    log('sameTab',opted,True,True)
    reload_page(listener)
    pick('[data-pane="settings"]').click()
    photo('restored','#panorama-settings')
    assert log('reloaded',opted,False)['ctx']=='none'
    pick('[data-pane="play"]').click()
    join_again()
    fixed=side=='after'
    shot(listener,speaker)
    returned=log('returned',opted,fixed,fixed)
    assert returned['loaded']==fixed
    returned['masterSignal']=meter(listener)
    assert returned['masterSignal']==fixed
    # Only the rendered scene. Room code and player identifiers are separate DOM overlays.
    frame=pick('#arena-view').evaluate("c=>c.toDataURL('image/jpeg',.94).split(',')[1]")
    (WORK/f'{side}-seat.jpg').write_bytes(b64decode(frame))
    walk(listener,True)
    shot(listener,speaker)
    log('firstInput',opted,True,True)

    for control in ('resume','manual-return'):
        if control=='resume':
            listener.keyboard.press('Escape')
        else:
            pick('#match-help').click()
        listener.evaluate('qaAudio.context.suspend()')
        listener.wait_for_function('qaAudio.environment.sources.length===0')
        pick('#'+control).click()
        listener.wait_for_timeout(320)
        shot(listener,speaker)
        row=log(control,opted,fixed,fixed)
        assert row['ctx']==('running' if fixed else 'suspended')
        pick('#arena-view').press('ArrowLeft')
        listener.wait_for_function('qaAudio.context.state==="running"&&qaAudio.environment.sources.length===3')
    pick('#match-help').click()
    pick('#mute-audio').check()
    volume(listener,'#audio-volume',70)
    pick('#manual-return').click()
    muted=[70,True,True,True]
    shot(listener,speaker)
    log('manualMuted',muted,False,False)
    assert not meter(listener)
    reload_page(listener)
    log('muteRestored',muted,False)
    join_again(True)
    shot(listener,speaker)
    log('mutedReturn',muted,False,False)
    walk(listener,False)
    assert not meter(listener)
    pick('#match-help').click()
    volume(listener,'#audio-volume',0)
    pick('#mute-audio').uncheck()
    pick('#manual-return').click()
    shot(listener,speaker)
    log('zero',[0,False,True,True],False,False)
    assert not meter(listener)
    cut()
    settings(listener,False,True,gain=30)
    reload_page(listener)
    log('stepsRestored',[30,False,False,True],False)
    join_again(True)
    shot(listener,speaker)
    log('stepsReturn',[30,False,False,True],False,fixed)
    walk(listener,True)
    log('stepsOnly',[30,False,False,True],False)
    cut()
    settings(listener,True,False,gain=50)
    join_again()
    walk(listener,False)
    log('bedOnly',[50,False,True,False],True)
    assert meter(listener)
    pick('#leave').click()
    pick('[data-pane="settings"]').click()
    assert pick('#reconnect-game').is_hidden()
    last=log('leave',[50,False,True,False],False)
    assert last['nodes']==0
    log('peerIndependent',default,False,page=speaker)
    speaker.close()
    # Sign out and use a new disposable identity in the same browser profile.
    # Registration is restricted to the loopback mailbox used by the fixture.
    listener.goto(url+'/account/',wait_until='domcontentloaded')
    pick('#sign-out').click()
    pick('#switch-access').click()
    pick('#account-email').fill('arda.local.mix.'+secrets.token_hex(8)+'@gmail.com')
    pick('#account-password').fill(secrets.token_urlsafe(24))
    pick('#access-submit').click()
    pick('#local-mail').click()
    pick('#mail-link').click()
    pick('#confirm-proof button').click()
    pick('#join').wait_for(state='visible')
    listener.wait_for_function('window.qaAudio && document.readyState!=="loading"')
    skip(listener)
    pick('[data-pane="settings"]').click()
    log('sameProfileNewAccount',[50,False,True,False],False)
    listener.close()
    assert not errors,errors
    return rows


def run(package,side):
    from frontline_load_check import local_build
    from playwright.sync_api import sync_playwright
    WORK.mkdir(exist_ok=True,parents=True)
    with local_build(package) as url,sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        data={'chrome':browser.version,'checks':collect(browser,url,side)}
    data['sha256']={file:sha256((package/'wwwroot'/file).read_bytes()).hexdigest()
                    for file in ('client.js','game-audio.js','sector-audio.js')}
    (WORK/f'{side}.json').write_text(json.dumps(data,indent=2)+'\n')


SIDES=('before','after')
SHOTS=('joined','sameTab','returned','firstInput','resume','manual-return','manualMuted','mutedReturn','zero','stepsReturn')


def publish():
    OUT.mkdir(parents=True,exist_ok=True)
    report={'fields':['volume','mute','bed','steps','context','gain','loaded','sources','nodes',
                      'stride','remotePulses','masterSignal'],'pictures':{}}
    for side in SIDES:
        data=json.loads((WORK/f'{side}.json').read_bytes())
        rows={}
        for key,r in data.pop('checks').items():
            pulses=[round(100*c[2]) for c in r['cues'] if c[0]=='pulse' and not c[1]]
            rows[key]=r['actual']+[r['ctx'],r['gain'],r['loaded'],r['bedSources'],r['nodes'],
                                    r['steps'],pulses if key in SHOTS else None,r.get('masterSignal')]
        report[side]={**data,'checks':rows}
    for name in ('before-initial','after-restored','before-seat','after-seat'):
        file=name+'.jpg'
        photo=(WORK/file).read_bytes()
        (OUT/file).write_bytes(photo)
        report['pictures'][file]=sha256(photo).hexdigest()
    (OUT/'checks.json').write_text(json.dumps(report,separators=(',',':'))+'\n',encoding='utf8')


def verify():
    data=json.loads((OUT/'checks.json').read_bytes())
    for file,digest in data['pictures'].items():
        assert sha256((OUT/file).read_bytes()).hexdigest()==digest
    for side in SIDES:
        rows=data[side]['checks']
        fixed=side=='after'
        assert len(rows)==24
        for key in ('fresh','peerLobby','peerMatch','peerIndependent'):
            assert rows[key][:4]==[65,False,False,False] and rows[key][7:10]==[0,0,0]
        assert rows['sameProfileNewAccount'][:4]==[50,False,True,False]
        assert rows['fresh'][4]=='none' and rows['reloaded'][4]=='none'
        assert rows['cut'][7:9]==rows['leave'][7:9]==[0,0]
        for key in ('joined','sameTab','reloaded','returned','resume','manual-return','firstInput'):
            assert rows[key][:4]==[40,False,True,True]
        for key in ('joined','sameTab','firstInput'):
            assert rows[key][10]==[40]
        for key in ('returned','resume','manual-return'):
            assert rows[key][7]==(3 if fixed else 0)
            assert rows[key][10]==([40] if fixed else [])
            assert rows[key][4]==('running' if fixed else 'none' if key=='returned' else 'suspended')
        assert rows['returned'][11]==fixed
        for key in ('muteRestored','mutedReturn','manualMuted'):
            assert rows[key][:4]==[70,True,True,True]
        for key in ('mutedReturn','manualMuted','zero'):
            assert rows[key][7:9]==[0,0] and rows[key][10]==[] and rows[key][5] in (None,0)
        assert rows['zero'][:2]==[0,False]
        assert rows['stepsReturn'][10]==([30] if fixed else [])
        assert rows['stepsOnly'][7]==0 and rows['stepsOnly'][9]>0
        assert rows['bedOnly'][7]==3 and rows['bedOnly'][9]==0
        print(side,len(rows),'states checked')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--pair',nargs=2,type=Path,metavar=('BEFORE','AFTER'))
    args=parser.parse_args()
    if args.pair:
        for side,package in zip(SIDES,args.pair):
            run(package,side)
        publish()
    verify()
