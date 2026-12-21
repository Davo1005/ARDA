"""Compare the visible muzzle and the first rendered tracer in a controlled replay."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from playwright.sync_api import sync_playwright
import roundtrip_effects
import verify_web_package as package
import wickflash_edges as w

ROOT=QA.parent/'verification/arda-worlds'


# Use the exact slot, source position, target and receipt from an occupied room.
# Set a side camera and vary the preceding unsmoothed pose for repeatability.
RENDER="""async ([row,action,age,save,patched])=>{
  const {RemotePlayers}=await import('/rival-motion.js');
  const {longEmitterTip}=await import('/world-renderer.js');
  const {eyeHeight}=await import('/movement-stance.js');
  const {canvas,movement,longEmitterFeedback:feed}=view;
  const peers=new RemotePlayers(),log=[];
  const source=row.now.find(p=>p.lastLongUse), use=source.lastLongUse;
  const old=row.prior.find(p=>p.id===source.id);
  const self={...row.now.find(p=>p.id==='c4'),x:source.x-3.45,z:source.z+.4,activeSlot:35,
    activeSkinId:null,deviceKey:'chroma-crescent',longAmmo:null};
  self.yaw=Math.atan2(source.x-self.x,source.z-.12-self.z);
  if (action==='turn') old.yaw-=1.35;
  if (action==='jump') {
    old.grounded=source.grounded=false;
    source.y=.22;
  }
  if (action==='sprint') old.sprinting=source.sprinting=true;
  old.z += action==='sprint' ? .36 : .27;
  canvas.style.cssText='width:1120px;height:630px;display:block';
  const t=5100;
  view.heldDevice.observe(null,t-100);
  movement.reset();
  feed.reset();
  // Mirror the game client's binding. Both versions use their packaged MovementView.
  if(patched)movement.onPeers=(p,now)=>feed.presentPeers(p,now);
  const observed=movement.peers;
  let pose;
  movement.peers=function(...args){
    const group=observed.apply(this,args);
    pose=group.find(p=>p.id===source.id);
    return group;
  };
  const sample=(players,now)=>{
    peers.observe(players,self.id,now,[],'round');
    feed.update({roundId:'round',phase:'playing',players},self.id,{play:k=>log.push(k)},now);
  };
  const draw=(players,now)=>{
    const cameraGroup=peers.sample(players,now);
    view.render(self,cameraGroup,self.yaw,now,true,[],[],[],null);
  };
  sample([self,old],t-50);
  draw([self,old],t-50);
  sample([self,source],t);
  draw([self,source],t+age);
  const {width,height}=canvas;
  const picture=save?canvas.toDataURL('image/webp',.97).split(',')[1]:null;
  const tip=longEmitterTip(pose,t+age,view.floorAt.heightAt);
  const shot=feed.shots[0];
  const from=shot.from.slice(),to=shot.to.slice();
  const project=([x,y,z])=>{
    const c=Math.cos(self.yaw),s=Math.sin(self.yaw),dx=x-self.x,dz=z-self.z;
    const depth=dx*s+dz*c,scale=Math.min(width*.77,height*1.25)/depth;
    return [width/2+(dx*c-dz*s)*scale,height/2-(y-eyeHeight(self))*scale];
  };
  const dist=(a,b)=>Math.hypot(...a.map((n,i)=>n-b[i]));
  const a=project(tip), b=project(from);
  const gap=dist(tip,from), pixels=dist(a,b);
  const matches=(lhs,rhs)=>JSON.stringify(lhs)===JSON.stringify(rhs);
  if(!matches(to,[use.x,use.y,use.z])||feed.shots.length!==1||width!==1120||height!==630)
    throw Error('Invalid replay state');
  if(![a,b].every(([x,y])=>x>=0&&x<width&&y>=0&&y<height))throw Error('Offscreen');
  if(!matches(log,use.outcome==='hit'?['pulse','long-hit']:['pulse']))throw Error('Cues');
  // The tracer must not follow the moving hand on later frames.
  sample([self,source],t+50);
  draw([self,source],t+70);
  if(!matches(from,shot.from)||!matches(to,shot.to)||feed.shots.length!==1)throw Error('Moved tracer');
  draw([self,source],t+233);
  if(feed.shots.length)throw Error('Late effect');
  movement.peers=observed;
  return {picture,slot:source.activeSlot,outcome:use.outcome,action,age,gap,pixels,tip:a,origin:b,to,
    engine:view.software?'canvas':'webgl'};
}"""


def run(browser,url,folder,fixtures,patched):
    page=browser.new_page(viewport=dict(width=1120,height=630))
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'/health')
    page.evaluate(w.b.OPEN)
    revision=page.evaluate(w.LOAD,'yerevan')
    rows={}
    for engine in ('webgl','canvas'):
        if engine=='canvas':
            page.evaluate('window.oldDepot=view.depot;view.depot=null')
        for sight in (1,3):
            for outcome in ('open','miss'):
                fixture=fixtures[f'north-walk-{outcome}-{sight}x']
                assert fixture['mapRevision']==revision
                for action in ('move','turn','jump','sprint'):
                    for age in (8,32):
                        save=age==8 and outcome=='open' and action in ('turn','sprint') and engine=='webgl'
                        row=page.evaluate(RENDER,[fixture,action,age,save,patched])
                        key=f"{engine}-{row['slot']}-{outcome}-{action}-{age}"
                        assert row['engine']==engine and key not in rows
                        assert row['outcome']==('hit' if outcome=='open' else 'miss')
                        assert row['gap']<.00001 if patched else row['gap']>.001
                        picture=row.pop('picture')
                        if picture:
                            blob=b64decode(picture)
                            (folder/(key+'.webp')).write_bytes(blob)
                            row['picture']=sha256(blob).hexdigest()
                        rows[key]=row
    page.close()
    assert not errors and len(rows)==64,errors
    return rows


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--before',action='store_true')
    args=parser.parse_args()
    package.require(__debug__,'Enable assertions')
    game=args.game.resolve()
    ref=ROOT/('sightline' if args.before else 'shoulder')
    receipt=json.loads((ref/'player.json').read_bytes())
    assert package.sha((game/package.DLL).read_bytes())==receipt['serverSha256']
    assert package.sha((game/'SHA256SUMS').read_bytes())==receipt['inventorySha256']
    client=(game/'wwwroot/client.js').read_text('utf8')
    binding='arena.movement.onPeers=(peers,now)=>arena.longEmitterFeedback.presentPeers(peers,now);'
    assert (binding in client)==(not args.before)
    args.out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        roundtrip_effects.native(game,work/'fixture')
        poses=json.loads((work/'fixture/room.json').read_bytes())
        assert poses['server']==receipt['serverSha256']
        with package.local_game(work,game,package.environment(work)) as server:
            url='http://127.0.0.1:'+str(server.port)
            with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                results=run(browser,url,args.out,poses['output'],not args.before)
                report=dict(chrome=browser.version,commit=receipt['commit'],archiveSha256=receipt['sha256'],
                            server=poses['server'],views=results)
    (args.out/'checks.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(len(results),'frames, maximum gap in pixels',max(r['pixels'] for r in results.values()))


if __name__=='__main__':
    main()
