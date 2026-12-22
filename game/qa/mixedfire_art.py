"""Compare long weapon geometry and render each finish in the shop and both hand pipelines."""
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
MP7_CAPTURE=dict(slot=28,weapon="mp7",collection="mp7Finishes",name="MP7",reload_ms=1140)
UMP_CAPTURE=dict(slot=26,weapon='ump-45',collection='ump45Finishes',name='UMP-45',reload_ms=1160)
MP5_CAPTURE=dict(slot=24,weapon='mp5-sd',collection='mp5SdFinishes',name='MP5-SD',reload_ms=1100)
GALIL_CAPTURE=dict(slot=30,weapon='galil-ar',collection='finishes',name='Galil AR',reload_ms=1350)
FAMAS_CAPTURE=dict(slot=29,weapon='famas',collection='finishes',name='FAMAS',reload_ms=1270)
AUG_CAPTURE=dict(slot=22,weapon='aug',collection='finishes',name='AUG',reload_ms=1320)
AWP_CAPTURE=dict(slot=27,weapon='awp',collection='awpFinishes',name='AWP',reload_ms=1780)
M4_CHECK=dict(slot=19,weapon='m4a4',magazine=76)
M4_CAPTURE=dict(slot=19,weapon='m4a4',collection='m4a4Finishes',name='M4A4',reload_ms=1200)
PROBE="""async({slot,weapon,collection,name})=>{
  const base='/assets/arda/devices/';
  const finishes=(await import(base+'finishes/'+weapon+'/index.js'))[collection];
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
  for(const [index,finish] of [null,...finishes].entries()){
    const skin=finish?.id??null,tool=getEconomyProp(slot,skin),support=supportForGrip(slot);
    const {faces,vertices,id}=tool.mesh;
    if(!vertices.every(v=>v.length===3&&v.every(Number.isFinite))||
       !faces.every(f=>tool.materials[f.material]&&f.indices.length>=3&&f.indices.every(i=>vertices[i])))
      throw Error('Invalid asset');
    const {width,height,pixels}=portrait(tool,1100,450);
    const canvas=document.createElement('canvas');
    canvas.width=width;canvas.height=height;
    canvas.getContext('2d').putImageData(new ImageData(pixels,width,height),0,0);
    save('profile-'+index,canvas);
    const row={id,index,name:finish?.name??name,faces:faces.length,points:vertices.length,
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
      const magazine=sprite.reloadLayers?await hash(rgba(sprite.reloadLayers().magazine)):null;
      row.hands.push({team,scale,actual,expected,magazine,tip:sprite.longTip});
      if(scale===720&&!skin)save(team, sprite.surface);
    }
    looks.push(row);
  }
  worker.terminate();
  return {looks,images};
}"""


def capture(game,receipt,out,*,slot=33,weapon='ak-47',collection='ak47Finishes',name='AK-47',reload_ms=1350):
    from playwright.sync_api import sync_playwright
    import filament_grain
    from verify_web_package import environment, hashes, local_game

    options=dict(slot=slot,weapon=weapon,collection=collection,name=name)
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
            report=page.evaluate(PROBE,options)
            for name,raw in report['images'].items():
                assert name==Path(name).name
                (out/name).write_bytes(b64decode(raw))
                images[name]=digest(out/name)
            version=browser.version
            for team in (('cyan','amber') if report['looks'][0]['magazine'] else ()):
                for scale in (512,720):
                    params=dict(team=team,scale=scale,models=[
                        dict(slot=slot,weapon=weapon,capacity={22:14,24:18,26:16,27:5,28:18,29:15,30:16}.get(slot,12),reloadMs=reload_ms)])
                    batch=page.evaluate(filament_grain.PROBE,params)
                    layers.extend(batch['records'])
                    for name,raw in batch['pictures'].items():
                        if name.endswith('-actual.png'):
                            assert name==Path(name).name
                            (out/name).write_bytes(b64decode(raw))
                            images[name]=digest(out/name)
    assert hashes(game)==files
    return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=version,
                model=files['wwwroot/assets/arda/devices/bases/'+weapon+'.js'],looks=report['looks'],layers=layers,images=images)


def verify(data,folder,receipt,*,slot=33,weapon='ak-47',magazine=228):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['commit']==receipt['commit'] and data['archiveSha256']==receipt['sha256']
    assert re.fullmatch('[0-9a-f]{64}',data['model'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    views=[(t,s) for t in ('cyan','amber') for s in (512,720)]
    assert [r['index'] for r in data['looks']]==list(range(11))
    assert len({r['id'] for r in data['looks']})==len({r['side'] for r in data['looks']})==11
    assert data['looks'][0]['id']==weapon
    hands=set()
    for row in data['looks']:
        assert re.fullmatch('[0-9a-f]{64}',row['side'])
        assert row['grip']==[0,-.032,0] and len(row['tip'])==3
        assert row['faces']>1000 and row['points']>row['faces'] and row['magazine']==magazine
        for hand,(team,scale) in zip(row['hands'],views,strict=True):
            assert (hand['team'],hand['scale'])==(team,scale) and len(hand['tip'])==2
            assert hand['actual']==hand['expected'] and re.fullmatch('[0-9a-f]{64}',hand['actual'])
            if magazine:
                assert re.fullmatch('[0-9a-f]{64}',hand['magazine'])
            else:
                assert hand['magazine'] is None
            hands.add(hand['actual'])
    assert len(hands)==44
    for layer,(team,scale) in zip(data['layers'],views if magazine else (),strict=True):
        assert (layer['team'],layer['scale'],layer['slot'])==(team,scale,slot)
        assert [s['t'] for s in layer['samples']]==[.0299,.0301,.31,.44,.9099,.9101]
        for sample in layer['samples']:
            assert sample['actual']==sample['reference'] and re.fullmatch('[0-9a-f]{64}',sample['actual'])
            assert sample['active']>0 and sample['changed']==sample['absolute']==sample['peak']==0
    names={f'profile-{i}.webp' for i in range(11)}|{'cyan.webp','amber.webp'}
    if magazine:
        names.update(f'{slot}-{i}-actual.png' for i in (3,31,44,91))
    assert set(data['images'])==names
    for name,stamp in data['images'].items():
        path=folder/name
        assert digest(path)==stamp
        raw=path.read_bytes()
        assert raw[8:12]==b'WEBP' if name.endswith('.webp') else raw.startswith(b'\x89PNG')
    return dict(finishes=11,workerMatches=44,reloadSamples=24 if magazine else 0,images=len(names))


# Panel art is clipped to the mesh. Each design cuts the new handguard
# at different points, so the face delta depends on the finish.
M4_DELTAS=(354,350,353,345,301,340,355,348,354,295,334)


def compare(before,after,*,face_deltas=(185,)*11):
    assert before['model']!=after['model']
    for old,new,face_delta in zip(before['looks'],after['looks'],face_deltas,strict=True):
        for key in ('id','name','index','grip','tip','magazine'):
            assert old[key]==new[key]
        assert old['side']!=new['side'] and new['faces']-old['faces']==face_delta
        for a,b in zip(old['hands'],new['hands'],strict=True):
            assert a['tip']==b['tip'] and a['actual']!=b['actual']
    return dict(oldFaces=before['looks'][0]['faces'],newFaces=after['looks'][0]['faces'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    guns=parser.add_mutually_exclusive_group()
    guns.add_argument('--m4a4',action='store_true')
    guns.add_argument('--awp',action='store_true')
    guns.add_argument('--aug',action='store_true')
    guns.add_argument('--famas',action='store_true')
    guns.add_argument('--galil',action='store_true')
    guns.add_argument('--mp5',action='store_true')
    guns.add_argument('--ump',action='store_true')
    guns.add_argument('--mp7',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose an unused folder outside the extraction.')
    receipt=json.loads(args.receipt.read_bytes())
    options=M4_CAPTURE if args.m4a4 else AWP_CAPTURE if args.awp else {}
    checks=M4_CHECK if args.m4a4 else {}
    if args.awp:
        prior=receipt['commit']=='a52b0945287a5b5097368ffa0b180135204a23a9'
        checks=dict(slot=27,weapon='awp',magazine=0 if prior else 24)
    elif args.mp7:
        prior=receipt['commit']=='16d06c8c4d63620dbd191f007eea4e48d88cd9d4'
        options=MP7_CAPTURE
        checks=dict(slot=28,weapon='mp7',magazine=0 if prior else 86)
    elif args.ump:
        prior=receipt['commit']=='07f96022763a20d69c7c50718adfe0cff4a9165f'
        options=UMP_CAPTURE
        checks=dict(slot=26,weapon='ump-45',magazine=50 if prior else 112)
    elif args.mp5:
        prior=receipt['commit']=='b795192420ac6d4b48e8f691b1d636451e4521ad'
        options=MP5_CAPTURE
        checks=dict(slot=24,weapon='mp5-sd',magazine=70 if prior else 98)
    elif args.galil:
        prior=receipt['commit']=='ea4a13c7266b9e54e49469f329186aecb48e0800'
        options=GALIL_CAPTURE
        checks=dict(slot=30,weapon='galil-ar',magazine=124 if prior else 174)
    elif args.famas:
        prior=receipt['commit']=='a31ef522edcc3dce70f9e5b118ad591fdccd3930'
        options=FAMAS_CAPTURE
        checks=dict(slot=29,weapon='famas',magazine=0 if prior else 74)
    elif args.aug:
        prior=receipt['commit']=='49f80679db2501881589623b16d8251e50a8dd50'
        options=AUG_CAPTURE
        checks=dict(slot=22,weapon='aug',magazine=0 if prior else 174)
    data=capture(args.game.resolve(),receipt,args.out,**options)
    (args.out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data,args.out,receipt,**checks))
