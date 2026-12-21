"""Extract ARDA's original models and finish variants from the verified local player for offline review."""
from argparse import ArgumentParser
from base64 import b64encode,b64decode
from gzip import compress,decompress
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_web_package import environment,local_game


EXTRACT="""async slot=>{
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const {getEconomyProp}=await import('/assets/economy/skins.js');
  const {key,name}=playableTiles.find(tile=>tile.slot===slot);
  const {finishes}=finishFamily(key);
  const variants=[{name:"Հիմնական",id:null},...finishes];
  const points=[],colors=[],faces=[],models=[];
  function index(array){
    const keys=new Map();
    return v=>{
      const key=v.join(',');
      if(!keys.has(key)){keys.set(key,array.length);array.push(v);}
      return keys.get(key);
    };
  }
  const vertex=index(points),palette=index(colors),polygon=index(faces);
  function material(tag){
    if(/lens|glass/i.test(tag))return 3;
    if(/wood|walnut|grain|birch|maple/i.test(tag))return 2;
    if(/polymer|inset|rubber|grip|recess|stock|seam|graphite/i.test(tag))return 1;
    if(tag.startsWith('finish-'))return 4;
    return 0;
  }
  for(const variant of variants){
    const {mesh,materials}=getEconomyProp(slot,variant.id);
    const ids=mesh.vertices.map(p=>vertex(p.map(x=>Math.round(x*1e6))));
    models.push(mesh.faces.map(({material:tag,indices})=>{
      const color=materials[tag].color;
      if(!/^#[0-9a-f]{6}$/i.test(color))throw Error('Unexpected material '+tag);
      return polygon([palette([parseInt(color.slice(1),16),material(tag)]),...indices.map(i=>ids[i])]);
    }));
  }
  return {slot,name,key,labels:variants.map(v=>v.name),geometry:JSON.stringify([points,colors,faces,models])};
}"""


def digest(raw):
    return sha256(raw).hexdigest()


def verify(file,receipt,catalog):
    prefix='const models = '
    text=file.read_text('utf8').strip()
    assert text.startswith(prefix) and text.endswith(';')
    data=json.loads(text[len(prefix):-1])
    assert data['commit']==receipt['commit'] and data['archive']==receipt['sha256']
    for i,model,entry in zip(range(18,35),data['weapons'],catalog['models'],strict=True):
        assert i==model['slot']
        assert all(model[k]==entry[k] for k in ('slot','name','labels','key'))
        raw=decompress(b64decode(model['payload'],validate=True))
        assert digest(raw)==model['digest']
        points,colors,faces,variants=json.loads(raw)
        assert all(len(p)==3 and all(type(x)==int and abs(x)<2000000 for x in p) for p in points)
        assert all(0<=c<=0xffffff and mat in range(5) for c,mat in colors)
        assert all(len(f)>=4 and 0<=f[0]<len(colors) and 0<=min(f[1:])<=max(f[1:])<len(points) for f in faces)
        assert len(variants)==len({tuple(row) for row in variants})==11
        assert all(0<=min(ids)<=max(ids)<len(faces) for ids in variants)
    return data


def export(game,receipt,out):
    from playwright.sync_api import sync_playwright
    listing=game/'SHA256SUMS'
    assert digest(listing.read_bytes())==receipt['inventorySha256']
    for line in listing.read_text('utf8').splitlines():
        stamp,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest((game/name).read_bytes())==stamp
    data=dict(commit=receipt['commit'],archive=receipt['sha256'],weapons=[])
    with TemporaryDirectory() as temp,sync_playwright() as pw:
        root=Path(temp)
        with local_game(root,game,environment(root)) as server,pw.chromium.launch(channel='chrome') as browser:
            page=browser.new_page()
            page.goto(f'http://127.0.0.1:{server.port}/health')
            for slot in range(18,35):
                model=page.evaluate(EXTRACT,slot)
                raw=model.pop('geometry').encode()
                model.update(digest=digest(raw),payload=b64encode(compress(raw,6,mtime=0)).decode())
                data['weapons'].append(model)
                print(model['name'],len(model['payload']),flush=True)
    out.parent.mkdir(exist_ok=True,parents=True)
    with out.open('x',encoding='utf8',newline='\n') as f:
        f.write('const models = '+json.dumps(data,ensure_ascii=False,indent=1)+';\n')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',required=True,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and a fresh location outside the game.')
    export(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out)
