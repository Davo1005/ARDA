"""Private toolbar trials for the Broken span detour, with no product changes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from base64 import b64decode
import gzip
import itertools
import json
from PIL import Image
import rivetmark_tour as tour

OUT=tour.ROOT.parent/'pocket'
SIZES=((320,568),(340,640),(360,640),(390,844))
SELECTOR=('#inspect-panel[open]:not(.expanded-view) .inspect-toolbar'
          ':has(> #inspect-platform:not([hidden])):has(> #inspect-side-place:not([hidden]))'
          ':has(> #station-walk-toggle:not([hidden]))')


def css(variant):
    if variant=='original':
        return '/* Current */'
    selector=SELECTOR
    base=selector+'{gap:4px;margin-bottom:4px}'
    end={
        'trim':'>:is(#inspect-postcard,#journal-toggle,#inspect-close){padding-inline:2px}',
        'columns':'>button{flex:1 0 calc((100% - 8px)/3);max-width:calc((100% - 8px)/3);white-space:normal;line-height:1.1;padding:2px}',
    }[variant]
    return '@media (pointer:coarse) and (max-width:360px) and (max-height:650px){'+base+selector+end+'}'


VIEW="""()=>{
  const box=e=>[e.offsetLeft,e.offsetTop,e.offsetWidth,e.offsetHeight];
  const buttons=[...document.querySelectorAll('.inspect-toolbar>button')].filter(b=>b.offsetWidth);
  const view=document.querySelector('#inspect-view'),r=view.getBoundingClientRect();
  return {width:innerWidth,height:innerHeight,frameHeight:r.height,
    fits:document.documentElement.scrollWidth<=innerWidth&&r.top>=0&&r.bottom<=innerHeight,
    canvas:[view.width,view.height],buttons:buttons.map(b=>{
      const p=b.getBoundingClientRect();
      return {id:b.id,text:b.innerText,box:box(b),clip:b.scrollWidth>b.clientWidth||b.scrollHeight>b.clientHeight,
        hit:b.contains(document.elementFromPoint(p.x+p.width/2,p.y+p.height/2))};
    })};
}"""


def trial(page,variant,width,folder):
    from playwright.sync_api import expect
    def settle():
        page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
    def tap(name):
        button=page.locator('#inspect-'+name)
        expect(button).to_be_in_viewport()
        button.tap()
        settle()
    style=page.add_style_tag(content=css(variant))
    settle()
    data=dict(name=variant,defaultView=page.evaluate(VIEW),samples=[])
    saved=page.locator('#journal-progress').text_content()
    page.evaluate("()=>document.querySelector('#journal-progress').textContent='11/11'")
    settle()
    data['fullJournal']=page.evaluate(VIEW)
    page.evaluate("s=>document.querySelector('#journal-progress').textContent=s",saved)
    settle()
    if width==320:
        for scale in (1,2):
            if scale==2:
                tap('magnify')
            page.wait_for_function('v=>visit.zoom===v',arg=scale==2)
            sample=page.evaluate(tour.PIXELS)
            file=f'{variant}-{scale}x.jpg'
            page.screenshot(path=folder/file,quality=94)
            data['samples'].append(dict(file=file,zoom=scale,raw=sample))
        tap('expand')
        data['expanded']=page.evaluate(VIEW)
        tap('expand')
        tap('magnify')
    tap('platform')
    expect(page.locator('#inspect-arrival-text')).to_contain_text('Footpath chart')
    data['chart']=page.evaluate(VIEW)
    tap('platform')
    expect(page.locator('#inspect-arrival-text')).to_contain_text('Broken span')
    data['restored']=page.evaluate(VIEW)
    style.evaluate('tag=>tag.remove()')
    settle()
    return data


def record(url,folder,sizes=SIZES):
    from playwright.sync_api import sync_playwright,expect
    from platform_tour_check import OBSERVE
    folder.mkdir(exist_ok=True,parents=True)
    records=[]
    errors=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width,height in sizes:
            page=browser.new_page(viewport=dict(width=width,height=height),is_mobile=True,
                                  has_touch=True,reduced_motion='reduce')
            page.on('pageerror',lambda exc:errors.append(str(exc)))
            page.goto(url.rstrip('/')+'/?world=opal-viaduct',wait_until='domcontentloaded')
            page.locator('#arda-intro-skip').tap()
            page.evaluate(OBSERVE)
            expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','opal-viaduct')
            for name in ('lobby','frontline','crew'):
                page.locator('#inspect-'+name).tap()
            page.wait_for_function("window.visit && Math.abs(visit.x+9.916)<1e-5")
            results=[trial(page,variant,width,folder) for variant in ('original','trim','columns')]
            page.locator('#inspect-district').tap()
            expect(page.locator('#inspect-crew')).to_be_visible()
            page.locator('#inspect-close').tap()
            expect(page.locator('#inspect-lobby')).to_be_visible()
            records.append(dict(width=width,height=height,revision=page.evaluate('arena.mapRevision'),variants=results))
            print(width,[r['defaultView']['frameHeight'] for r in results],flush=True)
            tour.write(folder/'rows.json',records)
            page.close()
    assert not errors,errors


VARIANTS=('original','trim','columns')
STEPS=('defaultView','fullJournal','chart','restored')


def controls(view,n):
    assert view['fits']
    items=view['buttons']
    assert len(items)==n and len({b['id'] for b in items})==n
    for btn in items:
        x,y,w,h=btn['box']
        assert w>=44 and h>=44 and not btn['clip'] and btn['hit']
        assert 0<=x<=view['width']-w and 0<=y<=view['height']-h
        assert btn['text']
    for left,right in itertools.combinations(items,2):
        x,y,w,h=left['box']
        u,v,r,s=right['box']
        assert x+w<=u or u+r<=x or y+h<=v or v+s<=y


def compare(data):
    public=tour.read(tour.ROOT/'tour.json')
    assert len(data['before'])==1 and len(data['after'])==len(SIZES)
    checks=[]
    for stage,rows in data.items():
        for row,size in zip(rows,SIZES):
            assert (row['width'],row['height'])==size
            assert row['revision']==public['builds'][stage][1]['revision']
            assert [q['name'] for q in row['variants']]==list(VARIANTS)
            original,trim,columns=row['variants']
            heights=[]
            for v in row['variants']:
                assert v['defaultView']==v['restored']
                assert len(v['samples'])==(2 if size[0]==320 else 0)
                for step in STEPS:
                    controls(v[step],11)
                    assert [(b['id'],b['text']) for b in v[step]['buttons']]==[
                        (b['id'],b['text']) for b in original[step]['buttons']]
                    assert v[step]['frameHeight']>=original[step]['frameHeight']
                assert '11/11' in next(b['text'] for b in v['fullJournal']['buttons'] if b['id']=='journal-toggle')
                heights.append([v[k]['frameHeight'] for k in STEPS[:3]])
                if size[0]==320:
                    controls(v['expanded'],2)
                    assert v['expanded']==original['expanded'] and v['expanded']['frameHeight']==454
            assert heights[1]==heights[2]
            if size[0]==390:
                assert heights[0]==heights[1]
            if size[0]==320:
                assert heights[0][0]==71.15625 and heights[1][0]==121.15625
            if stage=='after':
                checks.append(dict(width=size[0],height=size[1],original=heights[0],trim=heights[1],columns=heights[2]))
    frames={}
    for old,new in zip(data['before'][0]['variants'],data['after'][0]['variants'],strict=True):
        for step in (*STEPS,'expanded'):
            assert old[step]==new[step]
        stats=[]
        for a,b,zoom in zip(old['samples'],new['samples'],(1,2),strict=True):
            assert a['zoom']==b['zoom']==zoom
            for sample in (a['raw'],b['raw']):
                assert sample['surface']==new['defaultView']['canvas']
            delta=tour.delta(a['raw'],b['raw'])
            stats.append(dict(zoom=zoom,sameCentres=sum(delta['centreSame']),
                              affectedRings=sum(v>0 for v in delta['changed']),changes=delta['changed']))
        frames[old['name']]=stats
    assert frames['columns']==frames['trim']
    assert [q['sameCentres'] for q in frames['original']]==[4,5]
    assert [q['sameCentres'] for q in frames['trim']]==[7,8]
    assert all(q['affectedRings']==8 for q in frames['trim'])
    return dict(frameHeights=checks,pixels=frames,targets=11,minimumSide=44,
                css={name:css(name) for name in VARIANTS[1:]},recommendation='Retest trim across all applicable detours before release.')


def seal(root):
    OUT.mkdir(parents=True,exist_ok=True)
    data={}
    photos={}
    for stage in ('before','after'):
        folder=root/('pocket-before' if stage=='before' else 'pocket')
        data[stage]=rows=tour.read(folder/'rows.json')
        for v in rows[0]['variants']:
            for q in v['samples']:
                file=q['file']
                image=(folder/file).read_bytes()
                photos.setdefault(file,{})[stage]=sha256(image).hexdigest()
                (OUT/(stage+'-'+file)).write_bytes(image)
    report=compare(data)
    tape=gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)
    (OUT/'trials.json.gz').write_bytes(tape)
    tour.write(OUT/'comparison.json',dict(report,photos=photos,sha256=sha256(tape).hexdigest()))


def verify():
    tape=(OUT/'trials.json.gz').read_bytes()
    data=json.loads(gzip.decompress(tape))
    report=tour.read(OUT/'comparison.json')
    assert sha256(tape).hexdigest()==report.pop('sha256')
    photos=report.pop('photos')
    assert report==compare(data) and len(photos)==6
    for stage in ('before','after'):
        for v in data[stage][0]['variants']:
            for s in v['samples']:
                path=OUT/(stage+'-'+s['file'])
                assert sha256(path.read_bytes()).hexdigest()==photos[s['file']][stage]
                with Image.open(path) as img:
                    assert img.size==(320,568)
                    img.verify()
    print('Verified two private CSS trials on four touch sizes and six matched 320 px photo pairs.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('folder',type=Path,nargs='?')
    parser.add_argument('--before')
    parser.add_argument('--after')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        record(args.after,args.folder/'pocket')
        record(args.before,args.folder/'pocket-before',SIZES[:1])
    if args.action!='verify':
        seal(args.folder)
    verify()
