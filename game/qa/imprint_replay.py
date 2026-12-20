"""Reconstruct the two C2 trajectories at a common game camera. Only positions come from the controller."""
import argparse
import gzip
import json
import math
from pathlib import Path
from playwright.sync_api import sync_playwright

from clasp_views import start,save
from frontline_render_check import write

HERE=Path(__file__).resolve().parents[1]/'verification/arda-worlds/imprint'
CAMERA=dict(x=-25.22,y=0,z=-16.87,yaw=2.57)
TICKS=(300,311,318,328,340,354)
DRAW="""({camera,actor,tick})=>{
    const player={id:'observer',team:'amber',modelId:'wayfinder',activeSlot:19,...camera};
    const time=4500+(tick-300)*50;
    view.depot.lastView=null;
    view.movement.reset();
    view.heldDevice.draw=()=>{};
    view.render(player,[actor],player.yaw,time,true,[],[],[],null);
    if(view.canvas.width!==640||view.canvas.height!==360||view.depot.gl.getError())throw Error('Lost WebGL');
    return view.canvas.toDataURL('image/png').split(',')[1];
}"""


def capture(browser,url,out,stage):
    records=json.loads(gzip.decompress((HERE/f'routes/{stage}-departure.json.gz').read_bytes()))
    run=next(c for c in records['cases'] if c['west'] and c['entry']=='south' and c['z']==-20.75)
    log={p['tick']:p for p in run['log']}
    page,revision=start(browser,url)
    result=dict(revision=revision,server=records['serverSha256'],first=run['first'],frames={})
    distance=0
    for tick in range(300,355):
        p,q=log[tick],log[tick-1]
        dx,dz=p['x']-q['x'],p['z']-q['z']
        stride=math.hypot(dx,dz)
        distance+=stride
        if tick not in TICKS:
            continue
        actor=dict(id='c2',team='cyan',modelId='wayfinder',activeSlot=19,
                   deviceKey='m4a4',activeSkinId='m4a4-base',grounded=True,
                   x=p['x'],y=0,z=p['z'],yaw=-math.pi/2,isMoving=stride>.01,
                   walkAmount=min(1,stride/.24),walkPhase=distance*4.5,spawnSequence=1)
        data=page.evaluate(DRAW,dict(camera=CAMERA,actor=actor,tick=tick))
        frame=dict(x=p['x'],z=p['z'])
        save(out,f'{stage}-{tick}',data,frame)
        result['frames'][tick]=frame
    page.close()
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('old')
    cli.add_argument('new')
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        before=capture(browser,args.old,args.output,'before')
        after=capture(browser,args.new,args.output,'after')
    assert before['revision']==after['revision'] and before['first']==354 and after['first']==328
    assert before['frames'][300]==after['frames'][300]
    assert before['frames'][328]['sha256']!=after['frames'][328]['sha256']
    write(args.output/'walk.json',dict(camera=CAMERA,hz=20,before=before,after=after))
    print('Reconstructed both routes at',TICKS)
