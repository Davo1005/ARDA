"""Play all fifth story panels through public touch or focused keyboard buttons."""
from argparse import ArgumentParser
from pathlib import Path

from gatefold_story import Entrance, MEASURE, SECTORS, STAGES, digest, slug
from turnleaf_story import ROOT as PREVIOUS
from waystitch_story import read, write

ROOT=PREVIOUS.parents[1]/'echofoil/story'
SCRATCH=Path('.local-check/echofoil-story')
DEFAULT={'before':'http://127.0.0.1:5081','after':'http://127.0.0.1:7332'}
MODES=('webgl','canvas')
REPEATS={'068-0-0':'pump','074-1-1':'lock','078-2-2':'bleed'}
OVERRIDES={'cloudbell-conservatory':1,'salt-archive':2,'saffron-tideworks':2,'cinder-library':1,
    'tokyo':1,'montreal':1,'lisbon':1,'harbor':1}
OBSERVER="""async()=>{
    const {ArenaView}=await import('/arena.js'),draw=ArenaView.prototype.render;
    ArenaView.prototype.render=function(p,...rest){
        const result=draw.call(this,p,...rest);
        if(this.canvas.id==='inspect-view'){
            window.fifthScene=this.scene;
            const stage={};
            for(const [k,v] of Object.entries(p)){
                if(v && typeof v==='object'){
                    const values=Object.fromEntries(['stage','phase','level','slot','count','pulls','hour','code']
                        .filter(key=>v[key]!==undefined).map(key=>[key,v[key]]));
                    if(Object.keys(values).length)stage[k]=values;
                }else if(['checkedSeal','kilnFired','tugWater'].includes(k))stage[k]=v;
            }
            window.fifthObjects=stage;
        }
        return result;
    };
}"""
GRAPH="""async world=>{
    const f=await import('/frontline-tour.js'),s=window.fifthScene;
    const cover=f.coverView(world,s);
    const roots={story:f.fieldStory(world,f.crewView(world,s),cover,f.machineLog(world,s),
        f.platformViews(world,s,cover,false))};
    const trail={
        yerevan:f.waymarkStory,'cape-town':f.breaklineStory,lisbon:f.wickglassStory,
        'cloudbell-conservatory':f.bellowsStory,'reedline-conservatory':f.moonwakeStory,
        'cinder-library':f.paperMothStory,'saffron-tideworks':f.skiffStory,
        'salt-archive':f.wellmarkStory,'rain-gardens':f.afterrainStory,
        'opal-viaduct':f.kitewireStory
    }[world];
    if(trail)roots.thread=trail();
    if(world==='opal-viaduct')roots.hall=f.scallopStory();
    if(world==='cape-town')roots.hall=f.gullwingStory();
    // Read story definitions, independent of the log and mark implementation.
    return Object.fromEntries(Object.entries(roots).map(([branch,route])=>[branch,
        route.views.map((destination,storyStep)=>f.storyOptions(route,{storyStep,departure:{destination}})
            .filter(Boolean).map(o=>[o.label,o.step]))]));
}"""
STATE=MEASURE.replace('return {entrance:',"""return {objects:window.fifthObjects,
    marks:[...p.querySelectorAll('.story-actions button[data-tried]')].map(b=>
        [b.id.replace('inspect-',''),b.dataset.tried,b.title,b.getAttribute('aria-description')]),
    edge:[...p.querySelectorAll('.story-actions button[data-tried]')].map(b=>
        getComputedStyle(b,'::after').right==='4px'),
    markSpace:[...p.querySelectorAll('.story-actions button[data-tried]')].map(b=>{
        const m=getComputedStyle(b,'::after'),px=parseFloat,ink=lines(b);
        const h=px(m.height)+(m.boxSizing==='border-box'?0:px(m.borderBottomWidth));
        const w=px(m.width)+(m.boxSizing==='border-box'?0:px(m.borderLeftWidth));
        const matrix=new DOMMatrix(m.transform);
        const top=box(b).bottom-px(getComputedStyle(b).borderBottomWidth)-px(m.bottom)
            -h/2-(Math.abs(matrix.b)*w+Math.abs(matrix.d)*h)/2;
        return m.content==='none'||!ink.length ? null : Math.round((top-Math.max(...ink.map(r=>r.bottom)))*100)/100;
    }),
    badges:[...p.querySelectorAll('svg[data-stage]')].map(e=>[e.id,e.getAttribute('data-stage')]),
    entrance:""")
BUTTON="""([key,touch])=>{
    const b=document.getElementById(key),r=b.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;
    if(!r.width||b.disabled)throw Error('Unavailable '+key);
    if(touch&&!b.contains(document.elementFromPoint(x,y)))throw Error('Hidden '+key);
    if(!touch)b.focus();
    return [x,y,b.innerText,document.querySelector('#inspect-arrival-text').textContent];
}"""
LOG="""()=>{const e=document.querySelector('#crew-log');return {
    visible:!!e.offsetWidth, filter:document.getElementById('journal-filter').value,
    title:e.querySelector('strong')?.innerText,
    items:[...e.querySelectorAll('li')].map(v=>[v.value,v.querySelector('b').innerText,v.querySelector('span').innerText])
}}"""


def paths():
    cases=read(PREVIOUS/'outcomes.json')
    jobs={k:[] for k in SECTORS}
    for case in cases:
        w=case['world']
        for i,label in enumerate(case['choices']):
            jobs[w].append(dict(id=case['id']+'-'+str(i),source=case['id'],index=i,
                branch=case['branch'],labels=[case['launch'],*case['answers'],label],
                photo='before' in case and i==OVERRIDES.get(w,0),novel=case['outcome']=='new'))
    assert len(cases)==256 and sum(map(len,jobs.values()))==528
    assert sum(j['novel'] for group in jobs.values() for j in group)==312
    assert all(sum(j['photo'] for j in group)==1 for group in jobs.values())
    return jobs


def order():
    jobs=paths()
    for w,group in jobs.items():
        group.sort(key=lambda job:(job['source']!='078-2',not job['photo']))
    return jobs


def dimensions(touch):
    return dict(width=568,height=320) if touch else dict(width=1120,height=720)


def press(p,touch,key):
    x,y,label,clue=p.evaluate(BUTTON,[key,touch])
    if touch:
        p.touchscreen.tap(x,y)
    else:
        p.keyboard.press('Enter')
    return label,clue


def inspect(browser,url,world,mode,folder,jobs,boundary=False):
    touch=mode=='webgl'
    t=Entrance(browser,url,world,folder,mode,touch)
    p=t.page
    p.evaluate(OBSERVER)
    p.set_viewport_size(dimensions(touch))
    start=p.evaluate(STATE)
    press(p,touch,'inspect-heading')
    origin=p.evaluate(STATE)
    graph=p.evaluate(GRAPH,world)
    actions={}
    for job in jobs:
        tag=job['id']
        options=[]
        key='inspect-'+job['branch']
        for i,expected in enumerate(job['labels']):
            if i:
                key=p.evaluate("""text=>Array.from(document.querySelectorAll('.story-actions button'))
                    .find(b=>b.offsetWidth&&b.innerText===text)?.id""",expected)
            label,clue=press(p,touch,key)
            assert label==expected,(tag,label,expected)
            if i:options.append(clue)
        panel=p.evaluate(STATE)
        case=actions[tag]=dict(path=job,trail=options,panel=panel)
        if touch:
            if job['photo'] or tag in REPEATS:
                file=folder/(REPEATS.get(tag,t.key)+'.jpg')
                p.screenshot(path=file,quality=87)
                panel['photo']=digest(file)
            p.set_viewport_size(dict(width=480,height=320))
            case['narrow']=p.evaluate(STATE)
            if boundary:
                for width in (559,560):
                    p.set_viewport_size(dict(width=width,height=320))
                    case[str(width)]=p.evaluate(STATE)
            p.set_viewport_size(dimensions(touch))
        press(p,touch,'journal-toggle')
        log=case['log']=p.evaluate(LOG)
        press(p,touch,'journal-toggle')
        press(p,touch,'inspect-frontline')
        back=case['back']=p.evaluate(STATE)
        case['clear']=p.evaluate("()=>!document.querySelector('#crew-log li')")
        for stage in ('panel','narrow'):
            r=case.get(stage)
            if r and (r['overlap'] or r['missed'] or any(r['overflow']) or r['cut'] or r['clipped'] or not r['centre'] or not r['readable']):
                print('issue',tag,stage,r['clue'][:30],r['overflow'],r['cut'],r['clipped'],flush=True)
        if not log['visible'] or len(log['items'])!=5 or back['pose']!=origin['pose']:
            print('log or pose',tag,log['items'],back['pose'],flush=True)
        if len(actions)%12==0:
            print(mode,world,len(actions),flush=True)
    t.finish()
    data=dict(world=world,revision=t.revision,mode=mode,start=start,origin=origin,graph=graph,actions=actions)
    write(folder/(t.key+'.json'),data)
    print(mode,world,len(actions),'done',flush=True)
    return data


def repeats(browser,url,folder):
    folder.mkdir(exist_ok=True,parents=True)
    world='cloudbell-conservatory'
    jobs=[job for job in order()[world] if job['id'] in REPEATS]
    return inspect(browser,url,world,'webgl',folder,jobs)


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    p=ArgumentParser(description=__doc__)
    p.add_argument('side',choices=STAGES)
    p.add_argument('--url')
    p.add_argument('--mode',choices=MODES,default='webgl')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    p.add_argument('--sectors',nargs='+',choices=SECTORS)
    p.add_argument('--resume',action='store_true')
    p.add_argument('--boundary',type=int,choices=(0,1))
    args=p.parse_args()
    folder=args.folder/args.side/args.mode
    folder.mkdir(exist_ok=True,parents=True)
    jobs=order()
    if args.boundary is not None:
        assert args.side=='after' and args.mode=='webgl'
        for n,world in enumerate(jobs):
            prior=read(folder/(slug(SECTORS[world]['name'])+'.json'))['actions']
            group=0 if world in ('cloudbell-conservatory','salt-archive','cinder-library') else n%2
            jobs[world]=[j for j in jobs[world] if group==args.boundary and prior[j['id']]['panel']['marks']]
        folder=args.folder/'boundary'
        folder.mkdir(parents=True,exist_ok=True)
    priority=['cloudbell-conservatory','harbor','saffron-tideworks','seoul','rain-gardens','opal-viaduct','yerevan']
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for key in args.sectors or (*priority,*(w for w in jobs if w not in priority)):
            if not jobs[key]:
                continue
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            inspect(browser,args.url or DEFAULT[args.side],key,args.mode,folder,jobs[key],args.boundary is not None)
