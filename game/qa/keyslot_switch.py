"""Check manual weapon swaps, including returning before either confirmation arrives."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from frontline_load_check import register
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import center, digest, focus, join, setup
from verify_web_package import environment, local_game, require

DELAY=425

# Gate only incoming state delivery, beginning with a real pistol swap.
# Keep the original payloads and order. No outgoing commands are edited.
WATCH="""()=>{
  const q=window.track={pending:[],sent:[],cues:[],expect:false,ms:0};
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-reload-complete','long-empty'].includes(d.cue))q.cues.push([d.cue,d.slot,d.pulseSequence]);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!e.isTrusted)return;
        const s=JSON.parse(e.data);
        if(s.type!=='state'||s.phase!=='playing')return;
        q.raw=s.players.find(p=>p.id===audit.id);
        if(!q.raw)return;
        if(q.expect&&q.raw.activeSlot===23&&!q.at){
          q.at=performance.now();
          setTimeout(()=>{
            q.expect=false;
            q.ms=performance.now()-q.at;q.count=q.pending.length;
            for(const saved of q.pending.splice(0))this.dispatchEvent(new MessageEvent('message',{data:saved}));
          },q.delay);
        }
        if(q.expect&&q.at){
          q.pending.push(e.data);
          e.stopImmediatePropagation();
        }
      });
    }
    send(data){
      const c=JSON.parse(data);
      if(['pulse','reload'].includes(c.type))
        q.sent.push({type:c.type,slot:q.raw.activeSlot,equip:q.raw.equipSequence??null,
          seenSlot:c.seenSlot,seenSpawn:c.seenSpawn,seenEquip:c.seenEquip??null,
          visible:document.querySelector('.loadout-current span').textContent,
          delayed:q.expect&&!!q.at,ms:q.at?Math.round(performance.now()-q.at):0});
      super.send(data);
    }
  };
}"""

STATUS="""()=>{
  const p=track.raw,m=p.longAmmo;
  return {team:p.team,slot:p.activeSlot,equip:p.equipSequence??null,spawn:p.spawnSequence,
    ammo:[m.loaded,m.reserve,p.pulseSequence],started:m.reloadStartedSequence,
    completed:m.reloadCompletedSequence,reloading:m.reloading,
    weapon:document.querySelector('.loadout-current span').textContent,
    reload:document.getElementById('reload-device').textContent,
    hint:document.getElementById('pulse-status').textContent};
}"""


def prepare(page,url):
    page.add_init_script('('+WATCH+')()')
    register(page,url)


def wait(page,expr,timeout=5500):
    page.wait_for_function('()=>'+expr,polling=9,timeout=timeout)


def exercise(browser,url,out,receipt,reference,side,mode):
    errors=[]
    tabs=setup(browser,url,errors,prepare)
    join(tabs,'casual','DT-'+token_hex(4))
    a,b=tabs[side],tabs[1-side]
    focus(a)
    team=a.evaluate('track.raw.team')
    label=team+'-'+mode
    delay=mode!='live'
    back=mode=='return'
    target=24 if back else 23
    leak=int(reference and back)
    states={}
    images={}

    def state(name,equip,photo=False):
        s=a.evaluate(STATUS)
        states[name]=s
        peer=b.evaluate("""()=>{
          const p=audit.state.players.find(p=>p.id!==audit.id),m=p.longAmmo;
          return [p.activeSlot,p.equipSequence??null,p.spawnSequence,m.loaded,m.reserve,p.pulseSequence,
                  m.reloadStartedSequence,m.reloadCompletedSequence,m.reloading];
        }""")
        assert peer==[s['slot'],s['equip'],s['spawn'],*s['ammo'],s['started'],s['completed'],s['reloading']],(peer,s)
        assert s['equip']==(None if reference else equip),(name,s)
        if photo:
            f=out/(label+'-'+name+'.png')
            a.screenshot(path=f,mask=[a.locator('#room-display')],mask_color='#303e49')
            images[f.name]=digest(f)
        print(label,name,s['slot'],s['equip'],s['ammo'],s['hint'],flush=True)
        return s

    def choose(slot):
        a.keyboard.press(str(slot-17))
        wait(a,f'track.raw.activeSlot==={slot}&&track.raw.weaponReady')
        wait(b,f'audit.state.players.find(p=>p.id!==audit.id).activeSlot==={slot}')

    def shot(n):
        a.keyboard.press('Space')
        wait(a,f'track.raw.pulseSequence==={n}&&track.raw.weaponReady')

    for p in tabs:
        assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
        assert p.evaluate('audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot)')
    spawn=state('start',0)['spawn']
    choose(23)
    shot(1)
    assert state('pistol',1)['ammo']==[7,16,1]
    choose(24)
    choose(24)  # same selection must not advance the equip counter
    shot(2)
    assert state('automatic',2,True)['ammo']==[17,36,2]

    # Hold the original trigger through the switch. The old automatic
    # repeat must stop before a new weapon can accept it.
    if delay:
        a.evaluate('d=>{track.expect=true;track.delay=d}',DELAY)
    a.keyboard.down('Space')
    a.keyboard.press('6')
    wait(a,'track.raw.activeSlot===23')
    if back:
        a.keyboard.press('7')
        wait(a,'track.raw.activeSlot===24')
    if delay:
        wait(a,'performance.now()-track.at>=219')
    else:
        a.wait_for_timeout(480)
    assert a.evaluate('track.raw.pulseSequence')==3
    a.keyboard.up('Space')
    if delay:
        a.keyboard.press('Space')
        a.keyboard.press('r')
        wait(a,'track.ms>0')
        print(label,'during switch',a.evaluate('track.sent.filter(c=>c.delayed)'),flush=True)
    a.wait_for_timeout(195)
    swapped=state('swapped',4 if back else 3,True)
    assert swapped['slot']==target and swapped['spawn']==spawn
    assert swapped['ammo']==([16-leak,36,3+leak] if back else [7,16,3])
    assert swapped['started']==leak and swapped['reloading']==bool(leak)
    wait(a,'track.raw.weaponReady&&!track.raw.longAmmo.reloading')
    wait(b,'!audit.state.players.find(p=>p.id!==audit.id).longAmmo.reloading')

    # A real fresh press and reload must still work on the confirmed weapon.
    shot(4+leak)
    a.keyboard.press('r')
    wait(a,'track.raw.longAmmo.reloading')
    wait(a,f'track.raw.longAmmo.reloadCompletedSequence==={1+leak}')
    a.wait_for_timeout(180)
    fresh=state('fresh',4 if back else 3,True)
    assert fresh['ammo']==([18,33-leak,4+leak] if back else [8,14,4])
    trace=a.evaluate('''()=>({sent:track.sent,cues:track.cues,delayMs:Math.round(track.ms),
        packets:track.count??0})''')
    assert trace['cues']==b.evaluate('track.cues')
    assert sum(c[0]=='pulse' for c in trace['cues'])==4+leak
    assert sum(c[0]=='long-reload-complete' for c in trace['cues'])==1+leak
    transit=[c for c in trace['sent'] if c['delayed']]
    assert [c['type'] for c in transit]==(['pulse','reload'] if delay else [])
    assert all(c['visible']=='MP5-SD' and c['seenSlot']==24 and c['slot']==target for c in transit)
    assert all(c['seenSpawn']==spawn for c in trace['sent'])
    if not reference:
        assert all(c['seenEquip']==(2 if c['delayed'] else c['equip']) for c in trace['sent'])
    if back:
        # Score a real defeat. A new life returns to the default with a
        # new spawn counter and an independent weapon counter.
        center(a)
        center(b)
        focus(b)
        b.keyboard.down('c')
        wait(b,'track.raw.crouching')
        b.keyboard.down('Space')
        wait(b,f'audit.state.players.find(p=>p.id!==audit.id).spawnSequence==={spawn+1}')
        b.keyboard.up('Space')
        b.keyboard.up('c')
        wait(a,f'track.raw.spawnSequence==={spawn+1}')
        a.wait_for_timeout(210)
        respawn=state('respawn',0)
        assert respawn['slot']==19 and respawn['ammo'][:2]==[12,24]
        assert not respawn['reloading'] and respawn['started']==0
        assert a.evaluate('track.cues')==b.evaluate('track.cues')
    assert a.evaluate(SETTINGS)==b.evaluate(SETTINGS)==DEFAULT and not errors
    for p in tabs:
        p.context.close()
    return dict(label=label,states=states,images=images,trace=trace,sameCues=True,
                wrongShot=swapped['ammo'][2]-3,wrongReload=swapped['started'])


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
  label(24,83,'MP5-SD    →    Desert Eagle    →    MP5-SD',36);
  label(24,124,'The player pressed Fire and Reload before either switch appeared on screen. Both matches used a 425 ms delay.',20);
  for(const {x,y,team,after,ammo,image} of images){
    const img=new Image();
    img.src='data:image/png;base64,'+image;await img.decode();
    label(x,y-14,(after?'After':'Before')+'    /    '+team+'    /    '+ammo,21,team==='Cyan'?cyan:amber);
    g.drawImage(img,48,78,1184,652,x,y,864,476);
  }
  label(24,1246,'After the fix, old inputs left 16 rounds loaded and 36 in reserve. A fresh shot and reload left 18 loaded and 33 in reserve.',20);
  label(24,1287,'Two Chrome clients on loopback. Only the shooter’s incoming updates were delayed. Room codes are masked.',18,'#becfd8');
  return c.toDataURL('image/webp',.95).split(',')[1];
}"""


def compare(browser,baseline,out,report):
    old=json.loads((baseline/'summary.json').read_bytes())
    assert old['reference'] and old['world']==report['world'] and not report['reference']
    images=[]
    for i,team in enumerate(('cyan','amber')):
        for j,(src,data) in enumerate(((baseline,old),(out,report))):
            name=team+'-return'
            row=next(r for r in data['rows'] if r['label']==name)
            assert row['wrongShot']==row['wrongReload']==1-j
            assert row['trace']['delayMs']>=DELAY-1 and row['trace']['packets']>0
            file=src/f'{name}-swapped.png'
            assert digest(file)==row['images'][file.name]
            s=row['states']['swapped']
            images.append(dict(image=b64encode(file.read_bytes()).decode(),after=bool(j),
                               x=24+888*j,y=184+524*i,team=team.capitalize(),ammo=s['reload']))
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
                  for mode in ('return','single','live') for case in [(0,mode),(1,mode)]]
            assert len({row['label'] for row in rows})==6
            data=dict(commit=record['commit'],archiveSha256=record['sha256'],chrome=browser.version,
                      rows=rows,reference=args.reference,world='depot',sound=DEFAULT)
            if args.before:
                compare(browser,args.before.resolve(),out,data)
    for row in rows:
        assert all(digest(out/name)==stamp for name,stamp in row['images'].items())
    raw=json.dumps(data,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|DT-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')
    print('Verified',len(rows),'two-player matches and',sum(len(row['images']) for row in rows),'masked frames')


if __name__=='__main__':
    main()
