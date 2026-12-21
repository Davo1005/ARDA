"""Visit every third story screen using the recorded second choices and the public touch UI."""
from argparse import ArgumentParser
from pathlib import Path

from gatefold_touch_report import faults
from storyglass_touch import (BRANCHES,INSETS,PORTS,Journal,SECTORS,STAGES,WIDE,inspect,manifest,
                              rotate,same_camera,set_insets,slug,sync_playwright,write)
from storyglass_depth import paths
from waystitch_story import read

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/turnleaf/touch'
SCRATCH=Path('.local-check/turnleaf-touch')
REFERENCE=ROOT.parents[1]/'storyglass/checks/depth.json'
PROFILES=[*((size,None) for size in PORTS),*INSETS]
FOCUS=('cloudbell-conservatory','opal-viaduct','reedline-conservatory','salt-archive')


def schedule():
    lookup=paths()
    controls=read(REFERENCE)['rows']
    jobs={key:[] for key in lookup}
    for world,records in lookup.items():
        expected=[row for row in controls if row['world']==world]
        for record in records:
            for index,label in enumerate(record['choices']):
                row=expected[len(jobs[world])]
                assert record['branch']==row['branch'] and label==row['second']
                jobs[world].append((record['branch'],record.get('choiceIndex',0),index,row))
        assert len(jobs[world])==len(expected)
    return jobs


EDGES=((480,320),(511,320))
LAYOUT="""()=>{
    const by=id=>document.getElementById(id), journal=by('field-journal'), log=by('crew-log');
    const title=by('inspect-title'), r=title.getBoundingClientRect(), toggle=by('journal-toggle');
    const out={titleSize:[parseFloat(getComputedStyle(title).fontSize),r.width,r.height],
      toggleBox:[toggle.clientWidth,toggle.scrollWidth,toggle.clientHeight,toggle.scrollHeight],log:null};
    if(!log?.getClientRects().length)return out;
    const j=journal.getBoundingClientRect(),x=j.left+journal.clientLeft,y=j.top+journal.clientTop;
    const edge=r=>Math.min(r.left-x,x+journal.clientWidth-r.right,r.top-y,y+journal.clientHeight-r.bottom);
    const range=document.createRange(),walker=document.createTreeWalker(log,NodeFilter.SHOW_TEXT);
    const lines=[];
    for(let t;t=walker.nextNode();) {
        if(!t.textContent.trim())continue;
        range.selectNodeContents(t);
        for(const line of range.getClientRects())if(line.width>0&&line.height>0)lines.push(line);
    }
    const icon=log.querySelector('svg');
    const items=[...log.querySelectorAll('ol li')].map(el=>[el.value,el.querySelector('b').textContent,el.querySelector('span').textContent]);
    out.log={title:log.querySelector('strong').textContent,items,clip:log.scrollWidth-log.clientWidth,
      reachable:lines.length>0&&lines.every(l=>l.left>=x-.5&&l.right<=x+journal.clientWidth+.5&&
          l.height<=journal.clientHeight&&l.top>=y-.5&&l.bottom<=y+journal.scrollHeight+.5),
      lines:lines.length,minTextEdge:lines.length?Math.min(...lines.map(edge)):null,
      hit:lines.every(l=>log.contains(document.elementFromPoint(l.x+l.width/2,l.y+l.height/2))),
      icon:icon?edge(icon.getBoundingClientRect()):null};
    return out;
}"""


def measure(t,label,photo=None,insets=None):
    row=inspect(t,label,photo,insets or (0,0,0,0))
    row.update(t.page.evaluate(LAYOUT))
    t.rows[-1].update(row)
    return row


def review_log(t):
    """Scroll the journal to each choice and put it back without moving the camera."""
    return t.page.evaluate("""()=>{
        const j=document.getElementById('field-journal'),p=document.getElementById('inspect-panel');
        const top=j.getBoundingClientRect().top+j.clientTop, offset=j.scrollTop;
        const checks=[...document.querySelectorAll('#crew-log ol li')].map(row=>{
            const r=row.getBoundingClientRect();
            j.scrollTop += r.y+r.height/2-top-j.clientHeight/2;
            const b=row.getBoundingClientRect();
            return row.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2));
        });
        j.scrollTop=offset;
        return checks.length===3&&checks.every(Boolean)&&p.scrollTop===0&&j.scrollTop===offset;
    }""")


def panel(t,session,key,i,control,boundaries=False):
    tag=f'panel-{i}'
    base=slug(t.name)
    issue=key=='rain-gardens' and i==5
    origin=measure(t,tag+'-start',base+'-tray.jpg' if issue else None)
    assert origin['clue']==control['clue'] and t.page.evaluate(BRANCHES)==control['branches']
    misses=[]
    for changed in (False,True):
        if changed:
            t.tap('inspect-magnify')
        level=bool(origin['pose']['zoom'])!=changed
        label=tag+('-2x' if level else '-1x')
        for size in EDGES if boundaries else ():
            rotate(t,size)
            photo=None
            if i==0 and not changed and key in FOCUS:
                photo=f'{base}-{size[0]}-closed.jpg'
            narrow=measure(t,label+'-compact',photo)
            if faults(narrow):
                misses.append([size,'closed',faults(narrow)])
        rotate(t,WIDE)
        t.settle()
        t.tap('journal-toggle')
        pose=None
        profiles=[(s,None) for s in EDGES] if boundaries else PROFILES
        for size,insets in profiles:
            rotate(t,size)
            if insets:
                set_insets(t,session,insets)
            photo=base+'.jpg' if i==0 and not changed and size==WIDE and not insets else None
            if i==0 and not changed and key in FOCUS and size in EDGES:
                photo=f'{base}-{size[0]}-open.jpg'
            row=measure(t,label+('-safe' if insets else ''),photo,insets)
            if row['log'] and size==WIDE and not insets:
                t.rows[-1]['review']=review_log(t)
            if pose is None:
                pose=row['pose']
            assert pose['zoom']==level and same_camera(pose,row['pose'])
            assert changed or same_camera(origin['pose'],row['pose'])
            assert row['filter']=='all' and row['clue']==origin['clue']
            issues=faults(row)+([] if row['readable'] else ['clue'])
            if issues:
                if not misses:
                    t.photo(f'{base}-{i}-{size[0]}-issue.jpg')
                misses.append([size,bool(insets),issues])
        set_insets(t,session)
        rotate(t,WIDE)
        t.settle()
        t.tap('journal-toggle')
    t.tap('inspect-magnify')
    restored=inspect(t,tag+'-restored')
    assert same_camera(origin['pose'],restored['pose'])
    assert origin['clue']==restored['clue'] and origin['choices']==restored['choices']
    if misses:
        print('Check',base,i,control['second'],len(misses),misses[:4],flush=True)


def run(browser,url,key,folder,choices,boundaries=False):
    t=Journal(browser,url,key,folder,size=WIDE)
    session=t.page.context.new_cdp_session(t.page)
    base=slug(t.name)
    initial=inspect(t,'entry')
    t.tap('inspect-heading')
    t.tap('inspect-magnify')
    saved=inspect(t,'saved')
    assert same_camera(saved['pose'],dict(initial['pose'],yaw=0,zoom=True))
    branches=t.page.evaluate(BRANCHES)
    for i,(branch,idx,n,control) in enumerate(choices):
        t.tap('inspect-'+branch)
        for k,choice in [(idx,'first'),(n,'second')]:
            buttons=t.page.evaluate(BRANCHES)
            action=list(buttons)[k]
            assert buttons[action]==control[choice]
            t.tap('inspect-'+action)
        panel(t,session,key,i,control,boundaries)
        t.tap('inspect-frontline')
        home=inspect(t,f'panel-{i}-return')
        assert same_camera(saved['pose'],home['pose']) and t.page.evaluate(BRANCHES)==branches
        print(base,i,home['focus'],control['clue'].split(' · ')[0],flush=True)
    session.detach()
    write(folder/(base+'.json'),dict(t.finish(),branches=branches))


def groups(jobs):
    buckets=[[] for _ in range(4)]
    counts=[0]*4
    for key in sorted(jobs,key=lambda k:-len(jobs[k])):
        group=counts.index(min(counts))
        buckets[group].append(key)
        counts[group]+=len(jobs[key])
    return buckets


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('side',choices=STAGES)
    p.add_argument('--url')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    p.add_argument('--sectors',nargs='+',choices=SECTORS)
    p.add_argument('--batch',type=int,choices=range(4))
    p.add_argument('--resume',action='store_true')
    p.add_argument('--boundaries',action='store_true',help='Separate flat-screen 480 and 511 px passes.')
    args=p.parse_args()
    url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7321')
    folder=args.folder/args.side/('boundaries' if args.boundaries else 'webgl')
    folder.mkdir(exist_ok=True,parents=True)
    jobs=schedule()
    keys=args.sectors or (groups(jobs)[args.batch] if args.batch is not None else [*FOCUS,*(k for k in jobs if k not in FOCUS)])
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in keys:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            run(browser,url,key,folder,jobs[key],args.boundaries)
