"""Frostwheel local actors and moving doorway crossfire at high, medium and low detail."""
from pathlib import Path
from sys import argv
import math
import json
from moonwake_regression import fields
from quillbend_checks_masks import BODY, SETUP_INK, OPEN, STRIDE, write, sync_playwright

# The collision bodies occupy y=0 on these flat spots. The art floor includes raised tiles.
SETUP = SETUP_INK.replace('melbourne','montreal').replace('Math.abs(y)<.09','Math.abs(y)<.28')
ACTOR = BODY.replace('const y=0;', 'const y=config.base;')
GROUPS={
    'stand': [((x,8.85),(x,12.45)) for x in (20.1,20.5,21.27,21.52,21.58,21.8,22.04,22.55)]
        + [((22.55,z),(x,11.71)) for x in (20.18,21.08) for z in (9.35,10.5,11.35)],
    'bench': [((x,9.5),(x,14.0)) for x in (22.55,23.4,23.84,23.95,23.98,24.05,24.3,24.5)]
        + [((21.1,12.1),(23.49,z)) for z in (10.65,11.88,12.95)],
    'arch': [((x,4.85),(x,8.95)) for x in (20.25,20.43,20.51,21.15,22.15,22.65,23.77,23.84,24.05)],
    'yard': [((x,14.4),(x,18.6)) for x in (21.75,22.45,22.63,22.67,23.13,23.62,24.06,24.49)]
        + [((23.62,14.6),(x,18.6)) for x in (19.8,20.95,21.5,21.85,22.3,24.9,25.5)]
        + [((22.55,13.35),(x,18.6)) for x in (22.3,23.62,24.5)],
    'return': [((x,18.6),(23.62,16.5)) for x in (19.8,20.8,21.8)]
        + [((x,18.6),(23.5,15.1)) for x in (21.1,21.9,22.5,23.62)],
    'arrows': [((23.62,16.5),(x,z)) for x in (23.22,23.62,24.02) for z in (19.05,19.6,20.15)]
        + [((12.25,22.55),(x,19.5)) for x in (16.03,16.10,16.175)]
        + [((23.62,z),(11.95,z)) for z in (18.71,19.46,19.5,19.56,19.6,19.8,20.2)],
    'studio': [((x,18.6),(x,22.66)) for x in (6.75,6.93,6.97,7.55,8.5,9.01,9.09,9.75)]
        + [((10.55,z),(13.65,z)) for z in (21.49,21.62,22.05,22.66,23.08,23.55,23.61)]
        + [((8.5,22.66),(x,18.6)) for x in (6.9,7.8,9.17,9.9)]
}
PAIRS={f'{name}/{i}':pair for name,items in GROUPS.items() for i,pair in enumerate(items)}

SOFTWARE="""async () => {
  const {SoftwareWorld}=await import('/world-renderer.js');
  const {worldTriangles}=await import('/depot-renderer.js');
  const c=document.createElement('canvas');
  c.width=480;c.height=270;
  const ctx=c.getContext('2d');
  const sw=new SoftwareWorld(worldTriangles(view.scene,'montreal'));
  window.frostActor=async config=>{
    const camera=config.camera, result=[];
    for(const target of config.targets){
      const rival={...target,id:'target',modelId:config.model,y:config.base,yaw:config.heading,team:config.targetTeam,
        grounded:true,walkAmount:config.amount,walkPhase:config.phase,activeSlot:config.slot};
      sw.draw(ctx,camera,[rival],camera.yaw,4500,337.5,cornerEye(camera),[],view.floorAt.heightAt);
      const raw=new Uint8Array(sw.depth.length);
      let visible=0;
      for(let j=0;j<raw.length;j++)visible+=(raw[j]=sw.depth[j]>sw.staticDepth[j]);
      const hash=await crypto.subtle.digest('SHA-256',raw);
      result.push({visible,sha256:Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('')});
    }
    return result;
  }
}"""

TICKS={
    ('c7','a2'): (341,342,343,346,350,381,382,435,436,510,511,535,536,604,605),
    ('c8','a2'): (493,494,495),
    ('c5','a5'): (512,513,514),
}


def collect(page,feed):
    points=sorted({p for pair in PAIRS.values() for p in pair})
    report=page.evaluate(SETUP,points)
    assert report['revision']==feed['mapRevision']
    page.evaluate(SOFTWARE)
    page.evaluate("async()=>{window.GateMotion=(await import('/rival-motion.js')).RivalMotion}")
    rows=report['results']={}
    def examine(key,a,b,team,crouched,walk=None):
        yaw=math.atan2(b['x']-a['x'],b['z']-a['z'])
        camera=dict(**fields(a,'x','y','z'),yaw=yaw,crouching=crouched,id='observer')
        targets=[dict(**fields(b,'x','z'),crouching=c) for c in (False,True)]
        amount,phase=walk or (0,0)
        config=dict(camera=camera,targets=targets,model='fitter' if walk else 'wayfinder',
                    base=b['y'],slot=19,targetTeam=team,amount=amount,phase=phase,
                    heading=b.get('yaw',yaw+math.pi))
        webgl=page.evaluate(ACTOR,config)['samples']
        canvas=page.evaluate('config=>frostActor(config)',config)
        assert key not in rows and len(webgl)==6 and len(canvas)==2
        assert all(s['silhouette']>0 and s['visible']<=s['silhouette'] for s in webgl),key
        rows[key]=dict(config=config,webgl=webgl,canvas=canvas)
    for name,pair in PAIRS.items():
        a,b=[dict(x=x,y=0,z=z) for x,z in pair]
        for team,p,q in [('amber',a,b),('cyan',b,a)]:
            for stance in 'SC':
                examine(f'{name}/{team}/{stance}',p,q,team,stance=='C')
    for race in feed['assignments']:
        frames=race['samples']
        seats=tuple(frames[0][t]['id'] for t in ('cyan','amber'))
        if seats not in TICKS:continue
        for team,opponent in [('cyan','amber'),('amber','cyan')]:
            positions=[[f['tick'],*(f[opponent][key] for key in ('x','y','z'))] for f in frames]
            gait=page.evaluate(STRIDE,positions)
            assert len(gait)==len(frames)
            for t in TICKS[seats]:
                frame=frames[t]
                assert frame['tick']==t
                key=f"race/{'-'.join(seats)}/{race['cyanMark']}/{team}/{t}"
                examine(key,frame[team],frame[opponent],opponent,False,gait[t])
    assert len(rows)==4*(len(PAIRS)+sum(map(len,TICKS.values())))
    return report


def run(url,root,nav,stage):
    feed=json.loads((nav/f'{stage}-frostwheel-contact.json').read_bytes())
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        page=chrome.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        result=collect(page,feed)
        write(root/(stage+'-masks.json'),result)
    print('Frostwheel',stage,len(result['results']),'paired poses',len(result['floor']),'floor samples')


if __name__=='__main__':
    if argv[1]=='fixtures':
        write(Path(argv[2]),PAIRS)
    else:
        run(argv[1],Path(argv[2]),Path(argv[3]),argv[4])
