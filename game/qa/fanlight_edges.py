"""Check the real Cerulean Lift actor masks and isolate the iron staves."""
import argparse
import base64
import gzip
import io
import json
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from wickglass_views import (CERULEAN,MODES,OPEN,SAMPLE,TICKS,focus,make_cases,probe_path,load,write,distinct,scene_controls)

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds'
WICK=ROOT/'wickglass'
WORK=Path('.local-check/fanlight-edges')
OUT=ROOT/'fanlight/edges'
BASE='http://127.0.0.1:5081'
PILOT="""async () => {
 const {mesh,box,instance}=await import('/assets/depot/geometry.js');
 const s=view.scene,m=mesh('trial');
 for(const x of [-.21,.21])for(const z of [-.21,.21])
    box(m,'iron',6.55+x,1.78,-20.1+z,.014,2.76,.014);
 window.setTrial=()=>view.depot.setScene({...s,meshes:[...s.meshes,m],instances:[...s.instances,instance(m.id,0,0,0)]},'lisbon');
 window.hideTrial=()=>view.depot.setScene({...s,instances:s.instances.filter(i=>i.mesh!=='fanlight-frame')},'lisbon');
 return s.meshes.find(m=>m.id==='fanlight-frame')?.faces.length??0;
}"""
def openpage(browser,url):
    page=browser.new_page()
    page.goto(url+'/health')
    revision=page.evaluate(OPEN.replace('gyumri',CERULEAN.world))
    contact=load(WICK/'native/after-cerulean-contact.json')
    walks=json.loads(gzip.decompress((WICK/'motion/walks.json.gz').read_bytes()))
    inputs,labels,_=make_cases(page,contact,walks,CERULEAN)
    assert len(inputs)==3726
    cases=focus(inputs,contact)
    scene_controls(page)
    count=page.evaluate(PILOT)
    return page,cases,revision,count,inputs,labels

def prepare(page,mode):
    w,h,smooth=MODES[mode]
    page.set_viewport_size({'width':w,'height':h})
    page.evaluate(probe_path().read_text('utf-8-sig'),dict(width=w,height=h,smooth=smooth))
    page.evaluate('src=>{window.readBody=(0,eval)(src)}',SAMPLE)


MODES_ORDER=('800-off','360-off','360-on')
SELECT={
    'hit-28':'c8/occupied/a3/28','hit-36':'c8/occupied/a3/36','hit-38':'c8/occupied/a3/38',
    'pass-39':'c8/occupied/a6/39','uphill-36':'c8/without-a3/a6/36',
    'downhill-28':'a6/occupied/c8/28','overlap-36':'a6/occupied/c8/36',
    'clear-36':'a6/without-a3/c8/36','clear-39':'a6/without-a3/c8/39',
    'direct-28':'c8/aim/20Hz/28',
}
def pics(page,cases,edition,rows):
    folder=OUT/edition
    folder.mkdir(exist_ok=True,parents=True)
    for name,part in SELECT.items():
        key=('c8A-a3B/' if name.startswith('direct') else 'c8A-a6B/')+part
        snap=page.evaluate('q=>{const r=stepSample(q,true);return {image:r.image,mask:r.v,box:r.box}}',cases[key])
        assert len(snap['mask'])==rows[key]['body']
        frame=Image.open(io.BytesIO(base64.b64decode(snap['image']))).convert('RGB')
        assert frame.size==(800,450)
        frame.save(folder/(name+'.webp'),lossless=True,method=1)
        mask=Image.new('L',frame.size)
        for sample in snap['mask']:
            idx,value=divmod(sample,256)
            mask.putpixel((idx%800,idx//800),value)
        x,y,w,h=snap['box']
        assert w<=32 and h<=48
        left,top=x+w//2-24,y+h//2-24
        crop=left,top,left+48,top+48
        both=Image.new('RGB',(96,48))
        both.paste(frame.crop(crop))
        both.paste(mask.crop(crop),(48,0))
        both.resize((480,240),Image.Resampling.NEAREST).save(folder/(name+'-crop.png'))

def digest(delta):
    return dict(changed=sum(a['bodyHash']!=b['bodyHash'] for a,b in delta),
                fewer=sum(a['body']>b['body'] for a,b in delta),
                more=sum(a['body']<b['body'] for a,b in delta),
                lost=sum(a['body']>0==b['body'] for a,b in delta),
                lostRGB=sum(a['onBody']>0==b['onBody'] for a,b in delta),
                visible=sum(b['body']>0 for _,b in delta))

def capture(edition,url):
    folder=WORK/edition
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p,cases,rev,n,_,_=openpage(browser,url)
        assert bool(n)==(edition=='after')
        write(folder/'stamp.json',dict(revision=rev,faces=n))
        controls=json.loads(gzip.decompress((WICK/'motion/controls.json.gz').read_bytes()))
        for mode in MODES_ORDER:
            prepare(p,mode)
            p.evaluate("()=>usePost('actual')")
            rows=distinct(p,cases)
            prior=controls[mode]['actual'] if edition=='before' else load(WORK/'before'/(mode+'.json'))['actual']
            print(mode,'actual',digest([(prior[k],v) for k,v in rows.items()]),flush=True)
            doc={'actual':rows}
            if mode=='800-off':
                pics(p,cases,edition,rows)
            if edition=='before':
                for variant,selector in [('staves','setTrial()'),('solid',"usePost('collision')")]:
                    p.evaluate('()=>'+selector)
                    alt=distinct(p,cases)
                    print(mode,variant,digest([(rows[k],v) for k,v in alt.items()]),flush=True)
                    doc[variant]=alt
            else:
                p.evaluate('()=>hideTrial()')
                replay=distinct(p,cases)
                print(mode,'undo',digest([(prior[k],v) for k,v in replay.items()]),flush=True)
                doc['undo']=replay
            write(folder/(mode+'.json'),doc)
            p.evaluate("()=>usePost('actual')")
        canvas(p,cases,folder)

SOFTWARE="""async q=>{
 const draw=actors=>{
   view.movement.reset();view.render(q.camera,actors,q.camera.yaw,q.timeMs,false);
 };
 draw(q.actors.filter(a=>a.id!==q.target));
 const sw=view.software,depth=sw.depth.slice(),before=sw.image.data.slice();
 draw(q.actors);
 if(sw.w!==640 || sw.h!==360)throw Error('Expected software scale 640x360');
 const f=sw.focus,stamp=new Uint8Array(sw.w*sw.h);
 for(let i=0;i<depth.length;i++)if(sw.depth[i]>depth[i]){
   const n=i-f.first,y=f.top+Math.floor(n/f.stride),x=f.left+n%f.width;
   stamp[n<0?i:y*sw.w+x]++;
 }
 let body=0,onBody=0;
 const after=sw.image.data;
 for(let i=0;i<stamp.length;i++)if(stamp[i]){
   body++;const j=4*i;
   if(before[j]!==after[j]||before[j+1]!==after[j+1]||before[j+2]!==after[j+2])onBody++;
 }
 const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',stamp));
 return {body,onBody,bodyHash:[...bytes].map(c=>c.toString(16).padStart(2,'0')).join('')};
}"""

def canvas(page,cases,folder):
    prepare(page,'800-off')
    page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",SOFTWARE)
    data=distinct(page,cases)
    write(folder/'canvas.json',data)
    print('Canvas',len(data),flush=True)

# Crop to Wickglass's exact unobstructed body box for the wider WebGL regression.
# The target pose and camera are identical. Use normal world depth and no boot shadows.
WIDE="""async q=>{
   const {mask,control}=alphaAt(q),box=control.box,entries=[];
   for(let i=0;i<mask.length/4;i++)if(mask[4*i+3]){
     const pos=box[0]+i%box[2]+width*(box[1]+Math.floor(i/box[2]));
     entries.push(pos*256+mask[4*i+3]);
   }
   const bytes=await crypto.subtle.digest('SHA-256',new Uint32Array(entries).buffer);
   return {body:entries.length,bodyHash:[...new Uint8Array(bytes)].map(x=>x.toString(16).padStart(2,'0')).join('')};
}"""

def broader(edition,url):
    folder=WORK/edition
    broad=json.loads(gzip.decompress((WICK/'motion/pairs.json.gz').read_bytes()))
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p,_,rev,n,inputs,labels=openpage(browser,url)
        assert bool(n)==(edition=='after')
        for mode in ('360-off','360-on','800-off'):
            w,h,smooth=MODES[mode]
            p.set_viewport_size({'width':w,'height':h})
            source=probe_path().read_text('utf-8-sig').replace('let control=clearCache.get(cacheKey);',
                'let control={box:q.box};').replace('window.stepPhoto=q=>','window.readBody='+WIDE+';window.stepPhoto=q=>')
            p.evaluate(source,dict(width=w,height=h,smooth=smooth))
            old=broad[mode]
            assert labels=={k:r['label'] for k,r in old.items()}
            samples={k:{**q,'box':old[k]['before']['box']} for k,q in inputs.items()}
            rows=distinct(p,samples)
            diff={k:v for k,v in rows.items() if v['bodyHash']!=old[k]['before']['bodyHash']}
            loss=[k for k,v in diff.items() if not v['body']]
            print(edition,mode,'wide',len(samples),len(diff),'lost',len(loss),loss[:4],flush=True)
            write(folder/('wide-'+mode+'.json'),dict(revision=rev,tested=len(samples),diff=diff))

def aim_result(k,label):
    """Restrict damage attribution to matching centred headings and recipients."""
    if label['site']=='race' and '/aim/' in k:
        return label['pulse']
    if label['site']=='occupied':
        return label['renderedTarget']==label['recipient']
    if label['site'] in ('brake','aid-chest'):
        return label['pulse']
    # A stance, a travel heading or rendering A3 alone has no independent damage test.
    return None


def summary(left,right):
    deltas=[(left[k],right[k]) for k in left]
    assert left.keys()==right.keys()
    stats=digest(deltas)
    stats['total']=len(deltas)
    stats['worst']=min(((v['body']/left[k]['body'],k,left[k]['body'],v['body'])
                        for k,v in right.items() if left[k]['body']),default=None)
    return stats


def pack(name,obj):
    raw=json.dumps(obj,sort_keys=True,separators=(',',':')).encode()
    (OUT/name).write_bytes(gzip.compress(raw,mtime=0))


def seal(ledgers=None):
    editions=('before','after')
    report=dict(editions={k:load(WORK/k/'stamp.json') for k in editions},ticks=TICKS,
                focused={},broad={},photos={})
    nav=load(OUT.parent/'routes/comparison.json')
    for k,stamp in report['editions'].items():
        assert stamp['revision']==nav['editions'][k]['mapRevision']
    route=load(WICK/'native/after-cerulean-contact.json')
    if ledgers:
        for k in editions:
            live=load(ledgers/(k+'-cerulean-contact.json'))
            assert live['mapRevision']==report['editions'][k]['revision']
            assert live=={**route,'mapRevision':live['mapRevision'],'release':live['release']}
    for tick,*info in nav['interception']['bothMarks']:
        if tick not in TICKS:
            continue
        for trip in route['assignments']:
            if trip['pair']=='c8-a6':
                sample=trip['samples'][tick]
                assert info[-3:]==[sample['occupied']['cyanRecipient'],sample['omittedSeats']['a3']['cyanRecipient'],
                                    sample['occupied']['amberRecipient']]
    archive=json.loads(gzip.decompress((WICK/'motion/controls.json.gz').read_bytes()))
    regression=json.loads(gzip.decompress((WICK/'motion/pairs.json.gz').read_bytes()))
    focusData={}
    modifications={}
    for mode in (*MODES_ORDER,'canvas'):
        old,new=[load(WORK/k/(mode+'.json')) for k in editions]
        if mode=='canvas':
            groups={'before':old,'after':new}
        else:
            assert old['actual']==archive[mode]['actual']==new['undo']
            assert old['solid']==archive[mode]['collision']
            groups={'before':old['actual'],'after':new['actual'],'solid':old['solid'],'staves':old['staves']}
        focusData[mode]=groups
        a,b=groups['before'],groups['after']
        assert len(a)==len(b)==120
        for k,v in b.items():
            mirror=k.replace('c8A-a6B','c8B-a6A').replace('c8A-a3B','c8B-a3A')
            assert v==b[mirror] and a[k]==a[mirror]
        for data in (a,b):
            for t in TICKS:
                key='c8A-a6B/'
                assert data[key+'c8/occupied/'+('a6' if t==39 else 'a3')+'/'+str(t)]['onBody']
                assert bool(data[key+'a6/occupied/c8/'+str(t)]['body'])==(t==28)
                assert data[key+'a6/without-a3/c8/'+str(t)]['onBody']
        report['focused'][mode]={name:summary(a,data) for name,data in groups.items() if name!='before'}
        if mode!='canvas':
            relative=summary(groups['solid'],b)
            assert not relative['fewer']
            report['focused'][mode]['afterVsSolid']=relative
        stats=report['focused'][mode]['after']
        assert not stats['lost'] and not stats['lostRGB']
        print(mode,'focus',stats)
        if mode=='canvas':
            continue
        origin,current=[load(WORK/k/('wide-'+mode+'.json')) for k in editions]
        assert origin['revision']==report['editions']['before']['revision']
        assert current['revision']==report['editions']['after']['revision']
        assert not origin['diff'] and origin['tested']==current['tested']==3726
        diff=modifications[mode]=current['diff']
        counts={}
        for group in ('all','confirmed','blocked','other','equipment'):
            changes=[]
            for k,r in regression[mode].items():
                verdict=aim_result(k,r['label'])
                if group=='equipment':
                    if r['label']['site'] not in ('aid-chest','brake'):
                        continue
                elif group!='all' and group!={True:'confirmed',False:'blocked',None:'other'}[verdict]:
                    continue
                x=r['before']
                y=diff.get(k,x)
                if k in a:
                    assert all(y[key]==b[k][key] for key in ('body','bodyHash'))
                changes.append((k,x['body'],y['body']))
            if group=='confirmed':
                unseen={k for k,u,c in changes if not u or not c}
                assert unseen=={f'c8{x}-a6{y}/a6/occupied/c8/{t}' for x,y in ('AB','BA') for t in TICKS[1:]}
            worst=min(((c/u,k,u,c) for k,u,c in changes if u),default=None)
            counts[group]=dict(total=len(changes),visible=sum(u>0 for _,u,c in changes),
                               changed=sum(k in diff for k,_,_ in changes),
                               fewer=sum(u>c for _,u,c in changes),more=sum(c>u for _,u,c in changes),
                               lost=sum(u>0==c for _,u,c in changes),worst=worst)
        assert not counts['all']['lost'] and not counts['equipment']['changed']
        report['broad'][mode]=counts
        print(mode,'wide',counts['all'],'confirmed',counts['confirmed'])
    for name,part in SELECT.items():
        key=('c8A-a3B/' if name.startswith('direct') else 'c8A-a6B/')+part
        record=report['photos'][name]=dict(key=key)
        for k in editions:
            for suffix,size in (('.webp',(800,450)),('-crop.png',(480,240))):
                with Image.open(OUT/k/(name+suffix)) as image:
                    assert image.size==size
                    image.load()
                    if suffix=='-crop.png':
                        frame=Image.open(OUT/k/(name+'.webp')).convert('RGB')
                        row=focusData['800-off'][k][key]
                        x,y,w,h=row['box']
                        l,t=x+w//2-24,y+h//2-24
                        halves=image.resize((96,48),Image.Resampling.NEAREST)
                        assert halves.crop((0,0,48,48)).tobytes()==frame.crop((l,t,l+48,t+48)).tobytes()
                        values=halves.crop((48,0,96,48)).convert('L').tobytes()
                        assert sum(values)==row['alpha'] and 2304-values.count(0)==row['body']
        for mode,groups in focusData.items():
            record[mode]={k:v[key]['body'] for k,v in groups.items()}
    pack('masks.json.gz',focusData)
    pack('wide-changes.json.gz',modifications)
    (OUT/'comparison.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition',choices=('before','after','seal'))
    parser.add_argument('--url',help='Existing base URL of the selected build')
    parser.add_argument('--ledgers',type=Path,help='Also compare both fresh native contact ledgers')
    options=parser.parse_args()
    if options.edition!='seal':
        url=options.url or (BASE if options.edition=='before' else 'http://127.0.0.1:7200')
        capture(options.edition,url)
        broader(options.edition,url)
    else:
        seal(options.ledgers)
