"""Check Gun Game promotions with real Chrome clients and ordered delayed delivery."""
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

# Start the delay at the first real promotion on the shooter. Original
# server payloads are delivered in order, without editing game state or
# substituting browser actions. The opponent's feed is always live.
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
        if(q.expect&&q.raw.activeSlot===18&&!q.at){
          q.at=performance.now();
          setTimeout(()=>{
            q.expect=false;
            q.ms=performance.now()-q.at;q.packets=q.pending.length;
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
        q.sent.push({type:c.type,authoritative:q.raw.activeSlot,visible:document.getElementById('gun-stage').textContent,
          seenSlot:c.seenSlot??null,seenSpawn:c.seenSpawn??null,ageMs:q.at?Math.round(performance.now()-q.at):0});
      super.send(data);
    }
  };
}"""

STATUS="""()=>{
  const p=track.raw,a=p.longAmmo;
  return {team:p.team,slot:p.activeSlot,ammo:[a.loaded,a.reserve,p.pulseSequence],
    reloading:a.reloading,started:a.reloadStartedSequence,completed:a.reloadCompletedSequence,
    spawn:p.spawnSequence,stage:document.getElementById('gun-stage').textContent,
    weapon:document.querySelector('.loadout-current span').textContent,
    hint:document.getElementById('pulse-status').textContent,
    reload:document.getElementById('reload-device').textContent};
}"""


def prepare(p,url):
    p.add_init_script('('+WATCH+')()')
    register(p,url)


def exercise(browser,url,out,record,reference,side,delay):
    errors=[]
    tabs=setup(browser,url,errors,prepare)
    join(tabs,'gun-game','HL-'+token_hex(4))
    a,b=tabs[side],tabs[1-side]
    label=('amber' if side else 'cyan')+('-delayed' if delay else '-live')
    states={}
    images={}

    def wait(p,expr,timeout=7000):
        p.wait_for_function('()=>'+expr,timeout=timeout,polling=9)

    def sample(name,photo=False):
        s=a.evaluate(STATUS)
        states[name]=s
        other=b.evaluate("""()=>{
          const p=audit.state.players.find(p=>p.id!==audit.id);
          return [p.activeSlot,p.longAmmo.loaded,p.longAmmo.reserve,p.pulseSequence];
        }""")
        assert other==[s['slot'],*s['ammo']],(s,other)
        print(label,name,s['slot'],s['ammo'],s['stage'],s['hint'],flush=True)
        if photo:
            f=out/(label+'-'+name+'.png')
            a.screenshot(path=f,mask=[a.locator('#room-display')],mask_color='#303e49')
            images[f.name]=digest(f)
        return s

    for p in tabs:
        assert p.evaluate('audit.state.mapRevision')==record['worlds']['depot']
        assert p.evaluate('audit.state.gunGame.slots')==[19,18,33]
        assert p.evaluate('audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot)')
    center(a)
    center(b)
    focus(a)
    a.keyboard.down('c')
    wait(a,'audit.me.crouching')
    start=sample('start',True)
    victim=b.evaluate('track.raw.spawnSequence')
    assert start['ammo']==[12,24,0] and start['stage']=='1/3'
    if delay:
        a.evaluate('d=>{track.expect=true;track.delay=d}',delay)
    a.keyboard.down('Space')
    wait(a,'track.raw.activeSlot===18')
    if delay:
        # The old rifle still appears on screen after server promotion.
        # Wait past the pistol cadence, but inside the stale-input limit.
        wait(a,'performance.now()-track.at>=327')
        a.keyboard.up('Space')
        a.keyboard.press('Space')
        a.keyboard.press('r')
        wait(a,'track.ms>0')
        print(label,'transit',a.evaluate('track.sent.slice(3)'),flush=True)
    else:
        a.wait_for_timeout(540)
        a.keyboard.up('Space')
    wait(a,"document.getElementById('gun-stage').textContent==='2/3'")
    a.wait_for_timeout(192)
    promoted=sample('promoted',True)
    bstate=b.evaluate(STATUS)
    assert bstate['spawn']==victim+1 and bstate['ammo']==[12,24,0] and not bstate['reloading']
    assert promoted['spawn']==start['spawn']
    leak=bool(reference and delay)
    assert promoted['ammo']==([9,20,4] if leak else [10,20,3])
    assert promoted['reloading']==leak and promoted['started']==int(leak)
    wait(a,'track.raw.weaponReady&&!track.raw.longAmmo.reloading')
    a.wait_for_timeout(150)
    ready=sample('ready')
    assert ready['ammo']==([10,19,4] if leak else [10,20,3])
    a.keyboard.up('c')
    center(b)
    focus(a)
    a.keyboard.down('c')
    wait(a,'track.raw.crouching')
    for i in range(4):
        a.keyboard.press('Space')
        wait(a,f'track.raw.pulseSequence==={ready["ammo"][2]+i+1}&&track.raw.weaponReady')
    wait(a,'track.raw.activeSlot===33')
    wait(b,f'track.raw.spawnSequence==={victim+2}')
    a.wait_for_timeout(220)
    rifle=sample('rifle',True)
    assert rifle['ammo']==[12,24,7+int(leak)] and rifle['stage']=='3/3'
    a.keyboard.press('Space')
    wait(a,f'track.raw.pulseSequence==={8+int(leak)}&&track.raw.weaponReady')
    a.keyboard.press('r')
    wait(a,'track.raw.longAmmo.reloading')
    wait(a,'track.raw.longAmmo.reloadCompletedSequence===1')
    a.wait_for_timeout(190)
    fresh=sample('fresh')
    assert fresh['ammo']==[12,23,8+int(leak)]
    a.keyboard.up('c')
    trace=a.evaluate('''()=>({sent:track.sent,cues:track.cues,delayMs:Math.round(track.ms),
        delayedPackets:track.packets??0,scores:audit.state.scores})''')
    assert trace['cues']==b.evaluate('track.cues')
    assert len([c for c in trace['cues'] if c[0]=='pulse'])==8+int(leak)
    assert len([c for c in trace['cues'] if c[0]=='long-reload-complete'])==1+int(leak)
    pending=[c for c in trace['sent'] if c['authoritative']==18 and c['visible']=='1/3']
    assert [c['type'] for c in pending]==(['pulse','reload'] if delay else [])
    if not reference:
        assert all(c['seenSlot']=={'1/3':19,'2/3':18,'3/3':33}[c['visible']] for c in trace['sent'])
    assert a.evaluate(SETTINGS)==b.evaluate(SETTINGS)==DEFAULT and not errors
    for p in tabs:
        p.context.close()
    return dict(label=label,requestedDelayMs=delay,states=states,images=images,trace=trace,
                wrongShot=promoted['ammo'][2]-3,wrongReload=promoted['started'],respawns=2,sameCues=True)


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
  label(24,83,'Gun Game    /    A shot during the switch to stage two',36);
  label(24,124,'The shooter still saw the M4A4 when pressing Fire and Reload. Both clients received the same shot and reload cues.',20);
  for(const {x,y,team,after,ammo,image} of images){
    const img=new Image();
    img.src='data:image/png;base64,'+image;await img.decode();
    label(x,y-14,(after?'After':'Before')+'    /    '+team+'    /    '+ammo,21,team==='Cyan'?cyan:amber);
    g.drawImage(img,52,78,1176,630,x,y,864,463);
  }
  label(24,1246,'The new pistol kept all 10 rounds and 20 in reserve. A fresh press fired it, and both players saw the next promotion to the AK-47.',20);
  label(24,1287,'Chrome on loopback. Ordered server messages were held for a requested 445 ms at promotion. Room codes are masked.',18,'#becfd8');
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
            assert row['wrongShot']==row['wrongReload']==1-j
            assert row['requestedDelayMs']==445 and row['trace']['delayedPackets']>0
            file=src/f'{name}-promoted.png'
            assert digest(file)==row['images'][file.name]
            s=row['states']['promoted']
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
                  for case in [(0,445),(1,445),(0,0),(1,0)]]
            assert len({row['label'] for row in rows})==4
            data=dict(commit=record['commit'],archiveSha256=record['sha256'],chrome=browser.version,
                      rows=rows,reference=args.reference,world='depot',sound=DEFAULT)
            if args.before:
                compare(browser,args.before.resolve(),out,data)
    for row in rows:
        assert all(digest(out/name)==stamp for name,stamp in row['images'].items())
    raw=json.dumps(data,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|HL-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')
    print('Verified',len(rows),'two-player matches and',sum(len(row['images']) for row in rows),'masked frames')


if __name__=='__main__':
    main()
