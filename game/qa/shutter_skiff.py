"""Saffron Tideworks: compare isolated touch layouts while retaining all game actions."""
from argparse import ArgumentParser
from pathlib import Path
import json,gzip,math
from PIL import Image
import plimsoll_controls as game
from hemline_tour import read,write
from hemline_bearing import digest

ROOT=game.ROOT.parent.parent/'shutter/skiff'
# The marker lives only on this browser's dialog. No changes to the map, camera or picker.
CSS="""
@media(pointer:coarse) and (orientation:landscape) and (min-width:700px) and (max-height:440px) {
  #inspect-panel[open][data-study="compact"]:not(.expanded-view):has(#field-journal[hidden]):has(#station-walk[hidden]) {
    & .inspect-toolbar {gap:2px 3px;margin-bottom:2px;padding-bottom:2px;}
    & .inspect-destination {gap:4px;}
    & .inspect-toolbar button {padding-inline:3px;}
    & #inspect-title {font-size:17px;}
    & #inspect-arrival-text {line-height:1.15;}
    & #inspect-hint, & #inspect-touch {margin-top:2px;}
  }
  #inspect-panel[open][data-study="side"]:not(.expanded-view):has(#field-journal[hidden]):has(#station-walk[hidden]) {
    display:grid;grid-template-columns:min(47%,320px) minmax(0,1fr);
    grid-template-rows:auto auto minmax(0,1fr) auto auto;column-gap:8px;
    & .inspect-toolbar {
      grid-area:1/1/-1/2;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));
      align-content:center;align-items:stretch;gap:5px;margin:0;padding:0;border:0;
    }
    & .inspect-destination {grid-column:1/-1;display:grid;grid-template-columns:1fr auto auto;gap:4px;}
    & #inspect-arrival:not([hidden]) {display:contents;}
    & #inspect-arrival-text {grid-column:1/-1;border-left:2px solid var(--cyan);padding-left:6px;line-height:1.2;}
    & #inspect-arrival-dismiss {grid-row:1;grid-column:3;}
    & #inspect-title {font-size:17px;}
    & .inspect-toolbar button {white-space:normal;min-width:44px;padding:2px 4px;line-height:1.15;}
    & .inspect-toolbar > button {grid-column:span 2;}
    & .story-actions {grid-column:1/-1;display:flex;gap:5px;}
    & .story-actions button {flex:1;}
    & #inspect-frontline {grid-column:span 3;}
    & #inspect-magnify {grid-row:2;grid-column:6;}
    & #inspect-place {grid-column:span 4;}
    & #journal-toggle {gap:3px;justify-content:center;flex-wrap:wrap;}
    & #journal-status {grid-area:1/2/2/3;}
    & #postcard-status {grid-area:2/2/3/3;}
    & .inspection-frame {grid-area:3/2/4/3;height:100%;}
    & #inspect-touch {grid-area:4/2/5/3;gap:4px;}
    & #inspect-hint {grid-area:5/2/6/3;line-height:1.25;}
  }
}
"""
MEASURE="""()=>{
    const box=e=>e.getBoundingClientRect(),panel=document.querySelector('#inspect-panel'),rect=box(panel);
    const visible=e=>e.getClientRects().length;
    const ui=[...panel.querySelectorAll('button,select')].filter(visible);
    const edge=Math.min(...ui.map(e=>Math.min(box(e).width,box(e).height)));
    const name=e=>e.id||e.dataset.key;
    const covered=ui.filter(e=>{
        const r=box(e);return !e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
    }).map(name);
    const clipped=ui.concat([...panel.querySelectorAll('#inspect-title,#inspect-arrival-text,#inspect-hint')].filter(visible))
       .filter(e=>(e.id!=='inspect-title'&&e.clientHeight+1<e.scrollHeight)||e.clientWidth+1<e.scrollWidth).map(name);
    const r=box(document.querySelector('#inspect-view'));
    const key=[...ui].map(name);
    return {frame:[r.x,r.y,r.width,r.height],edge,covered,clipped,ids:key,stage:phase.stage,
        text:document.querySelector('#inspect-arrival-text').innerText,
        overflow:[panel.scrollWidth-panel.clientWidth,panel.scrollHeight-panel.clientHeight],
        safe:[Math.min(...ui.map(e=>box(e).left)),innerWidth-Math.max(...ui.map(e=>box(e).right)),
              innerHeight-Math.max(...ui.map(e=>box(e).bottom))],zoom:visit.zoom};
}"""


def layout(page,mode):
    page.evaluate("m=>document.querySelector('#inspect-panel').dataset.study=m",mode)
    game.settle(page)


def viewport(page,session,size,inset):
    page.set_viewport_size(dict(zip(('width','height'),size)))
    session.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(
        top=0,left=44*inset,right=44*inset,bottom=21*inset)))
    game.settle(page)

SAMPLE="""()=>{
    const result=(MEASURE)();
    const sites=(SITES)();
    const title=document.querySelector('#inspect-title'),range=document.createRange();
    range.selectNodeContents(title);
    const text=range.getBoundingClientRect();
    const compass=document.querySelector('#inspect-heading').getBoundingClientRect();
    return {...result,sites,titleGap:compass.left-text.right};
}""".replace('MEASURE',MEASURE).replace('SITES',game.SITES)
MODES=('before','compact','side')
# The side layout is disabled when the visitor expands the view.
def matrix(software):
    for w,h in game.LAND:
        for inset in (True,False):
            for mode in MODES:
                if mode=='compact' and not inset:
                    continue
                for expanded in (False,True):
                    if expanded and (mode=='compact' or not inset):continue
                    for zoom in (False,True):
                        yield (w,h),inset,mode,expanded,zoom


def press(page,key,label=None):
    x,y,text=page.evaluate("""key=>{
        const a=document.getElementById('inspect-'+key),b=a.getBoundingClientRect();
        return [b.x+b.width/2,b.y+b.height/2,a.innerText];
    }""",key)
    assert label is None or label==text,(key,text,label)
    page.touchscreen.tap(x,y)
    game.settle(page)


def execute(page,folder,row,software):
    w,h=row['size']
    mode,zoom,expanded,inset=[row[k] for k in ('mode','zoom','expanded','inset')]
    calls=row['samples']=[]
    commands=row['commands']=[]
    def state():
        return page.evaluate('()=>[phase?.stage,phase?.slot]')
    def command(name,label):
        press(page,name,label)
        commands.append(dict(action=label,view=page.evaluate(MEASURE)))
    def tap(point):
        page.touchscreen.tap(*point)
        game.settle(page)
        return state()
    def pick(stage,slot,result):
        if expanded:press(page,'expand')
        r=page.evaluate(SAMPLE)
        sites=r['sites']
        assert (sites['stage'],sites['expanded'],sites['zoom'])==(stage,expanded,zoom),sites
        if not software and inset and not expanded and (
            w==740 and slot==0 and (not zoom or (stage=='cargo' and mode!='compact'))
            or (w in (844,915) and not zoom and slot==0 and stage=='cargo' and mode!='compact')):
            name=f'{mode}-{w}-{stage}-{1+int(zoom)}.jpg'
            r.update(game.photo(page,folder,name))
        c=sites['centres'][slot]
        radius=c['radius']
        gap=abs(c['x']-sites['centres'][1]['x']) if stage!='answer' and slot!=1 else 0
        offset=0
        if slot==0:
            r['outside']=tap((c['x']-radius-3,c['y']))
            assert r['outside']==([stage,1]if stage=='answer'else[stage,None]),r
        if stage!='answer':
            if slot==1:
                gap=abs(c['x']-sites['centres'][0]['x'])
                offset=(1 if stage=='cargo' else -1)*(min(gap/2,radius)-2)
            else:
                offset=(1 if slot==0 else -1)*(min(gap/2,radius)-2)
        actual=tap((c['x']+offset,c['y']))
        r.update(offset=offset,slot=slot,result=actual)
        calls.append(r)
        assert actual==[result,1 if stage=='answer'else slot],(w,mode,stage,slot,actual,result)
        if expanded:press(page,'expand')
    press(page,'thread','Deliver case')
    if not zoom:press(page,'magnify')
    for slot in (0,2):
        pick('cargo',slot,'wrong')
        command('story','Retry')
    pick('cargo',1,'loaded')
    command('story','Shutter')
    command('story','Sail')
    command('story-third','Signal')
    for slot in (0,2):
        pick('signal',slot,'missed')
        command('story','Retry')
    pick('signal',1,'answer')
    pick('answer',0,'home')
    row['home']=page.evaluate(MEASURE)
    press(page,'frontline','Return to start')
    row['return']=page.evaluate('visit')


def run(url,folder,software):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    mode='canvas' if software else 'webgl'
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        p,button,errors=game.setup(browser,url,game.PORT,game.LAND[0],True,game.PORT_OBSERVER,software)
        p.add_style_tag(content=CSS)
        cdp=p.context.new_cdp_session(p)
        origin=p.evaluate('visit')
        revision=p.evaluate('arena.mapRevision')
        start=folder/f'{mode}-start.json'
        identity=dict(origin=origin,revision=revision)
        if start.exists():assert read(start)==identity,'Use fresh scratch for a different map or start.'
        write(start,identity)
        for i,(size,inset,variant,expanded,zoom)in enumerate(matrix(software)):
            dest=folder/f'{mode}-{i}.json'
            if dest.exists(): continue
            viewport(p,cdp,size,inset)
            layout(p,variant)
            row=dict(size=list(size),inset=inset,mode=variant,expanded=expanded,zoom=zoom)
            execute(p,folder,row,software)
            assert row['return']==origin and not errors,errors
            write(dest,row)
            if i%5==0: print(mode,i,size,variant,expanded,zoom,flush=True)
        button('inspect-close')
        p.close()
        assert not errors


def offsets(page,cdp,folder,software):
    result=[]
    for size in game.LAND:
        viewport(page,cdp,size,True)
        for mode in MODES:
            layout(page,'before')
            press(page,'thread','Deliver case')
            press(page,'magnify')
            layout(page,mode)
            def challenge(stage,dx):
                state=page.evaluate(game.SITES)
                assert state['stage']==stage and not state['expanded'] and not state['zoom']
                p=state['centres'][1]
                page.touchscreen.tap(p['x']+dx,p['y'])
                game.settle(page)
                phase=page.evaluate('()=>[phase.stage,phase.slot]')
                row=dict(size=list(size),mode=mode,stage=stage,offset=dx,sites=state,result=phase)
                if size==game.LAND[0] and not software and stage=='cargo':
                    row.update(game.photo(page,folder,mode+'-offset.jpg'))
                result.append(row)
                if phase[1]!=1:
                    press(page,'story','Retry')
                    press(page,'story-other','Middle'if stage=='cargo'else'Two')
            challenge('cargo',18)
            press(page,'story','Shutter')
            press(page,'story','Sail')
            press(page,'story-third','Signal')
            challenge('signal',-18)
            press(page,'story','Go dark')
            assert page.evaluate("phase.stage==='home'")
            press(page,'frontline','Return to start')
    return result


# A visit via the journal adds a city-return button, so four labels need slots.
RETURN_CSS="""
#inspect-panel[data-study="side"][data-back-fit]:not(.expanded-view):has(#field-journal[hidden]):has(#station-walk[hidden]):has(#journal-city-return:not([hidden])) {
   & .inspect-toolbar {grid-template-columns:repeat(12,minmax(0,1fr));column-gap:4px;}
   & .inspect-toolbar > button {grid-column:span 4;}
   & #inspect-frontline {grid-column:span 6;}
   & #inspect-magnify {grid-column:11/13;}
   & #inspect-place {grid-column:span 8;}
   & :is(#inspect-postcard,#journal-toggle,#journal-city-return,#inspect-close) {
      grid-column:span 3;padding:1px;overflow-wrap:anywhere;line-height:1.1;
   }
}
"""


def journal(browser,url,folder):
    p,button,errors=game.setup(browser,url,'kiln-arcade',game.LAND[0],True,game.PORT_OBSERVER)
    p.add_style_tag(content=CSS+RETURN_CSS)
    origin=p.evaluate('visit')
    cdp=p.context.new_cdp_session(p)
    viewport(p,cdp,game.LAND[0],True)
    button('journal-toggle')
    p.locator('#journal-filter').select_option('landmarks')
    p.locator('button[data-landmark="saffron-tideworks"]').tap()
    p.wait_for_function('arena.world==="saffron-tideworks"')
    game.settle(p)
    press(p,'thread')
    press(p,'magnify')
    results=[]
    for key in ('before','side','fit'):
        if key=='fit':
            p.evaluate("document.querySelector('#inspect-panel').setAttribute('data-back-fit','')")
        layout(p,'side'if key=='fit'else key)
        judge=p.evaluate(SAMPLE)
        judge.update(game.photo(p,folder,key+'-return.jpg'),mode=key)
        results.append(judge)
    actions=[]
    def act(key,label):
        press(p,key,label)
        actions.append(p.evaluate(MEASURE))
    for key,label in [
        ('story','Left'),('story','Retry'),('story-third','Right'),('story','Retry'),
        ('story-other','Middle'),('story-other','Sail'),('story-other','Retry'),
        ('story','Shutter'),('story','Sail'),('story-third','Signal'),('story','One'),
        ('story','Retry'),('story-third','Three'),('story','Retry'),('story-other','Two'),
        ('story-other','Sail'),('story','Retry'),('story','Go dark')]:
        act(key,label)
    assert p.evaluate("phase.stage==='home'")
    button('journal-toggle')
    assert p.locator('#field-journal').is_visible()
    button('journal-toggle')
    assert p.locator('#field-journal').is_hidden()
    restored=p.evaluate(MEASURE)
    button('journal-city-return')
    p.wait_for_function('arena.world==="kiln-arcade"')
    game.settle(p)
    returned=p.evaluate('visit')
    p.close()
    assert not errors,errors
    return dict(origin=origin,returned=returned,rows=results,actions=actions,restored=restored,errors=errors)


def extras(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        write(folder/'journal.json',journal(browser,url,folder))
        for mode in ('webgl','canvas'):
            software=mode=='canvas'
            page,button,errors=game.setup(browser,url,game.PORT,game.LAND[0],True,game.PORT_OBSERVER,software)
            page.add_style_tag(content=CSS)
            cdp=page.context.new_cdp_session(page)
            comparisons=offsets(page,cdp,folder,software)
            write(folder/f'{mode}-offsets.json',comparisons)
            page.close()
            assert not errors,errors


def boundaries(url,folder):
    """Where a narrow or short screen should fall back to the current layout."""
    from playwright.sync_api import sync_playwright
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        p,button,errors=game.setup(browser,url,game.PORT,game.LAND[0],True,game.PORT_OBSERVER)
        p.add_style_tag(content=CSS)
        cdp=p.context.new_cdp_session(p)
        button('inspect-thread')
        button('inspect-magnify')
        layout(p,'side')
        results=[]
        for size in ((700,320),(700,360),(720,336),(720,360),(740,340),(740,350),
                     (740,360),(740,375),(844,360),(844,390),(915,412),(960,440),(390,844)):
            viewport(p,cdp,size,True)
            row=dict(size=list(size),base=p.evaluate(SAMPLE))
            for key,label in [('postcard-status','Could not save the postcard. Try again.'),
                              ('journal-status','The city was updated. You are back at the entrance.')]:
                prev=p.evaluate('([id,m])=>{const el=document.getElementById(id),before=el.innerText;el.textContent=m;return before}',[key,label])
                game.settle(p)
                row[key]=p.evaluate(SAMPLE)
                p.evaluate('([id,m])=>document.getElementById(id).textContent=m',[key,prev])
            results.append(row)
        viewport(p,cdp,game.LAND[0],True)
        p.evaluate("document.querySelector('#inspect-arrival-dismiss').click()")
        game.settle(p)
        dismissed=p.evaluate(SAMPLE)
        button('inspect-frontline')
        button('inspect-close')
        p.close()
        assert not errors,errors
        write(folder/'boundary.json',dict(rows=results,dismissed=dismissed,errors=errors))


def controls(t,inset):
    assert t['edge']>=44 and not t['covered'] and not t['clipped'] and not any(t['overflow']),t
    assert t.get('titleGap',0)>=0
    assert min(t['safe'][:2])>=44*inset and t['safe'][2]>=21*inset,t['safe']


def projection(s):
    """Independently recover the original Skiff centres from the frame and zoom."""
    x,y,w,h=s['rect']
    lamp=s['stage']=='answer'
    scale=min(.77*w,1.25*h)*(2 if s['zoom'] else 1)/(2.434 if lamp else 2.44)
    xs=(.358,) if lamp else (-.48,0,.48)
    for centre,dx in zip(s['centres'],xs,strict=True):
        assert math.isclose(centre['x'],x+w/2+dx*scale)
        assert math.isclose(centre['y'],y+h/2+(-.037 if lamp else .234)*scale)
        assert math.isclose(centre['radius'],max(22,.16*scale))
        assert x<=centre['x']-centre['radius'] and centre['x']+centre['radius']<=x+w
        assert y<=centre['y']-centre['radius'] and centre['y']+centre['radius']<=y+h


def width(s):
    a,b,c=s['centres']
    assert math.isclose(c['x']-b['x'],b['x']-a['x'])
    return round(min(b['radius']*2,b['x']-a['x']),3)


def summary(data):
    counts={key:dict(visits=0,picks=0,outside=0,wanted=0,attempts=0)for key in MODES}
    metrics={}
    revision=data['webgl']['start']['revision']
    assert data['canvas']['start']==data['webgl']['start']
    for engine in ('webgl','canvas'):
        suite=data[engine]
        base={}
        for r,(size,inset,mode,expanded,zoom)in zip(suite['cases'],matrix(engine=='canvas'),strict=True):
            assert [r[k]for k in ('size','inset','mode','expanded','zoom')]==[list(size),inset,mode,expanded,zoom]
            assert r['return']==suite['start']['origin'] and r['home']['stage']=='home'
            assert [t['action']for t in r['commands']]==['Retry','Retry','Shutter','Sail','Signal','Retry','Retry']
            counter=counts[mode]
            counter['visits']+=1
            frames=r['samples']+[t['view']for t in r['commands']]+[r['home']]
            for t in frames: controls(t,inset)
            key=(size,inset,expanded,zoom)
            labels=[(v['stage'],v['ids'],v['text'])for v in frames]
            if mode=='before':base[key]=(labels,r['samples'])
            assert labels==base[key][0]
            if expanded:assert r['samples']==base[key][1]
            for t,(stage,slot,expected) in zip(r['samples'],game.SEQUENCE,strict=True):
                s=t['sites']
                projection(s)
                assert s['renderer']==engine and s['rect']==t['frame'] and s['expanded']==expanded
                assert s['zoom']==zoom and t['slot']==slot and s['stage']==stage
                assert [b['label']for b in s['buttons']]==([] if expanded else game.BUTTONS[stage])
                assert all(b['edge']>=44 and b['hit'] for b in s['buttons'])
                assert all(c['hit']for c in s['centres'])
                assert t['result']==[expected,1 if stage=='answer'else slot]
                counter['picks']+=1
                if slot==0:
                    assert t['outside']==[stage,1 if stage=='answer'else None]
                    counter['outside']+=1
                if stage=='answer':
                    assert t['offset']==0 and len(s['centres'])==1
                    continue
                target=width(s)
                assert abs(abs(t['offset'])+2-target/2)<.001
                if mode=='side':assert target>=44
                if inset and not expanded:
                    entry=dict(frame=t['frame'][2:],middle=target)
                    cells=metrics.setdefault(str(size[0]),{}).setdefault(mode,{})
                    assert cells.setdefault('2x'if zoom else '1x',entry)==entry
        expected=[(list(size),m,stage,dx)for size in game.LAND for m in MODES
                  for stage,dx in [('cargo',18),('signal',-18)]]
        for t,case in zip(suite['offsets'],expected,strict=True):
            size,mode,stage,dx=case
            assert tuple(t[k]for k in ('size','mode','stage','offset'))==case
            s=t['sites']
            assert s['renderer']==engine and s['stage']==stage and not s['zoom'] and not s['expanded']
            projection(s)
            points=s['centres']
            x=points[1]['x']+dx
            slot=min(range(3),key=lambda i:abs(x-points[i]['x']))
            assert abs(x-points[slot]['x'])<=points[slot]['radius']
            state=('loaded'if slot==1 else 'wrong')if stage=='cargo'else('answer'if slot==1 else 'missed')
            assert t['result']==[state,slot]
            counts[mode]['attempts']+=1
            counts[mode]['wanted']+=slot==1
    assert [counts[m]['wanted']for m in MODES]==[0,4,12]
    j=data['journal']
    assert not j['errors'] and j['origin']==j['returned'] and len(j['actions'])==18
    for t in [j['rows'][0],j['rows'][2],*j['actions'],j['restored']]:controls(t,True)
    assert j['restored']['stage']=='home'
    clearance={t['mode']:t['safe'][2]for t in j['rows']}
    assert clearance['side']<21<=clearance['fit']
    b=data['boundary']
    assert len(b['rows'])==13 and not b['errors']
    controls(b['dismissed'],True)
    narrow=[]
    for r in b['rows']:
        for key in ('base','postcard-status','journal-status'):
            t=r[key]
            landscape=r['size'][0]>=700
            controls(t,landscape)
            if landscape and width(t['sites'])<44:
                narrow.append(dict(size=r['size'],state=key,middle=width(t['sites'])))
    assert narrow==[dict(size=[700,320],state='journal-status',middle=43.586)]
    return dict(revision=revision,counts=counts,metrics=metrics,journalBottom=clearance,
                boundarySizes=[r['size']for r in b['rows']],narrow=narrow)


def photos(data):
    if isinstance(data,dict):
        if 'file'in data: yield data['file'],data['sha256']
        for v in data.values():yield from photos(v)
    elif isinstance(data,list):
        for item in data:yield from photos(item)


def report(blob):
    data=json.loads(gzip.decompress(blob))
    return dict(**summary(data),photos=dict(photos(data)),samples=digest(blob),
                css=digest((CSS+RETURN_CSS).encode()))


def seal(folder):
    data={k:read(folder/f'{k}.json')for k in ('journal','boundary')}
    for engine in ('webgl','canvas'):
        data[engine]=dict(start=read(folder/f'{engine}-start.json'),
                          cases=[read(folder/f'{engine}-{i}.json')for i,_ in enumerate(matrix(engine=='canvas'))],
                          offsets=read(folder/f'{engine}-offsets.json'))
    blob=gzip.compress(json.dumps(data,separators=(',',':'),ensure_ascii=False).encode(),mtime=0)
    findings=report(blob)
    ROOT.mkdir(exist_ok=True,parents=True)
    for name in findings['photos']:(ROOT/name).write_bytes((folder/name).read_bytes())
    (ROOT/'samples.json.gz').write_bytes(blob)
    write(ROOT/'report.json',findings)


def verify():
    result=report((ROOT/'samples.json.gz').read_bytes())
    assert result==read(ROOT/'report.json')and len(result['photos'])==21
    for name,value in result['photos'].items():
        assert digest((ROOT/name).read_bytes())==value
        with Image.open(ROOT/name)as im:
            assert im.size==next((s for s in game.LAND if '-'+str(s[0])+'-' in name),game.LAND[0])
            im.verify()
    print(result['counts'])


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('action',choices=['capture','seal','verify'])
    parser.add_argument('--folder',type=Path,default=Path('.local-check/shutter-skiff/runs'))
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    args=parser.parse_args()
    if args.action=='capture':
        for software in (False,True):run(args.url,args.folder,software)
        extras(args.url,args.folder)
        boundaries(args.url,args.folder)
    if args.action!='verify':seal(args.folder)
    verify()
