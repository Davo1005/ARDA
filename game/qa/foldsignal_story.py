"""Follow actual fifth decisions until the six-entry history forgets the chosen move."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path

from echofoil_story import (Entrance, GRAPH, LOG, MODES, OBSERVER, ROOT as PREVIOUS, SECTORS,
                            STAGES, STATE, digest, press, read, slug, write)
from echofoil_story_check import unpack

ROOT=PREVIOUS.parents[1]/'foldsignal/story'
SCRATCH=Path('.local-check/foldsignal-story')
DEFAULT={'before':'http://127.0.0.1:5081','after':'http://127.0.0.1:7343'}
NAMES={k:slug(v['name']) for k,v in SECTORS.items()}
ROWS={v['id']:v for v in read(PREVIOUS/'outcomes.json')}
TIMED={
    'kestrel-cableway':('Rescue line','Safe landing',27,28,'Signal car|Read lamp|Find cases|Check lens|Twin peaks|Short|Long|Short|Check car|Bring home|Short|Long|Short|Winch in|Replay|Again'),
    'melbourne':('Hand press','Sunbird print',15,16,'Find the bird|South face|Left sheet|See mark|Three|On air|Hand press|Gold|Pull|Again|Ink')
}
ILLUSTRATIONS={('078-2-2',11):'bleed-recalled',('078-2-2',12):'bleed-expired',
    ('047-1-1',10):'span-recalled',('047-1-1',12):'span-expired',
    ('timed-kestrel-cableway',15):'safe-landing',('timed-melbourne',10):'sunbird'}
SHORT="""()=>{
    const p=document.querySelector('#inspect-panel');
    const buttons=[...p.querySelectorAll('.story-actions button')].filter(b=>b.offsetWidth);
    return {
        title:document.querySelector('#inspect-arrival-text').textContent.split(' · ')[0],
        buttons:Object.fromEntries(buttons.map(b=>[b.id.slice(8),b.innerText])),
        marks:buttons.filter(b=>b.hasAttribute('data-tried')).map(b=>[b.innerText,b.dataset.tried,
            b.title,b.getAttribute('aria-description')]),focus:document.activeElement.id,
        pressure:window.fifthObjects?.bellows??null
    }
}"""


def after(sequence,graph):
    step=0
    for label in sequence[1:]:
        step=dict(graph[step])[label]
    return step


def expiry(r,graph):
    # At choice 6, choose an exit and find a way back twice without reusing it.
    # The first return still has the tick. The second evicts it at choice 12.
    start=after(r['sequence'],graph)
    queue=[(to,[label],0) for label,to in graph[start]]
    paths=[]
    for length in range(1,8):
        new=[]
        for step,path,seen in queue:
            if step==start:
                if length<=6:
                    seen=length
                elif seen>=5:
                    paths.append((seen,path))
            if length<7:
                for label,to in graph[step]:
                    if step!=start or label!=path[0]:
                        new.append((to,path+[label],seen))
        queue=new
    length,extension=max(paths)
    return dict(id=r['id'],branch=r['branch'],kind='expiry',last=length+5,
        actions=r['sequence']+extension+[extension[0]])


def jobs():
    prior=unpack(PREVIOUS)['after']['webgl']
    cases=defaultdict(list)
    for r in ROWS.values():
        if r['outcome']=='repeat' or r['ending']:
            cases[r['world']].append(expiry(r,prior[r['slug']]['graph'][r['branch']]))
    assert sum(map(len,cases.values()))==39
    for world,key in NAMES.items():
        if cases[world]:
            continue
        # Also cross the first eviction in the other worlds.
        raw=prior[key]
        options=[]
        for r in ROWS.values():
            if r['world']!=world:
                continue
            route=raw['graph'][r['branch']]
            panel=raw['actions'][r['id']]['panel']
            step=after(r['sequence'],route)
            for a,n in route[step]:
                for b,_ in route[n]:
                    options.append((bool(panel['marks']),a in [panel['branches'][m[0]] for m in panel['marks']],
                                    r['id'],a,b))
        _,_,tag,a,b=max(options)
        r=ROWS[tag]
        cases[world].append(dict(id=tag,branch=r['branch'],kind='seventh',actions=[*r['sequence'],a,b]))
    for world,timed in TIMED.items():
        cases[world].append(dict(id='timed-'+world,branch='story',kind='timed',actions=timed[-1].split('|')))
    cases['opal-viaduct'].append(dict(id='branch',kind='branch',branch='thread',
        actions='Fly signal|Gold|Fly|Right|Star|Replay|Star|Light span|Turn|Cradle|Right|Three|Replay|Three|Again'.split('|')))
    cases['cloudbell-conservatory'].append(dict(id='pressure',kind='pressure',branch='thread',
        actions='Pump air|Pump|Pump|Pump|Pump|Pump|Pump|Lock|Bleed|Lock|Bleed|Lock|Replay|Again|Bleed|Bleed'.split('|')))
    return cases


def size(w):
    return dict(width=w,height=720 if w==1120 else 320)


def log(p,touch):
    press(p,touch,'journal-toggle')
    result=p.evaluate(LOG)
    press(p,touch,'journal-toggle')
    return result


def landmarks(job):
    if job['kind']=='expiry':
        return {5,6,7,job['last'],11,12,13}
    return {5,6,7,len(job['actions'])-1,len(job['actions'])}


def play(t,job,touch):
    p=t.page
    result=dict(job=job,visits=[],logs={},screens={},transitions=[])
    actions=job['actions']
    for n,action in enumerate(actions,1):
        key=job['branch'] if n==1 else next(k for k,v in snapshot['buttons'].items() if v==action)
        label,_=press(p,touch,'inspect-'+key)
        assert label==action,(job,n,action,label)
        snapshot=p.evaluate(SHORT)
        if job['kind']=='timed' and n in (len(actions)-2,len(actions)-1):
            transient,landed,*_=TIMED[t.world]
            transition=dict(n=n,initial=snapshot)
            if touch:
                assert snapshot['title']==transient,(t.world,n,snapshot)
                # Leave the journal open as the live title changes.
                press(p,touch,'journal-toggle')
                transition['initialLog']=p.evaluate(LOG)
                p.wait_for_function("s=>document.querySelector('#inspect-arrival-text').textContent.startsWith(s+' · ')",
                                    arg=landed,timeout=10000)
                transition['landedLog']=p.evaluate(LOG)
                press(p,touch,'journal-toggle')
                snapshot=p.evaluate(SHORT)
            assert snapshot['title']==landed,(t.world,n,snapshot)
            result['transitions'].append(transition)
        result['visits'].append(snapshot)
        if n in landmarks(job):
            result['logs'][str(n)]=log(p,touch)
        if n in ({job['last'],12} if job['kind']=='expiry' else {len(actions)-1}):
            for w in ((559,560) if touch else (1120,)):
                if p.viewport_size['width']!=w:
                    p.set_viewport_size(size(w))
                r=result['screens'][f'{n}-{w}']=p.evaluate(STATE)
                picture=ILLUSTRATIONS.get((job['id'],n))
                if picture and w==559:
                    file=t.folder/(picture+'.jpg')
                    p.screenshot(path=file,quality=87)
                    r['photo']=digest(file)
    press(p,touch,'inspect-frontline')
    result['back']=p.evaluate(STATE)
    result['clear']=p.evaluate("()=>!document.querySelector('#crew-log li')")
    return result


def inspect(browser,url,folder,mode,world,group):
    touch=mode=='webgl'
    t=Entrance(browser,url,world,folder,mode,touch)
    p=t.page
    p.evaluate(OBSERVER)
    p.set_viewport_size(size(559 if touch else 1120))
    press(p,touch,'inspect-heading')
    origin=p.evaluate(STATE)
    result=dict(world=world,mode=mode,revision=t.revision,origin=origin,
        graph=p.evaluate(GRAPH,world),runs={})
    for job in group:
        if touch:
            p.set_viewport_size(size(559))
        r=play(t,job,touch)
        result['runs'][job['id']]=r
        if r['transitions']:
            print(world,mode,'timed',[(v['n'],v['initial']['title'],v.get('landedLog',{}).get('title')) for v in r['transitions']],flush=True)
    t.finish()
    write(folder/(NAMES[world]+'.json'),result)
    print(mode,world,len(group),'done',flush=True)
    return result


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--mode',choices=MODES,default='webgl')
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',nargs='+',choices=NAMES)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    group=jobs()
    folder=args.folder/args.side/args.mode
    folder.mkdir(parents=True,exist_ok=True)
    early=[*TIMED,'cloudbell-conservatory','opal-viaduct']
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world in args.sectors or [*early,*(w for w in group if w not in early)]:
            if args.resume and (folder/(NAMES[world]+'.json')).exists():
                continue
            inspect(browser,args.url or DEFAULT[args.side],folder,args.mode,world,group[world])
