"""Real delivery to 8v8 handoff. Same page, isolated account, temporary server data."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json

from playwright.sync_api import sync_playwright, expect
from frontline_load_check import register
from goldtrace_tug import STOPS, ROUTE
from sailframe_checks import serve

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/tuglight/routes'

# Observe the published scene callback in place. Never write to a player object.
TRACE="""async()=>{
    const {ArenaView}=await import('/arena.js'),render=ArenaView.prototype.render;
    const track=window.track={renders:0,full:0,signals:0,faces:0,activeCallbacks:0,
        inspect:false,activeViews:0,samples:[]};
    let start,previous;
    const positions=new Map();
    ArenaView.prototype.render=function(...args){
        const [self,players,yaw,now,active]=args;
        const match=active && this.layout?.world==='harbor';
        const scene=this.scene;
        const original=scene?.viewFaces;
        let amount=0,count=0;
        if(original){
            scene.viewFaces=function(camera,eye,context){
                const result=original.call(this,camera,eye,context);
                if(context.active!==active)throw Error('Mode mismatch');
                count++;amount+=result?.length||0;
                return result;
            };
        }
        let result;
        try{result=render.apply(this,args)}finally{if(original)scene.viewFaces=original}
        if(this.canvas.id==='inspect-view'){
            track.inspect=true;
            track.visit={x:self.x,z:self.z,tag:!!self.tugWater,faces:amount,zoom:this.exploreMagnified};
            track.revision=this.layout.mapRevision;
        }
        if(match){
            if(track.revision!==this.layout.mapRevision)throw Error('Changed map');
            track.renders++;
            if(scene)track.activeViews++;
            track.activeCallbacks+=count;
            if(self.tugWater || players.some(p=>p.tugWater))track.signals++;
            track.faces+=amount;
            if(players.length===16){
                start??=now;
                track.full++;
                if(previous==null || now-previous>=100){
                    const slots=players.map(p=>p.activeSlot);
                    let moving=0;
                    for(const p of players){
                        const earlier=positions.get(p.id);
                        if(earlier && earlier.spawn===p.spawnSequence && Math.hypot(earlier.x-p.x,earlier.z-p.z)>.01) moving++;
                        positions.set(p.id,{x:p.x,z:p.z,spawn:p.spawnSequence});
                    }
                    track.samples.push({ms:Math.round(now-start),x:self.x,z:self.z,spawn:self.spawnSequence,
                      count:players.length,bots:players.filter(p=>p.isBot).length,
                      moving,slots:[...new Set(slots)]});
                    previous=now;
                }
            }
        }
        return result;
    };
}"""


def run(browser,origin,stage):
    page=browser.new_page(viewport=dict(width=1120,height=790))
    page.set_default_timeout(14000)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    register(page,origin)
    page.goto(origin+'/?world=harbor',wait_until='domcontentloaded')
    pick=page.locator
    if pick('#arda-intro-skip').is_visible():
        pick('#arda-intro-skip').click()
    expect(pick('#world')).to_have_value('harbor')
    pick('#player-name').fill('WaveWalker')
    page.evaluate(TRACE)
    expect(pick('#inspect-lobby')).to_have_attribute('data-world-key','harbor')
    pick('#inspect-lobby').click()
    expect(pick('#inspect-story')).to_have_text('Follow the sand')
    pick('#inspect-story').click()
    for step,text,secondary in ROUTE[:4]:
        control=pick('#inspect-story-other' if secondary else '#inspect-story')
        expect(control).to_have_text(text)
        control.click()
        _,x,z,_,phase=STOPS[step]
        expect(pick('#inspect-signal')).to_have_attribute('data-stage',phase)
        page.wait_for_function('([x,z])=>track.visit.zoom && Math.hypot(track.visit.x-x,track.visit.z-z)<1e-5',arg=[x,z])
    expect(pick('.pilot-water').first).to_be_visible()
    delivery=page.evaluate('track.visit')
    print(stage,'before exit',delivery,flush=True)
    # Exit directly while Water is still displayed. Do not lower the flag or reload.
    pick('#inspect-close').click()
    pick('#new-code').click()
    pick('#panorama-mode-menu summary').click()
    pick('[name="gameMode"][value="gun-game"]').check()
    pick('#team-size').select_option('8')
    pick('#join').click()
    expect(pick('#inspect-waiting')).to_be_visible()
    pick('#match-help').click()
    pick('#room-command').fill('bot add 15')
    pick('#run-command').click()
    expect(pick('#manual-return')).to_be_visible()
    pick('#manual-return').click()
    expect(pick('#bot-count')).to_have_text('15')
    pick('#arena-view').focus()
    for keys,ms in [(('w',),900),(('a',),850),(('s','ArrowRight'),1100),(('d',),1100),(('w',),1150)]:
        for key in keys:
            page.keyboard.down(key)
        page.wait_for_timeout(ms)
        for key in keys:
            page.keyboard.up(key)
    result=page.evaluate('track')
    pick('#leave').click()
    assert not errors,errors
    page.close()
    print(stage,'ms',result['samples'][-1]['ms'],'moving',max(s['moving'] for s in result['samples']),'full',result['full'],'active',result['renders'],'signals',result['signals'],'faces',result['faces'],flush=True)
    return dict(result,delivery=delivery,chrome=browser.version)


def check(stage,data):
    assert data['inspect'] and data['full']>=45 and len(data['samples'])>=20
    assert data['delivery']['tag']==(stage=='after') and data['delivery']['faces']==(20 if stage=='after' else 0)
    assert data['activeCallbacks']==(data['activeViews'] if stage=='after' else 0)
    assert not data['signals'] and not data['faces']
    assert all(s['bots']==15 and s['count']==16 for s in data['samples'])
    assert data['samples'][-1]['ms']>=3000 and any(s['moving'] for s in data['samples'])


def capture(stage,pub,port):
    with TemporaryDirectory(prefix='tuglight-') as tmp,serve(pub.resolve(),Path(tmp),port) as origin:
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            result=run(browser,origin,stage)
    check(stage,result)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/f'{stage}-live.json').write_bytes((json.dumps(result,separators=(',',':'))+'\n').encode())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=('before','after'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    name,port=('goldtrace',7280) if args.stage=='before' else ('tuglight',7281)
    capture(args.stage,args.publication or Path(f'.local-check/{name}-live'),args.port or port)
