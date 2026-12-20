"""Saffron Tideworks. Compare identical occupied views with the A5 layer omitted."""
import argparse
import base64
import gzip
import io
import json
import shutil
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from afterrain_visibility import isolate
from drawell_sight import digest
from fernspring_edges import BOOK, load_gz, write
from frontline_render_check import OPEN
from prismline_art import LOAD
from skiff_readability import static_cases

WORLD='saffron-tideworks'
SITES=(0,300,350,400)
MODES=[(z,s) for z in (1,2) for s in (False,True)]

# The game uses its own destination compositor to resolve the 408-row
# smoothed buffer back to 204 rows. Keep that step in the alpha test too.
INSTALL="""async ()=>{
  const {eyeHeight}=await import('/movement-stance.js');
  const {canvas,depot:r}=view,gl=r.gl,rig=r.mechanics;
  const draw=rig.draw;
  const scratch=document.createElement('canvas');
  scratch.width=360;scratch.height=204;
  const reader=scratch.getContext('2d',{willReadFrequently:true});
  canvas.style.cssText='width:360px;height:204px;display:block';
  window.examine=({q,zoom,smooth,partial,detail,save,clean})=>{
    const {actors,camera,target,timeMs}=q;
    const peers=actors.filter(p=>!partial||p.id!=='a5');
    if(actors.length!==15||peers.length!==(partial?14:15))throw Error('Bad roster');
    const others=peers.filter(p=>p.id!==target);
    const rival=peers.find(p=>p.id===target);
    if(!rival)throw Error('Bad rival');
    view.exploreMagnified=zoom===2;
    r.smoothSmallScreens=view.smoothSmallScreens=smooth;
    r.environmentDetail=view.environmentDetail=1;
    function reset(){
      r.lastView=null;r.stillReady=false;
      reader.clearRect(0,0,360,204);
    }
    function read(){
      if(r.surface.width!==360||r.surface.height!==(smooth?408:204)||gl.getError())
        throw Error('Bad raster');
      return reader.getImageData(0,0,360,204).data;
    }
    function mask(bare){
      window.omitProp=bare?target:null;
      try{
        rig.draw=function(observer,roster,t,h){
          if(!roster.some(a=>a.id===target))throw Error('Unexpected cull');
          draw.call(this,observer,roster.filter(a=>a.id!==target),t,h);
          gl.clear(gl.COLOR_BUFFER_BIT);
          draw.call(this,observer,[rival],t,h);
          return [];
        };
        reset();
        if(!r.draw(reader,camera,peers,camera.yaw,timeMs,255*zoom,eyeHeight(camera),[],
                   view.floorAt.heightAt))throw Error('Lost WebGL');
        const rgba=read(),ids=[];
        for(let i=3;i<rgba.length;i+=4)if(rgba[i])ids.push(i>>2);
        return ids;
      }finally{window.omitProp=null;rig.draw=draw}
    }
    function image(roster){
      reset();view.movement.reset();view.heldDevice.observe(null,timeMs);
      view.render(camera,roster,camera.yaw,timeMs,zoom===1,[],[],[],null);
      if(view.software||canvas.width!==360||canvas.height!==204)throw Error('Lost renderer');
      reader.drawImage(canvas,0,0);
      return read();
    }
    const result={};
    if(save||detail){
      const photo=image(peers);
      if(save)result.png=canvas.toDataURL().split(',')[1];
      if(clean)return result;
      const empty=image(others),body=mask(true),full=mask(false);
      let peak=0,rgb=0,onBody=0,onFull=0;
      const delta=p=>Math.max(Math.abs(photo[p]-empty[p]),Math.abs(photo[p+1]-empty[p+1]),
                              Math.abs(photo[p+2]-empty[p+2]));
      for(let p=0;p<photo.length;p+=4)if(delta(p))rgb++;
      for(const p of full){
        const d=delta(p*4);if(d)onFull++;peak=Math.max(peak,d);
      }
      for(const p of body)if(delta(p*4))onBody++;
      Object.assign(result,{body:body.length,full:full.length,peak,rgb,onBody,onFull});
      if(save)Object.assign(result,{bodyMask:body,fullMask:full});
    }else result.body=mask(true).length;
    return result;
  };
}"""


def start(browser,url,probe=True):
    page=browser.new_page()
    if probe:
        page.route('**/world-renderer.js*',isolate)
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    rev=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),WORLD)
    page.evaluate(INSTALL)
    return page,rev


def read(path):
    return json.loads(path.read_bytes())


def queries(ledger):
    for key,q in ledger['poses'].items():
        pair,stance,aim,mm=key.split('/')
        seat,target=pair.split('>')
        mm,aim=int(mm),int(aim)
        assert seat==q['camera']['id'] and q['target']==target
        assert all(p['activeSlot']==19 and p['modelId']=='wayfinder' for p in [q['camera'],*q['actors']])
        main=aim==15 and mm%50==0
        if main or mm==350:
            label=ledger['labels'][key]
            for zoom,smooth in MODES:
                for partial in (False,True):
                    room='noa5' if partial else 'full'
                    mode='on' if smooth else 'off'
                    name=f'{seat}-{stance.lower()}-{aim}-{mm}-{zoom}x-{mode}-{room}'
                    row=dict(seat=seat,stance=stance,aim=aim,offsetMm=mm,target=target,
                        victim=label['victim'],withoutA5=label['withoutA5'],pulse=label['pulse'],zoom=zoom,smooth=smooth,room=room)
                    yield name,row,dict(q=q,zoom=zoom,smooth=smooth,partial=partial,
                                        detail=True,save=main and mm in SITES)


def photo(encoded):
    return Image.open(io.BytesIO(base64.b64decode(encoded))).convert('RGB')


def measure(page,queries,out,clean=False):
    rows={}
    for first in range(0,len(queries),24):
        batch=queries[first:first+24]
        answers=page.evaluate('batch=>batch.map(examine)',[dict(q,clean=clean) for _,_,q in batch])
        for (key,fields,q),answer in zip(batch,answers,strict=True):
            row={**fields}
            if encoded:=answer.pop('png',None):
                file=out/f'{key}.webp'
                image=photo(encoded)
                if not clean:
                    image.save(file,lossless=True,method=1)
                assert image.tobytes()==Image.open(file).convert('RGB').tobytes(),key
                row['sha256']=digest(file.read_bytes())
            row.update(answer)
            assert key not in rows
            rows[key]=row
        if first%240==0:
            print(first,len(queries),flush=True)
    return rows


def c8():
    poses,groups=static_cases()
    for k,q in poses.items():
        if groups[k]!='C8':
            continue
        _,stance,aim=k.split('/')
        for zoom,smooth in MODES:
            name=f"c8-{stance.lower()}-{aim}-{zoom}x-{'on' if smooth else 'off'}"
            yield name,dict(source=k,zoom=zoom,smooth=smooth),dict(
                q=q,zoom=zoom,smooth=smooth,partial=False,detail=True,save=False)


def edges(ledger):
    # Preserve the original lane definitions even if the reverse angular
    # projection reaches a different solid. Offsets are signed millimetres.
    lanes=read(BOOK/'intervals.json')['worlds'][WORLD]['lanes']
    cases=[]
    for key,entry in lanes.items():
        _,stance,aim=key.split('/')
        reverse=f'c5>a7/{stance[::-1]}/{aim}'
        for left,right in entry['remaining']:
            for mm in range(left,right+1):
                for lane in (key,reverse):
                    cases.append(f'{lane}/{mm}')
    assert len(cases)==len(set(cases))==748
    # The ordinary nonsmoothed projection for every 1 mm sample.
    # Both zooms and both smoothing settings on the whole 50 mm walk.
    for key in cases:
        for partial in (False,True):
            yield key+('/noa5' if partial else '/full'),{},dict(
                q=ledger['poses'][key],zoom=1,smooth=False,partial=partial,detail=False,save=False)


def capture(browser,url,nav,work,era):
    ledger=source(nav,era,'poses')
    out=work/era
    out.mkdir(parents=True,exist_ok=True)
    page,revision=start(browser,url)
    assert revision==ledger['revision']
    selected=list(queries(ledger))
    assert len(selected)==864
    rows=measure(page,selected,out)
    report=dict(revision=revision,rows=rows)
    report['c8']=measure(page,list(c8()),out)
    print('C8',len(report['c8']),flush=True)
    report['edges']={k:v['body'] for k,v in measure(page,list(edges(ledger)),out).items()}
    print('Edges',len(report['edges']),flush=True)
    page.close()
    page,rev=start(browser,url,False)
    assert rev==revision
    matched=measure(page,[t for t in selected if t[2]['save']],out,True)
    assert len(matched)==128
    page.close()
    write(work/f'{era}.json',report)
    print('Replayed',len(matched),'unmodified photos',flush=True)


def extra(browser,url,nav,work,era):
    ledger=source(nav,era,'extra-poses')
    page,revision=start(browser,url)
    assert revision==ledger['revision']
    tasks=[]
    for key,q in ledger['poses'].items():
        assert key.startswith('c5>a7/')
        for partial in (False,True):
            tasks.append((key+('/noa5' if partial else '/full'),{},dict(
                q=q,zoom=1,smooth=False,partial=partial,detail=False,save=False)))
    assert len(tasks)==380
    result={k:v['body'] for k,v in measure(page,tasks,work).items()}
    write(work/f'{era}-extra.json',dict(revision=revision,rows=result))
    print(era,len(result),'additional',flush=True)
    page.close()


def source(nav,era,stem):
    path=nav/era/f'{stem}.json'
    if path.exists():
        return read(path)
    reference=read(nav/'comparison.json')
    packed=gzip.decompress((nav/f'{stem}.json.gz').read_bytes())
    assert digest(packed)==reference['after']['files'][f'{stem}.json']
    assert reference['sameBeyondReleaseIds']
    return dict(json.loads(packed),revision=reference[era]['mapRevision'])


def sheet(folder):
    # Exact crops at +350 mm. Show the two outer settings and both rosters.
    output=Image.new('RGB',(4*224+3*3,4*144+3*3),'#e7d8b6')
    for y,pose in enumerate(('a7-ss','a7-cs','c5-ss','c5-sc')):
        for x,setting in enumerate(('1x-off-full','1x-off-noa5','2x-on-full','2x-on-noa5')):
            img=Image.open(folder/'after'/f'{pose}-15-350-{setting}.webp').convert('RGB')
            crop=img.crop((152,84,208,120)).resize((224,144),Image.Resampling.NEAREST)
            output.paste(crop,(x*227,y*147))
    return output


def restored(entries):
    pairs=[(b,entries[k[:-4]+'noa5']) for k,b in entries.items() if k.endswith('/full')]
    assert all(b>=a for a,b in pairs)
    return dict(total=len(pairs),visible=sum(a>0 for a,b in pairs),
                restored=sum(a==0<b for a,b in pairs),changed=sum(a!=b for a,b in pairs))


def check_edges(values,ledger,prefix,total,seen,recovered,opens):
    subset={k:v for k,v in values.items() if k.startswith(prefix)}
    report=restored(subset)
    assert (report['total'],report['visible'],report['restored'])==(total,seen,recovered)
    accepted=0
    for key in subset:
        if not key.endswith('/full'):
            continue
        shot=ledger['labels'][key[:-5]]
        if shot['pulse']:
            assert prefix=='c5>a7' and shot['victim']=='a5' and shot['withoutA5']=='a7'
            assert subset[key]>0
            accepted+=1
        else:
            assert shot['victim'] is None and shot['withoutA5'] is None
    assert accepted==opens


def check(report,folder,nav):
    before,after=report['before'],report['after']
    assert before['revision']!=after['revision']
    baseline=load_gz(BOOK/'readability/after/saffron-fixed.json.gz')['rows']
    for era in ('before','after'):
        data=report[era]
        ledger=source(nav,era,'poses')
        additional=source(nav,era,'extra-poses')
        assert data['revision']==ledger['revision']==additional['revision']
        for key in ('rows','c8','edges','extra'):
            assert data[key]==after[key],key
        rows=data['rows']
        assert len(rows)==864 and len(data['c8'])==136
        photos={k for k,v in rows.items() if 'sha256' in v}
        assert len(photos)==128 and {f.stem for f in (folder/era).glob('*.webp')}==photos
        for key,fields,params in queries(ledger):
            row=rows[key]
            assert all(row[k]==v for k,v in fields.items())
            assert row['body']<=row['full'] and row['onBody']<=row['body']
            assert row['onFull']<=row['full'] and bool(row['onBody'])==bool(row['body'])
            if params['save']:
                path=folder/era/f'{key}.webp'
                assert digest(path.read_bytes())==row['sha256']
                with Image.open(path) as pic:
                    assert pic.size==(360,204)
                    pic.verify()
                for part in ('body','full'):
                    mask=row[part+'Mask']
                    assert len(mask)==row[part] and sorted(set(mask))==mask
                    assert all(0<=n<360*204 for n in mask)
            if row['offsetMm']==350:
                if row['seat']=='c5':
                    assert row['body'] and row['victim']=='a5' and row['withoutA5']=='a7'
                else:
                    assert row['victim']==row['withoutA5']=='c5'
                    hidden=row['stance']=='SS' and row['room']=='full'
                    assert bool(row['body'])!=hidden
        assert data['edges'].keys()=={k for k,_,_ in edges(ledger)}
        expected={k+'/'+room for k in additional['poses'] for room in ('full','noa5')}
        assert len(expected)==380 and expected==data['extra'].keys()
        check_edges(data['edges'],ledger,'a7>c5',374,155,31,0)
        check_edges(data['edges'],ledger,'c5>a7',374,186,0,186)
        check_edges(data['extra'],additional,'c5>a7',190,146,44,0)
        for value in data['c8'].values():
            ref=baseline['on' if value['smooth'] else 'off'][value['source']]
            assert value['body'] and value['onBody']
            if value['zoom']==1:
                assert [value['body'],value['full']]==[ref['b'],ref['n']]
    assert sheet(folder).tobytes()==Image.open(folder/'detail.webp').convert('RGB').tobytes()
    for direction in ('a7>c5/SS','a7>c5/CS','c5>a7/SS','c5>a7/SC'):
        print(direction,restored({k:v for k,v in after['edges'].items() if k.startswith(direction)}))
    print('Additional reverse',restored(after['extra']))
    print('128 matched views, 864 detailed rows, 136 C8 controls and 1876 depth samples per build.')


def archive(work,out,nav):
    report={}
    for era in ('before','after'):
        data=read(work/f'{era}.json')
        more=read(work/f'{era}-extra.json')
        assert data['revision']==more['revision']
        report[era]={**data,'extra':more['rows']}
    sheet(work).save(work/'detail.webp',lossless=True,method=1)
    check(report,work,nav)
    out.mkdir(parents=True,exist_ok=True)
    for era in report:
        shutil.copytree(work/era,out/era,dirs_exist_ok=True)
    shutil.copyfile(work/'detail.webp',out/'detail.webp')
    write(out/'sight.json',report)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['before','after','archive','verify'])
    parser.add_argument('--url')
    parser.add_argument('--nav',type=Path,default=Path('game/verification/arda-worlds/homewake/edges'))
    parser.add_argument('--work',type=Path,default=Path('.local-check/homewake-sight'))
    parser.add_argument('--out',type=Path,default=Path('game/verification/arda-worlds/homewake/sight'))
    args=parser.parse_args()
    if args.action=='archive':
        archive(args.work,args.out,args.nav)
    elif args.action=='verify':
        check(read(args.out/'sight.json'),args.out,args.nav)
    else:
        if not args.url:
            parser.error('Set --url to the publication')
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            capture(browser,args.url,args.nav,args.work,args.action)
            extra(browser,args.url,args.nav,args.work,args.action)
