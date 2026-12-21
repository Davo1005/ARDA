"""Measure the loose petal that gives away the sorter in Rosevault."""
from argparse import ArgumentParser
from base64 import b64decode
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from shutil import copyfile
from urllib.request import urlopen
from PIL import Image, ImageChops
from waystitch_story import DETAIL, digest, read, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/raincurl/rose'
SCRATCH=Path('.local-check/raincurl-rose')
WORLD='yerevan'
MODULE='assets/worlds/yerevan/fourfold.js'
MARK='tile(loose?"ffCut":'
ROUTE=('Call train','Four','Four','Blue','Look','Orange')


def modes(width):
    return ('webgl','smooth','canvas') if width==320 else ('webgl','canvas')


def tour(browser,url,folder,width):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE
    from world_scenic_check import observe
    touch=width==320
    height=568 if touch else 790
    page=browser.new_page(viewport=dict(width=width,height=height),is_mobile=touch,has_touch=touch)
    page.set_default_timeout(15000)
    errors,shots,photos=[],{},{}
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')

    def press(key):
        button=page.locator('#'+key)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def snapshot(key):
        row=page.evaluate(DETAIL)
        shots[key]=row
        if key=='2' or (key in ('1','Blue') and touch):
            shot=folder/f'sorter-{width}-{key}.jpg'
            page.screenshot(path=shot,quality=95)
            photos[shot.name]=digest(shot)

    press('arda-intro-skip')
    smoothing=page.locator('#small-screen-smoothing').is_checked()
    observe(page)
    page.evaluate(OBSERVE)
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='yerevan' && !visit.zoom")
    initial=page.evaluate('visit')
    for i,label in enumerate(ROUTE):
        button='inspect-story' if page.locator('#inspect-story').inner_text()==label else 'inspect-story-other'
        expect(page.locator('#'+button)).to_have_text(label)
        press(button)
        if i==2:
            page.wait_for_function('visit.zoom&&visit.x===-22.1')
            snapshot('2')
            press('inspect-magnify')
            page.wait_for_function('!visit.zoom')
            snapshot('1')
        if i>2:
            snapshot(label)
    press('inspect-frontline')
    page.wait_for_function('o=>Object.keys(o).every(k=>o[k]===visit[k])',arg=initial)
    page.close()
    assert not errors
    return dict(width=width,height=height,touch=touch,smoothing=smoothing,
                photos=photos,shots=shots,errors=errors)


def amend(source,version):
    assert source.count(MARK)==1
    if version=='absent':
        return source.replace(MARK,'if(!loose)'+MARK)
    if version=='amber':
        return source.replace(MARK,'tile(loose?"flLamp":')
    assert version=='installed'
    return source


def pixels(installed,absent):
    diff=ImageChops.difference(installed,absent)
    if not diff.getbbox():
        return []
    left,top,right,bottom=diff.getbbox()
    assert right-left<installed.width*.12 and bottom-top<installed.height*.25,(left,top,right,bottom)
    return [[x,y,*installed.getpixel((x,y)),*absent.getpixel((x,y))]
            for y in range(top,bottom) for x in range(left,right)
            if any(diff.getpixel((x,y)))]


def replay(browser,url,source,tours,folder):
    from airwave_views import OPEN, LOAD_800, SNAP
    masks,blank,photos={},{},{}
    for version in ('absent','installed','amber'):
        page=browser.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        body=amend(source,version)
        if version!='installed':
            page.route('**/fourfold.js*',lambda r:r.fulfill(status=200,content_type='text/javascript',body=body))
        page.goto(url+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD_800,WORLD)
        for tour in tours:
            width=tour['width']
            for zoom in (1,2):
                shot=tour['shots'][str(zoom)]
                assert shot['revision']==revision
                w,h=shot['raw']
                point=shot['pose']
                actor=dict(point,id='porter',crouching=point['crouch'])
                for engine in modes(width):
                    key=f'{width}-{engine}-{zoom}'
                    params=dict(actor=actor,w=w,h=h,zoom=zoom,mode=engine)
                    def capture():
                        raw=b64decode(page.evaluate(SNAP,params))
                        return Image.open(BytesIO(raw)).convert('RGB')
                    frame=capture()
                    assert frame.tobytes()==capture().tobytes()
                    if version=='absent':
                        blank[key]=frame
                        continue
                    masks.setdefault(key,{})[version]=pixels(frame,blank[key])
                    if engine=='smooth':
                        dst=folder/f'{version}-{zoom}.webp'
                        frame.save(dst,lossless=True)
                        photos[dst.name]=digest(dst)
        assert not errors,errors
        page.close()
        print('Replayed',version,flush=True)
    return masks,photos


def measure(values):
    assert values
    x,y=zip(*[v[:2] for v in values])
    # Same amber used by the nearby indicator lights. Compare every
    # channel at the best matching pixel, including antialiased edges.
    distances=[max(255-r,abs(g-115),abs(b-54)) for _,_,r,g,b,*_ in values]
    gray=orange=bright=0
    for _,_,r,g,b,a,c,d in values:
        gray+=abs(.299*(r-a)+.587*(g-c)+.114*(b-d))>=32
        warm=r>=g+32 and g>=b+16
        orange+=warm
        bright+=warm and r>=160
    return dict(box=[min(x),min(y),max(x)+1,max(y)+1],changed=len(values),
                gray=gray,orange=orange,bright=bright,lampError=min(distances),
                exactLamp=distances.count(0))


def report(masks):
    return {key:{version:measure(values) for version,values in variants.items()}
            for key,variants in masks.items()}


def capture(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    raw=urlopen(url+'/'+MODULE,timeout=12).read()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        tours=[tour(browser,url,folder,width) for width in (320,1120)]
        write(folder/'public.json',tours)
        print('Public tour complete',flush=True)
        masks,photos=replay(browser,url,raw.decode(),tours,folder)
    data=dict(source=sha256(raw).hexdigest(),tours=tours,photos=photos,results=report(masks))
    dst=folder/'pixels.json.gz'
    dst.write_bytes(gzip.compress(json.dumps(masks,separators=(',',':')).encode(),mtime=0))
    data['pixels']=digest(dst)
    write(folder/'results.json',data)
    for key,result in data['results'].items():
        print(key,result)


def verify(folder=None):
    if folder:
        verify_folder(folder)
        ROOT.mkdir(parents=True,exist_ok=True)
        data=read(folder/'results.json')
        for path in ('pixels.json.gz','results.json',*data['photos'],
                     *(name for row in data['tours'] for name in row['photos'])):
            copyfile(folder/path,ROOT/path)
    verify_folder(ROOT)
    print('Public sorter, wrong answer, retry, ticket and ten camera comparisons verified.')


def verify_folder(folder):
    data=read(folder/'results.json')
    archive=folder/'pixels.json.gz'
    assert digest(archive)==data['pixels']
    masks=json.loads(gzip.decompress(archive.read_bytes()))
    assert data['results']==report(masks)
    assert len(data['source'])==64
    revision=set()
    expected={'2':('Sorter jaw','Blue','Orange'),'Blue':('Sorter pause','Look','Orange'),
              'Orange':('Ticket punch','Call box','Board')}
    expected['1']=expected['Look']=expected['2']
    assert [row['width']for row in data['tours']]==[320,1120]
    photos=dict(data['photos'])
    for row in data['tours']:
        width=row['width']
        assert row['touch']==(width==320) and not row['errors'] and not row['smoothing']
        photos.update(row['photos'])
        shots=row['shots']
        assert shots['1']==shots['Look']
        assert shots.keys()==expected.keys()
        for key,(name,*choices) in expected.items():
            shot=shots[key]
            revision.add(shot['revision'])
            assert shot['readable'] and shot['clue'].startswith(name+' · ')
            assert [b['name'] for b in shot['buttons']]==choices and all(b['hit'] for b in shot['buttons'])
            assert shot['pose']['zoom']==(key=='2')
        for zoom in (1,2):
            pose=shots[str(zoom)]['pose']
            assert (pose['x'],pose['y'],pose['z'])==(-22.1,-.32 if zoom==2 else 0,13)
            w,h=shots[str(zoom)]['raw']
            for engine in modes(width):
                key=f'{width}-{engine}-{zoom}'
                assert masks[key].keys()=={'installed','amber'}
                before,trial=[data['results'][key][label] for label in ('installed','amber')]
                assert before['box']==trial['box']
                assert trial['gray']>=before['gray'] and trial['orange']>=before['orange']
                assert trial['bright']>before['bright'] and trial['lampError']<before['lampError']
                for label,values in masks[key].items():
                    points={(x,y) for x,y,*_ in values}
                    assert len(points)==len(values)
                    assert all(0<=x<w and 0<=y<h for x,y in points)
                    assert all(len(v)==8 and all(0<=c<=255 for c in v[2:]) and v[2:5]!=v[5:] for v in values)
                    if engine=='smooth':
                        image=Image.open(folder/f'{label}-{zoom}.webp').convert('RGB')
                        assert image.size==(w,h)
                        assert all(image.getpixel((x,y))==(r,g,b) for x,y,r,g,b,*_ in values)
    assert len(revision)==1 and len(masks)==10 and len(photos)==8
    assert all(digest(folder/path)==value for path,value in photos.items())


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('capture','seal','verify'))
    ap.add_argument('--url',default='http://127.0.0.1:7292')
    ap.add_argument('--folder',default=SCRATCH,type=Path)
    args=ap.parse_args()
    if args.action=='capture':
        capture(args.url.rstrip('/'),args.folder)
    else:
        verify(args.folder if args.action=='seal' else None)
