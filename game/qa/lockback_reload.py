"""Exercise live automatic holds and manual reloads with real Chrome touch input."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from deckview_rotate import PAIR, SEAT, WORLD, digest, join, rotate, wait
from eyepiece_touch import PORTRAIT, LANDSCAPE
from lastseat_browser import DEFAULT, SETTINGS
from sidestep_motion import Fingers, point
from verify_web_package import environment, local_game, require

# Observe only the two command types and public magazine counters. The
# original socket sends each packet immediately, with no mutation or delay.
WATCH="""()=>{
  qa.actions=[];qa.edges=[];qa.audio=[];
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(...args){
    const {type}=JSON.parse(args[0]);
    const p=qa.me,a=p?.longAmmo;
    if(a&&['pulse','reload'].includes(type))
      qa.actions.push([type,a.loaded,a.reserve,a.reloading,p.pulseSequence]);
    return send.apply(this,args);
  };
  for(const t of ['pointerdown','pointerup','pointercancel'])addEventListener(t,e=>{
    const key=e.target.closest('#use-device,#reload-device')?.id;
    if(!key)return;
    if(!e.isTrusted||e.pointerType!=='touch')throw Error('expected native touch');
    qa.edges.push([t,key,e.isPrimary,qa.pressed.size]);
  },true);
  addEventListener('prism:audio-cue',e=>{
    const {cue}=e.detail;
    if(['pulse','long-empty','long-reload-complete'].includes(cue))qa.audio.push(cue);
  });
}"""

STATUS="""()=>{
  const q=id=>document.getElementById(id);
  const blocked=[],outside=[],boxes={};
  for(const key of ['use-device','reload-device','pulse-status']){
    const b=q(key),r=b.getBoundingClientRect();
    boxes[key]=[r.x,r.y,r.width,r.height].map(Math.round);
    if(r.left<-.5||r.top<-.5||r.right>innerWidth+.5||r.bottom>innerHeight+.5||
       r.width===0||r.height===0)outside.push(key);
    if(b.tagName==='BUTTON'&&!b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)))
      blocked.push(key);
  }
  const a=qa.me.longAmmo,b=q('reload-device'),f=q('use-device');
  const bar=getComputedStyle(b,'::after');
  const tag=document.querySelector('.player-tag').getBoundingClientRect();
  const hint=q('pulse-status').getBoundingClientRect();
  if(Math.min(tag.bottom,hint.bottom)>Math.max(tag.top,hint.top)&&
     Math.min(tag.right,hint.right)>Math.max(tag.left,hint.left))blocked.push('tag overlaps status');
  if(b.scrollHeight>b.clientHeight+1||b.scrollWidth>b.clientWidth+1)blocked.push('reload overflow');
  return {team:qa.me.team,slot:qa.me.activeSlot,ammo:qa.ammo(qa.me),
    remaining:a.reloadRemainingMs,empty:a.emptySequence,reloading:a.reloading,
    started:a.reloadStartedSequence,completed:a.reloadCompletedSequence,
    touch:qa.pressed.size,viewport:[innerWidth,innerHeight],boxes,blocked,outside,
    hint:q('pulse-status').textContent,fire:f.textContent,reload:b.textContent,
    progress:b.style.getPropertyValue('--reload-progress'),markEmpty:b.hasAttribute('data-empty'),
    barWidth:parseFloat(bar.width)||0,barHeight:parseFloat(bar.height)||0,buttonWidth:b.clientWidth,
    reloadDisabled:b.getAttribute('aria-disabled'),fireDisabled:f.getAttribute('aria-disabled'),
    fireLabel:f.getAttribute('aria-label'),reloadLabel:b.getAttribute('aria-label')};
}"""


def exercise(browser,url,out,record,reference,side,slot,size):
    errors=[]
    code='LB-'+token_hex(4)
    pages=[join(browser,url,code,alias,errors,size) for alias in ('Cloud','Copper')]
    actor,peer=pages[side],pages[1-side]
    actor.bring_to_front()
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
        p.evaluate(WATCH)
    seats=[p.evaluate(SEAT) for p in pages]
    label=f'{seats[side][3]}-{slot}'
    hand=Fingers(actor)
    hand.tap('loadout-toggle')
    expect(actor.locator('#loadout-options')).to_be_visible()
    actor.locator(f'#loadout-options [data-slot="{slot}"]').tap()
    wait(actor,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady')
    wait(peer,f'qa.peer.activeSlot==={slot}')
    profile=actor.evaluate('qa.me.longAmmo')
    n=profile['capacity']
    assert profile['automatic'] and n=={22:14,29:15}[slot]
    assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==[n,2*n,0]
    states={}
    photos={}

    def sample(name,photo=True):
        s=actor.evaluate(STATUS)
        states[name]=s
        print(label,name,s['ammo'],s['hint'],s['touch'],s['remaining'],flush=True)
        assert not s['outside'] and not s['blocked'],s
        assert s['markEmpty']==(not reference and not s['ammo'][0] and not s['reloading'])
        if not reference and s['reloading']:
            assert s['progress'].endswith('%')
            target=100*(1-s['remaining']/profile['reloadDurationMs'])
            assert abs(float(s['progress'][:-1])-target)<.11,(s['progress'],target)
            assert s['barHeight']>0 and abs(s['barWidth']-s['buttonWidth']*target/100)<1
        else:
            assert not s['progress'] and not s['barWidth']
        if photo:
            f=out/(label+'-'+name+'.png')
            actor.screenshot(path=f,mask=[actor.locator('#room-display')],mask_color='#303e49')
            photos[f.name]=digest(f)
        return s

    def held(magazine):
        x,y,_=point(actor,'use-device')
        hand.event('Start',1,x,y)
        expected=[0,n*(3-magazine),n*magazine]
        wait(actor,'qa.me.longAmmo.loaded===0',10000)
        wait(peer,'qa.peer.longAmmo.loaded===0')
        actor.wait_for_timeout(430)
        assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==expected
        s=sample(['empty','second','depleted'][magazine-1],magazine!=2)
        assert not s['reloading'] and s['touch']==1 and s['started']==magazine-1
        assert s['reloadDisabled']==('true' if magazine==3 else 'false')
        assert s['hint']==('Empty' if magazine==3 else 'Tap reload')

    def completed(magazine):
        wait(actor,f'qa.me.longAmmo.reloadCompletedSequence==={magazine}')
        wait(peer,f'qa.peer.longAmmo.reloadCompletedSequence==={magazine}')
        actor.wait_for_timeout(525)
        expected=[n,n*(2-magazine),n*magazine]
        assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==expected
        s=sample('loaded'+str(magazine),magazine==1)
        assert s['completed']==s['started']==magazine and not s['reloading'] and s['reloadDisabled']=='true'
        return s

    held(1)
    hand.tap('reload-device')
    wait(actor,'qa.me.longAmmo.reloading')
    wait(peer,'qa.peer.longAmmo.reloading')
    hand.tap('reload-device')
    hand.tap('use-device')
    assert sample('early',False)['touch']==1
    wait(actor,'qa.me.longAmmo.reloadRemainingMs<=qa.me.longAmmo.reloadDurationMs*.65')
    manual=sample('manual')
    assert manual['touch']==1 and manual['reloading'] and manual['reloadDisabled']=='true'
    assert manual['hint']=='Reloading'
    assert 0<manual['remaining']<states['early']['remaining']
    if not reference:
        assert float(manual['progress'][:-1])>float(states['early']['progress'][:-1])
    if side:
        rotate(actor,size[::-1])
        assert actor.evaluate('qa.rotation.length')>=1
    loaded=completed(1)
    assert loaded['touch']==1 and loaded['viewport']==list(size[::-1] if side else size)
    hand.event('End' if side else 'Cancel')
    hand.tap('reload-device')
    assert actor.evaluate('qa.pressed.size===0')
    held(2)
    hand.event('End')
    hand.tap('use-device')
    wait(actor,'qa.me.longAmmo.reloading',1500)
    wait(peer,'qa.peer.longAmmo.reloading')
    for i in range(3):
        hand.tap('use-device')
        hand.tap('reload-device')
    assert sample('repeated',False)['reloading']
    print(label,'requests when reloading',actor.evaluate('qa.actions.filter(a=>a[3])'),flush=True)
    completed(2)
    held(3)
    hand.event('End')
    for i in range(3):
        hand.tap('reload-device')
        hand.tap('use-device')
        actor.wait_for_timeout(profile['cadenceMs']+60)
    final=sample('dry',False)
    assert final['ammo']==peer.evaluate('qa.ammo(qa.peer)')==[0,0,3*n]
    assert final['started']==final['completed']==2 and not final['touch']
    actions=actor.evaluate('qa.actions')
    edges=actor.evaluate('qa.edges')
    pulses=[a for a in actions if a[0]=='pulse' and a[1]>0 and not a[3]]
    reloads=[a for a in actions if a[0]=='reload']
    loading=[a for a in actions if a[3]]
    dry=[a for a in actions if not a[1] and not a[2] and not a[3]]
    empty=[a for a in actions if a[0]=='pulse' and not a[1] and a[2] and not a[3]]
    print(label,'live pulses',len(pulses),'reloads',len(reloads),'loading',len(loading),'dry',len(dry),flush=True)
    cues=[p.evaluate('qa.audio') for p in pages]
    shots=['pulse']*n
    expected=shots+['long-reload-complete']+shots+['long-empty','long-reload-complete']+shots+['long-empty']*3
    assert cues[0]==cues[1]==expected and final['empty']==4
    assert pulses==[['pulse',n-i,(2-k)*n,False,k*n+i] for k in range(3) for i in range(n)]
    assert reloads==[['reload',0,2*n,False,n]]
    assert empty==[['pulse',0,n,False,2*n]]
    assert dry==[['pulse',0,0,False,3*n]]*3
    assert loading==[['pulse',0,n,True,2*n]]*(3 if reference else 0)
    assert edges.count(['pointerup','reload-device',False,1])==2
    if not side:
        assert ['pointercancel','use-device',True,0] in edges
    assert actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT
    assert [p.evaluate(SEAT) for p in pages]==seats
    assert all(p.evaluate('qa.welcomes===1') for p in pages) and not errors
    for p in pages:
        p.context.close()
    return dict(label=label,slot=slot,capacity=n,states=states,images=photos,actions=actions,edges=edges,
                shots=len(pulses),whileReloading=len(loading),dry=len(dry),cues=cues[0],samePeerCues=True)


SHEET="""async ({old,current,images,counts})=>{
  const c=document.createElement('canvas'),g=c.getContext('2d');
  c.width=1790;c.height=1146;
  g.fillStyle='#0c1820';g.fillRect(0,0,c.width,c.height);
  const label=(x,y,value,size,tint='#f5f5eb')=>{
    g.font='600 '+size+'px "Segoe UI",Arial,sans-serif';
    g.fillStyle=tint;g.fillText(value,x,y);
  };
  const cyan='#9fdde8',amber='#ffcb8f';
  label(24,33,'ARDA    /    HARBOR   1v1     •     '+old+'    →    '+current,18,cyan);
  label(24,79,'Reloading while holding Fire',38);
  for(const [i,heading] of ['Before    /    Reloading','After    /    Empty','After    /    Reload progress'].entries()){
    label(24+341*i,122,heading,20,cyan);
    label(24+587*i,751,heading,20,amber);
  }
  label(1085,192,'Fire requests sent during reload',28);
  label(1085,245,'Weapon',18,cyan);
  label(1330,245,'Before',18,cyan);label(1537,245,'After',18,cyan);
  for(const [i,name] of ['AUG','FAMAS'].entries()){
    const y=285+i*44;
    label(1085,y,name,21);
    label(1330,y,counts[i][0]+' of 3 taps',21);
    label(1537,y,counts[i][1]+' of 3 taps',21);
  }
  label(1085,409,'Six magazines across two live matches',27);
  label(1085,455,'A second finger started the reload. Holding Fire through',20);
  label(1085,487,'the reload kept the next magazine full until a fresh press.',20);
  label(1085,550,'Both clients recorded the same shots and reloads.',20);
  label(1085,592,'AUG       42 shots    /    2 completed reloads',20,cyan);
  label(1085,628,'FAMAS   45 shots    /    2 completed reloads',20,amber);
  for(const {x,y,image} of images){
    const img=new Image();
    img.src='data:image/png;base64,'+image;await img.decode();
    g.drawImage(img,x,y);
  }
  label(24,1124,'Chrome touch emulation. Room codes are masked. The top row shows Cyan in portrait and the bottom row shows Amber in landscape.',18,'#becfd8');
  return c.toDataURL('image/webp',.95).split(',')[1];
}"""


def compare(browser,baseline,out,report):
    old=json.loads((baseline/'summary.json').read_bytes())
    assert old['reference'] and old['world']==report['world'] and not report['reference']
    images=[]
    counts=[]
    for i,name in enumerate(('cyan-22','amber-29')):
        before=next(r for r in old['rows'] if r['label']==name)
        after=next(r for r in report['rows'] if r['label']==name)
        assert before['cues']==after['cues']
        counts.append([before['whileReloading'],after['whileReloading']])
        for j,mode in enumerate(('manual','empty','manual')):
            src,row=(out,after) if j else (baseline,before)
            file=src/f'{name}-{mode}.png'
            assert digest(file)==row['images'][file.name]
            images.append(dict(image=b64encode(file.read_bytes()).decode(),
                               x=24+(587 if i else 341)*j,y=766 if i else 137))
    page=browser.new_page()
    body=page.evaluate(SHEET,dict(old=old['commit'][:12],current=report['commit'][:12],
                                  images=images,counts=counts))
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
                  for case in [(0,22,PORTRAIT),(1,29,LANDSCAPE)]]
            assert len({row['label'] for row in rows})==2
            data=dict(commit=record['commit'],archiveSha256=record['sha256'],chrome=browser.version,
                      rows=rows,reference=args.reference,world=WORLD,sound=DEFAULT)
            if args.before:
                compare(browser,args.before.resolve(),out,data)
    for row in rows:
        assert all(digest(out/name)==stamp for name,stamp in row['images'].items())
    raw=json.dumps(data,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|LB-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')
    print('Verified',len(rows),'two-player matches and',sum(len(row['images']) for row in rows),'masked frames')


if __name__=='__main__':
    main()
