"""Reconnect during two simultaneous reloads and immediately switch away and back."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from keyslot_switch import DELAY, STATUS, WATCH, wait
from frontline_load_check import register
from lastseat_browser import DEFAULT, SETTINGS
from quickdraw_rejoin import skip
from roundtrip_series import center, digest, focus, join, setup
from verify_web_package import environment, local_game, require

# Keep proofs in browser memory except for the in-process equality check.
# Save only public gameplay counters. The peer never has delayed receipts.
OBSERVE="""()=>{
  track.summary=p=>{
    const m=p.longAmmo;
    return {team:p.team,slot:p.activeSlot,spawn:p.spawnSequence,equip:p.equipSequence,
      score:audit.state.scores,health:[p.hp,p.armor,p.xp],stance:[p.crouching,p.sprinting],
      ammo:[m.loaded,m.reserve,p.pulseSequence],started:m.reloadStartedSequence,
      completed:m.reloadCompletedSequence,reloading:m.reloading};
  };
  track.returned=false;
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        const s=JSON.parse(e.data);
        if(s.type==='welcome'){
          track.proof=s.returnProof;
          track.returned=s.returned;
        }
        if(s.type!=='state'||s.phase!=='playing')return;
        const p=s.players.find(p=>p.id===audit.id);
        if(!p)return;
        if(s.activeCount===1&&s.heldCount===1)track.held=true;
        if(!track.first&&track.returned&&s.activeCount===2){
          track.first=track.summary(p);
          track.atReturn=performance.now();
        }
      });
    }
    send(data){
      const c=JSON.parse(data);
      if(track.returned&&c.type==='equip')track.firstSwap??=performance.now()-track.atReturn;
      super.send(data);
    }
  };
}"""
SEAT="""()=>[audit.state.roundId,audit.state.matchId,audit.id,track.raw.team,track.proof]"""
PAIR="""audit.state.phase==='playing'&&audit.state.activeCount===2&&audit.state.heldCount===0"""
BOTH="""audit.state.players.length===2&&audit.state.players.every(p=>p.longAmmo.reloading)"""


def prepare(p,url):
    p.add_init_script('('+WATCH+')();('+OBSERVE+')()')
    register(p,url)


def notice(p,returned=False):
    result=p.evaluate("""()=>{
      const badge=document.getElementById('round-start');
      const live=document.getElementById('announcer');
      const label=live.textContent;
      return {badge:badge.checkVisibility(),hidden:badge.hidden,text:badge.textContent,
              polite:live.getAttribute('aria-live')==='polite'&&live.getAttribute('role')==='status',
              announcement:/^(Round started|Reconnected)[.] /.test(label)?label:null};
    }""")
    assert result['badge']==(not returned) and result['hidden']==returned,result
    assert result['polite'] and result['text']=='Round started'
    assert result['announcement']==('Reconnected. ' if returned else 'Round started. ')+'Casual Team PvP.',result
    return result


def exercise(browser,url,out,record,reference,side,delay):
    errors=[]
    tabs=setup(browser,url,errors,prepare)
    join(tabs,'casual','TR-'+token_hex(4))
    a,b=tabs[side],tabs[1-side]
    seats=[p.evaluate(SEAT) for p in tabs]
    team=seats[side][3]
    label=team+('-delayed' if delay else '-live')
    states={}
    images={}
    messages={'initial':[notice(p) for p in tabs]}

    def sample(name,photo=False):
        status=a.evaluate(STATUS)
        first=a.evaluate('track.summary(track.raw)')
        other=b.evaluate('track.summary(track.raw)')
        assert first==b.evaluate('track.summary(audit.state.players.find(p=>p.id!==audit.id))')
        assert other==a.evaluate('track.summary(audit.state.players.find(p=>p.id!==audit.id))')
        states[name]=dict(actor=first,peer=other,hud=status)
        print(label,name,first['ammo'],first['equip'],first['health'],other['ammo'],status['hint'],flush=True)
        if photo:
            f=out/(label+'-'+name+'.png')
            a.screenshot(path=f,mask=[a.locator('#room-display')],mask_color='#303e49')
            images[f.name]=digest(f)
        return first,other

    def fire(p,seq):
        p.keyboard.press('Space')
        wait(p,f'track.raw.pulseSequence==={seq}&&track.raw.weaponReady')

    # Make persistence observable: score a point, take actual damage,
    # and spend different magazines on the two players.
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision')==record['worlds']['depot']
        assert p.evaluate('audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot)')
    center(a)
    center(b)
    focus(a)
    a.keyboard.down('c')
    wait(a,'track.raw.crouching')
    for n in (1,2,3):
        fire(a,n)
    a.keyboard.up('c')
    wait(a,'audit.state.scores[track.raw.team]===1')
    center(b)
    focus(b)
    b.keyboard.down('c')
    wait(b,'track.raw.crouching')
    for n in (1,2):
        fire(b,n)
    b.keyboard.up('c')
    focus(a)
    a.keyboard.press('7')
    wait(a,'track.raw.activeSlot===24&&track.raw.weaponReady')
    fire(a,4)
    focus(b)
    b.keyboard.press('r')
    focus(a)
    a.keyboard.down('c')
    a.keyboard.press('r')
    wait(a,BOTH+'&&track.raw.crouching')
    wait(b,BOTH)
    a.wait_for_timeout(100)
    anchor,opponent=sample('overlap',True)
    assert anchor['reloading'] and opponent['reloading']
    assert anchor['ammo']==[17,36,4] and opponent['ammo']==[10,24,2]
    assert anchor['health'][0]<100 and anchor['health'][2]==1
    assert anchor['score'][team]==1
    cues=b.evaluate('track.cues.length')

    # Do not release C before the browser disappears. The held player
    # returns standing, with no pending shot, movement, or reload.
    a.reload(wait_until='domcontentloaded')
    skip(a)
    wait(b,'track.held')
    if delay:
        a.evaluate('ms=>{track.expect=true;track.delay=ms}',delay)
    a.locator('#reconnect-game').click()
    wait(a,'track.first&&'+PAIR)
    focus(a)
    messages['returned']=notice(a,not reference)
    a.keyboard.press('6')
    wait(a,'track.raw.activeSlot===23')
    a.keyboard.press('7')
    wait(a,'track.raw.activeSlot===24&&track.raw.equipSequence===3')
    if delay:
        a.keyboard.press('Space')
        a.keyboard.press('r')
        wait(a,'track.ms>0')
    wait(a,"document.querySelector('.loadout-current span').textContent==='MP5-SD'")
    a.keyboard.up('c')
    wait(b,'track.raw.longAmmo.reloadCompletedSequence===1')
    a.wait_for_timeout(290)
    first=a.evaluate('track.first')
    print(label,'first',first,'cues',a.evaluate('track.cues'),flush=True)
    user=a.evaluate(SEAT)
    assert user[:-1]==seats[side][:-1] and user[-1]!=seats[side][-1] and a.evaluate('track.returned')
    assert b.evaluate(SEAT)==seats[1-side] and a.evaluate('audit.state.mapRevision')==record['worlds']['depot']
    returned,steady=sample('returned',True)
    assert first==dict(anchor,reloading=False,stance=[False,False]),(first,anchor)
    assert returned==dict(first,equip=3)
    assert steady==dict(opponent,reloading=False,completed=1,ammo=[12,22,2]),(steady,opponent)
    assert b.evaluate('i=>track.cues.slice(i)',cues)==[['long-reload-complete',19,2]]
    before=a.evaluate('track.cues')
    assert before in ([],[['long-reload-complete',19,2]])
    if delay:
        old=a.evaluate('track.sent.filter(c=>c.delayed)')
        assert [c['type'] for c in old]==['pulse','reload']
        assert all(c['seenEquip']==1 and c['equip']==3 and c['seenSlot']==c['slot']==24 for c in old)
    else:
        assert not a.evaluate('track.sent')
    a.keyboard.down('c')
    wait(a,'track.raw.crouching')
    wait(b,'audit.state.players.find(p=>p.id!==audit.id).crouching')
    fire(a,5)
    a.keyboard.press('r')
    wait(a,'track.raw.longAmmo.reloading')
    a.wait_for_timeout(325)
    pending,_=sample('fresh',True)
    assert pending['ammo']==[16,36,5] and pending['started']==2
    wait(a,'track.raw.longAmmo.reloadCompletedSequence===1')
    a.keyboard.up('c')
    wait(a,'!track.raw.crouching')
    a.wait_for_timeout(210)
    final,peer=sample('ready',True)
    assert final==dict(returned,ammo=[18,34,5],started=2,completed=1)
    assert peer['ammo']==steady['ammo'] and peer['score']==steady['score']
    expected=[['pulse',24,5],['long-reload-complete',24,5]]
    assert a.evaluate('track.cues')==before+expected
    assert b.evaluate('i=>track.cues.slice(i)',cues+1)==expected
    trace=a.evaluate('''()=>({sent:track.sent,cues:track.cues,delayMs:Math.round(track.ms),
      packets:track.count??0,firstSwapMs:Math.round(track.firstSwap)})''')
    assert a.evaluate(SETTINGS)==b.evaluate(SETTINGS)==DEFAULT and not errors
    for p in tabs:
        p.context.close()
    return dict(label=label,states=states,images=images,first=first,trace=trace,messages=messages,
                sameSeat=True,proofChanged=True,sameRound=True,peerReloaded=True)


SHEET="""async ({old,current,images})=>{
  const c=document.createElement('canvas'),g=c.getContext('2d');
  c.width=1800;c.height=1328;
  g.fillStyle='#0c1820';g.fillRect(0,0,c.width,c.height);
  const label=(x,y,value,size,tint='#f5f5eb')=>{
    g.font='600 '+size+'px "Segoe UI",Arial,sans-serif';
    g.fillStyle=tint;g.fillText(value,x,y);
  };
  const cyan='#9fdde8',amber='#ffcb8f';
  label(24,33,'ARDA    /    SWITCHYARD   1v1     •     '+old+'    →    '+current,18,cyan);
  label(24,83,'Rejoining a live round during two reloads',36);
  label(24,124,'Both players started reloading. One refreshed the page, returned to the same seat and switched to the Desert Eagle and back.',20);
  for(const {x,y,team,after,notice,image} of images){
    const img=new Image();
    img.src='data:image/png;base64,'+image;await img.decode();
    label(x,y-14,(after?'After':'Before')+'    /    '+team+'    /    '+notice,21,team==='Cyan'?cyan:amber);
    g.drawImage(img,48,78,1184,652,x,y,864,476);
  }
  label(24,1246,'The 1–0 lead, 50 HP and 1 XP stayed intact. The MP5-SD kept 17 rounds and 36 in reserve. The opponent completed one M4A4 reload.',20);
  label(24,1287,'Chrome on loopback with 425 ms of requested delay during the switch. Column labels quote the live status announcement. Room codes are masked.',18,'#becfd8');
  return c.toDataURL('image/webp',.95).split(',')[1];
}"""


def compare(browser,baseline,out,report):
    old=json.loads((baseline/'summary.json').read_bytes())
    assert old['reference'] and old['world']==report['world'] and not report['reference']
    images=[]
    for i,team in enumerate(('cyan','amber')):
        for j,(src,data) in enumerate(((baseline,old),(out,report))):
            name=team+'-delayed'
            row=next(r for r in data['rows'] if r['label']==name)
            assert row['messages']['returned']['badge']==bool(1-j)
            assert row['trace']['delayMs']>=DELAY-1 and row['trace']['packets']>0
            file=src/f'{name}-returned.png'
            assert digest(file)==row['images'][file.name]
            notice=row['messages']['returned']['announcement']
            images.append(dict(image=b64encode(file.read_bytes()).decode(),after=bool(j),
                               x=24+888*j,y=184+524*i,team=team.capitalize(),notice=notice))
    page=browser.new_page()
    body=page.evaluate(SHEET,dict(old=old['commit'][:12],current=report['commit'][:12],images=images))
    page.close()
    file=out/'comparison.webp'
    file.write_bytes(b64decode(body))
    report.update(beforeCommit=old['commit'],comparison=digest(file))


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--before',type=Path)
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
    require(not args.before or (not args.reference and args.before.resolve()!=out),'Keep baseline separate')
    record=json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==record['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==record['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        expected,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==expected
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            rows=[exercise(browser,f'http://127.0.0.1:{server.port}',out,record,args.reference,*case)
                  for case in [(0,DELAY),(1,DELAY),(0,0),(1,0)]]
            assert len({row['label'] for row in rows})==4
            data=dict(commit=record['commit'],archiveSha256=record['sha256'],chrome=browser.version,
                      rows=rows,reference=args.reference,world='depot',sound=DEFAULT)
            if args.before:
                compare(browser,args.before.resolve(),out,data)
    for row in rows:
        assert all(digest(out/name)==stamp for name,stamp in row['images'].items())
    raw=json.dumps(data,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|TR-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')
    print('Verified',len(rows),'two-player matches and',sum(len(row['images']) for row in rows),'masked frames')


if __name__=='__main__':
    main()
