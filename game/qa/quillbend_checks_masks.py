"""Compare paired Ink Junction sightlines and actors around the Book walk rail."""
from pathlib import Path
import json
import math
from sys import argv
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from moonwake_regression import fields
from pinion_regression_lane import SETUP
from sunplume_checks import GATE, STRIDE

BODY = GATE.replace('return draw.apply(this,args);', 'draw.apply(this,args); return [];').replace(
    'const y=view.floorAt.heightAt(x,z);','const y=0;')
assert BODY != GATE and 'return []' in BODY and 'const y=0;' in BODY

# Accept contact with a collision boundary. The original stalled corner lies on it.
SETUP_INK = SETUP.replace('yerevan','melbourne').replace('gap<=.45','gap<.45-1e-8').replace('Math.abs(y)<.04','Math.abs(y)<.09')
GROUPS = {
    'turn': [((x,18.95),(-13.4,14.85)) for x in
             (-14.045,-13.99,-13.945,-13.8,-13.55,-13.4)] +
            [((-19.15,20.2),(x,20.2)) for x in (-13.4,-13.55)] +
            [((-19.3,14.85),(x,20.2)) for x in (-13.4,-13.55)] +
            [((-13.4,z),(-15.48,19.14)) for z in (14.85,15.55,16,17,18.5,19.4)] +
            [((-13.4,z),(-19.3,14.85)) for z in (14.85,15.55,16,17,18.5,19.4)],
    'step': [((-13.4,far),(-13.4+side,near+dz)) for far,near in [(20.2,14.85),(14.85,20.2)]
             for side in (0,.32) for dz in (-.66,-.35,0,.35,.66)],
    'tram': [((x,-24.65),(x,-12.1)) for x in (-21.72,-21.15,-20.92,-20.8,-20.7,-19.5,-18.2,-17.86)] +
            [((-22.05,-18.5),(-21.3,z)) for z in (-2.3,1,3.35)],
    'cabinet': [((x,10.6),(x,14.6)) for x in (-1.8,-1.45,-1.26,-.25,.77,.95,1.08,1.37)] +
               [((x,-18.2),(x,-16.08)) for x in (-8.6,-8.25,-7.85,-7.52,-7.3)],
    'signal': [((x,19),(x,27.1)) for x in (.8,1.2,1.53,3,4.53,4.8,5.12)],
    'cover': [((x,z-1.25),(x,z+1.25)) for z,xs in
              ((-15,(-6.9,-5.5,-4.05)),(15,(2.4,4,5.62)),(-8,(1.88,4,6.14)),
               (-22.125,(7.64,8.375,9.05)),(-20,(-8.52,-8.38,-8.25))) for x in xs]
}


def collect(page,feed):
    points = sorted({point for ab in GROUPS.values() for pair in ab for point in pair})
    report = page.evaluate(SETUP_INK,points)
    assert report['revision']==feed['mapRevision']
    loc={(r['x'],r['z']):r for r in report['floor']}
    result={}
    def test(key,a,b,team,standing,walk=None):
        camera=fields(a,'x','y','z')
        camera.update(y=0,id='observer',crouching=not standing,yaw=math.atan2(b['x']-a['x'],b['z']-a['z']))
        targets=[dict(**fields(b,'x','z'),crouching=c) for c in (False,True)]
        amount,phase = walk or [0,0]
        config=dict(camera=camera, targets=targets, model='fitter' if walk else 'wayfinder',
                    slot=19,targetTeam=team,amount=amount,phase=phase,
                    heading=b['yaw'] if walk else camera['yaw']+math.pi)
        samples=page.evaluate(BODY,config)['samples']
        assert key not in result and len(samples)==6
        assert all(t['silhouette']>0 and 0<=t['visible']<=t['silhouette'] and
                   len(t['visibleHash'])==64 and len(t['fullHash'])==64 for t in samples)
        result[key]=dict(config=config,samples=samples)

    for name,pairs in GROUPS.items():
        for i,(a,b) in enumerate(pairs):
            for team,source,target in [('amber',a,b),('cyan',b,a)]:
                for stance in 'SC':
                    test(f'{name}/{i}/{team}/{stance}',loc[source],loc[target],team,stance=='S')
    report["rails"] = page.evaluate("view.scene.meshes.filter(m=>m.id==='ink-quill').map(m=>m.faces.length)")
    page.evaluate("async()=>{window.GateMotion=(await import('/rival-motion.js')).RivalMotion}")
    for race in feed['assignments']:
        for src,dst in [('cyan','amber'),('amber','cyan')]:
            positions=[[f['tick'],*(f[dst][key] for key in ('x','y','z'))] for f in race['samples']]
            gait=page.evaluate(STRIDE,positions)
            assert len(gait)==61 and max(a for a,b in gait)>0
            for f in race['samples']:
                tick=f['tick']
                test(f"opening/{race['cyanMark']}/{src}/{tick}",f[src],f[dst],dst,True,gait[tick])
    report['results']=result
    return report


def run(url, root, edition):
    feed=json.loads((root/f'ink/sealed/{edition}-ink-contact.json').read_bytes())
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        page=chrome.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        report=collect(page,feed)
    write(root/(edition+'-masks.json'),report)
    print('Verified actor controls:',len(report['results'])*6,report['revision'][:12])


if __name__=='__main__':
    run(argv[1],Path(argv[2]),argv[3])
