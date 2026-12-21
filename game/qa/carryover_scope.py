"""Use Chrome to verify sniper optics and movement preferences on the private ZIP."""
import argparse
from base64 import b64decode
from pathlib import Path
import json
import math
import sys
from tempfile import TemporaryDirectory

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from lastseat_browser import WATCH, REFERENCE, ROOT, digest, read

OUT=ROOT/'carryover/scope'

# Observe the real renderer arguments and Canvas calls. Only capture a requested
# frame after drawing completes. Neither the player state nor the camera is set.
OBSERVE="""async () => {
    const {ArenaView}=await import('/arena.js');
    const {DepotRenderer}=await import('/depot-renderer.js');
    const {SoftwareWorld}=await import('/world-renderer.js');
    const {HeldDeviceView}=await import('/loadout-view.js');
    const track=window.optic={};
    let frame;
    for(const [kind,Class] of [['webgl',DepotRenderer],['software',SoftwareWorld]]){
        const draw=Class.prototype.draw;
        Class.prototype.draw=function(...args){
            if(frame && args[0].canvas.id==='arena-view'){
                frame.focal=args[5];
                frame.scale=args[0].getTransform().a;
                frame.renderer=kind;
                frame.yaw=args[3];
            }
            return draw.apply(this,args);
        };
    }
    const held=HeldDeviceView.prototype;
    const observe=held.observe, paint=held.draw;
    held.observe=function(...args){
        const value=observe.apply(this,args);
        if(frame)frame.motion=value;
        return value;
    };
    let sprite;
    held.draw=function(...args){
        if(frame){
            frame.draws++;
            sprite=args[5]?.sprite?.surface;
        }
        try{return paint.apply(this,args)}
        finally{sprite=null}
    };
    const context=CanvasRenderingContext2D.prototype;
    const image=context.drawImage;
    context.drawImage=function(source,...args){
        if(frame && sprite && sprite===source && this.canvas.id==='arena-view'){
            const t=this.getTransform();
            frame.angle=Math.atan2(t.b,t.a);
        }
        return image.call(this,source,...args);
    };
    for(const key of ['moveTo','lineTo']){
        const original=context[key];
        context[key]=function(x,y){
            if(frame && this.canvas.id==='arena-view' &&
                this.strokeStyle==='#16181a' && this.lineWidth===1.25)
                frame.cross.push([x,y]);
            return original.call(this,x,y);
        }
    }
    const render=ArenaView.prototype.render;
    ArenaView.prototype.render=function(...args){
        const p=args[0];
        if(!args[4] || this.canvas.id!=='arena-view' || !this.scene)
            return render.apply(this,args);
        frame={slot:p.activeSlot,sequence:p.pulseSequence,draws:0,
            reduced:this.reducedMotion.matches,cross:[]};
        const result=render.apply(this,args);
        frame.size=[this.canvas.width,this.canvas.height];
        const target=track.target;
        if(target && frame.slot===target.slot && frame.sequence===target.sequence &&
                !!frame.cross.length===target.scoped){
            track.saved={...frame};
            if(target.photo)track.photo=this.canvas.toDataURL('image/jpeg',.94).split(',')[1];
            track.target=null;
        }
        track.last=frame;
        frame=null;
        return result;
    };
}"""


def trial(actor, peer, output, mode):
    from roundtrip_series import focus
    reduced=mode=='reduced'
    actor.emulate_media(reduced_motion='reduce' if reduced else 'no-preference')
    focus(actor)
    actor.wait_for_function('r=>window.optic.last?.reduced===r',arg=reduced)
    keys=actor.keyboard
    mouse=actor.mouse
    frames={}
    photos={}

    def seen(slot):
        actor.wait_for_function('s=>mine.activeSlot===s && mine.weaponReady',arg=slot)
        peer.wait_for_function('s=>rival.activeSlot===s',arg=slot)

    def capture(label,slot,scoped,photo=False,fire=False,switch=False):
        seq=actor.evaluate('mine.pulseSequence')+int(fire)
        actor.evaluate('t=>{optic.target=t}',dict(slot=slot,sequence=seq,scoped=scoped,photo=photo))
        if switch:
            keys.press('1')
            seen(19)
        if fire:
            keys.press('Space')
            peer.wait_for_function('n=>rival.pulseSequence===n',arg=seq)
        actor.wait_for_function('!optic.target')
        assert actor.evaluate("document.querySelector('#stage').hasAttribute('data-scoped')")==scoped
        row=actor.evaluate('optic.saved')
        frames[label]=row
        if photo:
            file=output/(mode+'-'+label+'.jpg')
            file.write_bytes(b64decode(actor.evaluate('optic.photo')))
            photos[label]=digest(file)
        print(mode,label,row['slot'],row['focal'],row['motion'],flush=True)

    def aim():
        actor.locator('#arena-view').hover()
        mouse.down(button='right')
        actor.wait_for_function("document.querySelector('#stage').hasAttribute('data-scoped')")

    def equip():
        actor.locator('#loadout-toggle').click()
        actor.locator('#loadout [data-slot="27"]').click()
        seen(27)
        focus(actor)
        actor.wait_for_timeout(350)

    seen(19)
    equip()
    capture('open',27,False,True)
    aim()
    capture('aim',27,True,True)
    mouse.up(button='right')
    capture('released',27,False)
    aim()
    capture('switchAim',27,True)
    capture('switched',19,False,True,switch=True)
    mouse.up(button='right')
    equip()
    aim()
    keys.press('Escape')
    actor.locator('#resume').wait_for(state='visible')
    assert not actor.locator('#stage[data-scoped]').count()
    mouse.up(button='right')
    actor.locator('#resume').click()
    capture('resumed',27,False)
    aim()
    capture('preDrop',27,True)
    original=actor.evaluate('[state.matchId,state.roundId,mine.id,mine.team]')
    actor.evaluate('window.state=null;window.mine=null;window.rival=null;ws.close()')
    peer.wait_for_function('state.activeCount===1 && state.heldCount===1')
    actor.locator('#reconnect-game').wait_for(state='visible')
    assert not actor.locator('#stage[data-scoped]').count()
    mouse.up(button='right')
    actor.locator('#reconnect-game').click()
    actor.wait_for_function("window.state?.phase==='playing' && state.activeCount===2 && mine?.activeSlot===27")
    assert actor.evaluate('[state.matchId,state.roundId,mine.id,mine.team]')==original
    seen(27)
    focus(actor)
    capture('reconnected',27,False)
    aim()
    ammo=actor.evaluate('mine.longAmmo.loaded')
    capture('shot',27,True,True,fire=True)
    assert actor.evaluate('mine.longAmmo.loaded')==peer.evaluate('rival.longAmmo.loaded')==ammo-1
    mouse.up(button='right')
    seen(27)
    capture('settled',27,False)
    capture('returned',19,False,switch=True)
    return dict(frames=frames,photos=photos,ammo=[ammo,ammo-1],sameSeat=True)


def exercise(browser, url, sink, output):
    from dispatch_mail import register
    from safestop_audio import enter, ready
    errors=[]
    tabs=[]
    for name,method in [('Copper','link'),('Willow','code')]:
        page=browser.new_page(viewport=dict(width=1280,height=800))
        page.set_default_timeout(9500)
        page.on('pageerror',lambda _:errors.append('browser error'))
        page.on('response',lambda r:errors.append('server error') if r.status>=500 else None)
        page.add_init_script('('+WATCH+')()')
        register(page,url,sink,name,method)
        enter(page,'TELESCOPE',name)
        if not tabs:
            page.locator('#inspect-waiting').wait_for(state='visible')
        tabs.append(page)
    peer,actor=tabs
    for page in tabs:
        page.wait_for_function("window.state?.phase==='playing' && state.activeCount===2 && state.roomConfig.world==='yerevan'")
        ready(page)
    actor.evaluate(OBSERVE)
    runs={mode:trial(actor,peer,output,mode) for mode in ('normal','reduced')}
    assert not errors and sink.messages.empty()
    return dict(chrome=browser.version,runs=runs,world='yerevan')


def run(server, output, software):
    from dispatch_stage import reopen
    from dispatch_mail import mailbox
    from verify_web_package import local_game, environment, hashes
    from playwright.sync_api import sync_playwright

    assert read(server/'verification.json')['sha256']==read(REFERENCE)['sha256']
    output.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as folder:
        root=Path(folder)
        record,_=reopen(server,root)
        game=root/'extracted'
        original=hashes(game)
        with mailbox() as sink, local_game(root,game,environment(root),
                local_smtp_port=sink.server_address[1]) as conn, sync_playwright() as pw:
            options=['--mute-audio']+(['--disable-webgl'] if software else [])
            with pw.chromium.launch(channel='chrome',args=options) as browser:
                result=exercise(browser,'http://127.0.0.1:'+str(conn.port),sink,output)
        assert hashes(game)==original
    result['archive']=record['sha256']
    (output/'result.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())


def verify(folder,renderer):
    report=read(folder/'result.json')
    assert report['archive']==read(REFERENCE)['sha256'] and report['world']=='yerevan'
    runs=report['runs']
    assert set(runs)=={'normal','reduced'}
    for offset,mode in enumerate(('normal','reduced')):
        run=runs[mode]
        assert run['ammo']==[5-offset,4-offset] and run['sameSeat']
        photos={k:digest(folder/(mode+'-'+k+'.jpg')) for k in ('open','aim','shot','switched')}
        assert run['photos']==photos and len(set(photos.values()))==4
        frames=run['frames']
        labels=['open','aim','released','switchAim','switched','resumed','preDrop','reconnected','shot','settled','returned']
        assert set(frames)==set(labels)
        w,h=frames['open']['size']
        x,y,r=w/2,h/2,min(w,h)*.47
        expected=[[x-r,y],[x+r,y],[x,y-r],[x,y+r]]
        assert w>0 and h>0
        for label in labels:
            frame=frames[label]
            aim=label in ('aim','switchAim','preDrop','shot')
            assert frame['size']==[w,h] and frame['renderer']==renderer
            assert frame['yaw']==frames['open']['yaw'] and frame['reduced']==(mode=='reduced')
            assert frame['slot']==(19 if label in ('switched','returned') else 27)
            assert frame['sequence']==offset+int(label in ('shot','settled','returned'))
            assert frame['draws']==int(not aim) and frame['cross']==(expected if aim else [])
            assert math.isclose(frame['focal'],min(.77*w,1.25*h)*(3 if aim else 1))
            if aim:
                assert 'angle' not in frame
            elif label in ('switched','returned') and mode=='normal':
                assert math.isclose(frame['angle'],-.12,abs_tol=1e-6)
            else:
                assert frame['angle']==0
            if label=='shot' and mode=='normal':
                assert frame['motion']>0 and frame['scale']>1
            else:
                assert frame['motion']==0 and frame['scale']==1
    print('Verified',renderer,'3x optics, centered reticles, switches, returns and two motion preferences.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--software',action='store_true',help='Exercise the software world renderer')
    parser.add_argument('--server',type=Path,help='Directory with the internal ZIP and verification.json')
    parser.add_argument('--out',type=Path,help='Fresh output directory for a live run')
    args=parser.parse_args()
    if not __debug__ or bool(args.server)!=bool(args.out):
        parser.error('Enable assertions and supply both --server and --out for a live run')
    if args.server:
        run(args.server.resolve(),args.out,args.software)
        verify(args.out,'software' if args.software else 'webgl')
    else:
        verify(OUT,'webgl')
        verify(OUT/'software','software')
