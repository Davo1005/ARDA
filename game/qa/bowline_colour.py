"""Trace Shutter's seven intermittent colour pairs without modifying the renderer."""
from argparse import ArgumentParser
from base64 import b64decode,b64encode
from hashlib import sha256
import gzip
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/bowline/colour'
ORIGINAL=ROOT.parent.parent/'shutter/checks'
STATIONS=json.loads((ORIGINAL/'regression.json').read_bytes())['stations']
CASES={k:d for k,d in STATIONS.items()if isinstance(d,dict)and d.get('initial') and 'pose'in d}
MODES=('WebGL','Canvas')
W,H=480,270
SPEC={
 'default':{},'reverse':dict(reverse=True),'actorFirst':dict(actorFirst=True),
 'oneRead':dict(reads=1),'twoReads':dict(reads=2),'readsAgain':dict(reads=2),
 'targetRead':dict(target=True),'targetWrite':dict(target=False),
 'noFilter':dict(filter='off'),'mediumFilter':dict(filter='medium'),'highFilter':dict(filter='high'),
 'software':dict(software=True),'softwareCopy':dict(software=True,copy=True),
 'softwareCopyMedium':dict(software=True,copy=True,filter='medium'),
 'explicitCanvas':dict(target=True,source=True),
 'fullOrder':dict(warm=True),
 'lockedRead':dict(reads=2,target=False),'lockedAgain':dict(reads=2,target=False),
 'reverseRead':dict(reads=2,reverse=True),'occupiedRead':dict(reads=2,actorFirst=True),
 'readOften':dict(reads=2,target=True),
 'fullAgain':dict(warm=True),'fullLocked':dict(warm=True,target=False),
 'prefix100':dict(prefix=100),'prefix99':dict(prefix=99),'prefix102':dict(prefix=102),
 'render100':dict(prefix=100,omit=True),'prefixLocked':dict(prefix=100,target=False),
 'read100':dict(prefix=100,blank=True),
 'noFill':dict(prefix=100,blank=True,noFill=True),'tinyRead':dict(prefix=100,blank=True,tiny=True),
 'fullLockedAgain':dict(warm=True,target=False)
}
PREFIX="""async([opt,camera])=>{
 const c=view.canvas,style=c.style.cssText;
 c.style.cssText='width:480px;height:270px;display:block';
 view.exploreMagnified=true;
 for(let i=0;i<opt.prefix;i++){
   if(opt.blank){
     if(i===0){c.width=480;c.height=270;}
     if(!opt.noFill){view.ctx.fillStyle='#114455';view.ctx.fillRect(0,0,480,270);}
   }else view.render(camera,[],camera.yaw,4500,false);
   if(!opt.omit)await crypto.subtle.digest('SHA-256',view.ctx.getImageData(0,0,opt.tiny?1:480,opt.tiny?1:270).data);
 }
 c.style.cssText=style;
}"""
PREP="""([canvas,opt])=>{
 const get=HTMLCanvasElement.prototype.getContext;
 HTMLCanvasElement.prototype.getContext=function(kind,attrs){
   const selected=this===canvas?opt.target:(this.width===4096&&this.height===512?opt.source:undefined);
   if(kind==='2d'&&selected!==undefined)attrs={...attrs,willReadFrequently:selected};
   return get.call(this,kind,attrs);
 };
}"""
DRAW="""async([opt,origin])=>{
 const c=view.skyline,ctx=c.getContext('2d');
 if(origin){
   const img=new Image();img.src='data:image/png;base64,'+origin;await img.decode();
   ctx.drawImage(img,0,0);
 }
 window.skyhash=async()=>{
  const pixels=ctx.getImageData(0,0,c.width,c.height).data;
  const hash=await crypto.subtle.digest('SHA-256',pixels);
  return Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('');
 };
 const pre=[];
 for(let i=0;i<(opt.reads??0);i++)pre.push(await skyhash());
 if(opt.filter){
   const draw=view.ctx.drawImage;
   view.ctx.drawImage=function(image,...args){
    if(image!==c)return draw.call(this,image,...args);
    this.save();
    if(opt.filter==='off')this.imageSmoothingEnabled=false;
    else this.imageSmoothingQuality=opt.filter;
    draw.call(this,image,...args);this.restore();
   };
 }
 return {pre,w:c.width,h:c.height,source:ctx.getContextAttributes().willReadFrequently,
   target:view.ctx.getContextAttributes().willReadFrequently};
}"""


def read(path):
    return json.loads(path.read_bytes())


def write(path,data):
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())


def measure(pw,url,folder,name,opts):
    import shutter_checks as shutter
    flags=['--mute-audio']
    if opts.get('software'):
        flags.append('--disable-accelerated-2d-canvas')
    with pw.chromium.launch(channel='chrome',args=flags)as browser:
        info=browser.new_browser_cdp_session().send('SystemInfo.getInfo')['gpu']
        errors=[]
        page=browser.new_page()
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url.rstrip('/')+'/health')
        opened=shutter.view.OPEN
        if 'target'in opts or 'source'in opts:
            opened=opened.replace('window.view=new','('+PREP+')([canvas,'+json.dumps(opts)+']);window.view=new')
        page.evaluate(opened)
        page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
        if opts.get('warm'):
            page.evaluate(shutter.MESH,shutter.WORLD)
        scene=page.evaluate(shutter.CAMERAS,shutter.WORLD)
        page.wait_for_function('!!view.skyline')
        origin=b64encode((folder/'source.png').read_bytes()).decode()if opts.get('copy')else None
        state=page.evaluate(DRAW,[opts,origin])
        if opts.get('prefix'):
            page.evaluate(PREFIX,[opts,CASES['lowGondola2x']['pose']['camera']])
        order=list(CASES)
        if opts.get('reverse'):
            order.reverse()
        if opts.get('warm'):
            order=list(ALL)
        raw=shutter.view.RAW
        if opts.get('actorFirst'):
            raw=raw.replace('of [[],[rival]]','of [[rival],[]]')
        rows={}
        for key in order:
            item=STATIONS[key]
            zoom=item['zoom']
            page.evaluate('z=>{view.exploreMagnified=z===2;view.depot.stillReady=false;view.depot.lastView=null;view.movement.reset()}',zoom)
            masks=page.evaluate(shutter.view.DEPTH.replace('337.5,',f'{337.5*zoom},'),item['pose'])['samples']
            digest=shutter.digest(masks)
            assert digest==item['maskSha256'],(name,key,digest)
            colours=page.evaluate(raw,item['pose'])
            frames=colours['frames']
            for mode in MODES:
                for frame,expected in zip(colours['samples'][mode],frames[mode],strict=True):
                    content=b64decode(frame)
                    assert len(content)==4*W*H and sha256(content).hexdigest()==expected
                    path=folder/f'{expected}.rgba'
                    if key in CASES and not path.exists():
                        path.write_bytes(content)
                if opts.get('actorFirst'):
                    frames[mode].reverse()
            rows[key]=dict(mask=digest,hashes=frames)
        if name=='default':
            (folder/'source.png').write_bytes(b64decode(page.evaluate('view.skyline.toDataURL().split(",")[1]')))
        state['post']=page.evaluate('skyhash()')
        assert not errors
        return dict(state=state,version=browser.version,canvas=info['featureStatus']['2d_canvas'],
                    renderer=info['auxAttributes'].get('glRenderer'),revision=scene['revision'],rows=rows)


def codes(result):
    return ''.join('R'if value==item[m]['hashes'][2+i]else 'I'if value==item['initial']['after'][m][i]else '-'
        for key,item in CASES.items()for m in MODES for i,value in enumerate(result['rows'][key]['hashes'][m]))


def run(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw:
        for name,opts in SPEC.items():
            output=folder/(name+'.json')
            if not output.exists():
                record=measure(pw,url,folder,name,opts)
                write(output,record)
                print(name,codes(record),record['state']['post'][:8],flush=True)


ALL={k:v for k,v in STATIONS.items()if isinstance(v,dict)and 'pose'in v}
REF=STATIONS['revisions']['kestrel-cableway'][1]
SIZE=W*H*4


def index(key,mode,i):
    return list(CASES).index(key)*4+MODES.index(mode)*2+i


def original(key):
    row=ALL[key]
    return row['initial'].get('after')or {m:row[m]['hashes'][2:]for m in MODES}


def steady(key):
    return {m:ALL[key][m]['hashes'][2:]for m in MODES}


def inspect_raw(folder):
    """The optional original scratch folder contains all three sets of uncompressed captures."""
    stamps={}
    for key,item in CASES.items():
        path='after-'+key.removesuffix('2x')+'-'+str(item['zoom'])+'.json'
        initial,rep1,rep2=[read(folder/sub/path)for sub in ('','rep1','rep2')]
        assert rep1==rep2 and dict(initial,colour=None)==dict(rep1,colour=None)
        for sample,expected in ((initial,original(key)),(rep1,steady(key))):
            assert sample['config']==item['pose'] and sample['revision']==REF
            digest=sha256(json.dumps(sample['masks'],separators=(',',':'),sort_keys=True).encode()).hexdigest()
            assert digest==item['maskSha256']
            for mode in MODES:
                assert expected[mode]==sample['colour']['frames'][mode]
                for rgba,reference in zip(sample['colour']['samples'][mode],expected[mode],strict=True):
                    data=b64decode(rgba)
                    assert len(data)==SIZE and sha256(data).hexdigest()==reference
        stamps[key]=dict(initial=original(key),repeat=steady(key),masks=digest)
    return stamps


def deltas(folder):
    from PIL import Image,ImageChops
    def image(digest):
        content=(folder/(digest+'.rgba')).read_bytes()
        assert len(content)==SIZE and sha256(content).hexdigest()==digest
        return Image.frombytes('RGBA',(W,H),content)
    parts=[]
    for key in CASES:
        for mode in MODES:
            for x,y in zip(original(key)[mode],steady(key)[mode],strict=True):
                a,b=image(x),image(y)
                diff=ImageChops.subtract_modulo(a,b)
                assert sha256(ImageChops.add_modulo(b,diff).tobytes()).hexdigest()==x
                assert len(parts)==index(key,mode,len(parts)%2)
                parts.append(diff.tobytes())
    return gzip.compress(b''.join(parts),mtime=0,compresslevel=5)


def describe(blob):
    from PIL import Image
    data=gzip.decompress(blob)
    assert len(data)==len(CASES)*4*SIZE
    rows={}
    for key in CASES:
        rows[key]={}
        for mode in MODES:
            measures=[]
            for i in range(2):
                offset=index(key,mode,i)*SIZE
                buf=data[offset:offset+SIZE]
                assert not any(buf[3::4])
                image=Image.frombytes('RGBA',(W,H),buf).convert('RGB')
                diff=image.point(lambda v:min(v,256-v))
                colours=diff.getcolors(W*H)
                count=sum(n for n,pixel in colours if max(pixel))
                peak=max(max(pixel)for n,pixel in colours)
                assert (count==0)==(original(key)[mode][i]==steady(key)[mode][i])
                measures.append(dict(pixels=count,maxChannel=peak,overTwo=sum(n for n,pixel in colours if max(pixel)>2)))
            rows[key][mode]=measures
    return rows


def evaluate(blob,delta):
    records=json.loads(gzip.decompress(blob))
    trials=records['trials']
    assert tuple(trials)==tuple(SPEC) and records['spec']==SPEC
    assert len(ALL)==32 and len(CASES)==7 and tuple(ALL)[25:]==tuple(CASES)
    if records['historical']:
        assert set(records['historical'])==set(CASES)
        for k,v in records['historical'].items():
            assert v==dict(initial=original(k),repeat=steady(k),masks=ALL[k]['maskSha256'])
    result={}
    count=0
    for name,run in trials.items():
        opt=SPEC[name]
        keys=list(ALL if opt.get('warm')else CASES)
        if opt.get('reverse'):
            keys.reverse()
        assert list(run['rows'])==keys and run['revision']==REF
        assert run['version']==trials['default']['version'] and run['renderer']==trials['default']['renderer']
        assert (run['canvas']=='disabled_software')==bool(opt.get('software'))
        state=run['state']
        assert (state['w'],state['h'])==(4096,512)
        assert state['pre']==[state['post']]*opt.get('reads',0)
        assert state['target']==opt.get('target',False)
        assert state['source']==opt.get('source',False)
        for key,r in run['rows'].items():
            count+=1
            assert r['mask']==ALL[key]['maskSha256']
            for mode in MODES:
                assert len(set(r['hashes'][mode]))==len(r['hashes'][mode])==2
                for digest in r['hashes'][mode]:
                    assert len(bytes.fromhex(digest))==32
            if opt.get('warm'):
                assert r['hashes']==(steady(key)if opt.get('target')is False else original(key)),(name,key)
        code=codes(run)
        result[name]=dict(signature=code,repeat=code.count('R'),initialOnly=code.count('I'),other=code.count('-'))
    for a,b in (('fullOrder','fullAgain'),('fullLocked','fullLockedAgain'),('twoReads','readsAgain'),
                ('lockedRead','lockedAgain')):
        assert trials[a]['rows']==trials[b]['rows']
    for key in ('default','reverse','actorFirst','oneRead','targetRead','targetWrite','render100',
                'read100','tinyRead','noFill','prefixLocked','lockedRead','fullLocked'):
        assert result[key]['signature']=='R'*28,key
    for key in ('fullOrder','prefix100'):
        assert result[key]['signature']=='R'+'I'*27
    assert result['prefix99']['signature']=='RR'+'I'*26
    assert result['prefix102']['signature']=='-'+'I'*27
    assert result['twoReads']['signature']=='RR------IIII----------------'
    assert result['reverseRead']['signature']=='--------IIII------------RR--'
    assert result['occupiedRead']==result['twoReads']
    for key in ('fullOrder','fullAgain','fullLocked','fullLockedAgain','prefix100','twoReads','lockedRead',
                'softwareCopy','reverseRead','occupiedRead','oneRead','noFilter','mediumFilter','highFilter'):
        assert trials[key]['state']['post']==trials['default']['state']['post']
    assert trials['software']['state']['post']!=trials['default']['state']['post']
    assert result['softwareCopy']['initialOnly']==4
    assert all(result[k]['initialOnly']==0 for k in ('noFilter','mediumFilter','highFilter'))
    differences=describe(delta)
    broken=[i for i,(a,b)in enumerate(zip(
        [v for k in ALL for m in MODES for v in original(k)[m]],
        [v for k in ALL for m in MODES for v in steady(k)[m]],strict=True),1)if a!=b]
    assert broken==list(range(102,129))
    return dict(world='kestrel-cableway',revision=REF,chrome=trials['default']['version'],
                renderer=trials['default']['renderer'],runs=len(trials),colourHashes=count*4,maskPairs=count*6,
                fullOrderMatches=128,fullExplicitMatches=128,firstDifference=broken[0],changed=len(broken),
                originalScratchChecked=bool(records['historical']),order=list(CASES),results=result,delta=differences,
                records=sha256(blob).hexdigest(),differences=sha256(delta).hexdigest())


def verify():
    trial=(ROOT/'runs.json.gz').read_bytes()
    delta=(ROOT/'differences.rgba.gz').read_bytes()
    report=evaluate(trial,delta)
    assert report==read(ROOT/'report.json')
    return report


def seal(folder,reference):
    payload=dict(spec=SPEC,trials={name:read(folder/(name+'.json'))for name in SPEC},
                 historical=inspect_raw(reference)if reference else None)
    trial=gzip.compress(json.dumps(payload,separators=(',',':')).encode(),mtime=0)
    delta=deltas(folder)
    report=evaluate(trial,delta)
    ROOT.mkdir(parents=True,exist_ok=True)
    (ROOT/'runs.json.gz').write_bytes(trial)
    (ROOT/'differences.rgba.gz').write_bytes(delta)
    write(ROOT/'report.json',report)
    return verify()


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--scratch',type=Path,default=Path('.local-check/bowline-colour/trials'))
    parser.add_argument('--original',type=Path,help='Original Shutter capture folder with rep1 and rep2')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        run(args.url,args.scratch)
    else:
        result=verify()if args.action=='verify'else seal(args.scratch,args.original)
        print(json.dumps({k:v for k,v in result.items()if k not in ('order','delta','results')}))
