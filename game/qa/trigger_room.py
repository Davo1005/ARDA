"""Exercise the authoritative 1v1 firearm state with two independent browser profiles."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import secrets
from statistics import median
from urllib.parse import urlsplit

DEFAULT=Path('.local-check/trigger-room')
ROOT=Path('game/verification/arda-worlds/trigger/room')
# The game receives the real message on the same socket. The delay affects browser
# delivery, including the local HUD. Outgoing messages and the peer are untouched.
WATCH="""([shooter,delay])=>{
    const states=[],sent=[],keys=[],lag=[];
    window.sample={states,sent,keys,lag};
    for(const type of ['keydown','keyup','blur']){
        addEventListener(type,e=>{
            if(e.target.id==='arena-view'||e.code==='Space')
                keys.push([type,e.code??'',Math.round(performance.now())]);
        },true);
    }
    window.WebSocket=class extends WebSocket{
        constructor(...args){
            super(...args);
            const queued=new WeakMap();
            let own;
            this.addEventListener('message',e=>{
                const arrived=performance.now();
                if(delay&&e.isTrusted){
                    e.stopImmediatePropagation();
                    const copy=new MessageEvent('message',{data:e.data,origin:e.origin});
                    queued.set(copy,arrived);
                    setTimeout(()=>this.dispatchEvent(copy),delay);
                    return;
                }
                const frame=JSON.parse(e.data);
                if(frame.type==='welcome')own=frame.id;
                if(frame.type!=='state'||frame.phase!=='playing')return;
                const me=frame.players.find(p=>p.id===own);
                const rival=frame.players.find(p=>p.id!==own);
                if(!me||!rival||me.team===rival.team||me.isBot||rival.isBot)return;
                const got=queued.get(e)??arrived;
                lag.push(Math.round(arrived-got));
                const player=shooter?me:rival;
                const {team,activeSlot,pulseSequence,crouching,sprinting,grounded,weaponReady}=player;
                const {reloadRemainingMs,...mag}=player.longAmmo??{};
                const use=player.lastLongUse;
                const receipt=use?{own:use.sourceId===player.id,slot:use.slot,sequence:use.pulseSequence,outcome:use.outcome}:null;
                const state={team,activeSlot,pulseSequence,crouching,sprinting,grounded,weaponReady,mag,receipt};
                const signature=JSON.stringify(state);
                if(signature!==window.previous){
                    window.previous=signature;
                    states.push({wire:Math.round(got),shown:Math.round(arrived),...state});
                }
                window.current=state;
                window.revision=frame.mapRevision;
            });
        }
        send(raw){
            const {type,slot}=JSON.parse(raw);
            if(['pulse','equip','reload'].includes(type))sent.push([type,slot??null,Math.round(performance.now())]);
            super.send(raw);
        }
    }
}"""


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def write(p,obj):
    p.write_bytes((json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode())


def connect(browser,url,delay,errors):
    from frontline_load_check import register
    from playwright.sync_api import expect
    room='TRIGGER-'+secrets.token_hex(4)
    tabs=[]
    for shooter,alias in ((False,'Copper'),(True,'Willow')):
        tab=browser.new_page(viewport=dict(width=1120,height=750))
        tab.on('pageerror',lambda e:errors.append(str(e)))
        token=json.dumps([shooter,delay if shooter else 0])
        tab.add_init_script('('+WATCH+')('+token+')')
        register(tab,url)
        tab.goto(url+'/?world=tokyo',wait_until='domcontentloaded')
        if tab.locator('#arda-intro-skip').is_visible():
            tab.locator('#arda-intro-skip').click()
        expect(tab.locator('#world')).to_have_value('tokyo')
        tab.locator('#player-name').fill(alias)
        tab.locator('#room-code').fill(room)
        tab.locator('#team-size').select_option('1')
        tab.locator('#join').click()
        if not shooter:
            expect(tab.locator('#inspect-waiting')).to_be_visible()
        tabs.append(tab)
    return tabs[::-1]


def run(browser,url,folder,before=False,delay=0):
    from playwright.sync_api import expect
    errors=[]
    tabs=connect(browser,url,delay,errors)
    page=tabs[0]
    keys=page.keyboard
    canvas=page.locator('#arena-view')
    resume=page.locator('#resume')
    evidence=dict(before=before,delay=delay,states={},pictures={},stops={},hud={})

    def both(test):
        for p in tabs:
            p.wait_for_function('()=>window.current&&('+test+')',timeout=9000,polling=20)

    def record(label):
        views=[p.evaluate('current') for p in tabs]
        evidence['states'][label]=views
        evidence['hud'][label]=page.evaluate("""()=>{
            const reload=document.querySelector('#reload-device');
            return {label:reload.hidden?null:reload.textContent,
                hint:document.querySelector('#control-hint').textContent,
                clipped:reload.scrollWidth>reload.clientWidth+1||reload.scrollHeight>reload.clientHeight+1,
                fire:document.querySelector('#use-device').textContent};
        }""")
        print(label,[(v['activeSlot'],v['pulseSequence'],v['mag'].get('loaded'),v['mag'].get('accuracy')) for v in views],flush=True)
        return views[0]

    def picture(label):
        if not delay:
            dest=folder/(label+'.jpg')
            page.screenshot(path=dest,type='jpeg',quality=85)
            evidence['pictures'][label]=digest(dest)

    def ready(slot):
        both(f'current.activeSlot==={slot} && current.weaponReady && !current.mag.reloading')

    def sent():
        return page.evaluate("sample.sent.filter(x=>x[0]==='pulse').length")

    def stopped(label,interval):
        # Leave several possible fire periods for a leaked hold to trigger.
        first=sent()
        page.wait_for_timeout(interval)
        last=sent()
        evidence['stops'][label]=[first,last]
        assert first==last,(label,first,last)

    def resume_game():
        if resume.is_visible():
            resume.click()
        canvas.focus()
        expect(canvas).to_be_focused()

    both('current.activeSlot===19 && current.grounded && current.mag.loaded===current.mag.capacity')
    page.bring_to_front()
    resume_game()
    ready(19)
    record('start')
    keys.down('Space')
    page.wait_for_timeout(810)
    keys.up('Space')
    both('current.pulseSequence>=1')
    stopped('release',540)
    burst=record('automatic')
    picture('automatic')
    ready(19)
    keys.down('Space')
    both('current.pulseSequence>'+str(burst['pulseSequence']))
    keys.press('2')
    both('current.activeSlot===18')
    stopped('swapHeld',760)
    record('swapHeld')
    keys.up('Space')
    ready(18)
    keys.down('Space')
    page.wait_for_timeout(1040)
    keys.up('Space')
    stopped('single',380)
    record('single')
    picture('single')
    keys.press('r')
    both('current.mag.reloading')
    record('reloadStart')
    keys.press('k')
    both('current.activeSlot===35')
    record('interrupted')
    keys.press('2')
    ready(18)
    record('cancelled')
    keys.press('r')
    both('current.mag.reloading')
    record('manual')
    both('!current.mag.reloading && current.mag.loaded===current.mag.capacity')
    record('reloaded')
    keys.press('1')
    ready(19)
    record('returnPrimary')
    keys.press('r')
    both('current.mag.reloading')
    both('!current.mag.reloading && current.mag.loaded===current.mag.capacity')
    loaded=record('loaded')
    ready(19)
    keys.down('Space')
    both('current.pulseSequence>'+str(loaded['pulseSequence']))
    page.wait_for_timeout(330)
    canvas.evaluate('e=>e.blur()')
    expect(resume).to_be_visible()
    stopped('blur',720)
    record('blur')
    keys.up('Space')
    resume_game()
    stopped('resume',530)
    record('resume')
    keys.down('Control')
    both('current.crouching'+('' if before else " && current.mag.accuracy==='braced'"))
    record('braced')
    keys.up('Control')
    both('!current.crouching')
    keys.down('w')
    if before:
        page.wait_for_timeout(210)
    else:
        both("current.mag.accuracy==='moving'")
    record('moving')
    keys.down('Shift')
    both('current.sprinting')
    record('sprinting')
    keys.press('j')
    both('!current.grounded')
    record('airborne')
    keys.up('Shift')
    keys.up('w')
    both('current.grounded && !current.sprinting'+('' if before else " && current.mag.accuracy==='steady'"))
    record('steady')
    if not delay:
        # The first two slots were exercised above. Select every other model using the live rack.
        for slot in range(20,35):
            page.locator('#loadout-toggle').click()
            page.locator(f'#loadout-options button[data-slot="{slot}"]').click()
            ready(slot)
            record('slot'+str(slot))
        keys.press('1')
        ready(19)
        record('restored')
    for name,tab in zip(('player','observer'),tabs):
        evidence[name]=tab.evaluate('()=>({revision,...sample})')
    for tab in tabs:
        tab.close()
    assert not errors,errors
    return evidence


def capture(args):
    from playwright.sync_api import sync_playwright
    folder=args.out/args.side/str(args.delay)
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        report=run(browser,args.url,folder,args.side=='before',args.delay)
    write(folder/'round.json',report)
    return report


# Capacity, reload duration, interval and repeated fire by inventory slot.
PROFILES=dict(enumerate([
    (10,950,310,False),(12,1200,220,True),(6,1450,520,False),(7,1580,510,False),
    (14,1320,240,True),(8,1250,430,False),(18,1100,165,True),(15,1030,260,False),
    (16,1160,195,True),(5,1780,820,False),(18,1140,170,True),(15,1270,210,True),
    (16,1350,225,True),(11,920,315,False),(22,1430,160,True),(12,1350,250,True),
    (17,1050,155,True)
],18))


def player_events(trace):
    return [{k:v for k,v in row.items() if k not in ('wire','shown')} for row in trace['states']]


def accepted(trace):
    previous=0
    shots=[]
    for row in player_events(trace):
        if row['pulseSequence']==previous:
            continue
        previous+=1
        receipt=row['receipt']
        assert receipt['own'] and receipt['sequence']==row['pulseSequence']==previous
        assert receipt['slot']==row['activeSlot'] and receipt['outcome'] in ('hit','miss')
        shots.append([previous,row['activeSlot'],row['mag']['loaded'],receipt['outcome']])
    return shots


def verify_round(data):
    player=data['player']
    observer=data['observer']
    assert player['revision']==observer['revision']
    assert not any(observer['lag']) and not observer['sent']
    assert min(player['lag'])>=data['delay']-1
    if not data['delay']:
        assert not any(player['lag'])
    # Include each distinct accepted state, independent of the arrival clock.
    shots=accepted(player)
    assert shots==accepted(observer)
    assert player_events(player)==player_events(observer)
    assert all(a==b for a,b in data['states'].values())
    before=data['before']
    states={k:v[0] for k,v in data['states'].items()}
    assert len(states)==(18 if data['delay'] else 34)
    identifiers={'start':19,'swapHeld':18}
    if not data['delay']:
        identifiers.update({f'slot{i}':i for i in range(20,35)})
        assert states['restored']==states['steady']
    for key,slot in identifiers.items():
        mag=states[key]['mag']
        assert states[key]['activeSlot']==slot
        capacity=12 if before else PROFILES[slot][0]
        assert mag['loaded']==capacity and mag['reserve']==2*capacity
    for name,row in states.items():
        hud=data['hud'][name]
        mag=row['mag']
        if row['activeSlot']==35:
            assert name=='interrupted' and not mag and not hud['label']
            continue
        assert not hud['clipped'] and hud['fire']=='Fire'
        if before:
            assert mag['capacity']==12 and mag['reloadDurationMs']==1200 and 'automatic' not in mag
        else:
            cap,reload,cadence,auto=PROFILES[row['activeSlot']]
            assert (mag['capacity'],mag['reloadDurationMs'],mag['cadenceMs'])==(cap,reload,cadence)
            assert mag['automatic'] is auto
            assert ('Hold Space to fire' in hud['hint'])==auto
            mode='Auto' if auto else 'Single'
            assert f"{mag['loaded']}/{cap} +{mag['reserve']} · {mode} · {mag['accuracy']}" in hud['label']
    if not before:
        for action in ('steady','moving','sprinting','braced','airborne'):
            assert states[action]['mag']['accuracy']==action
    assert states['braced']['crouching'] and states['sprinting']['sprinting']
    assert not states['airborne']['grounded'] and states['steady']['grounded']
    assert states['start']['pulseSequence']==0
    count=states['automatic']['pulseSequence']
    assert (count==1 if before else count>=2)
    assert states['automatic']['mag']['loaded']==12-count
    assert states['swapHeld']['pulseSequence']==count+1
    assert states['single']['pulseSequence']==count+2
    side=12 if before else 10
    for key,reloading,begun,done in [('single',False,0,0),('reloadStart',True,1,0),
                                    ('cancelled',False,1,0),('manual',True,2,0),('reloaded',False,2,1)]:
        mag=states[key]['mag']
        assert mag['reloading'] is reloading
        assert (mag['reloadStartedSequence'],mag['reloadCompletedSequence'])==(begun,done)
        assert (mag['loaded'],mag['reserve'])==(side-1+done,2*side-done)
    missing=count+1
    primary=states['returnPrimary']['mag']
    assert primary['loaded']==12-missing and primary['reserve']==24
    full=states['loaded']['mag']
    assert full['loaded']==12 and full['reserve']==24-missing and full['reloadCompletedSequence']==1
    assert states['blur']==states['resume']
    assert states['blur']['pulseSequence']>count+2
    assert all(x==y for x,y in data['stops'].values())
    edges=[t for e,k,t in player['keys'] if k=='Space']
    assert len(edges)==8
    blur=next(t for e,k,t in player['keys'] if e=='blur' and edges[6]<=t<edges[7])
    equip=next(t for action,slot,t in player['sent'] if action=='equip' and slot==18)
    pulses=[t for action,slot,t in player['sent'] if action=='pulse']
    assert len(shots)==len(pulses)==states['steady']['pulseSequence']
    # A sustained trigger, an interrupted hold, a single press and a blurred hold.
    assert [sum(a<=t<b for t in pulses) for a,b in [(edges[0],edges[1]),(edges[2],equip),
            (edges[4],edges[5]),(edges[6],blur)]]==[count,1,1,len(shots)-count-2]
    gaps=[b-a for a,b in zip(pulses[:count],pulses[1:count])]
    assert all(g>=219 for g in gaps)
    return dict(paired=len(states),transitions=len(player['states']),automatic=count,
                autoHoldMs=edges[1]-edges[0],autoSendGapsMs=gaps,
                single=states['single']['pulseSequence']-states['swapHeld']['pulseSequence'],
                singleHoldMs=edges[5]-edges[4],accepted=shots,profiles=len(identifiers),
                lagMedianMs=median(player['lag']),lagRangeMs=[min(player['lag']),max(player['lag'])])


def pack(source,out):
    import gzip
    from shutil import copyfile
    out.mkdir(exist_ok=True,parents=True)
    recordings={}
    for side in ('before','after'):
        recordings[side]={}
        for delay in ('0','100'):
            path=source/side/delay
            data=json.loads((path/'round.json').read_bytes())
            verify_round(data)
            recordings[side][delay]=data
            for key in data['pictures']:
                copyfile(path/(key+'.jpg'),out/(side+'-'+key+'.jpg'))
    raw=json.dumps(recordings,separators=(',',':'),ensure_ascii=False).encode()
    (out/'rounds.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    write(out/'report.json',summary(out))


def summary(out):
    import gzip
    path=out/'rounds.json.gz'
    data=json.loads(gzip.decompress(path.read_bytes()))
    scores={}
    photos={}
    for side in ('before','after'):
        scores[side]={}
        for delay in ('0','100'):
            row=data[side][delay]
            assert row['before']==(side=='before') and row['delay']==int(delay)
            scores[side][delay]=verify_round(row)
            for key,h in row['pictures'].items():
                assert delay=='0' and h==digest(out/(side+'-'+key+'.jpg'))
                photos.setdefault(key,{})[side]=h
    assert set(photos)=={'automatic','single'} and all(len(v)==2 for v in photos.values())
    return dict(rounds=digest(path),scores=scores,photos=photos)


def verify(out=ROOT):
    result=summary(out)
    assert result==json.loads((out/'report.json').read_bytes())
    print('Verified four two-player rooms, 17 profiles, five accuracy states and two screenshot pairs.')
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('side',choices=('before','after','pack','verify'))
    p.add_argument('url',nargs='?')
    p.add_argument('--out',type=Path,default=DEFAULT)
    p.add_argument('--archive',type=Path,default=ROOT)
    p.add_argument('--delay',type=int,choices=(0,100),default=0)
    args=p.parse_args()
    if not __debug__:
        p.error('Enable Python assertions.')
    if args.side in ('pack','verify'):
        if args.side=='pack':
            pack(args.out,args.archive)
        verify(args.archive)
    else:
        if not args.url or urlsplit(args.url).hostname!='127.0.0.1':
            p.error('Use an isolated loopback game with a disposable profile directory.')
        verify_round(capture(args))
