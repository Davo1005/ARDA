"""Nightferry · repeat real Salt snapshots, rival controls and close-up views."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from larkstamp_edges import PARTS, diagnostics
from nightferry_edges_cost import SHADOW, WORLD, ART, SCENE, cameras, save
import wickflash_edges as w
from wickflash_edges import b, compare

WORK=Path('.local-check/nightferry-edges')
BASE=b.ARCHIVE/'wickflash/edges'
TAGS=('east','east-close','bend','bend-close','north','north-close','south','south-close')

# Keep all the archived controls except those on the unrelated map.
def native(package,work):
    stage="after" # Both current builds use the Wickflash feedback contract.
    w.native(package,stage,work)
    w.native(package,stage,work/'crossing',True)
    for source in (work,work/'crossing'):
        p=source/stage/'trials.json'
        all_trials=b.read(p)
        b.write(p,{k:v for k,v in all_trials.items() if v['world']==WORLD})


def individual(route):
    # Larkstamp had one rival on screen. Narrow the same omission hook to the
    # single subject under test, leaving all other actors' limbs intact.
    class IndividualRig:
        def fetch(self):
            return route.fetch()
        def fulfill(self,response,body):
            key='const partMode=window.omitPart;'
            assert body.count(key)==1
            route.fulfill(response=response,body=body.replace(key,
                'const partMode=rival.id===window.omitBoot?window.omitPart:null;'))
    diagnostics(IndividualRig())


def page_for(browser,url,probe=False):
    p=browser.new_page(viewport=dict(width=640,height=360))
    if probe:
        p.route('**/world-renderer.js*',individual)
    p.goto(url.rstrip('/')+'/health')
    p.evaluate(b.OPEN)
    return p,p.evaluate(w.LOAD,WORLD)


# Record screen support, omitting the rival's held item, limb groups and
# shadows separately. The other players retain their own depth throughout.
CONTROL=PARTS.replace('const {camera,actors,timeMs}=q;',
    'const {camera,actors,timeMs}=q;view.scoped=camera.activeSlot===27;').replace(
    'result[id]={armRgb:', '''result[id]={bodyMask:[...body].sort((a,b)=>a-b),
         fullMask:[...equipped].sort((a,b)=>a-b), armRgb:''')
CONTROL=CONTROL.replace('result[id]={bodyMask:', '''const support=(first,last)=>{
        const pixels=[];
        for(let i=0;i<first.length;i+=4){
           if(first[i]!==last[i]||first[i+1]!==last[i+1]||first[i+2]!==last[i+2])pixels.push(i>>2);
        }
        return pixels;
      };
      result[id]={armSupport:support(gear,noArms),shadowSupport:support(full,gear),bodyMask:''')
assert 'armSupport:' in CONTROL


def controls(browser,url,work):
    stage="after"
    p,revision=page_for(browser,url,True)
    gait=w.movement(p)['salt']
    records={}
    for source in (work,work/'crossing'):
        folder=source/stage
        traces=b.read(folder/'room.json')['output']
        for tag,test in b.read(folder/'trials.json').items():
            if test['policy']=='idle':
                continue
            frame=traces[tag]
            assert frame['mapRevision']==revision
            people=frame['now']
            motion=dict(gait[str(test['tick'])])
            if 'cross' in test:
                motion.update(p.evaluate(w.MOTION,frame['path'])['6'])
            for actor in people:
                actor.update({k:motion[actor['id']][k] for k in ('walkAmount','walkPhase')})
            q=dict(camera=next(a for a in people if a['id']=='a2'),
                   actors=[a for a in people if a['id']!='a2'],timeMs=4500+test['tick']*1000/60)
            for mode in w.MODES:
                args=dict(q=q,targets=['c2','c5'],width=640,height=360,gpu=mode=='webgl',probe=1)
                row=p.evaluate(CONTROL,args)['result']
                for m in row.values():
                    assert len(m['armSupport'])==m['armRgb'] and len(m['shadowSupport'])==m['shadowRgb']
                    for field in ('bodyMask','fullMask','armSupport','shadowSupport'):
                        m[field]=hashlib.sha256(json.dumps(m[field]).encode()).hexdigest()
                records[tag+'-'+mode]=row
    p.close()
    return records


def capture(stage,url,work,out):
    for path in (work,work/'crossing'):
        w.render('after',url,path,path)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p,rev=page_for(browser,url)
        directory=out/'lantern'/stage
        directory.mkdir(parents=True,exist_ok=True)
        art={}
        settings={k:cameras()[k] for k in TAGS}
        for key,png in p.evaluate(ART,settings).items():
            info=art[key]={}
            save(directory,key,png,info)
        data=dict(revision=rev,scene=p.evaluate(SCENE,True),atlas=p.evaluate(SHADOW),art=art)
        p.close()
        data['actors']=controls(browser,url,work)
        b.write(work/'evaluation.json',data)
        print('Actors',stage,len(data['actors']),flush=True)


def seal(out):
    report={s:b.read(WORK/s/'evaluation.json') for s in w.STAGES}
    a,z=report['before'],report['after']
    assert a['scene']['digest']==z['scene']['digest']
    marks={}
    for scene in ('','crossing'):
        roots=[WORK/s/scene for s in w.STAGES]
        sources=[b.read(r/'after'/'room.json') for r in roots]
        shots=[b.read(r/'after'/'photos.json') for r in roots]
        for tag in b.read(roots[0]/'after'/'trials.json'):
            left,right=[r['output'][tag] for r in sources]
            assert all(left[k]==right[k] for k in ('prior','now'))
        assert shots[0].keys()==shots[1].keys()
        for name,old in shots[0].items():
            new=shots[1][name]
            assert all(old[k]==new[k] for k in old if k!='sha256')
            paths=[r/'photos'/'after'/name for r in roots]
            marks[name]=dict(old,afterSha256=new['sha256'],change=compare(*paths))
    assert len(marks)==32
    changed={}
    for key,rows in a['actors'].items():
        for actor,entry in rows.items():
            other=z['actors'][key][actor]
            assert entry['bodyMask']==other['bodyMask'] and entry['fullMask']==other['fullMask'],key
            if entry!=other:
                changed[key+'/'+actor]={k:[entry[k],other[k]] for k in entry if entry[k]!=other[k]}
    report['shots']=marks
    report['actorDeltas']=changed
    report['lantern']={name:compare(*(out/'lantern'/s/(name+'.webp') for s in w.STAGES)) for name in TAGS}
    b.write(out/'matches.json',report)
    print('Changed renders',sum(bool(m['change']['pixels']) for m in marks.values()),
          'actor metrics',len(changed),'same depth atlas',a['atlas']==z['atlas'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=(*w.STAGES,'seal'))
    parser.add_argument('out',type=Path)
    parser.add_argument('package',nargs='?',type=Path)
    parser.add_argument('url',nargs='?')
    args=parser.parse_args()
    if args.stage=='seal':
        seal(args.out)
    else:
        folder=WORK/args.stage
        native(args.package,folder)
        capture(args.stage,args.url,folder,args.out)
