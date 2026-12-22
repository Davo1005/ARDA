"""Track real 3x AWP frames and authoritative moving shots through a short receipt gap."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

WORLDS = ('yerevan','cape-town')
TEAMS = ('cyan','amber')

# Record the same seat from two separate socket streams. Scope data belongs
# only to the shooter. Sample the renderer after the game paints its reticle.
WATCH = """team=>{
  const q=window.runAim={shots:[],cues:[],changes:[],errors:0};
  const el=id=>document.getElementById(id);
  const scope=()=>el('stage').hasAttribute('data-scoped');
  const pos=p=>[Math.round(p.x*1000),Math.round(p.z*1000)];
  const heading=p=>Math.round(p.yaw*10000);
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const m=JSON.parse(raw);
    if(['pulse','reload','equip','jump'].includes(m.type))
      q.shots.push([m.type,m.seenSlot,scope(),audit.pausedIn,audit.me.longAmmo.loaded]);
    return send.call(this,raw);
  };
  const cue=({detail:d})=>{
    if(['pulse','long-reload-complete','long-empty'].includes(d.cue))
      q.cues.push([d.cue,d.slot,d.pulseSequence,d.actorId===audit.me.id]);
  };
  addEventListener('prism:audio-cue',cue);
  let state=audit.state;
  const read=s=>{
    const p=s.players.find(p=>p.team===team),a=p.longAmmo;
    if(s.activeCount!==2||s.heldCount||s.phase!=='playing'||s.players.some(x=>x.isBot)||
       p.activeSlot!==27||a.emptySequence||!p.grounded||p.crouching)q.errors++;
    const row=[p.pulseSequence,a.loaded,a.reserve,a.reloading,a.reloadStartedSequence,
               a.reloadCompletedSequence];
    if(JSON.stringify(row)!==JSON.stringify(q.changes.at(-1)?.ammo)){
      q.changes.push({ammo:row,accuracy:a.accuracy,sprint:p.sprinting,pos:pos(p),yaw:heading(p)});
    }
  };
  read(state);
  Object.defineProperty(audit,'state',{get(){return state},set(s){state=s;read(s)},configurable:true});
  // Start after the intentional camera turn. Validate every subsequent frame,
  // including the very first unscoped draw, without updating the camera.
  q.monitor=()=>{
    let last=optic.last;
    const yaw=last.yaw;
    q.frames=[0,0];q.zoom=[];
    Object.defineProperty(optic,'last',{configurable:true,get(){return last},set(frame){
      last=frame;
      const {size:[w,h],cross,draws,focal}=frame;
      const x=w/2,y=h/2,r=Math.min(w,h)*.47;
      const mag=scope()?3:1;
      const expected=mag===3?[[x-r,y],[x+r,y],[x,y-r],[x,y+r]]:[];
      if(frame.slot!==27||frame.yaw!==yaw||focal!==Math.min(w*.77,h*1.25)*mag||
         draws!==Number(mag===1)||JSON.stringify(expected)!==JSON.stringify(cross))q.errors++;
      q.frames[mag===3?0:1]++;
      if(q.zoom.at(-1)!==mag)q.zoom.push(mag);
    }});
  };
  q.sample=()=>{
    const {size:[w,h],focal,draws,cross,yaw,sequence,slot}=optic.last;
    const x=w/2,y=h/2,r=Math.min(w,h)*.47;
    const expected=scope()?[[x-r,y],[x+r,y],[x,y-r],[x,y+r]]:[];
    if(slot!==27||sequence!==audit.me.pulseSequence||document.activeElement!==el('arena-view')||
       !el('released').hidden||JSON.stringify(expected)!==JSON.stringify(cross)||
       el('control-hint').textContent.includes('Connection delayed'))q.errors++;
    return [focal/Math.min(w*.77,h*1.25),cross.length,draws,Math.round(yaw*10000),
            heading(audit.me),audit.me.longAmmo.accuracy,sequence,audit.me.longAmmo.reloading];
  };
  q.stop=()=>{
    WebSocket.prototype.send=send;
    removeEventListener('prism:audio-cue',cue);
    Object.defineProperty(audit,'state',{value:state,writable:true,configurable:true});
    if(q.frames)Object.defineProperty(optic,'last',{value:optic.last,writable:true,configurable:true});
    const {shots,cues,changes,errors,frames,zoom}=q;
    return {shots,cues,changes,errors,frames,zoom};
  };
}"""


def trial(actor, peer, world, team, out):
    from changeover_tabs import picture
    from coldframe_respawn import PHOTO
    from roundtrip_series import focus

    focus(actor)
    actor.locator('#loadout-toggle').press('Enter')
    actor.locator('#loadout-options [data-slot="27"]').press('Enter')
    pair = [(actor,'me'),(peer,'other')]
    views, images = {}, {}
    sprint = (world=='yerevan') == (team=='cyan')
    motion = 'sprinting' if sprint else 'moving'

    def both(condition):
        for page, role in pair:
            page.wait_for_function(condition.replace('@','audit.'+role),polling=8)

    def capture(tag, photo=False):
        actor.evaluate("()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok())))")
        views[tag] = actor.evaluate('runAim.sample()')
        if photo:
            name=f'{world}-{team}-{tag}.webp'
            images[name]=picture(out,name,actor.evaluate(PHOTO))

    both('@.activeSlot===27 && @.weaponReady')
    for page, _ in pair:
        page.evaluate(WATCH,team)
    actor.locator('#arena-view').focus()
    actor.mouse.move(550,370)
    keys=actor.keyboard
    capture('ready')
    actor.mouse.down(button='right')
    actor.wait_for_function('optic.last.cross.length===4')
    # Turn deliberately, so a release that resets the heading cannot pass.
    keys.down('ArrowRight')
    actor.wait_for_function('start=>Math.sin(optic.last.yaw-start/10000)>.08',
                            arg=views['ready'][3],polling=8)
    keys.up('ArrowRight')
    if sprint:
        keys.down('Shift')
    keys.down('d')
    both(f"@.longAmmo.accuracy==='{motion}'")
    actor.evaluate('runAim.monitor()')
    capture('moving',True)
    actor.evaluate('audit.pausedIn=true;audit.start=performance.now();audit.begin=audit.received')
    keys.press('Space')
    peer.wait_for_function('audit.other.pulseSequence===1',polling=8)
    actor.wait_for_timeout(90)
    keys.press('r')
    peer.wait_for_function('audit.other.longAmmo.reloading',polling=8)
    gap=actor.evaluate("""()=>[Math.round(performance.now()-audit.start),audit.received-audit.begin,
                              audit.me.pulseSequence,audit.me.longAmmo.loaded,audit.resumeIn()]""")
    both('@.longAmmo.reloading')
    capture('loading')
    keys.up('d')
    if sprint:
        keys.up('Shift')
    both("@.longAmmo.accuracy==='steady' && !@.sprinting")
    capture('stopped')
    both('@.longAmmo.reloadCompletedSequence===1 && @.weaponReady')
    capture('zoom',True)
    actor.mouse.up(button='right')
    actor.wait_for_function('optic.last.cross.length===0')
    capture('released',True)
    keys.press('Space')
    both('@.pulseSequence===2 && @.weaponReady')
    capture('fresh')
    return dict(world=world,team=team,sprint=sprint,views=views,images=images,gap=gap,
                actor=actor.evaluate('runAim.stop()'),peer=peer.evaluate('runAim.stop()'))


def verify(data,folder):
    """Check saved render observations, seat changes and image hashes offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert not re.search(r'https?://|wss?://|@|profileId|password|token|127[.]0[.]0[.]1',json.dumps(data),re.I)
    assert data['errors']==0 and data['sound']==[65,False,False,False]
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    assert set(data['worlds'])==set(WORLDS)
    assert len(set(data['worlds'].values()))==len(WORLDS)
    for value in [data['inventorySha256'],*data['worlds'].values()]:
        assert re.fullmatch('[0-9a-f]{64}',value)
    assert [(r['world'],r['team']) for r in data['rows']]==[(w,t) for w in WORLDS for t in TEAMS]
    frames=0
    for row in data['rows']:
        world,team=row['world'],row['team']
        ms,delivered,shots,loaded,queued=row['gap']
        assert 90<=ms<500 and [delivered,shots,loaded]==[0,0,5] and queued>=2
        sprint=(world=='yerevan')==(team=='cyan')
        assert row['sprint'] is sprint
        motion='sprinting' if sprint else 'moving'
        actor,peer=row['actor'],row['peer']
        assert actor['shots']==[['pulse',27,True,True,5],['reload',27,True,True,5],
                                ['pulse',27,False,False,5]]
        assert peer['shots']==[] and actor['errors']==peer['errors']==0
        assert actor['zoom']==[3,1] and len(actor['frames'])==2 and min(actor['frames'])>0
        frames+=sum(actor['frames'])
        for log,local in [(actor,True),(peer,False)]:
            assert log['cues']==[['pulse',27,1,local],['long-reload-complete',27,1,local],
                                ['pulse',27,2,local]]
        edges=actor['changes']
        assert edges==peer['changes']
        assert [e['ammo'] for e in edges]==[[0,5,10,False,0,0],[1,4,10,False,0,0],
            [1,4,10,True,1,0],[1,5,9,False,1,1],[2,4,9,False,1,1]]
        assert [e['accuracy'] for e in edges]==['steady',motion,motion,'steady','steady']
        assert [e['sprint'] for e in edges]==[False,sprint,sprint,False,False]
        points=[tuple(e['pos']) for e in edges]
        assert len(set(points[:3]))==3 and points[2]!=points[3]==points[4]
        start,yaw=edges[0]['yaw'],edges[1]['yaw']
        assert 780<(yaw-start)%62832<5000 and all(e['yaw']==yaw for e in edges[1:])
        # Projection ratio, path points, visible hands, rendered and server
        # headings in 1/10000 rad, current accuracy, pulse count and reload.
        assert row['views']==dict(ready=[1,0,1,start,start,'steady',0,False],
            moving=[3,4,0,yaw,yaw,motion,0,False],loading=[3,4,0,yaw,yaw,motion,1,True],
            stopped=[3,4,0,yaw,yaw,'steady',1,True],zoom=[3,4,0,yaw,yaw,'steady',1,False],
            released=[1,0,1,yaw,yaw,'steady',1,False],fresh=[1,0,1,yaw,yaw,'steady',2,False])
        assert set(row['images'])=={f'{world}-{team}-{k}.webp' for k in ('moving','zoom','released')}
        for name,expected in row['images'].items():
            raw=(Path(folder)/name).read_bytes()
            assert raw[8:12]==b'WEBP' and sha256(raw).hexdigest()==expected
    return dict(cases=len(data['rows']),shots=8,reloads=4,frames=frames,images=12)


def run(game,out):
    from carryover_scope import OBSERVE
    from lastseat_browser import SETTINGS,DEFAULT
    from playwright.sync_api import sync_playwright,expect
    from roundtrip_series import join
    from safestop_browser import DRIVER,register
    from verify_web_package import local_game,environment,hashes

    inventory=game/'SHA256SUMS'
    stamp=sha256(inventory.read_bytes()).hexdigest()
    expected={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert hashes(game)==dict(expected,SHA256SUMS=stamp)
    out.mkdir(parents=True)
    errors,rows,revisions=[],[],{}
    with TemporaryDirectory() as tmp,sync_playwright() as pw,pw.chromium.launch(
            channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
        expect.set_options(timeout=9000)
        work=Path(tmp)
        with local_game(work,game.resolve(),environment(work)) as host:
            url=f'http://127.0.0.1:{host.port}'
            for world in WORLDS:
                tabs=[]
                for name in ('Copper','Willow'):
                    page=browser.new_page(viewport=dict(width=1100,height=740))
                    page.set_default_timeout(9000)
                    page.on('pageerror',lambda _:errors.append('page'))
                    register(page,url)
                    page.goto(url+'/?world='+world,wait_until='domcontentloaded')
                    if page.locator('#arda-intro-skip').is_visible():
                        page.locator('#arda-intro-skip').click()
                    page.locator('#player-name').fill(name)
                    page.evaluate(DRIVER)
                    page.evaluate(OBSERVE)
                    tabs.append(page)
                join(tabs,'casual','RF-'+token_hex(4).upper())
                revisions[world]=tabs[0].evaluate('audit.state.mapRevision')
                for i,team in enumerate(TEAMS):
                    page=tabs[i]
                    assert page.evaluate('[audit.state.roomConfig.world,audit.state.mapRevision,audit.me.team]')==[
                        world,revisions[world],team]
                    rows.append(trial(page,tabs[1-i],world,team,out))
                for page in tabs:
                    assert page.evaluate(SETTINGS)==DEFAULT
                    page.context.close()
            return dict(chrome=browser.version,inventorySha256=stamp,worlds=revisions,
                        sound=DEFAULT,rows=rows,errors=len(errors))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory outside the game.')
    data=run(args.game,args.out)
    (args.out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data,args.out))
