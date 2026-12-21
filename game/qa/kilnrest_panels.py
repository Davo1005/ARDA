"""Public story panels outside Glaze Circuit, using Wakebend as the reference."""
import argparse
import json
from pathlib import Path
from shutil import copyfile
from waystitch_story import TourPage, digest, read, write

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/kilnrest/panels'
SCRATCH = Path('.local-check/kilnrest-panels')
SECTORS = read(ROOT.parents[1]/'wakebend/atlas.json')['sectors']
STAGES = ('before', 'after')
INPUTS = {1120:790,320:568}
PHOTO_LABEL = {'depot':'switchyard','harbor':'breakwater','cinder-library':'cinder-library'}

# The route begins at the first story button or a second story (T).
# Later digits are zero-based button slots, including gaps in the markup.
MAIN = {'depot':'0', 'observatory':'0', 'harbor':'0000', 'kiln-arcade':'0',
        'tideglass-works':'00', 'kestrel-cableway':'0', 'gyumri':'0', 'lisbon':'1',
        'marrakesh':'000010', 'rio-de-janeiro':'00000', 'stockholm':'0', 'melbourne':'00010'}
EXTRA = {'salt-archive':'0','cinder-library':'0','saffron-tideworks':'0'}
SLOTS = {'0':'story','1':'story-other','2':'story-third','T':'thread'}
PHOTOS = {('depot','0'),('cinder-library','T0'),('harbor','00000')}
DEEP = {('depot','0'),('cinder-library','T0'),('harbor','00000'),('melbourne','000010')}
RECORD = """() => {
  const by = id=>document.getElementById(id), p=by("inspect-panel"), c=by("inspect-view");
  const visible=e=>e.getClientRects().length>0;
  const controls=[...p.querySelectorAll("button,select")].filter(visible);
  const missed=controls.filter(b=>{
    const r=b.getBoundingClientRect();
    return !b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
  });
  const readable=e=>{
    if(!visible(e))return null;
    const range=document.createRange();
    range.selectNodeContents(e);
    const lines=[...range.getClientRects()];
    return lines.length>0 && lines.every(r=>r.left>=0 && r.right<=innerWidth && r.top>=0 &&
      r.bottom<=innerHeight && e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)));
  };
  const choices=[...p.querySelectorAll('.story-actions button')].filter(visible);
  return {single:p.hasAttribute('data-single-choice'),pose:visit, frame:[c.width,c.height], expanded:p.classList.contains("expanded-view"),
    overflow:[p.scrollWidth-p.clientWidth,p.scrollHeight-p.clientHeight],
    missed:missed.map(e=>e.id), hint:readable(by("inspect-hint")), readable:readable(by("inspect-arrival-text")),
    clue:by("inspect-arrival-text").innerText, choices:choices.map(b=>b.innerText),
    buttons:choices.map(b=>b.id), renderer:scenicFrame.software?'canvas':'webgl'};
}"""


def collect(browser,url,world,width,folder,mode='webgl'):
    from world_scenic_check import observe
    from place_postcard_check import download
    from platform_tour_check import OBSERVE
    page=browser.new_page(viewport=dict(width=width,height=INPUTS[width]), reduced_motion='reduce',
                          has_touch=width==320,is_mobile=width==320)
    TourPage(page,mode,folder)
    errors,rows,pictures,returns=[],[],{},[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(9500)
    page.goto(url.rstrip('/')+'/?world='+world,wait_until='domcontentloaded')

    def press(key):
        b=page.locator('#'+key)
        if width==320:
            b.tap()
        else:
            b.press('Enter')

    def snap(path,kind):
        page.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done())))")
        state=page.evaluate(RECORD)
        assert state['renderer']==mode
        rows.append(dict(path=path,kind=kind,**state))
        return state

    press('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE)
    press('inspect-lobby')
    page.wait_for_function("w=>window.arena?.world===w && window.visit?.zoom===false",arg=world)
    initial=snap('','entry')
    revision=page.evaluate('arena.mapRevision')
    paths=['0'+MAIN.get(world,'')]
    if world in EXTRA:
        paths.append('T'+EXTRA[world])
    for route in paths:
        for n,slot in enumerate(route):
            path=route[:n+1]
            press('inspect-'+SLOTS[slot])
            # Include each endpoint as well as the start, even for a linear route.
            if n and n<len(route)-1 and not (world=='harbor' and n==1) and not (world=='marrakesh' and n in (4,5)):
                continue
            first=snap(path,'story')
            if (world,path) in PHOTOS and mode=='webgl' and (world!='harbor' or width==1120):
                image=folder/f'{world}-{width}.jpg'
                page.screenshot(path=image,quality=88)
                pictures[image.name]=digest(image)
            press('inspect-magnify')
            second=snap(path,'story')
            assert first['pose']['zoom']!=second['pose']['zoom']
            if (world,path) in DEEP:
                press('inspect-expand')
                snap(path,'expanded')
                press('inspect-magnify')
                snap(path,'expanded')
                press('inspect-expand')
                snap(path,'restored')
                press('journal-toggle')
                snap(path,'journal')
                press('journal-toggle')
            else:
                press('inspect-magnify')
        press('inspect-frontline')
        returned=snap(route,'return')
        returns.append(returned['pose']==initial['pose'])
    rotated=[]
    if world=='marrakesh' and width==320:
        # The same short-phone selector is used for the bowl and the jar.
        for slot in paths[0]:
            press('inspect-'+SLOTS[slot])
        page.set_viewport_size(dict(width=568,height=320))
        for control in (None,'journal-toggle','inspect-magnify','journal-toggle'):
            if control:
                press(control)
            page.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done())))")
            sample=page.evaluate(RECORD)
            assert sample['clue'].startswith('Jar carving')
            sample['journal']=page.locator('#field-journal').is_visible()
            rotated.append(sample)
    cards=[]
    if world in ('depot','cinder-library'):
        # Keep the save notification out of earlier layout measurements.
        # Trigger after the real story handler, in the same click before the next frame.
        route=paths[-1]
        for slot in route[:-1]:
            press('inspect-'+SLOTS[slot])
        button='inspect-'+SLOTS[route[-1]]
        name=next(r['clue'].split(' · ')[0] for r in rows if r['kind']=='story' and r['path']==route)
        page.evaluate("""id=>document.getElementById(id).addEventListener('click',()=>{
            window.instant={pose:visit,focus:document.activeElement.id};
            document.getElementById('inspect-postcard').click();
        },{once:true})""",button)
        path=folder/f'{world}-{width}-{mode}.png'
        card=download(page,world,name,path,trigger=lambda:press(button))
        instant=page.evaluate('instant')
        assert instant['focus']=='inspect-view'
        frame=next(r for r in rows if r['path']==route and r['kind']=='story')
        assert frame['pose']==instant['pose'] and frame['frame']==card['frame']
        cards.append(card)
    press('inspect-close')
    assert page.locator('#inspect-panel[data-single-choice]').count()==0
    assert page.locator('#inspect-panel').is_hidden() and not errors
    page.close()
    record=dict(sector=SECTORS[world]['name'],width=width,height=INPUTS[width],revision=revision,
                renderer=mode,returns=returns,rows=rows,pictures=pictures,errors=errors,cards=cards,rotated=rotated)
    write(folder/f'{world}-{width}-{mode}.json',record)
    print(world,width,mode,returns,[(r['path'],len(r['buttons']),r['overflow'][1],r['hint'],r['missed'])
          for r in rows if r['kind']=='story'][::2],flush=True)


def run(args):
    from playwright.sync_api import sync_playwright
    folder=args.folder/args.action
    folder.mkdir(exist_ok=True,parents=True)
    url=args.url or ('http://127.0.0.1:5081' if args.action=='before' else 'http://127.0.0.1:7302')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world in args.sectors or SECTORS:
            if world=='seoul':
                continue
            for width in INPUTS:
                for mode in ('webgl','canvas') if world in ('depot','cinder-library') else ('webgl',):
                    if args.resume and (folder/f'{world}-{width}-{mode}.json').exists():
                        continue
                    collect(browser,url,world,width,folder,mode)


def compare(a,b):
    for key in ('sector','width','height','revision','renderer','returns','errors'):
        assert a[key]==b[key],(key,a[key],b[key])
    assert a['returns'] and all(a['returns']) and not a['errors']
    assert len(a['rows'])==len(b['rows'])
    counts={}
    visits=[]
    fitted=[]
    entry=[]
    primary={r['path'] for r in b['rows'] if r['kind']=='story' and r['buttons']==['inspect-story']}
    for old,new in zip(a['rows'],b['rows'],strict=True):
        kind=old['kind']
        counts[kind]=counts.get(kind,0)+1
        label=(a['sector'],a['renderer'],a['width'],kind,old['path'])
        # Buttons without IDs in the scrollable journal are list entries. They
        # may lie beyond its scrollport, independently of the outer dialog.
        assert not old.get('single')
        assert new['single']==(kind not in ('entry','return') and new['path'] in primary),label
        if kind in ('entry','return'):
            assert old['hint']==new['hint'] and old['frame']==new['frame']
            entry.append(new['overflow'][1])
        if kind=='journal':
            fitted.append([new['path'],old['overflow'][1],new['overflow'][1],new['frame']])
        for r in (old,new):
            assert not r['overflow'][0] and r['frame'][1]>0,label
            assert not r['missed'] or (kind=='journal' and not any(r['missed'])),label
            assert r['expanded']==(kind=='expanded')
            if kind not in ('entry','return','expanded'):
                assert r['readable'],label
        for field in ('buttons','choices','renderer','clue','path','kind','expanded','readable','missed'):
            assert old[field]==new[field],(label,field)
        assert dict(old['pose'],yaw=new['pose']['yaw'])==new['pose']
        assert abs(old['pose']['yaw']-new['pose']['yaw'])<1e-10
        if kind in ('entry','return','expanded') or a['width']==320 or old['buttons']!=['inspect-story']:
            assert old['frame']==new['frame'] and old['overflow']==new['overflow'],label
        assert old['frame'][0]==new['frame'][0] and new['frame'][1]<=old['frame'][1],label
        if kind not in ('entry','return'):
            assert new['overflow']==[0,0] and new['hint']==(None if kind=='expanded' else True),label
        if kind=='story':
            if old['overflow'][1]:
                assert old['hint'] is False and old['frame'][1]-new['frame'][1]==old['overflow'][1]
            else:
                assert old['frame']==new['frame']
            visits.append([old['path'],old['clue'].split(' · ')[0],len(old['buttons']),
                           2 if old['pose']['zoom'] else 1,old['frame'][1],new['frame'][1]])
    assert counts['story']==len(visits)
    for path in {v[0] for v in visits}:
        assert sorted(v[3] for v in visits if v[0]==path)==[1,2]
    cards=[]
    for x,y in zip(a.get('cards',[]),b.get('cards',[]),strict=True):
        assert x['exactFrame'] and y['exactFrame']
        assert dict(x,frame=y['frame'],sha256=y['sha256'])==y
        cards.append(dict(caption=x['caption'],old=x['frame'],new=y['frame'],before=x['sha256'],after=y['sha256']))
    landscape=[]
    for x,y in zip(a.get('rotated',[]),b.get('rotated',[]),strict=True):
        assert y['single'] and dict(x,single=True)==y
        assert y['overflow']==[0,0] and y['hint'] and y['readable'] and not any(y['missed'])
        landscape.append([2 if y['pose']['zoom'] else 1,y['journal'],y['frame']])
    return dict(sector=a['sector'],renderer=a['renderer'],width=a['width'],counts=counts,
                returns=len(a['returns']),entryOverflow=entry,visits=visits,cards=cards,
                journals=fitted,landscape=landscape)


def report(folder):
    result=[]
    photos={}
    for world in SECTORS:
        if world=='seoul':
            continue
        for width in INPUTS:
            for mode in ('webgl','canvas') if world in ('depot','cinder-library') else ('webgl',):
                files=[folder/s/f'{world}-{width}-{mode}.json' for s in STAGES]
                first,last=map(read,files)
                assert first['revision']==SECTORS[world]['after']
                result.append(compare(first,last))
                for source,data in zip(files,(first,last),strict=True):
                    for card in data.get('cards',[]):
                        assert digest(source.parent/card['file'])==card['sha256']
                    for name,checksum in data['pictures'].items():
                        path=source.parent/name
                        assert digest(path)==checksum
                        label=PHOTO_LABEL[world]
                        photos[f'{source.parent.name}-{label}-{width}.jpg']=checksum
    return dict(before='Wakebend',after='Kilnrest',
                visitColumns=['route','stop','buttons','zoom','heightBefore','heightAfter'],
                rows=result,photos=photos)


def verify(info):
    from collections import Counter
    rows=info['rows']
    assert info['before']=='Wakebend' and info['after']=='Kilnrest'
    assert len({(r['sector'],r['renderer'],r['width']) for r in rows})==50
    assert len(rows)==50 and len({r['sector'] for r in rows})==23
    assert len(info['photos'])==10
    assert sum(r['returns'] for r in rows)==58
    counts=Counter()
    choices=Counter()
    improvements=Counter()
    sectors=set()
    for row in rows:
        counts.update(row['counts'])
        assert row['entryOverflow']==[57 if row['width']==1120 else 0]*(1+row['returns'])
        for path in {v[0] for v in row['visits']}:
            assert sorted(v[3] for v in row['visits'] if v[0]==path)==[1,2]
        assert row['counts']['story']==len(row['visits'])
        for path,name,n,zoom,old,new in row['visits']:
            assert zoom in (1,2)
            choices[n]+=1
            if old!=new:
                assert n==1 and row['width']==1120 and 0<new<old
                improvements[old-new]+=1
                sectors.add(row['sector'])
    assert counts=={'entry':50,'story':196,'expanded':24,'journal':12,'restored':12,'return':58}
    assert choices=={1:76,2:100,3:20} and improvements=={57:10,76:14,95:8}
    assert len(sectors)==13
    cards=[card for r in rows for card in r['cards']]
    assert len(cards)==8 and sum(c['old']!=c['new'] for c in cards)==2
    for c in cards:
        assert (c['old']==c['new'])==(c['before']==c['after'])
    journals=[j for r in rows for j in r['journals']]
    assert len(journals)==12 and all(j[2]==0 for j in journals)
    assert sum(j[1]>0 for j in journals)==4
    landscape=[row for r in rows for row in r['landscape']]
    assert {(z,j) for z,j,frame in landscape}=={(z,j) for z in (1,2) for j in (False,True)}
    print('Matched',sum(counts.values())+len(landscape),'views,',sum(improvements.values()),'story hints restored,',len(cards),'immediate PNG pairs.')


def archive(folder=None):
    if folder:
        data=report(folder)
        verify(data)
        ROOT.mkdir(parents=True,exist_ok=True)
        for photo in data['photos']:
            stage,name=photo.split('-',1)
            label,width=name.rsplit('-',1)
            world=next(k for k,v in PHOTO_LABEL.items() if v==label)
            copyfile(folder/stage/f'{world}-{width}',ROOT/photo)
        (ROOT/'panels.json').write_bytes((json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    info=read(ROOT/'panels.json')
    for photo,checksum in info['photos'].items():
        assert digest(ROOT/photo)==checksum
    verify(info)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'verify','seal'))
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',nargs='+')
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    if args.action in STAGES:
        run(args)
    else:
        archive(args.folder if args.action=='seal' else None)
