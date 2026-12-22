"""Compare AK-47 geometry and render each finish in the shop and both hand pipelines."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from roundtrip_series import digest

MODEL='assets/arda/devices/bases/ak-47.js'
PROBE="""async()=>{
  const base='/assets/arda/devices/';
  const {ak47Finishes}=await import(base+'finishes/ak-47/index.js');
  const {getEconomyProp}=await import('/assets/economy/skins.js');
  const {portrait}=await import(base+'studio.js');
  const {frontFaceCenter}=await import('/long-hand-pose.js');
  const {heldFirearm,supportForGrip}=await import(base+'held-firearm.js');
  const worker=new Worker(base+'equip-worker.js',{type:'module'});
  const hash=async buf=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',buf)),
      v=>v.toString(16).padStart(2,'0')).join('');
  const rgba=c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data;
  const images={},looks=[];
  const save=(name,c)=>images[name+'.webp']=c.toDataURL('image/webp',.96).split(',')[1];
  for(const [index,finish] of [null,...ak47Finishes].entries()){
    const slot=33,skin=finish?.id??null,tool=getEconomyProp(slot,skin),support=supportForGrip(slot);
    const {faces,vertices,id}=tool.mesh;
    if(!vertices.every(v=>v.length===3&&v.every(Number.isFinite))||
       !faces.every(f=>tool.materials[f.material]&&f.indices.length>=3&&f.indices.every(i=>vertices[i])))
      throw Error('Invalid asset');
    const {width,height,pixels}=portrait(tool,1100,450);
    const canvas=document.createElement('canvas');
    canvas.width=width;canvas.height=height;
    canvas.getContext('2d').putImageData(new ImageData(pixels,width,height),0,0);
    save('profile-'+index,canvas);
    const row={id,index,name:finish?.name??'AK-47',faces:faces.length,points:vertices.length,
      grip:tool.gripCenter,tip:frontFaceCenter(vertices),magazine:faces.filter(f=>f.magazine).length,
      side:await hash(pixels),hands:[]};
    for(const team of ['cyan','amber'])for(const scale of [512,720]){
      const pending=new Promise((resolve,reject)=>{
        worker.onmessage=e=>resolve(e.data);
        worker.onerror=worker.onmessageerror=reject;
        worker.postMessage({slot,skin,team,scale,support});
      });
      const sprite=heldFirearm(tool,slot,team,scale);
      const reply=await pending;
      if(reply.id!==id)throw Error('Wrong finish');
      const actual=await hash(reply.image.pixels),expected=await hash(rgba(sprite.surface));
      const magazine=await hash(rgba(sprite.reloadLayers().magazine));
      row.hands.push({team,scale,actual,expected,magazine,tip:sprite.longTip});
      if(scale===720&&!skin)save(team, sprite.surface);
    }
    looks.push(row);
  }
  worker.terminate();
  return {looks,images};
}"""


def capture(game,receipt,out):
    from playwright.sync_api import sync_playwright
    import filament_grain
    from verify_web_package import environment, hashes, local_game

    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    files={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    files['SHA256SUMS']=digest(inventory)
    assert hashes(game)==files and digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    out.mkdir(parents=True)
    images={}
    layers=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--disable-background-networking','--mute-audio']) as browser:
            page=browser.new_page(reduced_motion='no-preference')
            page.goto(f'http://127.0.0.1:{server.port}/health')
            report=page.evaluate(PROBE)
            for name,raw in report['images'].items():
                assert name==Path(name).name
                (out/name).write_bytes(b64decode(raw))
                images[name]=digest(out/name)
            version=browser.version
            for team in ('cyan','amber'):
                for scale in (512,720):
                    params=dict(team=team,scale=scale,models=[
                        dict(slot=33,weapon='ak-47',capacity=12,reloadMs=1350)])
                    batch=page.evaluate(filament_grain.PROBE,params)
                    layers.extend(batch['records'])
                    for name,raw in batch['pictures'].items():
                        if name.endswith('-actual.png'):
                            assert name==Path(name).name
                            (out/name).write_bytes(b64decode(raw))
                            images[name]=digest(out/name)
    assert hashes(game)==files
    return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=version,
                model=files['wwwroot/'+MODEL],looks=report['looks'],layers=layers,images=images)


def verify(data,folder,receipt):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['commit']==receipt['commit'] and data['archiveSha256']==receipt['sha256']
    assert re.fullmatch('[0-9a-f]{64}',data['model'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    views=[(t,s) for t in ('cyan','amber') for s in (512,720)]
    assert [r['index'] for r in data['looks']]==list(range(11))
    assert len({r['id'] for r in data['looks']})==len({r['side'] for r in data['looks']})==11
    assert data['looks'][0]['id']=='ak-47'
    hands=set()
    for row in data['looks']:
        assert re.fullmatch('[0-9a-f]{64}',row['side'])
        assert row['grip']==[0,-.032,0] and len(row['tip'])==3
        assert row['faces']>1000 and row['points']>row['faces'] and row['magazine']==228
        for hand,(team,scale) in zip(row['hands'],views,strict=True):
            assert (hand['team'],hand['scale'])==(team,scale) and len(hand['tip'])==2
            assert hand['actual']==hand['expected'] and re.fullmatch('[0-9a-f]{64}',hand['actual'])
            assert re.fullmatch('[0-9a-f]{64}',hand['magazine'])
            hands.add(hand['actual'])
    assert len(hands)==44
    for layer,(team,scale) in zip(data['layers'],views,strict=True):
        assert (layer['team'],layer['scale'],layer['slot'])==(team,scale,33)
        assert [s['t'] for s in layer['samples']]==[.0299,.0301,.31,.44,.9099,.9101]
        for sample in layer['samples']:
            assert sample['actual']==sample['reference'] and re.fullmatch('[0-9a-f]{64}',sample['actual'])
            assert sample['active']>0 and sample['changed']==sample['absolute']==sample['peak']==0
    names={f'profile-{i}.webp' for i in range(11)}|{'cyan.webp','amber.webp'}
    names.update(f'33-{i}-actual.png' for i in (3,31,44,91))
    assert set(data['images'])==names
    for name,stamp in data['images'].items():
        path=folder/name
        assert digest(path)==stamp
        raw=path.read_bytes()
        assert raw[8:12]==b'WEBP' if name.endswith('.webp') else raw.startswith(b'\x89PNG')
    return dict(finishes=11,workerMatches=44,reloadSamples=24,images=len(names))


def compare(before,after):
    assert before['model']!=after['model']
    for old,new in zip(before['looks'],after['looks'],strict=True):
        for key in ('id','name','index','grip','tip','magazine'):
            assert old[key]==new[key]
        assert old['side']!=new['side'] and new['faces']-old['faces']==185
        for a,b in zip(old['hands'],new['hands'],strict=True):
            assert a['tip']==b['tip'] and a['actual']!=b['actual']
    return dict(oldFaces=before['looks'][0]['faces'],newFaces=after['looks'][0]['faces'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose an unused folder outside the extraction.')
    data=capture(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out)
    (args.out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data,args.out,json.loads(args.receipt.read_bytes())))
