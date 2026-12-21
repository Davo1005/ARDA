"""Exercise a real rifle reload across an ordered step in inbound latency."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from quickdraw_rejoin import DELAY, PAIR, REPORT, SEAT, TRACK, ammo, seat, select, skip
from shoulder_room import WORLD, focus, wait, digest
from verify_web_package import environment, local_game, require


# All packets from the first late sample onward have the same extra delay.
# The socket observer checks delivery order and unchanged wire data.
JITTER = """async extra=>{
  const {ArenaView}=await import('/arena.js');
  const render=ArenaView.prototype.render;
  const snap=(name,c)=>{
    if(qa.photos[name])return;
    const dst=document.createElement('canvas');
    dst.width=c.width;dst.height=c.height;
    dst.getContext('2d').drawImage(c,0,0);
    qa.photos[name]=dst;
  };
  qa.extraDelay=data=>{
    if(qa.cut)return extra;
    const s=JSON.parse(data);
    if(s.type==='state'){
      const m=s.players.find(p=>p.id===qa.me.id)?.longAmmo;
      if(m?.reloading&&m.reloadRemainingMs<=.48*m.reloadDurationMs)
        qa.cut=m.reloadRemainingMs;
    }
    return qa.cut?extra:0;
  };
  ArenaView.prototype.render=function(...args){
    const result=render.apply(this,args);
    const m=qa.me?.longAmmo;
    if(qa.cut&&m?.reloading&&this.canvas.id==='arena-view'&&qa.shown){
      const remaining=m.reloadRemainingMs;
      if(remaining>qa.cut&&qa.split&&qa.shown.ids.length===1){
        qa.beforeGap??={remaining,ids:qa.shown.ids};
        snap('held',this.canvas);
      }
      if(remaining<=qa.cut){
        qa.afterGap??={remaining,ids:qa.shown.ids};
        snap('delivered',this.canvas);
      }
    }
    return result;
  };
}"""


def trial(actor, peer, slot, out, baseline, revision):
    select(actor, slot)
    before = actor.evaluate(SEAT)
    team = before[3]
    observer = peer.evaluate(SEAT)
    label = f'{team}-{slot}'
    loaded, reserve, done = ammo(actor)
    seq = actor.evaluate('qa.me.pulseSequence') + 1
    offset = peer.evaluate('qa.cues.length')
    assert loaded == 12
    actor.keyboard.press('Space')
    wait(actor, f'qa.me.pulseSequence==={seq}&&qa.me.weaponReady')
    wait(peer, f'qa.peer.pulseSequence==={seq}&&qa.cues.length>{offset}')
    actor.reload(wait_until='domcontentloaded')
    skip(actor)
    wait(peer,'qa.state.heldCount===1&&qa.state.activeCount===1')
    actor.evaluate(TRACK)
    actor.locator('#reconnect-game').click()
    wait(actor, PAIR+'&&qa.shown')
    focus(actor)
    after = actor.evaluate(SEAT)
    assert after[:-1]==before[:-1] and after[-1]!=before[-1] and peer.evaluate(SEAT)==observer
    assert actor.evaluate('qa.revision')==revision and actor.evaluate('qa.welcome.returned')
    assert ammo(actor)==ammo(peer,'peer')==[11,reserve,done]
    extra = 840
    actor.evaluate(JITTER,extra)
    actor.keyboard.press('r')
    wait(peer,'qa.peer.longAmmo.reloading')
    wait(actor,'qa.photos.loaded&&qa.cues.length>0')
    wait(peer, f'qa.cues.length>{offset+1}')
    actor.wait_for_timeout(175)
    final = ammo(actor)
    assert final==ammo(peer,'peer')==[12,reserve-1,done+1]
    cues = [['pulse',slot,seq],['long-reload-complete',slot,seq]]
    assert peer.evaluate('n=>qa.cues.slice(n)',offset)==cues
    report = actor.evaluate(REPORT)
    observed = actor.evaluate("()=>({cut:qa.cut,held:qa.beforeGap,delivered:qa.afterGap,transitions:qa.changes})")
    print(label, observed,flush=True)
    assert not report['invalid'] and not report['traces'] and report['cues']==cues[1:]
    assert report['minLag']>=DELAY-2 and report['maxLag']>=DELAY+extra-2
    assert observed['held']['remaining']>observed['cut']>=observed['delivered']['remaining']>0
    assert observed['held']['ids']==[0]
    assert observed['delivered']['ids']==([1,2,3] if baseline else [0])
    expected = [[0],[1,2,3],[0]]
    if baseline:
        expected += [[1,2,3],[0]]
    assert report['draws']==[dict(slot=slot,ids=ids) for ids in expected]
    images = {}
    for stage in ['held','delivered']:
        payload=actor.evaluate("k=>qa.photos[k].toDataURL('image/webp',.95).split(',')[1]",stage)
        f=out/(label+'-'+stage+'.webp')
        f.write_bytes(b64decode(payload))
        images[f.name]=digest(f)
    return dict(label=label,team=team,slot=slot,extraMs=extra,images=images,
                ammo=[[11,reserve,done],final],observerCues=cues,sameSeatRound=True,
                proofRotated=True,**observed,**report)


def exercise(browser,url,out,receipt,baseline):
    errors=[]
    rows=[]
    # Each extra delay lasts for the lifetime of the socket. Isolate each
    # trial so outstanding messages cannot reach another trial on that page.
    for slot in (19,33):
        for index in (0,1):
            room='TB-'+token_hex(4)
            pages=[seat(browser,url,room,alias,errors) for alias in ('Cloud','Copper')]
            for page in pages:
                wait(page,PAIR)
            rows.append(trial(pages[index],pages[1-index],slot,out,baseline,receipt['worlds'][WORLD]))
            for page in pages:
                page.context.close()
            assert not errors
    return dict(rows=rows,baseline=baseline,delayMs=DELAY)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--baseline',action='store_true',help='Require the old double draw on the reference package')
    args = parser.parse_args()
    game = args.game.resolve()
    out = args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output directory')
    receipt = json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        h,name = line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==h
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            report = exercise(browser,f'http://127.0.0.1:{server.port}',out,receipt,args.baseline)
            report.update(world=WORLD,chrome=browser.version,commit=receipt['commit'],archiveSha256=receipt['sha256'])
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
