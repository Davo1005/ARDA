"""Compare sprint, stance changes, delayed reload and braking in two live Chrome seats."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus, join

CITIES=('yerevan','cape-town')
# Sample the same player from each WebSocket. Measure motion after acceleration
# using the room's clock, with no changes to the inputs, positions or physics.
WATCH="""team=>{
    const a=audit,q=window.runTest={team,rifle:[],knife:[],events:[],commands:[],moves:[],keys:[],errors:0};
    const local=a.me.team===team;
    const sample=s=>{
        const p=s.players.find(p=>p.team===team),m=p.longAmmo;
        if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.players.some(v=>v.isBot)||
           !p.grounded||p.y!==q.y||p.spawnSequence!==q.life||p.wallContactSequence!==q.wall||
           p.moveScale!==(p.activeSlot===35?1.18:1))q.errors++;
        const {activeSlot:slot,pulseSequence:n}=p;
        const now=s.inputTimeMs;
        q.position=[Math.round(p.x*1e4),Math.round(p.z*1e4)];
        q.seen=performance.now();
        q.now=now;
        const info=[slot,p.sprinting,p.crouching,m?.accuracy??null,n,m?.loaded??null,
                    m?.reserve??null,!!m?.reloading,m?.reloadStartedSequence??null,m?.reloadCompletedSequence??null];
        if(String(info)!==String(q.events.at(-1)))q.events.push(info);
        if(p.sprinting&&((slot===19&&n===0)||slot===35)){
            const travel=slot===19?q.rifle:q.knife;
            travel.push([now,...q.position]);
        }
    };
    let state=a.state;
    const subject=state.players.find(p=>p.team===team);
    q.y=subject.y;q.life=subject.spawnSequence;q.wall=subject.wallContactSequence;
    const self=Object.getOwnPropertyDescriptor(a,'state');
    Object.defineProperty(a,'state',{configurable:true,get:()=>state,set:s=>{state=s;sample(s)}});
    sample(state);
    const send=WebSocket.prototype.send;
    WebSocket.prototype.send=function(raw){
        const c=JSON.parse(raw);
        if(local){
            if(c.type==='input'){
                const move=[c.forward,c.strafe,c.sprint,c.crouch];
                if(String(move)!==String(q.moves.at(-1)))q.moves.push(move);
            }else{
                q.commands.push([c.type,c.slot??c.seenSlot,a.pausedIn]);
                if(c.seenSpawn!==a.me.spawnSequence)q.errors++;
            }
        }
        return send.call(this,raw);
    };
    const key=e=>{
        if(!local)return;
        if(e.repeat||!e.isTrusted||e.target.id!=='arena-view')q.errors++;
        q.keys.push([e.code,e.type==='keydown',a.pausedIn,Math.floor(performance.now()-q.seen)]);
    };
    addEventListener('keydown',key,true);
    addEventListener('keyup',key,true);
    q.finish=()=>{
        removeEventListener('keydown',key,true);
        removeEventListener('keyup',key,true);
        Object.defineProperty(a,'state',{...self,value:state});
        WebSocket.prototype.send=send;
        const {events,commands,moves,keys,rifle,knife,errors}=q;
        return {events,commands,moves,keys,rifle,knife,errors};
    };
}"""

PHOTO="""()=>{
    const src=document.getElementById('arena-view'),dst=document.createElement('canvas');
    dst.width=840;dst.height=Math.round(dst.width*src.height/src.width);
    dst.getContext('2d').drawImage(src,0,0,dst.width,dst.height);
    return dst.toDataURL('image/webp',.87).split(',')[1];
}"""


def exercise(tabs, i, city, out):
    from changeover_tabs import picture
    actor,peer=tabs[i],tabs[1-i]
    team=TEAMS[i]
    keys=actor.keyboard
    focus(actor)
    both=((actor,'me'),(peer,'other'))

    def wait(test):
        for page,seat in both:
            page.wait_for_function(test.replace('@','audit.'+seat),polling=10)

    wait('@.activeSlot===19&&@.weaponReady&&@.grounded')
    # Shift the start with ordinary controls to keep the sprint clear of cover.
    # The unadjusted lanes are tested separately by RunningFireChecks.
    if city=='yerevan' and team=='amber':
        keys.down('c')
        keys.down('a')
        actor.wait_for_timeout(193)
        keys.up('a')
        actor.wait_for_timeout(135)
        wait('@.longAmmo.accuracy==="braced"')
        keys.up('c')
        wait('@.longAmmo.accuracy==="steady"')
    if city=='cape-town' and team=='amber':
        keys.down('s')
        actor.wait_for_function('audit.me.z>=17.4')
        keys.up('s')
        wait('@.longAmmo.accuracy==="steady"')
    for page,seat in both:
        assert page.evaluate(f'audit.{seat}.team')==team
        page.evaluate(WATCH,team)
    row={'team':team,'images':{},'stops':{}}

    def photo(phase):
        name=f'{team}-{phase}.webp'
        row['images'][name]=picture(out,name,actor.evaluate(PHOTO))

    def stop(label):
        actor.wait_for_timeout(260)
        states=[]
        for _ in range(2):
            states.append([p.evaluate('[runTest.now,...runTest.position]') for p,_ in both])
            actor.wait_for_timeout(145)
        row['stops'][label]=states

    def run(kind):
        keys.down('Shift')
        keys.down('w')
        actor.wait_for_function(f"()=>{{const r=runTest.{kind};return r.length>=4 && r.at(-1)[0]-r[0][0]>=570}}",polling=8)

    photo('ready')
    home=actor.evaluate('[audit.me.x,audit.me.z,audit.me.yaw]')
    row['home']=home
    run('rifle')
    wait('@.sprinting && @.longAmmo.accuracy==="sprinting"')
    print(city,team,'sprint',actor.evaluate('runTest.position'),flush=True)
    actor.wait_for_function('performance.now()-runTest.seen<70')
    actor.evaluate('()=>{audit.test={arrived:null};audit.pausedIn=true}')
    keys.down('Space')
    actor.wait_for_function('audit.test.arrived?.[0]===1',polling=8)
    peer.wait_for_function('audit.other.pulseSequence===1&&audit.other.sprinting',polling=8)
    first,second=('Control','c') if i==0 else ('c','Control')
    keys.down(first)
    peer.wait_for_function('audit.other.crouching&&!audit.other.sprinting',polling=8)
    row['held']=actor.evaluate('[audit.me.sprinting,audit.me.crouching,audit.me.longAmmo.loaded,...audit.test.arrived]')
    keys.press('r')
    peer.wait_for_function('audit.other.longAmmo.reloading',polling=8)
    row['queued']=actor.evaluate('audit.resumeIn()')
    wait('@.longAmmo.reloading&&@.crouching&&!@.sprinting')
    keys.down(second)
    keys.up(first)
    actor.wait_for_timeout(160)
    wait('@.longAmmo.accuracy==="moving" && @.crouching && !@.sprinting')
    keys.up('w')
    wait('@.longAmmo.accuracy==="braced"&&@.longAmmo.reloading')
    actor.wait_for_timeout(160)
    photo('reload')
    wait('@.longAmmo.loaded===12 && @.longAmmo.reserve===23 && @.longAmmo.reloadCompletedSequence===1')
    actor.wait_for_timeout(320)
    wait('@.pulseSequence===1 && @.crouching && !@.sprinting')
    keys.up('Space')
    keys.press('Space')
    wait('@.pulseSequence===2 && @.longAmmo.accuracy==="braced"')
    keys.up(second)
    keys.up('Shift')
    wait('!@.crouching && !@.sprinting && @.longAmmo.accuracy==="steady"')
    actor.wait_for_timeout(390)
    stop('rifle')
    # Walk back along the same heading before the second acceleration.
    keys.down('s')
    actor.wait_for_function("""([x,z,yaw])=>(audit.me.x-x)*Math.sin(yaw)+(audit.me.z-z)*Math.cos(yaw)<.7""",arg=home,polling=8)
    keys.up('s')
    wait('@.longAmmo.accuracy==="steady"')
    keys.press('k')
    wait('@.activeSlot===35 && @.moveScale===1.18')
    run('knife')
    photo('knife')
    keys.up('w')
    keys.up('Shift')
    wait('!@.sprinting&&!@.crouching')
    stop('knife')
    keys.press('1')
    wait('@.activeSlot===19&&@.longAmmo.loaded===11&&@.longAmmo.reserve===23')
    row['actor']=actor.evaluate('runTest.finish()')
    row['peer']=peer.evaluate('runTest.finish()')
    print(city,team,'returned',row['actor']['errors'],row['peer']['errors'],flush=True)
    return row


def play(game,out,city):
    from playwright.sync_api import sync_playwright
    from verify_web_package import local_game,environment,hashes
    from frontline_load_check import register
    from safestop_browser import DRIVER
    from volleydelay_cancel import INBOUND
    inv=game/'SHA256SUMS'
    expected={line[66:]:line[:64] for line in inv.read_text('utf8').splitlines()}
    expected['SHA256SUMS']=digest(inv)
    assert hashes(game)==expected
    out.mkdir(exist_ok=False,parents=True)
    errors,tabs=[],[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw,pw.chromium.launch(
            channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as host:
            url='http://127.0.0.1:'+str(host.port)
            for name in ('Copper','Willow'):
                page=browser.new_page(viewport=dict(width=1360,height=850))
                page.set_default_timeout(9000)
                page.on('pageerror',lambda _:errors.append('page'))
                register(page,url)
                page.goto(url+'/?world='+city,wait_until='domcontentloaded')
                if page.locator('#arda-intro-skip').is_visible():
                    page.locator('#arda-intro-skip').click()
                page.locator('#player-name').fill(name)
                page.evaluate(INBOUND)
                page.evaluate(DRIVER)
                tabs.append(page)
            join(tabs,'casual','RF-'+token_hex(4).upper())
            revision=tabs[0].evaluate('audit.state.mapRevision')
            for p in tabs:
                assert p.evaluate('audit.state.mapRevision')==revision and p.evaluate(SETTINGS)==DEFAULT
            rows=[exercise(tabs,i,city,out) for i in range(2)]
            for p in tabs:
                assert p.evaluate(SETTINGS)==DEFAULT
                p.context.close()
            data=dict(world=city,revision=revision,inventory=digest(inv),client=expected['wwwroot/client.js'],
                      chrome=browser.version,rows=rows,errors=len(errors),sound=DEFAULT)
    assert hashes(game)==expected
    (out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    return data


def speed(series):
    # Use only samples after acceleration. Room timestamps are whole milliseconds.
    assert all(b[0]>a[0] for a,b in zip(series,series[1:]))
    assert series[-1][0]-series[0][0]>=570
    start=next(t for t in series if t[0]-series[0][0]>=300)
    end=series[-1]
    assert end[0]-start[0]>=150
    return hypot(end[1]-start[1],end[2]-start[2])*.1/(end[0]-start[0])


def verify(data,folder):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['world'] in CITIES and data['sound']==DEFAULT and data['errors']==0
    assert tuple(r['team'] for r in data['rows'])==tuple(TEAMS)
    speeds=[]
    for i,row in enumerate(data['rows']):
        assert row['held']==[True,False,12,1,19,11] and row['queued']>0
        actor,peer=row['actor'],row['peer']
        assert actor['errors']==peer['errors']==0
        assert all(not peer[k] for k in ('moves','keys','commands'))
        assert all(actor[k]==peer[k] for k in ('events','rifle','knife'))
        assert actor['commands']==[['pulse',19,True],['reload',19,True],['pulse',19,False],
                                   ['equip',35,False],['equip',19,False]]
        first,second=('ControlLeft','KeyC')[::1 if i==0 else -1]
        sequence=['ShiftLeft','KeyW','Space',first,'KeyR','-KeyR',second,'-'+first,'-KeyW',
                  '-Space','Space','-Space','-'+second,'-ShiftLeft','KeyS','-KeyS','KeyK','-KeyK',
                  'ShiftLeft','KeyW','-KeyW','-ShiftLeft','Digit1','-Digit1']
        assert [k[:3] for k in actor['keys']]==[
            [v.lstrip('-'),not v.startswith('-'),2<=j<=5] for j,v in enumerate(sequence)]
        assert actor['moves']==[[0,0,1,0],[1,0,1,0],[1,0,1,1],[0,0,1,1],[0,0,1,0],
                                [0,0,0,0],[-1,0,0,0],[0,0,0,0],[0,0,1,0],[1,0,1,0],
                                [0,0,1,0],[0,0,0,0]]
        events=actor['events'][:]
        if events[1]==[19,True,False,'steady',0,12,24,False,0,0]:
            events.pop(1)  # Input arrived before the first acceleration step.
        assert events==[
            [19,0,0,'steady',0,12,24,0,0,0],
            [19,1,0,'sprinting',0,12,24,0,0,0],
            [19,1,0,'sprinting',1,11,24,0,0,0],
            [19,0,1,'moving',1,11,24,0,0,0],
            [19,0,1,'moving',1,11,24,1,1,0],
            [19,0,1,'braced',1,11,24,1,1,0],
            [19,0,1,'braced',1,12,23,0,1,1],
            [19,0,1,'braced',2,11,23,0,1,1],
            [19,0,0,'steady',2,11,23,0,1,1],
            [19,0,0,'moving',2,11,23,0,1,1],
            [19,0,0,'steady',2,11,23,0,1,1],
            *[[35,s,0,None,2,None,None,0,None,None] for s in (0,1,0)],
            [19,0,0,'steady',2,11,23,0,1,1]]
        rifle,knife=(speed(actor[k]) for k in ('rifle','knife'))
        assert abs(rifle-8.4)<.08 and abs(knife-9.912)<.08 and abs(knife/rifle-1.18)<.015
        speeds.append([round(rifle,3),round(knife,3)])
        for kind in ('rifle','knife'):
            a,b=row['stops'][kind]
            assert len(a)==len(b)==2 and all(y[0]-x[0]>=80 for x,y in zip(a,b))
            assert all(v[1:]==a[0][1:] for v in a+b)
        assert set(row['images'])=={row['team']+'-'+p+'.webp' for p in ('ready','reload','knife')}
        for name,value in row['images'].items():
            assert digest(folder/name)==value
    return speeds


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    for city in CITIES:
        directory=args.out/city
        print(city,verify(play(args.game.resolve(),directory,city),directory))
