"""Check a transferred launcher's two real Yerevan seats and saved audio settings."""
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from urllib.parse import urlsplit

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from changeover_tabs import picture
from coldframe_respawn import PHOTO
from lastseat_browser import ACTIVATION,DEFAULT,IDENTITY,SETTINGS,WATCH,digest
from roundtrip_series import TEAMS
from safestop_audio import READ,ready,reload_page,settings,skip,walk

CHOICES=([40,False,True,False],[70,False,False,True])
PAIR="""window.state?.phase==='playing'&&state.activeCount===2&&!state.heldCount&&
        state.roomConfig.world==='yerevan'&&mine&&rival&&!mine.isBot&&!rival.isBot&&mine.team!==rival.team"""
KIT="""()=>[mine,rival].map(p=>[p.team,p.activeSlot,p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve])
       .sort((a,b)=>b[0].localeCompare(a[0]))"""
# The existing socket observer keeps identifiers in the page for equality
# checks only. Retain no raw messages, player handles or credentials in reports.
TRACK="""()=>{
  window.returns=[];
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',event=>{
        const s=JSON.parse(event.data);
        if(s.type==='welcome')returns.push(!!s.returned);
      });
    }
  };
}"""


def mix(page):
    page.bring_to_front()
    ready(page)
    page.wait_for_function("""window.qaAudio?.context?.state==='running'&&qaAudio.longEmitterCues&&
                            qaAudio.environment.nodes.length>0""")
    r=page.evaluate(READ)
    assert r['ui']==r['actual'] and r['manual']==r['actual'][:2]
    return [r['actual'],r['gain'],r['bedSources']]


def pair(browser,url,out):
    from frontline_load_check import register
    room='TR-'+token_hex(4).upper()
    tabs,errors=[],[]
    for i,name in enumerate(('Copper','Willow')):
        p=browser.new_page(viewport=dict(width=1200,height=780))
        p.set_default_timeout(12000)
        p.on('pageerror',lambda _:errors.append('page'))
        register(p,url)
        p.add_init_script('('+WATCH+')();('+TRACK+')()')
        p.goto(url+'/?world=yerevan',wait_until='domcontentloaded')
        skip(p)
        assert p.evaluate(SETTINGS)==DEFAULT
        gain,_,bed,steps=CHOICES[i]
        settings(p,bed,steps,gain=gain)
        p.evaluate(ACTIVATION)
        p.locator('[data-pane="play"]').click()
        p.locator('#player-name').fill(name)
        p.locator('#team-size').select_option('1')
        p.locator('#room-code').fill(room)
        p.locator('#join').click()
        if not i:
            p.locator('#inspect-waiting').wait_for(state='visible')
        tabs.append(p)
    baseline=[]
    for p in tabs:
        p.wait_for_function(PAIR)
        assert p.evaluate('returns')==[False]
        baseline.append(p.evaluate(IDENTITY))
    assert baseline[0][:2]==baseline[1][:2] and baseline[0][2:4]==baseline[1][4:]
    revision=tabs[0].evaluate('state.mapRevision')
    rows=[]
    for i,actor in enumerate(tabs):
        team=TEAMS[i]
        peer=tabs[1-i]
        images={}
        def shot(stage):
            name=f'{team}-{stage}.webp'
            images[name]=picture(out,name,actor.evaluate(PHOTO))

        initial=mix(actor)
        before=actor.evaluate(KIT)
        assert before==peer.evaluate(KIT)
        shot('before')
        actor.evaluate('ws.close()')
        actor.locator('#reconnect-game').wait_for(state='visible')
        actor.wait_for_function('qaAudio.environment.nodes.length===0&&qaAudio.voices.size===0')
        peer.wait_for_function('state.activeCount===1&&state.heldCount===1')
        reload_page(actor)
        saved=actor.evaluate(SETTINGS)
        actor.evaluate(ACTIVATION)
        actor.locator('#reconnect-game').click()
        for p,identity in zip(tabs,baseline):
            p.wait_for_function(PAIR)
            assert p.evaluate(IDENTITY)==identity and p.evaluate('state.mapRevision')==revision
            assert p.evaluate(KIT)==before
        assert actor.evaluate('returns')==[True]
        restored=mix(actor)
        walk(actor,CHOICES[i][3])
        actor.wait_for_function('mine.weaponReady&&document.activeElement.id==="arena-view"')
        for p in tabs:
            p.evaluate('cues.length=0')
        actor.keyboard.press('Space')
        for p,who in ((actor,'mine'),(peer,'rival')):
            p.wait_for_function(f'{who}.pulseSequence===1&&{who}.weaponReady&&cues.length>0')
        after=actor.evaluate(KIT)
        assert after==peer.evaluate(KIT)
        shot('after')
        rows.append(dict(team=team,initial=initial,saved=saved,restored=restored,
                         returned=True,held=True,steps=actor.evaluate('qaAudio.environment.stride>0'),
                         before=before,after=after,cues=[p.evaluate('cues') for p in tabs],images=images))
    assert not errors
    return dict(world='yerevan',revision=revision,chrome=browser.version,defaults=DEFAULT,rows=rows)


def run(url: str,out: Path) -> dict:
    """Use only the caller's disposable launcher and return a serializable receipt."""
    from playwright.sync_api import sync_playwright
    url=url.rstrip('/')
    origin=urlsplit(url)
    if (not __debug__ or origin.scheme!='http' or origin.hostname not in ('127.0.0.1','localhost')
            or origin.port in (None,5080,5081) or origin.username is not None or origin.password is not None
            or origin.path or origin.query or origin.fragment):
        raise ValueError('Use an isolated loopback launcher with assertions enabled')
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',
            args=['--mute-audio','--disable-background-networking']) as browser:
        data=pair(browser,url,out)
    verify(data,out)
    return data


def verify(data,folder):
    """Verify the in-memory report or archived JSON without browser dependencies."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['world']=='yerevan' and re.fullmatch('[a-f0-9]{64}',data['revision'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    assert data['defaults']==[65,False,False,False] and len(data['rows'])==2
    assert not re.search(r'https?://|wss?://|@|profileId|resumeProof|127[.]0[.]0[.]1|localhost|password|token|TR-[a-f0-9]{8}',json.dumps(data),re.I)
    def kit(shots):
        return [[team,19,int(i<shots),12-int(i<shots),24] for i,team in enumerate(TEAMS)]
    for i,row in enumerate(data['rows']):
        team,choice=TEAMS[i],CHOICES[i]
        assert row['team']==team and row['held'] and row['returned']
        assert row['initial']==row['restored']==[choice,choice[0],3 if choice[2] else 0]
        assert row['saved']==choice and row['steps']==choice[3]
        assert row['before']==kit(i) and row['after']==kit(i+1)
        assert row['cues']==[[['pulse',i==j,pref[0]/100]] for j,pref in enumerate(CHOICES)]
        assert set(row['images'])=={f'{team}-{stage}.webp' for stage in ('before','after')}
        for name,stamp in row['images'].items():
            path=Path(folder)/name
            assert path.read_bytes()[8:12]==b'WEBP' and digest(path)==stamp
    return dict(returns=2,shots=2,images=4)
