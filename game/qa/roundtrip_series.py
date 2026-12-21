"""Two human seats, one natural timeout, a replay and a change of game mode."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

ARCHIVE=Path('game/verification/arda-worlds/roundtrip/series')
SCRATCH=Path('.local-check/roundtrip-series')
TEAMS=('cyan','amber')

# Observe the room on both clients. Keep identifiers in memory only to compare
# rounds and participants. Neither outgoing nor incoming packets are changed.
TAP="""()=>{
    const audit=window.audit={sent:[],edges:[],clock:[],frames:0};
    window.WebSocket=class extends WebSocket{
        constructor(...args){
            super(...args);
            this.addEventListener('message',event=>{
                const s=JSON.parse(event.data);
                if(s.type==='welcome')audit.id=s.id;
                if(s.type!=='state')return;
                audit.frames++;
                const now=Math.round(performance.now());
                const end=audit.edges.at(-1);
                if(end?.id!==s.roundId||end?.phase!==s.phase){
                    audit.edges.push({id:s.roundId,match:s.matchId,phase:s.phase,mode:s.roomConfig.mode,
                        scores:s.scores,matchCompleted:s.matchCompleted,winner:s.winner,
                        now,remaining:s.remaining,players:s.players.map(p=>[p.team,p.activeSlot,
                        p.weaponReady,p.pulseSequence,p.longAmmo?.loaded,p.x,p.z])});
                }
                if(s.phase==='playing'&&s.roomConfig.mode==='casual'&&audit.clock.at(-1)!==s.remaining)
                    audit.clock.push(s.remaining);
                audit.state=s;
                audit.me=s.players.find(p=>p.id===audit.id);
            });
        }
        send(raw){
            const c=JSON.parse(raw);
            if(['restart','pulse','reload','equip','jump','ping'].includes(c.type)
                ||(c.type==='input'&&(c.forward||c.strafe||c.sprint||c.crouch)))
                audit.sent.push([audit.edges.length,c.type,c.slot??null,Math.round(performance.now())]);
            super.send(raw);
        }
    };
}"""
READ="""()=>{
    const state=audit.state;
    const val=id=>document.getElementById(id);
    const visible=e=>!!e&&!!e.getClientRects().length;
    const text=id=>visible(val(id))?val(id).textContent.trim():null;
    const {phase,scores,winner,matchWinner,matchCompleted,series,remaining}=state;
    const players=Object.fromEntries(state.players.map(p=>{
        const {team,activeSlot,isBot,x,z,hp,armor,xp,weaponReady,utilityReady,crouching,sprinting,
            grounded,spawnSequence,pulseSequence}=p;
        const m=p.longAmmo;
        return [team,{activeSlot,isBot,x,z,hp,armor,xp,weaponReady,utilityReady,crouching,sprinting,
            grounded,spawnSequence,pulseSequence,shot:p.lastLongUse?.outcome??null,ammo:m&&[
            m.loaded,m.reserve,m.reloading,m.reloadStartedSequence,m.reloadCompletedSequence]}];
    }));
    const fields=['phase-title','phase-label','phase-detail','restart-label','series-result',
        'cyan-score','amber-score','clock','match-game-mode','control-hint','reload-device',
        'clock-label','gun-stage','loadout-toggle','human-count','bot-count','series-round','loadout-xp','pulse-status','use-device'];
    const hud=Object.fromEntries(fields.map(id=>[id,text(id)]));
    const timer=document.querySelector('.timer');
    hud.timer=visible(timer)?timer.innerText:null;
    hud.announcer=val('announcer').textContent;
    hud.fixedText=document.getElementById('loadout')?.innerText;
    hud.focus=document.activeElement.id;
    hud.history=Array.from(val('history-list')?.children??[],e=>e.textContent);
    return {phase,mode:state.roomConfig.mode,players,scores,series,remaining,winner,matchWinner,matchCompleted,
        roster:state.activeCount,held:state.heldCount,slots:state.gunGame?.slots,pings:state.teamPings.length,
        impacts:state.deviceImpacts.length,hud,own:audit.me?.team,commands:audit.sent.length};
}"""


def save(path,obj):
    path.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def setup(browser,url,errors,prepare=None):
    if prepare is None:
        from frontline_load_check import register as prepare
    from playwright.sync_api import expect
    tabs=[]
    for alias in ('Copper','Willow'):
        p=browser.new_page(viewport=dict(width=1280,height=800))
        p.set_default_timeout(10000)
        p.on('pageerror',lambda err:errors.append(str(err)))
        p.add_init_script('('+TAP+')()')
        prepare(p,url)
        p.goto(url+'/?world=depot',wait_until='domcontentloaded')
        if p.locator('#arda-intro-skip').is_visible():
            p.locator('#arda-intro-skip').click()
        expect(p.locator('#world')).to_have_value('depot')
        p.locator('#player-name').fill(alias)
        tabs.append(p)
    return tabs


def join(tabs,mode,code,*,settle_ms=450):
    from playwright.sync_api import expect
    for i,p in enumerate(tabs):
        p.locator('#room-code').fill(code)
        if not i:
            pick=p.locator(f'[name="gameMode"][value="{mode}"]')
            if not pick.is_visible():
                p.locator('#panorama-mode-menu summary').click()
            pick.check()
            p.locator('#team-size').select_option('1')
        p.locator('#join').click()
        if not i:
            expect(p.locator('#inspect-waiting')).to_be_visible()
    for p in tabs:
        p.wait_for_function("m=>audit.state?.roomConfig.mode===m&&audit.state.phase==='playing'",arg=mode)
    if settle_ms:
        tabs[0].wait_for_timeout(settle_ms)


def focus(p):
    p.bring_to_front()
    if p.locator('#resume').is_visible():
        p.locator('#resume').click()
    p.locator('#arena-view').focus()


def center(p):
    # Sidestep into the open gap. Crouching lowers travel per input sample.
    focus(p)
    p.keyboard.down('c')
    for _ in range(8):
        x=p.evaluate('audit.me.x')
        if abs(x)<.16:
            break
        left=(x>0)==(p.evaluate('audit.me.team')=='cyan')
        key='a' if left else 'd'
        p.keyboard.down(key)
        if abs(x)>.42:
            p.wait_for_function("s=>s*audit.me.x<.21",arg=1 if x>0 else -1,timeout=3500,polling=12)
        else:
            p.wait_for_timeout(78)
        p.keyboard.up(key)
        p.wait_for_timeout(250)
    p.keyboard.up('c')
    p.wait_for_timeout(240)
    print('Aligned',p.evaluate('[audit.me.team,audit.me.x,audit.me.z]'),flush=True)


def finish_gun_game(tabs,snap,photo,wait,result):
    host,peer=tabs
    center(host)
    for index,n in enumerate((3,4,3),1):
        center(peer)
        focus(host)
        host.keyboard.down('c')
        wait("audit.state.players.find(p=>p.team==='cyan').crouching")
        for shot in range(n):
            if index==3 and shot==n-1:
                # Enter is a fresh press on the focused restart button. Space
                # remains down through restart as it can in a hardware game.
                host.keyboard.down('Space')
                host.wait_for_function("audit.state.phase==='finished'",polling=8)
                result['gunFinish']=host.evaluate("""()=>({
                    hint:document.getElementById('control-hint').textContent,
                    action:document.getElementById('restart-label').textContent,
                    focus:document.activeElement.id,stage:document.getElementById('gun-stage')?.textContent,
                    announcement:document.getElementById('announcer').textContent})""")
                host.keyboard.press('Enter')
                host.wait_for_function("audit.state.phase==='playing'",polling=8)
                host.keyboard.up('c')
                wait("audit.state.phase==='playing'")
                host.wait_for_timeout(600)
                snap('reset',True)
                host.keyboard.up('Space')
                host.wait_for_timeout(420)
                snap('held')
            else:
                host.keyboard.press('Space')
                host.wait_for_timeout(445)
        if index<3:
            host.keyboard.up('c')
            host.wait_for_timeout(275)
            snap('step'+str(index+1))
            photo('step'+str(index+1),dict(x=417,y=90,width=446,height=68))
        else:
            host.keyboard.press('Space')
            host.wait_for_timeout(615)
            snap('resumed')


def play(browser,url,folder):
    errors=[]
    tabs=setup(browser,url,errors)
    host,peer=tabs
    shots={}
    stages={}
    scores={}
    result=dict(stages=stages,passXP=scores,pictures=shots)

    def snap(name,pass_xp=False):
        pair=[p.evaluate(READ) for p in tabs]
        stages[name]=pair
        if pass_xp:
            scores[name]=[p.evaluate("""async()=>{const response=await fetch('/api/pass');
                if(!response.ok)throw Error('Pass failed');return (await response.json()).xp}""") for p in tabs]
        print(name, pair[0]['phase'],pair[0]['scores'], pair[0]['remaining'],
              [r['hud']['focus'] for r in pair], pair[0]['hud']['restart-label'],
              scores.get(name),flush=True)
        save(folder/'partial.json',result)

    def photo(name,crop):
        for key,box in ((name,None),(name+'-crop',crop)):
            path=folder/(key+'.jpg')
            host.screenshot(path=path,type='jpeg',quality=88,clip=box)
            shots[key]=digest(path)

    def wait(test,timeout=6000):
        for p in tabs:
            p.wait_for_function('()=>'+test,polling=16,timeout=timeout)

    join(tabs,'casual','DEMO-ONE')
    snap('spawn',True)
    for p in tabs:
        center(p)
    focus(host)
    snap('lane')
    for _ in range(3):
        host.keyboard.press('Space')
        host.wait_for_timeout(440)
    snap('point')
    focus(peer)
    peer.keyboard.press('2')
    peer.wait_for_timeout(460)
    peer.keyboard.press('Space')
    peer.wait_for_timeout(420)
    snap('sidearm')
    focus(host)
    host.keyboard.press('r')
    host.wait_for_timeout(1850)
    snap('ready')
    photo('casual',dict(x=418,y=80,width=444,height=494))
    wait('audit.state.remaining<=3',99000)
    host.keyboard.press('p')
    host.keyboard.down('c')
    wait('audit.state.remaining<=2')
    host.keyboard.down('Space')
    wait("audit.state.phase==='finished'")
    snap('timeout',True)
    photo('finish',host.locator('#phase-card').bounding_box())
    host.keyboard.up('c')
    host.keyboard.up('Space')
    host.wait_for_timeout(520)
    snap('released')
    if host.evaluate("audit.state.phase==='finished'"):
        host.keyboard.press('Enter')
    wait("audit.state.phase==='playing'")
    host.wait_for_timeout(780)
    snap('replay',True)
    photo('replay',dict(x=418,y=80,width=444,height=494))
    focus(host)
    host.keyboard.press('Space')
    host.wait_for_timeout(610)
    snap('fresh')
    for p in tabs:
        p.locator('#leave').click()
        p.locator('#join').wait_for(state='visible')
    join(tabs,'gun-game','DEMO-TWO')
    host.locator('#match-help').click()
    result['help']=host.locator('#manual dl').inner_text()
    host.locator('#manual-return').click()
    focus(host)
    host.wait_for_timeout(1250)
    snap('gun',True)
    photo('gun',dict(x=418,y=80,width=444,height=494))
    host.keyboard.press('2')
    host.keyboard.press('k')
    host.wait_for_timeout(600)
    snap('locked')
    host.keyboard.press('Space')
    host.wait_for_timeout(550)
    snap('gunFire')
    finish_gun_game(tabs,snap,photo,wait,result)
    data=[p.evaluate('()=>({edges:audit.edges,clock:audit.clock,sent:audit.sent,frames:audit.frames})') for p in tabs]
    # Common ordinals allow cross-client identity checks without retaining room tokens.
    for field in ('id','match'):
        labels={}
        for capture in data:
            for edge in capture['edges']:
                edge[field]=labels.setdefault(edge[field],len(labels)+1)
    result['clients']=data
    assert not errors,errors
    save(folder/'record.json',result)
    for p in tabs:
        p.close()
    return result


def capture(package,folder):
    from frontline_load_check import local_build
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with local_build(package) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            return play(browser,url,folder)


def reverse(package,folder):
    """Check restored Casual controls and profile progress after leaving Gun Game."""
    from frontline_load_check import local_build
    from playwright.sync_api import sync_playwright
    errors=[]
    result={}
    with local_build(package) as url, sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            tabs=setup(browser,url,errors)
            host,peer=tabs
            join(tabs,'gun-game','DEMO-THREE')

            def wait(test):
                for p in tabs:
                    p.wait_for_function('()=>'+test,timeout=5000)

            def progress():
                return [p.evaluate("async()=>(await (await fetch('/api/pass')).json()).xp") for p in tabs]

            result['before']=progress()
            finish_gun_game(tabs,lambda *_:None,lambda *_:None,wait,result)
            result['complete']=progress()
            for p in tabs:
                p.locator('#leave').click()
                p.locator('#join').wait_for(state='visible')
            join(tabs,'casual','DEMO-FOUR')
            focus(peer)
            peer.keyboard.press('2')
            wait("audit.state.players.find(p=>p.team==='amber').activeSlot===18")
            result['casual']=[p.evaluate(READ) for p in tabs]
            for p in tabs:
                p.locator('#leave').click()
                p.locator('#join').wait_for(state='visible')
                p.reload(wait_until='domcontentloaded')
                if p.locator('#arda-intro-skip').is_visible():
                    p.locator('#arda-intro-skip').click()
                p.locator('#join').wait_for(state='visible')
            result['reload']=progress()
            assert not errors,errors
    folder.mkdir(parents=True,exist_ok=True)
    save(folder/'reverse.json',result)
    check_reverse(result)


def check_reverse(result):
    assert result['before']==[0,0] and result['complete']==result['reload']==[25,25]
    assert result['gunFinish']['action']=='Play again'
    for state,team in zip(result['casual'],TEAMS,strict=True):
        assert state['own']==team and state['mode']=='casual'
        assert state['players']['amber']['activeSlot']==18 and state['players']['cyan']['activeSlot']==19
        assert state['scores']==dict(cyan=0,amber=0)
        hud=state['hud']
        assert hud['clock-label']=='Time left' and hud['clock'] and not hud['gun-stage']
        assert hud['loadout-toggle']=='Open loadout' and 'K knife' in hud['control-hint']
    assert result['gunFinish']['hint']=='Select Play again to start a new match.'


def check_room(record,after):
    stages=record['stages']
    assert record['passXP']==dict(spawn=[0,0],timeout=[25,25],replay=[25,25],gun=[25,25],reset=[50,50])
    if after:
        end=record['gunFinish']
        assert end['focus']=='restart' and end['action']=='Play again' and end['stage']=='3/3'
        assert end['hint']=='Select Play again to start a new match.'
        assert 'Cyan wins' in end['announcement'] and '!.' not in end['announcement']
    assert ('No time limit.' in record['help'])==after
    assert ('Casual Team PvP' in record['help'])==after
    for label,(a,b) in stages.items():
        assert a['own']=='cyan' and b['own']=='amber'
        for key in ('mode','series','scores','winner','matchWinner','matchCompleted','phase','roster','held'):
            assert a[key]==b[key],(label,key)
        for team in TEAMS:
            player=a['players'][team]
            for key in ('hp','armor','xp','pulseSequence','activeSlot','ammo','spawnSequence','shot'):
                assert player[key]==b['players'][team][key],(label,team,key)
        assert a['roster']==2 and a['held']==0 and a['series']['round']==1
        for row in (a,b):
            hud=row['hud']
            gun=row['mode']=='gun-game'
            player=row['players'][row['own']]
            assert not player['isBot'] and hud['human-count']=='2' and hud['bot-count']=='0'
            assert hud['cyan-score']==str(row['scores']['cyan'])
            assert hud['amber-score']==str(row['scores']['amber'])
            assert hud['series-round']==(None if after else '1')
            assert hud['match-game-mode']==('Gun Game' if gun else 'Casual Team PvP')
            if after and gun:
                assert row['slots']==[19,18,33]
                assert hud['clock-label']=='Your stage' and hud['clock'] is None
                assert hud['gun-stage']==str(row['slots'].index(player['activeSlot'])+1)+'/3'
                assert not hud['loadout-toggle']
                assert 'Score to advance' in hud['control-hint'] and 'knife' not in hud['control-hint']
            else:
                assert not hud['gun-stage'] and hud['clock']==f"{row['remaining']//60}:{row['remaining']%60:02d}"
            if row['phase']=='finished':
                assert hud['phase-title']=='Cyan wins!' and 'Cyan 1 — 0 Amber' in hud['phase-detail']
                assert hud['restart-label']==('Play again' if after else 'Next round')
                assert hud['phase-label']==('Match finished' if after else 'Round 1 finished')
                assert hud['focus']=='restart' and not hud['use-device'] and not hud['reload-device']
                assert ('Series wins' in hud['announcer'])!=after
                if after:
                    assert hud['control-hint']=='Select Play again to start a new match.'
                    assert '!.' not in hud['announcer'] and 'Cyan wins' in hud['announcer']
                else:
                    assert 'Hold Space to fire' in hud['control-hint'] or 'Space to use' in hud['control-hint']
                assert row['remaining']==0 and row['matchCompleted'] and row['winner']==row['matchWinner']=='cyan'
            else:
                assert not hud['restart-label'] and hud['use-device']=='Fire'
                assert not row['matchCompleted'] and not row['winner'] and not row['matchWinner']

    def seat(name,team='cyan'):
        return stages[name][0]['players'][team]

    for name in ('spawn','replay','gun','reset'):
        for row in stages[name]:
            assert row['scores']==dict(cyan=0,amber=0) and row['series']['history']==[]
            assert row['pings']==row['impacts']==0
            for team in TEAMS:
                p=row['players'][team]
                assert p['activeSlot']==19 and p['ammo']==[12,24,False,0,0]
                assert p['hp']==100 and p['armor']==50 and p['grounded']
                assert p['weaponReady'] and p['utilityReady'] and not p['crouching'] and not p['sprinting']
                assert not p['shot'] and (p['x'],p['z'])==(2.15,8 if team=='amber' else -8)
    assert seat('point')['shot']=='hit' and seat('point')['ammo']==[9,24,False,0,0]
    assert seat('ready')['ammo']==[12,21,False,1,1]
    assert seat('timeout','amber')['ammo']==[9,20,False,0,0]
    assert seat('timeout')['crouching'] and seat('timeout')['ammo'][0]<11
    for team in TEAMS:
        frozen=seat('timeout',team)
        assert seat('released',team)['pulseSequence']==seat('replay',team)['pulseSequence']==frozen['pulseSequence']
        assert seat('replay',team)['spawnSequence']==frozen['spawnSequence']+1
        assert seat('replay',team)['xp']==frozen['xp']==(1 if team=='cyan' else 0)
        assert seat('gun',team)['pulseSequence']==seat('gun',team)['xp']==0
    assert seat('fresh')['ammo'][0]==11 and seat('fresh')['pulseSequence']==seat('replay')['pulseSequence']+1
    for name,slot,score in (('locked',19,0),('step2',18,1),('step3',33,2)):
        assert seat(name)['activeSlot']==slot and seat(name,'amber')['activeSlot']==19
        assert stages[name][0]['scores']==dict(cyan=score,amber=0)
    assert seat('reset')['xp']==3 and seat('reset')['pulseSequence']==seat('held')['pulseSequence']==11
    assert seat('resumed')['pulseSequence']==12 and seat('resumed')['ammo'][0]==11

    active=[]
    for client in record['clients']:
        transitions=[e for e in client['edges'] if e['phase']!='waiting']
        active.append(transitions)
        start,end,replay,gun,win,again=transitions
        assert [x['phase'] for x in transitions]==['playing','finished','playing']*2
        assert start['mode']==end['mode']==replay['mode']=='casual'
        assert gun['mode']==win['mode']==again['mode']=='gun-game'
        assert start['remaining']==replay['remaining']==90 and end['remaining']==0
        assert 88500<=end['now']-start['now']<=92500 and client['clock'][:90]==list(range(90,0,-1))
        for edge,key in ((end,1),(win,3)):
            assert edge['scores']==dict(cyan=key,amber=0) and edge['matchCompleted'] and edge['winner']=='cyan'
        for key in ('id','match'):
            assert len({start[key],replay[key],gun[key],again[key]})==4
            assert end[key]==start[key] and win[key]==gun[key]
        assert win['players'][0][1:4]==[33,False,11] and again['players'][0][1:5]==[19,after,11,12]
        assert win['now']<again['now']<win['now']+250
        for edge in client['sent']:
            if client['edges'][edge[0]-1]['phase']=='finished':
                assert edge[1]=='restart'
    for a,b in zip(*active):
        assert (a['id'],a['match'],a['phase'],a['players'])==(b['id'],b['match'],b['phase'],b['players'])
    sent=record['clients'][0]['sent']
    assert [x[1] for x in sent].count('restart')==2
    # Count commands as well as accepted pulses. Rejected stale shots matter too.
    for index,client in enumerate(record['clients']):
        commands=client['sent']
        for old,new,expected in (('timeout','released',[]),('released','replay',['restart']),
                ('replay','fresh',['pulse']),('fresh','gun',[]),('reset','held',[]),('held','resumed',['pulse'])):
            start=stages[old][index]['commands']
            end=stages[new][index]['commands']
            assert [x[1] for x in commands[start:end]]==(expected if index==0 else [])
        if index==0:
            assert [e[1] for e in commands[-2:]]==['restart','pulse']
        else:
            assert all(e[1]!='restart' for e in commands)
    assert [x[2] for x in sent if x[1]=='equip']==([] if after else [18,35])
    return dict(checkpoints=len(stages),stateFrames=[c['frames'] for c in record['clients']],
                casualMs=[e[1]['now']-e[0]['now'] for e in active],
                triggerShots=seat('timeout')['pulseSequence']-3,
                restart=stages['timeout'][0]['hud']['restart-label'],
                hint=stages['timeout'][0]['hud']['control-hint'],
                gunStages=[[p['hud']['gun-stage'] for p in stages[key]] for key in ('gun','step2','step3')],
                quickReplayMs=[e[-1]['now']-e[-2]['now'] for e in active],
                quickReady=active[0][-1]['players'][0][2],passXP=record['passXP'])


def summarize(records,out):
    scores={}
    photos={}
    for side in ('before','after'):
        record=records[side]
        scores[side]=check_room(record,side=='after')
        for key,expected in record['pictures'].items():
            path=out/f'{side}-{key}.jpg'
            assert digest(path)==expected
            photos.setdefault(key,{})[side]=expected
    keys={step+suffix for step in ('casual','finish','replay','gun','step2','step3') for suffix in ('','-crop')}
    assert set(photos)==keys and all(len(v)==2 for v in photos.values())
    check_reverse(records['reverse'])
    return dict(scores=scores,photos=photos,records=digest(out/'records.json.gz'),
                reverseXP=records['reverse']['reload'])


def pack(source,out):
    import gzip
    from shutil import copyfile
    records={'reverse':json.loads((source/'reverse.json').read_bytes())}
    check_reverse(records['reverse'])
    for side in ('before','after'):
        data=json.loads((source/side/'record.json').read_bytes())
        check_room(data,side=='after')
        records[side]=data
    out.mkdir(parents=True,exist_ok=True)
    for side in ('before','after'):
        for key in records[side]['pictures']:
            copyfile(source/side/(key+'.jpg'),out/f'{side}-{key}.jpg')
    raw=json.dumps(records,separators=(',',':'),ensure_ascii=False).encode()
    (out/'records.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    save(out/'report.json',summarize(records,out))


def verify(out=ARCHIVE):
    import gzip
    records=json.loads(gzip.decompress((out/'records.json.gz').read_bytes()))
    report=summarize(records,out)
    assert report==json.loads((out/'report.json').read_bytes())
    print('Verified Casual and Gun Game on two builds, four replay sequences, saved progress and 12 photo pairs.')
    return report


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=('before','after','pack','verify','reverse'))
    parser.add_argument('package',type=Path,nargs='?')
    parser.add_argument('--out',type=Path,default=SCRATCH)
    parser.add_argument('--archive',type=Path,default=ARCHIVE)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions.')
    if args.side in ('pack','verify'):
        if args.side=='pack':
            pack(args.out,args.archive)
        verify(args.archive)
    elif args.package and args.side=='reverse':
        reverse(args.package,args.out)
        print('Verified both returning Casual timers and loadouts, Amber slot change and progress after reload.')
    elif args.package:
        check_room(capture(args.package,args.out/args.side),args.side=='after')
    else:
        parser.error('Specify a local game build.')
