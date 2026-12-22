"""First-shot reloads on both sides of four Chrome rooms with the real loadout."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS
from remainder_rooms import PROFILES
from roundtrip_series import TEAMS, digest, focus, join
from triggerwindow_delay import AUTOMATIC

WORLDS = {
    'yerevan': (19,33,18,27),
    'cape-town': (20,21,22,23),
    'gyumri': (24,25,26,28),
    'lisbon': (29,30,31,32,34)
}

# The socket wrapper holds only the shooter's inbound state, never the peer's.
# Instrument the normal render call and take an in-browser camera crop. Do not
# inject shots, edit snapshots, place weapons or alter camera transforms.
WATCH = """async ()=>{
    const {HeldDeviceView}=await import('/loadout-view.js');
    const draw=HeldDeviceView.prototype.draw;
    const a=audit,q=window.mag={trial:null,drawn:null,seen:performance.now()};
    HeldDeviceView.prototype.draw=function(ctx,p,t,light,kick,frame){
        const result=draw.apply(this,arguments);
        if(ctx.canvas.id==='arena-view' && frame?.sprite?.gun && frame.authoritativeLong){
            const m=p.longAmmo;
            q.drawn=[p.activeSlot,p.pulseSequence,m.reloading,m.reloadRemainingMs];
        }
        return result;
    };
    const sample=s=>{
        q.seen=performance.now();
        const trial=q.trial;
        if(!trial)return;
        const p=s.players.find(p=>p.team===trial.team),m=p?.longAmmo;
        if(!m || p.activeSlot!==trial.slot || p.isBot || s.activeCount!==2 ||
           s.phase!=='playing' || s.heldCount!==0 || s.players.length!==2){
            trial.errors++;
            return;
        }
        const profile=[p.deviceKey,m.capacity,m.reloadDurationMs,m.cadenceMs,m.automatic];
        trial.profile??=profile;
        if(String(profile)!==String(trial.profile))trial.errors++;
        const reading=[p.pulseSequence,m.loaded,m.reserve,m.reloadStartedSequence,
                       m.reloadCompletedSequence,m.reloading,m.emptySequence];
        if(String(reading)!==String(trial.states.at(-1))){
            if(trial.states.length && trial.states.at(-1)[0]!==reading[0]){
                const shot=p.lastLongUse;
                if(!shot || shot.slot!==p.activeSlot || shot.sourceId!==p.id ||
                   shot.pulseSequence!==reading[0] || !['hit','miss'].includes(shot.outcome))trial.errors++;
                trial.cooldown.push(!p.weaponReady);
            }
            trial.times.push(s.inputTimeMs);
            trial.states.push(reading);
        }
    };
    let state=a.state;
    Object.defineProperty(a,'state',{get:()=>state,set:s=>{state=s;sample(s)}});
    addEventListener('keydown',e=>{
        if(!q.trial || !['Space','KeyR'].includes(e.code))return;
        if(!e.isTrusted || e.target.id!=='arena-view' || e.repeat)q.trial.errors++;
        q.trial.keys.push([e.code,a.pausedIn,Math.floor(performance.now()-q.seen)]);
    },true);
    const send=WebSocket.prototype.send;
    WebSocket.prototype.send=function(raw){
        const c=JSON.parse(raw);
        if(q.trial && c.type!=='input'){
            if(c.seenSlot!==a.me.activeSlot || c.seenEquip!==a.me.equipSequence ||
               c.seenSpawn!==a.me.spawnSequence)q.trial.errors++;
            q.trial.commands.push([c.type,a.pausedIn]);
        }
        return send.call(this,raw);
    };
    q.start=([team,slot])=>{
        q.trial={team,slot,errors:0,states:[],times:[],keys:[],commands:[],cooldown:[]};
        sample(state);
    };
    q.finish=()=>{const trial=q.trial;q.trial=null;return trial};
    q.hud=()=>{
        const button=document.getElementById('reload-device'),m=a.me.longAmmo;
        if(button.hidden || !button.textContent.includes(m.loaded+'/'+m.capacity+' +'+m.reserve) ||
           !button.textContent.startsWith(m.reloading?'Reloading':'Reload ·'))q.trial.errors++;
        return [m.loaded,m.reserve,button.getAttribute('aria-disabled')==='false'];
    };
}"""

PHOTO = """()=>{
    const src=document.getElementById('arena-view'),c=document.createElement('canvas');
    const w=Math.floor(src.width*.55),h=Math.floor(src.height*.76);
    c.width=Math.min(w,780);
    c.height=Math.round(h*c.width/w);
    c.getContext('2d').drawImage(src,src.width-w,src.height-h,w,h,0,0,c.width,c.height);
    return [mag.drawn,c.width,c.height,c.toDataURL('image/webp',.9).split(',')[1]];
}"""


def exercise(tabs, index, slot, sequence, out, reference):
    from changeover_tabs import picture
    actor,peer=tabs[index],tabs[1-index]
    team=TEAMS[index]
    weapon,cap,duration,_=PROFILES[slot]
    focus(actor)
    if actor.evaluate('audit.me.activeSlot')!=slot:
        actor.locator('#loadout-toggle').press('Enter')
        actor.locator(f'#loadout-options [data-slot="{slot}"]').press('Enter')
    both=((actor,'me'),(peer,'other'))

    def wait(test):
        for page,seat in both:
            page.wait_for_function(test.replace('@','audit.'+seat))

    wait(f'@.activeSlot==={slot} && @.weaponReady && @.pulseSequence==={sequence}')
    for page,seat in both:
        assert page.evaluate('audit.'+seat+'.team')==team
        page.evaluate('mag.start',[team,slot])
    row={'team':team,'slot':slot,'hud':[],'pictures':{}}
    keys=actor.keyboard

    def hud():
        row['hud'].append(actor.evaluate('mag.hud()'))

    def photo(name):
        pose,width,height,encoded=actor.evaluate(PHOTO)
        filename=f'{slot}-{team}-{name}.webp'
        row['pictures'][filename]=[pose,width,height,picture(out,filename,encoded)]

    actor.wait_for_function(f'mag.drawn?.[0]==={slot} && mag.drawn[1]==={sequence}')
    actor.wait_for_timeout(250)
    keys.press('r')
    hud()
    if not reference:
        photo('ready')
    actor.wait_for_function('performance.now()-mag.seen<75 && audit.me.weaponReady')
    actor.evaluate('()=>{audit.test={arrived:null};audit.pausedIn=true}')
    keys.down('Space')
    peer.wait_for_function(f'audit.other.pulseSequence==={sequence+1} && audit.other.longAmmo.loaded==={cap-1}')
    # The peer can see the shot before any frame has reached the other socket.
    # Require the real consumed-round packet in the hold before testing R.
    actor.wait_for_function(f'audit.test.arrived?.[0]==={sequence+1}',polling=8)
    row['arrived']=actor.evaluate('audit.test.arrived')
    hud()
    keys.press('r')
    hud()
    if not reference:
        peer.wait_for_function('audit.other.longAmmo.reloading')
    row['buffered']=actor.evaluate('audit.resumeIn()')
    actor.wait_for_function('(ready)=>audit.me.longAmmo.loaded===audit.me.longAmmo.capacity-1 && audit.me.longAmmo.reloading===ready',
                            arg=not reference)
    actor.wait_for_timeout(110)
    button=actor.locator('#reload-device')
    name=f'{slot}-{team}.png'
    actor.screenshot(clip=button.bounding_box(),path=out/name)
    row['button']=[button.inner_text(),digest(out/name)]
    if reference:
        keys.press('r')
    wait('@.longAmmo.reloading')
    keys.press('r')
    hud()
    actor.wait_for_function(f'mag.drawn?.[0]==={slot} && mag.drawn[2] && mag.drawn[3]<={duration*.56}')
    if not reference:
        photo('reload')
    wait('@.longAmmo.reloadCompletedSequence===1 && @.weaponReady')
    actor.wait_for_timeout(300)
    hud()
    keys.up('Space')
    keys.press('Space')
    wait(f'@.pulseSequence==={sequence+2} && @.weaponReady')
    hud()
    row['actor']=actor.evaluate('mag.finish()')
    row['peer']=peer.evaluate('mag.finish()')
    print(team,weapon,row['hud'],row['buffered'],flush=True)
    return row


def run(game, receipt, world, out, reference):
    from frontline_load_check import register
    from playwright.sync_api import sync_playwright
    from safestop_browser import DRIVER
    from volleydelay_cancel import INBOUND
    from verify_web_package import local_game, environment, hashes
    inv=game/'SHA256SUMS'
    assert receipt['inventorySha256']==digest(inv)
    inventory={s[66:]:s[:64] for s in inv.read_text('utf8').splitlines()}
    assert hashes(game)==dict(inventory,SHA256SUMS=digest(inv))
    out.mkdir(exist_ok=False,parents=True)
    errors,tabs,rows=[],[],[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw,pw.chromium.launch(
            channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server:
            url='http://127.0.0.1:'+str(server.port)
            for name in ['Copper','Willow']:
                p=browser.new_page(viewport=dict(width=1440,height=900))
                p.set_default_timeout(9000)
                p.on('pageerror',lambda _:errors.append('page'))
                register(p,url)
                p.goto(url+'/?world='+world,wait_until='domcontentloaded')
                if p.locator('#arda-intro-skip').is_visible():
                    p.locator('#arda-intro-skip').click()
                p.locator('#player-name').fill(name)
                p.evaluate(INBOUND)
                p.evaluate(DRIVER)
                p.evaluate(WATCH)
                tabs.append(p)
            join(tabs,'casual','CL-'+token_hex(4).upper())
            for p in tabs:
                assert p.evaluate('audit.state.mapRevision')==receipt['worlds'][world]
                assert p.evaluate(SETTINGS)==DEFAULT
            for i,slot in enumerate(WORLDS[world]):
                for seat in (0,1):
                    rows.append(exercise(tabs,seat,slot,2*i,out,reference))
            for p in tabs:
                assert p.evaluate(SETTINGS)==DEFAULT
                p.context.close()
            result=dict(chrome=browser.version,reference=reference,world=world,revision=receipt['worlds'][world],
                        errors=len(errors),sound=DEFAULT,rows=rows,inventory=digest(inv),
                        client=digest(game/'wwwroot/client.js'))
    assert hashes(game)==dict(inventory,SHA256SUMS=digest(inv))
    return result


def verify(data, folder, receipt, reference):
    assert data['reference'] is reference
    assert data['sound']==DEFAULT and data['errors']==0
    world=data['world']
    assert data['inventory']==receipt['inventorySha256'] and data['revision']==receipt['worlds'][world]
    assert [(r['slot'],r['team']) for r in data['rows']]==[(s,t) for s in WORLDS[world] for t in TEAMS]
    for i,row in enumerate(data['rows']):
        seq=i//2*2
        team,slot=row['team'],row['slot']
        key,cap,duration,cadence=PROFILES[slot]
        reserve=cap*2
        spent=cap-1
        assert row['buffered']>0 and row['arrived']==[seq+1,slot,spent]
        assert row['hud']==[[cap,reserve,False],[cap,reserve,not reference],[cap,reserve,False],
                           [spent,reserve,False],[cap,reserve-1,False],[spent,reserve-1,True]]
        states=[[seq,cap,reserve,0,0,False,0],[seq+1,spent,reserve,0,0,False,0],
                [seq+1,spent,reserve,1,0,True,0],[seq+1,cap,reserve-1,1,1,False,0],
                [seq+2,spent,reserve-1,1,1,False,0]]
        for side in ('actor','peer'):
            c=row[side]
            assert c['slot']==slot and c['team']==team and c['errors']==0
            assert c['profile']==[key,cap,duration,cadence,slot in AUTOMATIC]
            assert c['states']==states and c['cooldown']==[True,True]
            times=c['times']
            assert len(times)==5 and times==sorted(times)
            # Room times are milliseconds. Magazine timers advance in physics steps.
            assert duration-17<=times[3]-times[2]<duration+500
            assert times[2]-times[1]<500
        a,p=row['actor'],row['peer']
        assert not p['commands'] and not p['keys']
        assert a['times'][1:]==p['times'][1:]
        assert a['commands']==[['pulse',True],['reload',not reference],['pulse',False]]
        assert [[k,held] for k,held,_ in a['keys']]==[
            ['KeyR',False],['Space',True],['KeyR',True],
            *([['KeyR',False]] if reference else []),['KeyR',False],['Space',False]]
        assert all(0<=age<500 for _,_,age in a['keys'])
        button=folder/f'{slot}-{team}.png'
        assert digest(button)==row['button'][1] and button.read_bytes()[1:4]==b'PNG'
        label='Reload' if reference else 'Reloading'
        assert row['button'][0].startswith(f'{label} · {spent}/{cap} +{reserve} · ')
        expected=set() if reference else {f'{slot}-{team}-{s}.webp' for s in ('ready','reload')}
        assert set(row['pictures'])==expected
        for name,(pose,w,h,stamp) in row['pictures'].items():
            if name.endswith('-ready.webp'):
                assert pose==[slot,seq,False,0]
            else:
                assert pose[:3]==[slot,seq+1,True] and 0<pose[3]<=duration*.56
            assert w>=500 and h>=300 and digest(folder/name)==stamp
            assert (folder/name).read_bytes()[8:12]==b'WEBP'
    return sum(r['actor']['commands'][1][1] for r in data['rows'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('receipt',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--world',choices=WORLDS)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an output folder outside the installation.')
    receipt=json.loads(args.receipt.read_bytes())
    for world in ([args.world] if args.world else WORLDS):
        folder=args.out/world
        report=run(args.game.resolve(),receipt,world,folder,args.reference)
        (folder/'summary.json').write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
        count=verify(report,folder,receipt,args.reference)
        print(world,'accepted early',count,'of',len(report['rows']),flush=True)
