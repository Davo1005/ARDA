"""Exercise held match triggers against a private packaged server and independent input clocks."""
from argparse import ArgumentParser
import json
from pathlib import Path
import secrets

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/trigger/input'

UNIT="""async () => {
  const {HeldTrigger}=await import('/held-trigger.js');
  const receipt=(pulse=0,patch={},ammo={})=>({
    id:'local',spawnSequence:1,activeSlot:19,pulseSequence:pulse,weaponReady:true,
    longAmmo:{automatic:true,loaded:12-pulse,cadenceMs:220,reloading:false,...ammo},
    lastLongUse:pulse?{sourceId:'local',pulseSequence:pulse,slot:19,outcome:'miss'}:null,...patch
  });
  const checks=[];
  const ok=(condition,name)=>{if(!condition)throw Error(name);checks.push(name)};
  const t=new HeldTrigger();
  ok(t.press("space",receipt(),10),"initial press");
  ok(!t.press("mouse",receipt(),25),"second source cannot double fire");
  t.release("mouse");
  ok(!t.repeat(receipt(1),229,true),"cooldown");
  ok(!t.repeat(receipt(1,{weaponReady:false}),230,true),"server still cooling");
  ok(!t.repeat(receipt(0),300,true),"new packet without acceptance");
  ok(!t.repeat(receipt(1,{lastLongUse:null}),301,true),"no receipt");
  for (const [field,value] of Object.entries({sourceId:'peer',slot:18,pulseSequence:2,outcome:'pending'})){
    ok(!t.repeat(receipt(1,{lastLongUse:{...receipt(1).lastLongUse,[field]:value}}),310,true),'invalid '+field);
  }
  ok(t.repeat(receipt(1),8000,true),"late frame one pulse");
  ok(!t.repeat(receipt(2),8001,true),"no backlog");
  ok(!t.repeat(receipt(1),8300,true),"already used");
  ok(!t.repeat(receipt(),8301,true),"older state");
  ok(t.repeat(receipt(2),8302,true),"next acceptance");
  t.release("space");
  ok(!t.repeat(receipt(3),9100,true),"matching release");
  t.press("space",receipt(0,{weaponReady:false}),0);
  ok(!t.repeat(receipt(0,{weaponReady:false}),500,false) && t.repeat(receipt(),510,false) &&
     !t.repeat(receipt(),780,false),"start during cooldown");
  for(const [reason,next] of Object.entries({
    spawn:receipt(1,{spawnSequence:2}),swap:receipt(1,{activeSlot:22}),actor:receipt(1,{id:'other'}),
    reload:receipt(1,{}, {reloading:true}),empty:receipt(1,{}, {loaded:0}),unlocked:receipt(1)
  })){
    t.release();
    t.press("mouse",receipt(),0);
    ok(!t.repeat(next,1000,reason!=='unlocked')&&!t.repeat(receipt(1),2000,true),'cancel '+reason);
  }
  for (const [reason,p] of Object.entries({
    single:receipt(0,{}, {automatic:false}),knife:receipt(0,{activeSlot:35}),
    legacy:receipt(0,{longAmmo:{loaded:2}}),zero:receipt(0,{}, {cadenceMs:0}),
    invalid:receipt(0,{}, {cadenceMs:1.5}),empty:receipt(0,{}, {loaded:0}),
    reloading:receipt(0,{}, {reloading:true})
  })){
    t.release();
    ok(t.press("space",p,0)&&!t.repeat(receipt(1),1000,true),'one tap '+reason);
  }
  const clocks={};
  for(const hz of [30,60,144]){
    t.release();
    t.press('space',receipt(),0);
    let sent=[0];
    for(let i=1;i<=hz*2;i++){
      const ms=1000*i/hz;
      const ack=receipt(sent.length,{weaponReady:ms-sent.at(-1)>=220});
      if(t.repeat(ack,ms,false))sent.push(ms);
    }
    ok(sent.length>=9&&sent.slice(1).every((v,i)=>v-sent[i]>=220),'clock '+hz);
    clocks[hz]=sent.map(v=>+v.toFixed(3));
  }
  return {checks,clocks};
}"""


OBSERVE="""() => {
  window.sent=[];
  window.WebSocket=class extends WebSocket {
    constructor(...args) {
      super(...args);
      this.addEventListener('message',event=>{
        const p=JSON.parse(event.data);
        if(p.type==='welcome')window.seat=p.id;
        if(p.type!=='state'||p.phase!=='playing')return;
        window.me=p.players.find(a=>a.id===window.seat);
        window.other=p.players.find(a=>a.id!==window.seat);
      });
    }
    send(data) {
      const cmd=JSON.parse(data);
      if(cmd.type==='pulse')sent.push({ms:performance.now(),slot:me.activeSlot,sequence:cmd.sequence,
        pulse:me.pulseSequence,ready:me.weaponReady,loaded:me.longAmmo?.loaded});
      return super.send(data);
    }
  };
}"""


def wait(page,condition):
    page.wait_for_function('()=>window.me && window.other && ('+condition+')',timeout=9500)


def room(browser,url,folder):
    from frontline_load_check import register
    from playwright.sync_api import expect
    code="FIRE-"+secrets.token_hex(4)
    pages=[browser.new_page(viewport={'width':1120,'height':750}) for _ in range(2)]
    errors=[]
    for page,alias in zip(pages,('GuestA','GuestB')):
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.add_init_script('('+OBSERVE+')()')
        register(page,url)
        page.goto(url+'/?world=tokyo',wait_until='domcontentloaded')
        pick=page.locator
        if pick('#arda-intro-skip').is_visible():
            pick('#arda-intro-skip').click()
        expect(pick('#world')).to_have_value('tokyo')
        pick('#player-name').fill(alias)
        pick('#room-code').fill(code)
        pick('#team-size').select_option('1')
        pick('#join').click()
        if page==pages[0]:
            expect(pick('#inspect-waiting')).to_be_visible()
    peer,page=pages
    wait(peer,'other.id!==me.id')
    page.bring_to_front()
    wait(page,'me.activeSlot===19&&me.team!==other.team')
    canvas=page.locator('#arena-view')
    pick=page.locator
    keys=page.keyboard
    mouse=page.mouse
    def resume():
        if pick('#resume').is_visible():
            pick('#resume').click()
        canvas.focus()
    def both(condition):
        wait(page,condition)
        wait(peer,condition.replace('me.','other.'))
    def pulse():
        return page.evaluate('me.pulseSequence')
    def quiet(ms=410):
        count=page.evaluate('sent.length')
        page.wait_for_timeout(ms)
        assert page.evaluate('sent.length')==count,'extra pulse after release'
    def ready():
        wait(page,'me.weaponReady&&!me.longAmmo?.reloading')
    def start():
        ready()
        page.evaluate('sent.length=0')
        return pulse()
    evidence={}
    def record(tag,previous,count):
        both('me.pulseSequence==='+str(previous+count))
        rows=page.evaluate('sent')
        assert len(rows)==count,(tag,rows)
        assert [r["pulse"] for r in rows]==list(range(previous,previous+count))
        assert all(a["sequence"]<b["sequence"] for a,b in zip(rows,rows[1:]))
        assert all(r['ready'] for r in rows)
        intervals=[round(b['ms']-a['ms'],1) for a,b in zip(rows,rows[1:])]
        evidence[tag]={'accepted':count,'slot':rows[0]['slot'],'intervalsMs':intervals}
        print(tag,evidence[tag],flush=True)
    def hold(tag,key='Space',duration=560):
        previous=start()
        keys.down(key)
        page.wait_for_timeout(duration)
        keys.up(key)
        quiet()
        record(tag,previous,1)
    def locked():
        canvas.click()
        page.wait_for_function('document.pointerLockElement===document.querySelector("#arena-view")',timeout=3000)
    resume()
    automatic=page.evaluate('me.longAmmo')
    hint=pick('#control-hint').inner_text()
    assert automatic['automatic'] and 'Hold Space' in hint, (automatic,hint)
    sizes={}
    def measure(label):
        for w,h in [(320,568),(360,640),(568,320),(700,460),(1120,750)]:
            page.set_viewport_size(dict(width=w,height=h))
            page.wait_for_timeout(100)
            r=page.evaluate("""() => {
              const b=document.getElementById('reload-device'), h=document.getElementById('control-hint');
              const rect=b.getBoundingClientRect(), hint=h.getBoundingClientRect();
              return {left:Math.round(rect.left),right:Math.round(rect.right),height:Math.round(rect.height),
                hintRight:Math.round(hint.right),overflow:b.scrollWidth-b.clientWidth,
                strip:b.closest('.match-strip').scrollWidth-b.closest('.match-strip').clientWidth};
            }""")
            sizes[label+'-'+str(w)]=r
            if w in (320,1120) and label=='auto':
                pick('.match-strip').screenshot(path=folder/f'hud-{w}.png')
    measure('auto')
    # Turn off the original facing before firing.
    keys.down('ArrowRight')
    page.wait_for_timeout(580)
    keys.up('ArrowRight')
    previous=start()
    keys.down('Space')
    wait(page,'me.pulseSequence>='+str(previous+3))
    keys.up('Space')
    quiet()
    record('space',previous,3)
    previous=start()
    keys.press('Space')
    quiet()
    record('tap',previous,1)
    previous=start()
    locked()
    expect(pick('#control-hint')).to_contain_text('Hold left mouse or Space')
    assert page.evaluate('sent.length')==0
    mouse.down()
    wait(page,'me.pulseSequence>='+str(previous+3))
    mouse.up()
    quiet()
    record('mouse',previous,3)
    previous=start()
    mouse.click(450,300)
    quiet()
    record('click',previous,1)
    previous=start()
    mouse.down()
    page.evaluate('document.exitPointerLock()')
    page.wait_for_function('!document.pointerLockElement')
    quiet()
    mouse.up()
    record('unlock',previous,1)
    resume()

    # A reload started under a held key must not resume fire on completion.
    previous=start()
    keys.down('Space')
    wait(page,'me.pulseSequence==='+str(previous+1))
    keys.press('r')
    both('me.longAmmo.reloading')
    both('!me.longAmmo.reloading && me.longAmmo.loaded===me.longAmmo.capacity')
    quiet()
    keys.up('Space')
    record('reload',previous,1)
    previous=start()
    keys.down('Space')
    keys.press('2')
    both('me.activeSlot===18')
    quiet()
    keys.up('Space')
    record('equip',previous,1)
    semi=page.evaluate('me.longAmmo')
    assert not semi['automatic'] and 'Hold Space' not in pick('#control-hint').inner_text()
    measure('single')
    hold('single')
    keys.press('k')
    both('me.activeSlot===35')
    previous=start()
    keys.down('Space')
    page.wait_for_timeout(760)
    keys.up('Space')
    quiet()
    assert page.evaluate('sent.length===1&&me.expansionStatus==="needsOpponent"')
    both('me.pulseSequence==='+str(previous))
    evidence['knife']={'slot':35,'sent':1,'accepted':0,'intervalsMs':[]}
    keys.press('1')
    both('me.activeSlot===19')
    previous=start()
    keys.down('Space')
    page.evaluate('document.querySelector("#match-help").click()')
    expect(pick('#manual')).to_be_visible()
    pick('#manual-return').click()
    quiet()
    keys.up('Space')
    record('manual',previous,1)
    previous=start()
    keys.down('Space')
    keys.press('Escape')
    expect(pick('#resume')).to_be_visible()
    resume()
    quiet()
    keys.up('Space')
    record('escape',previous,1)
    previous=start()
    keys.down('Space')
    page.evaluate('window.dispatchEvent(new Event("blur"))')
    resume()
    quiet()
    keys.up('Space')
    record('blur',previous,1)
    labels={}
    def label(name):
        wait(page,'me.longAmmo.accuracy==="'+name+'"')
        target=pick('#reload-device')
        expect(target).to_contain_text(name)
        labels[name]=target.inner_text()
        assert 'Auto' in labels[name]
        assert target.evaluate('b=>b.scrollWidth<=b.clientWidth+1&&b.getBoundingClientRect().right<=innerWidth+1')
    label('steady')
    for key,tag in [('Control','braced'),('Shift','sprinting')]:
        previous=start()
        keys.down(key)
        if key=='Shift':
            keys.down('w')
        label(tag)
        keys.down('Space')
        wait(page,'me.pulseSequence>='+str(previous+2))
        keys.up('Space')
        keys.up(key)
        if key=='Shift':
            label('moving')
            keys.up('w')
        quiet()
        record(tag,previous,2)
    keys.press('j')
    label('airborne')
    label('steady')
    previous=start()
    remaining=page.evaluate('me.longAmmo.loaded')
    keys.down('Space')
    both('me.longAmmo.loaded===0&&!me.longAmmo.reloading')
    quiet()
    keys.up('Space')
    record('emptyStop',previous,remaining)
    expect(pick('#pulse-status')).to_contain_text('Empty')
    before=pulse()
    page.evaluate('sent.length=0')
    keys.down('Space')
    both('me.longAmmo.reloading')
    both('!me.longAmmo.reloading&&me.longAmmo.loaded>0')
    quiet()
    keys.up('Space')
    assert page.evaluate('sent.length')==1 and pulse()==before
    remaining=page.evaluate('me.longAmmo.loaded+me.longAmmo.reserve')
    assert remaining==automatic['capacity']+automatic['reserve']-sum(
        v['accepted'] for v in evidence.values() if v['slot']==19)
    assert not errors,errors
    for target in pages:
        target.close()
    return dict(actions=evidence,automatic=automatic,single=semi,labels=labels,
                remaining=remaining,emptyPressReloadsOnly=True,hud=sizes)


def collect(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url+'/health')
        unit=page.evaluate(UNIT)
        print('unit',len(unit['checks']),flush=True)
        page.close()
        live=room(browser,url,folder)
        result=dict(browser=browser.version,unit=unit,room=live)
        (folder/'input.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

def verify(folder):
    report=json.loads((folder/'input.json').read_text(encoding='utf-8'))
    unit=report['unit']
    assert len(set(unit['checks']))==33 and set(unit['clocks'])=={'30','60','144'}
    for shots in unit['clocks'].values():
        assert shots[0]==0 and len(shots)>=9 and all(b-a>=219.999 for a,b in zip(shots,shots[1:]))
    live=report['room']
    auto=live['automatic']
    single=live['single']
    assert auto['automatic'] and not single['automatic']
    assert (auto['cadenceMs'],auto['capacity'])==(220,12)
    assert (single['cadenceMs'],single['capacity'])==(310,10)
    expected=dict(space=3,tap=1,mouse=3,click=1,unlock=1,reload=1,equip=1,single=1,knife=0,
                  manual=1,escape=1,blur=1,braced=2,sprinting=2,emptyStop=4)
    assert live['actions'].keys()==expected.keys()
    for tag,count in expected.items():
        row=live['actions'][tag]
        assert row['slot']=={'single':18,'knife':35}.get(tag,19)
        assert row['accepted']==count and len(row['intervalsMs'])==max(0,count-1)
        assert all(ms>=auto['cadenceMs']-1 for ms in row['intervalsMs'])
    assert live['actions']['knife']['sent']==1 and live['emptyPressReloadsOnly']
    assert live['remaining']==auto['loaded']+auto['reserve']-sum(expected.values())+1
    assert set(live['labels'])=={'steady','braced','moving','sprinting','airborne'}
    assert all(label in text and 'Auto' in text for label,text in live['labels'].items())
    for mode in ('auto','single'):
        for width in (320,360,568,700,1120):
            box=live['hud'][f'{mode}-{width}']
            assert 0<=box['left']<box['right']<=width and box['hintRight']<=width
            assert box['height']>0 and not box['overflow'] and not box['strip']
    for width in (320,1120):
        assert (folder/f'hud-{width}.png').read_bytes()[:8]==bytes.fromhex('89504e470d0a1a0a')
    print('Verified 33 trigger checks, 15 room actions, 5 accuracy labels and 10 HUD fits')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT)
    commands=parser.add_subparsers(dest='mode',required=True)
    commands.add_parser('verify')
    commands.add_parser('collect').add_argument('package',type=Path)
    opt=parser.parse_args()
    if opt.mode=='collect':
        from frontline_load_check import local_build
        with local_build(opt.package) as origin:
            collect(origin,opt.out)
    verify(opt.out)
