"""Replay both directions and rosters at the 236 Wellmark samples, plus the early #20 approach."""
from collections import Counter
from pathlib import Path
import gzip
import json
import math
import sys

from playwright.sync_api import sync_playwright
from drawell_sight import FRAME, start
from moonwake_regression import digest
from springseal_edges import MOTION

ARCHIVE = Path(__file__).resolve().parents[1]/'verification/arda-worlds'
# Drawell retains other players' depth while rendering only the target's alpha.
# Retain WebGL alpha per pixel and all Canvas depth differences including centre subsamples.
MEASURE = FRAME.split("    const full=frame(),result={};")[0].replace(
    "reader.drawImage(canvas,0,0);","").replace(
    "return reader.getImageData(0,0,width,height).data;","").replace(
    "result.add((height-1-Math.floor(at/width))*width+at%width);",
    "result.add(((height-1-Math.floor(at/width))*width+at%width)*256+rgba[i]);").replace(
    "out.add(at<0?i:(f.top+Math.floor(at/f.stride))*w+f.left+at%f.width);",
    "out.add(i);") + """
    const id=targets[0],compact=mask=>Array.from(mask).sort((a,b)=>a-b);
    if(gpu) return [compact(alpha(id,null)),compact(alpha(id,id))];
    frame(id);
    const other=view.software.depth.slice();
    frame(null,null);
    const equipped=compact(depth(other));
    frame(null,id);
    return [equipped,compact(depth(other))];
  }finally{
    view.depot=r;rig.draw=draw;view.heldDevice.draw=held;
    view.software=null;window.omitProp=null;
  }
}"""


def probes(page, ledger, stage):
    data=json.loads((ARCHIVE/'wellmark/native/after-reopening.json').read_bytes())
    assert len(data['samples'])==236 and data['acceptedShots']==944
    xyz=json.loads(gzip.decompress((ARCHIVE/'springseal/routes/poses.json.gz').read_bytes()))
    spawn=xyz['policies']['contact']['samples'][0]['players']
    assert len(spawn)==16
    feeds={}
    for mode in ('contact','parked'):
        packet=json.loads((ledger/f'{stage}-salt-{mode}.json').read_bytes())
        for case in packet['assignments']:
            frames=case['samples']
            a=frames[0]
            key=(a['cyan']['seat'],a['amber']['seat'],case['cyanMark']+case['amberMark'],mode)
            feeds[key]=frames
    gait={}
    def seats(fixture,tick):
        if fixture not in gait:
            source=[]
            if fixture[:3]==(5,2,'BA'):
                source=[dict(tick=f['tick'],players=f['players'])
                        for f in xyz['policies'][fixture[3]]['samples']]
            else:
                for f in feeds[fixture]:
                    people=dict(spawn)
                    for side in ('cyan','amber'):
                        p=f[side]
                        people[p['id']]={**spawn[p['id']],**p,'modelId':p['model']}
                    source.append(dict(tick=f['tick'],players=people))
            gait[fixture]=page.evaluate(MOTION,source)
        return gait[fixture][str(tick)]
    def view(key,players,tick,observer,target,recipient):
        me=players[observer]
        rival=players[target]
        camera=dict(me,yaw=math.atan2(rival['x']-me['x'],rival['z']-me['z']))
        for room in ('duel','occupied'):
            actors=[rival] if room=='duel' else [p for k,p in players.items() if k!=observer]
            yield f'{key}/{observer}/{room}',dict(camera=camera,actors=actors,timeMs=4500+tick*1000/60),target,recipient.get(room)
    for r in data['samples']:
        c,a,m,p,t=(r[k] for k in ('cyan','amber','marks','policy','tick'))
        players=seats((c,a,m,p),t)
        ca,am=f'c{c}',f'a{a}'
        assert all(abs(players[am][k]-r['amber'+k.upper()])<1e-7 for k in 'xyz')
        for observer,target,direction in ((ca,am,'cyan'),(am,ca,'amber')):
            victims={room:r[room][direction+'Recipient'] for room in ('duel','occupied')}
            yield from view(f'{ca}-{am}/{m}/{p}/{t}',players,t,observer,target,victims)
    for t in range(10,17):
        players=seats((5,2,'BA','contact'),t)
        for observer,target in [('a2','c5'),('c5','a2'),('a2','c2'),('c2','a2')]:
            yield from view(f'shelf20/{observer}-{target}/{t}',players,t,observer,target,{})


def capture(url,ledger,stage,lane=0,workers=1):
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,revision=start(browser,url,True)
        rows=list(probes(page,ledger,stage))
        assert len(set(k for k,*_ in rows))==len(rows)==1000
        assert revision==json.loads((ledger/f'{stage}-salt.json').read_bytes())['mapRevision']
        results={}
        secondary=[("intercept/"+k,q,victim,victim) for k,q,target,victim in rows
                   if victim and victim!=target]
        assert all(any(p["id"]==v for p in q["actors"]) for k,q,v,w in secondary)
        for gpu in (True,False):
            renderer='webgl' if gpu else 'canvas'
            for k,q,target,victim in (rows+secondary)[lane::workers]:
                masks=page.evaluate(MEASURE,dict(q=q,targets=[target],width=480,height=270,gpu=gpu))
                row=results.setdefault(k,dict(target=target,victim=victim))
                row[renderer]=[dict(count=len(x),sha256=digest(x)) for x in masks]
            print(stage,renderer,len(results),'paired masks captured',flush=True)
        return dict(revision=revision,poseSha256=digest(rows),rows=results)


def compare(root,revisions):
    a,b=[json.loads((root/f'{stage}-masks.json').read_bytes()) for stage in ('before','after')]
    assert [a['revision'],b['revision']]==revisions and a['poseSha256']==b['poseSha256']
    assert a['rows'].keys()==b['rows'].keys() and len(a['rows'])>=1000
    result={}
    for sweep in ('reopening','shelf20','intercept'):
        keys=[k for k in a['rows'] if (k.split('/')[0] if k.startswith(('shelf20/','intercept/')) else 'reopening')==sweep]
        if sweep!='intercept':
            assert len(keys)==(944 if sweep=='reopening' else 56)
        stats=Counter()
        differences={}
        for key in keys:
            u,v=a['rows'][key],b['rows'][key]
            assert u['target']==v['target'] and u['victim']==v['victim']
            for renderer in ('webgl','canvas'):
                for name,x,y in zip(('equipped','body'),u[renderer],v[renderer],strict=True):
                    metric=f'{renderer}/{name}'
                    if y['count']:
                        stats[metric]+=1
                    if x!=y:
                        differences.setdefault(key,{})[metric]=[x['count'],y['count']]
        assert not differences, list(differences.items())[:8]
        result[sweep]=dict(poses=len(keys),visible=stats,changes=differences)
    return dict(**result,size=[480,270],poseSha256=a['poseSha256'],resultsSha256=digest(b['rows']))


if __name__=='__main__':
    url,ledger,stage,out=sys.argv[1:5]
    workers=int(sys.argv[5]) if len(sys.argv)>5 else 1
    assert 1<=workers<=4
    if workers==1:
        result=capture(url,Path(ledger),stage)
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=workers) as pool:
            shards=[pool.submit(capture,url,Path(ledger),stage,i,workers) for i in range(workers)]
            result=shards[0].result()
            for shard in shards[1:]:
                part=shard.result()
                assert part['revision']==result['revision'] and part['poseSha256']==result['poseSha256']
                assert not result['rows'].keys() & part['rows'].keys()
                result['rows'].update(part['rows'])
    Path(out).write_text(json.dumps(result),encoding='utf-8')
