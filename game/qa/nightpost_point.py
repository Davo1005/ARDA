"""Compare the two wings of the envelope mark on the measured gate and walk poses."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
from hashlib import sha256
from io import BytesIO
from math import atan
import gzip
import json

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from quilltip_cut import ROOT as OLD, OPEN, LOAD_800, SHOT, TURNS, VARIANTS, cameras, readout

OUT=OLD.parent/'nightpost/point'
EVIDENCE=OUT/'marks.json.gz'
REPORT=OUT/'comparison.json'
STAGES=('before','after')
PARTS={'whole':'[-1,1]','blank':'[]','negative':'[-1]','positive':'[1]'}
MARK='for(const k of [-1,1])shape(night,21,'
SHOW=('474-1-4','475-0-2','475-1-5','475-1-7','475-1-0')
SOURCES={'before':'36f24dee8ca1a62bdce484d0da2f8c9aeb3eb057cbdf2c57a68944f9ef53ab39',
         'after':'17a7b4400b6a9b3244665791ad650938d13d669bab0b8d0919f6c72c40313efe'}
MAPS={'before':'edff7fba508b72582b1fc3392ae3b66c17809d6db1fbe48f31dee231448505c9',
      'after':'1d744add601a36f43d2619e80910929a9420ee4462cc8c5d4a87747b455a290b'}


def digest(data):
    return sha256(data).hexdigest()


def positions():
    poses=cameras()
    assert len(poses)==214
    for step in (474,475,476):
        for aa in (0,1):
            original=poses[f'walk-{aa}-{step}']['pose']
            for n in TURNS:
                pose=dict(original,yaw=original['yaw']+atan(n/(16*255)))
                poses[f'{step}-{aa}-{n}']=dict(aa=aa,pose=pose,box=[163,101,34,38])
    assert len(poses)==316
    return poses


def reference(poses):
    raw=(OLD/'cut/tiles.json.gz').read_bytes()
    tips=(OLD/'tip/offsets.json.gz').read_bytes()
    shots=json.loads(gzip.decompress(raw))['after']
    assert shots['revision']==MAPS['before']
    tiles=dict(shots['tiles'])
    for k,s in json.loads(gzip.decompress(tips))['after'].items():
        tiles[k.replace('/','-')]=s
    assert tiles.keys()==poses.keys()
    images={}
    for key,parts in tiles.items():
        _,_,w,h=poses[key]['box']
        images[key]=[Image.frombytes('RGB',(w,h),b64decode(parts[p])) for p in VARIANTS]
    return images,dict(cut=digest(raw),tip=digest(tips))


def photo(stage,key):
    return OUT/f'{stage}-{key}.webp'


def capture(browser,url,stage,poses,baseline):
    shots={k:[] for k in poses}
    url=url.rstrip('/')
    source=browser.new_context()
    try:
        original=source.request.get(url+'/assets/worlds/tokyo/shelter.js').body()
        assert digest(original)==SOURCES[stage] and original.decode().count(MARK)==1
    finally:
        source.close()
    modules={}
    for part in VARIANTS:
        errors=[]
        page=browser.new_page()
        page.on('pageerror',lambda exc:errors.append(str(exc)))

        def isolate(route):
            response=route.fetch()
            assert response.body()==original
            text=original.decode().replace(MARK,MARK.replace('[-1,1]',PARTS[part]))
            modules[part]=digest(text.encode())
            route.fulfill(response=response,body=text)

        if part!='whole':
            page.route('**/worlds/tokyo/shelter.js*',isolate)
        page.goto(url+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD_800,'tokyo')
        assert revision==MAPS[stage]
        keys=list(poses)
        for j in range(0,len(keys),12):
            chunk=keys[j:j+12]
            frames=page.evaluate('arr=>arr.map('+SHOT+')',[
                dict(pose=poses[k]['pose'],aa=bool(poses[k]['aa'])) for k in chunk])
            for key,png in zip(chunk,frames,strict=True):
                image=Image.open(BytesIO(b64decode(png))).convert('RGB')
                assert image.size==(360,204)
                x,y,w,h=poses[key]['box']
                crop=image.crop((x,y,x+w,y+h))
                if stage=='before':
                    assert crop.tobytes()==baseline[key][VARIANTS.index(part)].tobytes(),(part,key)
                if key in SHOW and part=='whole':
                    image.save(photo(stage,key),lossless=True,method=4)
                    assert Image.open(photo(stage,key)).convert('RGB').tobytes()==image.tobytes()
                shots[key].append(crop)
        page.close()
        assert not errors,errors
        print(stage,part,len(shots),flush=True)
    assert len(modules)==3
    return shots,dict(revision=revision,shelter=digest(original),isolated=modules)


def union(images):
    # Select the support of the two arms, wherever they affect the plain wax.
    blank=images[1]
    boxes=[ImageChops.difference(img,blank).getbbox() for img in images]
    present=[r for r in boxes if r]
    l=min(r[0] for r in present)-1
    t=min(r[1] for r in present)-1
    r=max(r[2] for r in present)+1
    b=max(r[3] for r in present)+1
    assert 0<=l<r<=blank.width and 0<=t<b<=blank.height
    return l,t,r,b


def pack(images):
    box=union(images)
    cropped=[img.crop(box) for img in images]
    assert readout(cropped)==readout(images)
    return [box,b64encode(b''.join(img.tobytes() for img in cropped)).decode()]


def unpack(item):
    (l,t,r,b),encoded=item
    raw=b64decode(encoded)
    n=(r-l)*(b-t)*3
    assert len(raw)==4*n
    result=[Image.frombytes('RGB',(r-l,b-t),raw[i*n:(i+1)*n]) for i in range(4)]
    assert union(result)==(0,0,r-l,b-t)
    return result


def generate(before,after):
    poses=positions()
    refs,hashes=reference(poses)
    OUT.mkdir(parents=True,exist_ok=True)
    builds={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        version=browser.version
        for stage,url in zip(STAGES,(before,after)):
            images,builds[stage]=capture(browser,url,stage,poses,refs)
    # The first capture matched every archived colour tile. Retain the smaller
    # candidate crops and the identities of both still and isolated passes.
    data=dict(builds=builds,reference=hashes,chrome=version,
              marks={k:pack(rgb) for k,rgb in images.items()})
    EVIDENCE.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))


def compare(group,before,after):
    gains=[k for k in group if not before[k]['v'] and after[k]['v']]
    losses=[k for k in group if before[k]['v'] and not after[k]['v']]
    return dict(total=len(group),before=sum(before[k]['v'] for k in group),
                after=sum(after[k]['v'] for k in group),gains=gains,losses=losses)


def verify():
    poses=positions()
    refs,hashes=reference(poses)
    blob=EVIDENCE.read_bytes()
    data=json.loads(gzip.decompress(blob))
    assert data['reference']==hashes and data['marks'].keys()==poses.keys()
    for stage,build in data['builds'].items():
        assert build['revision']==MAPS[stage] and build['shelter']==SOURCES[stage]
        assert set(build['isolated'])==set(VARIANTS[1:])
    assert set(data['builds'])==set(STAGES)
    after={}
    before={}
    photos={}
    for key,spec in poses.items():
        original=refs[key]
        packed=data['marks'][key]
        box=packed[0]
        current=unpack(packed)
        assert 0<=box[0]<box[2]<=spec['box'][2] and 0<=box[1]<box[3]<=spec['box'][3]
        before[key]=readout(original)['strong']
        after[key]=readout(current)['strong']
        assert current[1].tobytes()==original[1].crop(box).tobytes(),('wax',key)
        if key in SHOW:
            paths={}
            x,y,w,h=spec['box']
            for stage in STAGES:
                p=photo(stage,key)
                img=Image.open(p).convert('RGB')
                assert img.size==(360,204)
                crop=img.crop((x,y,x+w,y+h))
                if stage=='before':
                    assert crop.tobytes()==original[0].tobytes()
                else:
                    assert crop.crop(box).tobytes()==current[0].tobytes()
                paths[stage]=p.name
                paths[stage+'Sha256']=digest(p.read_bytes())
            photos[key]=dict(paths,shot=spec,readings=dict(before=before[key],after=after[key]))
    fixed=[k for k in poses if k[0].isalpha()]
    nearby=[k for k in poses if k[0].isdigit()]
    result=dict(builds=data['builds'],sha256=digest(blob),chrome=data['chrome'],reference=hashes,
                fixed=compare(fixed,before,after),nearby=compare(nearby,before,after),
                bothArms={s:sum(all(v['arms']) for v in tests.values())
                          for s,tests in zip(STAGES,(before,after))},photos=photos,
                turns={f'{step}-{aa}':compare([k for k in nearby if k.startswith(f'{step}-{aa}-')],before,after)
                       for step in (474,475,476) for aa in (0,1)})
    assert result['fixed']==dict(total=214,before=214,after=214,gains=[],losses=[])
    assert result['nearby']==dict(total=102,before=88,after=91,gains=['475-0-2','475-1-5','475-1-7'],losses=[])
    assert result['bothArms']==dict(before=316,after=316)
    for step in (474,475,476):
        for aa in (0,1):
            centre=f'{step}-{aa}-0'
            walk=f'walk-{aa}-{step}'
            # The two experiments overlap on six camera poses. Locate the
            # tighter turn crops in the walk photos before comparing them.
            x,y,w,h=poses[centre]['box']
            dx,dy=x-poses[walk]['box'][0],y-poses[walk]['box'][1]
            for outer,inner in zip(refs[walk],refs[centre],strict=True):
                assert outer.crop((dx,dy,dx+w,dy+h)).tobytes()==inner.tobytes()
            (l,t,r,b),rgb=data['marks'][centre]
            assert data['marks'][walk]==[[l+dx,t+dy,r+dx,b+dy],rgb]
    assert all(not stage[f'474-{aa}-4']['v'] for stage in (before,after) for aa in (0,1))
    print(result['fixed'],result['nearby'],result['bothArms'])
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('capture','verify'))
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--after',default='http://127.0.0.1:7261')
    args=parser.parse_args()
    if args.mode=='capture':
        generate(args.before,args.after)
        REPORT.write_bytes((json.dumps(verify(),indent=2)+'\n').encode())
    assert json.loads(REPORT.read_bytes())==verify()
