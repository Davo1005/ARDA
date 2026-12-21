"""Measure white frame and tray marks in the public Rime Ferry crane views."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import gzip
import json
from pathlib import Path
from shutil import copyfile
from urllib.request import urlopen
from PIL import Image, ImageChops

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/seedrise/ferry'
SCRATCH=Path('.local-check/seedrise-ferry')
WORLD='stockholm'
MODULE='assets/worlds/stockholm/'
WIDTHS=(320,1120)
PICKS=('first','sunPick','firPick')


def read(path):
    return json.loads(path.read_bytes())


def write(path,data):
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def tour(browser,url,width,folder):
    from playwright.sync_api import expect
    from seedwake_tour_check import STOPS, OBSERVE
    touch=width==320
    page=browser.new_page(viewport=dict(width=width,height=568 if touch else 790),
                          is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    errors,visits,shots,photos=[],[],{},{}
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    page.set_default_timeout(10000)

    def press(key):
        button=page.locator('#'+key)
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def choose(label,step,secondary=False):
        key='inspect-story-other' if secondary else 'inspect-story'
        expect(page.locator('#'+key)).to_have_text(label)
        press(key)
        name,x,z,phrase=STOPS[step]
        clue=page.locator('#inspect-arrival-text')
        expect(clue).to_contain_text(phrase)
        expect(page.locator('#inspect-seed')).to_have_attribute('data-stage',step)
        page.wait_for_function('p=>Math.hypot(visit.x-p.x,visit.z-p.z)<1e-5',arg=dict(x=x,z=z))
        if name=='Bow crane':
            page.wait_for_function('step=>cargo?.stage===step && cargo.still',arg=step)
        cargo=page.evaluate('cargo??null')
        visits.append(dict(step=step,label=label,text=clue.inner_text(),cargo=cargo))
        if step not in PICKS or step in shots:
            return
        if step!='first':
            expect(page.locator('#inspect-story')).to_have_text('Left frame')
            expect(page.locator('#inspect-story-other')).to_have_text('Right frame')
        shots[step]={}
        for zoom in (2,1):
            page.wait_for_function('z=>visit.zoom===z',arg=zoom==2)
            data=page.evaluate("""()=>{
                const c=document.getElementById('inspect-view');
                return {pose:visit,load:cargo,w:c.width,h:c.height};
            }""")
            assert data['pose']['y']==(.4 if zoom==2 else 0)
            shots[step][str(zoom)]=data
            if zoom==2:
                path=folder/f'{width}-{step}.jpg'
                page.screenshot(path=path,quality=94)
                photos[path.name]=digest(path)
            press('inspect-magnify')
        page.wait_for_function('visit.zoom')

    press('arda-intro-skip')
    page.evaluate(OBSERVE.replace('window.visit =','window.cargo=p.nurseryLoad; window.visit ='))
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='stockholm' && window.visit?.zoom===false")
    revision=page.evaluate('arena.mapRevision')
    origin=page.evaluate('visit')
    for label,step in [('Load ferry','nursery'),('Read seals','banks'),('Find call','call'),
                       ('Trace call','lock'),('Find lever','lever'),('Check ferry','deck'),('Use crane','first')]:
        choose(label,step)

    def load(kind,last):
        right=kind=='fir'
        choose('Spruces' if right else 'Sunflowers',kind+('Last' if last else 'Pick'),right and not last)
        choose('Left frame' if right else 'Right frame',kind+('Full' if last else 'Miss'),not right)
        choose('Right frame' if right else 'Left frame',kind+('Both' if last else 'Set'),right)

    load('sun',False)
    load('fir',True)
    choose('Unload','first',True)
    load('fir',False)
    load('sun',True)
    choose('Signal crew','done')
    choose('See nursery','home')
    press('inspect-frontline')
    page.wait_for_function('o=>visit.zoom===o.zoom&&visit.x===o.x&&visit.z===o.z&&cargo==null',arg=origin)
    restored=page.evaluate('visit')
    page.close()
    assert not errors and origin==restored
    return dict(width=width,revision=revision,visits=visits,shots=shots,photos=photos,
                errors=errors,origin=origin,restored=restored)


def visit(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in WIDTHS:
            data=tour(browser,url,width,folder)
            write(folder/f'{width}.json',data)
            print(width,data['revision'],data['shots']['sunPick'])


FRAME='ticks(p,s===1?1:2,0,2.301,.12,.152);'
HELD='for(const u of flower?[0]:[-.077,.077])plate(foam,x+u,y+.104,-41.425,.068,.09);'
PLATE='p.rect(ink,-s*.95,2.301,.135,.66,.394);'
LARGE='for(const d of s===1?[0]:[-.19,.19])p.rect(snow,-s*.95+d,2.301,.14,.16,.282);'
VARIANTS=('original','frame','tray','trial','blank','repeat')


def mark(source,tag):
    assert source.count(FRAME)==1
    if tag=='frame':
        return source.replace(FRAME,'')
    if tag in ('trial','blank'):
        return source.replace(FRAME,PLATE+(LARGE if tag=='trial' else ''))
    raise ValueError(tag)


def render(browser,url,folder,tours):
    from airwave_views import OPEN,LOAD_800,SNAP
    src={name:urlopen(url+'/'+MODULE+name).read() for name in ('catkin.js','nursery-load.js')}
    original,masks,trial={}, {}, {}
    photos={}
    for tag in VARIANTS:
        page=browser.new_page()
        if tag in ('frame','trial','blank'):
            code=mark(src['catkin.js'].decode(),tag)
            page.route('**/catkin.js*',lambda r:r.fulfill(status=200,content_type='text/javascript',body=code))
        if tag=='tray':
            code=src['nursery-load.js'].decode()
            assert code.count(HELD)==1
            code=code.replace(HELD,'')
            page.route('**/nursery-load.js*',lambda r:r.fulfill(status=200,content_type='text/javascript',body=code))
        page.goto(url+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD_800,WORLD)
        for tour_data in tours:
            assert tour_data['revision']==revision
            width=tour_data['width']
            for step,samples in tour_data['shots'].items():
                for z,data in samples.items():
                    for mode in ('webgl','canvas'):
                        pose=data['pose']
                        actor=dict(pose,nurseryLoad=data['load'],id='reader',crouching=pose['crouch'])
                        params=dict(w=data['w'],h=data['h'],actor=actor,zoom=int(z),
                                    mode='smooth' if width==320 and mode=='webgl' else mode)
                        key=f'{width}-{mode}-{step}-{z}'
                        result=page.evaluate(SNAP,params)
                        frame=Image.open(BytesIO(b64decode(result))).convert('RGB')
                        if tag=='original':
                            original[key]=frame
                            masks[key]={}
                        elif tag=='repeat':
                            assert original[key].tobytes()==frame.tobytes(),key
                        elif tag=='trial':
                            trial[key]=frame
                        else:
                            control=trial[key] if tag=='blank' else original[key]
                            delta=ImageChops.difference(control.convert('L'),frame.convert('L'))
                            box=delta.getbbox()
                            if box:
                                l,t,r,b=box
                                assert (r-l)<frame.width*.55 and (b-t)<frame.height*.4,(key,box)
                            values=delta.load()
                            masks[key][tag]=[[x,y,values[x,y]] for x in range(l,r) for y in range(t,b)
                                             if values[x,y]] if box else []
                        if key=='320-webgl-firPick-2' and tag in ('original','trial'):
                            path=folder/f'{tag}-spruces.webp'
                            frame.save(path,lossless=True)
                            photos[path.name]=digest(path)
        page.close()
        print(tag,flush=True)
    return dict(tours=tours,masks=masks,photos=photos,
                sources={name:sha256(data).hexdigest() for name,data in src.items()})


def study(url,folder):
    from playwright.sync_api import sync_playwright
    tours=[read(folder/f'{w}.json') for w in WIDTHS]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        data=render(browser,url,folder,tours)
    write(folder/'study.json',data)


ROUTE=('nursery banks call lock lever deck first sunPick sunMiss sunSet firLast '
       'firFull firBoth first firPick firMiss firSet sunLast sunFull sunBoth done home').split()


def count(values,width):
    sides=[]
    for left in (True,False):
        side=[v for v in values if (v[0]<width//2)==left and v[2]>=32]
        columns=sorted({x for x,_,_ in side})
        gap=max((j-i-1 for i,j in zip(columns,columns[1:])),default=0)
        sides.append(dict(strong=len(side),columns=columns,gap=gap))
    return sides


def measure(data):
    results={}
    for tour_data in data['tours']:
        width=tour_data['width']
        assert not tour_data['errors'] and tour_data['origin']==tour_data['restored']
        assert [v['step'] for v in tour_data['visits']]==ROUTE
        for item in tour_data['visits']:
            cargo,step=item['cargo'],item['step']
            if step.endswith(('Miss','Full')):
                assert cargo['miss'] and cargo['held']==step[:3]
                assert bool(cargo.get('fir' if step.startswith('sun') else 'sun'))==step.endswith('Full')
            if step.endswith('Both') or step=='done':
                assert cargo['sun'] and cargo['fir']
        for step in PICKS:
            for zoom in (1,2):
                shot=tour_data['shots'][step][str(zoom)]
                assert shot['load']['stage']==step and shot['load']['still']
                for mode in ('webgl','canvas'):
                    key=f'{width}-{mode}-{step}-{zoom}'
                    masks=data['masks'][key]
                    assert set(masks)=={'frame','tray','blank'}
                    assert all(0<=x<shot['w'] and 0<=y<shot['h'] and 0<v<=255
                               for values in masks.values() for x,y,v in values)
                    results[key]={tag:count(values,shot['w']) for tag,values in masks.items()}
    assert set(results)==set(data['masks']) and len(results)==24
    return results


def seal(folder):
    data=read(folder/'study.json')
    ROOT.mkdir(exist_ok=True,parents=True)
    data['measurements']=measure(data)
    for manifest in [data['photos'],*[t['photos'] for t in data['tours']]]:
        for filename in manifest:
            copyfile(folder/filename,ROOT/filename)
    path=ROOT/'masks.json.gz'
    raw=json.dumps(data.pop('masks'),separators=(',',':')).encode()
    path.write_bytes(gzip.compress(raw,mtime=0))
    data['maskDigest']=digest(path)
    write(ROOT/'study.json',data)


def verify():
    data=read(ROOT/'study.json')
    assert [t['width'] for t in data['tours']]==list(WIDTHS)
    assert len({t['revision'] for t in data['tours']})==1
    for name,sha in data['sources'].items():
        assert digest(ROOT.parents[3]/'work/full-game/PrismYard.Server/wwwroot'/MODULE/name)==sha
    for manifest in [data['photos'],*[t['photos'] for t in data['tours']]]:
        for name,sha in manifest.items():
            assert digest(ROOT/name)==sha
    path=ROOT/'masks.json.gz'
    assert digest(path)==data['maskDigest']
    data['masks']=json.loads(gzip.decompress(path.read_bytes()))
    results=measure(data)
    assert results==data['measurements']
    for key,values in results.items():
        left,right=values['frame']
        test=values['blank']
        assert test[0]['strong']>0 and test[1]['strong']>0 and test[1]['gap']>=1
        if '-first-' in key:
            assert left['strong']>0 and right['strong']>0
            assert not any(mark['strong'] for mark in values['tray'])
        else:
            held=0 if 'sunPick' in key else 1
            assert not values['frame'][held]['strong'] and values['frame'][1-held]['strong']
            first=key.replace('sunPick','first').replace('firPick','first')
            assert test==results[first]['blank']
    assert not results['320-webgl-sunPick-1']['tray'][0]['strong']
    print('44 tour stops and 24 camera replays. Original held-side counts vanish in all 16 loaded views.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.action=='capture':
        visit(args.url.rstrip('/'),args.folder)
        study(args.url.rstrip('/'),args.folder)
    else:
        if args.action=='seal':
            seal(args.folder)
        verify()
