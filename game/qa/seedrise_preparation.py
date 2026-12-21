"""Isolated test of retaining the two bowl geometries in an inspection tab."""
from argparse import ArgumentParser
import json
from hashlib import sha256
from base64 import b64decode
from pathlib import Path
from io import BytesIO
from PIL import Image
from playwright.sync_api import sync_playwright
from seedrise_views import ROOT, WORLD, OPEN, LOAD_800, frames, SNAP, pixels, read
from seedrise_timing import SETUP, LOOP, cameras, stats

FILE=ROOT/'preparation.json'
ORIGINAL='export function worldTriangles(scene,world) {'
TRIAL="""const kilnMeshes=new WeakMap();
export function worldTriangles(scene,world){
  if (!scene.joinedTrayScene) return makeTriangles(scene,world);
  if(!kilnMeshes.has(scene)){
    const start=performance.now();
    const model=makeTriangles(scene,world);
    window.prepared??=[];
    window.prepared.push({bytes:model.data.byteLength+(model.normalData?.byteLength||0),
                          time:+(performance.now()-start).toFixed(3)});
    kilnMeshes.set(scene,model);
  }
  return kilnMeshes.get(scene);
}
function makeTriangles(scene,world) {"""


def patch(route):
    res=route.fetch()
    source=res.text()
    assert source.count(ORIGINAL)==1
    route.fulfill(status=200,content_type='text/javascript',body=source.replace(ORIGINAL,TRIAL))


def run(browser,url,mode):
    page=browser.new_page()
    page.route('**/depot-renderer.js*',patch)
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD_800,WORLD)
    w,h=(640,360) if mode=='canvas' else (800,450)
    page.evaluate(SETUP,dict(mode=mode,w=w,h=h))
    page.evaluate("""async ()=> {
       const {worldTriangles}=await import('/depot-renderer.js');
       worldTriangles(ordinary,view.world);
       worldTriangles(ordinary.joinedTrayScene(),view.world);
    }""")
    samples=[]
    for cycle in range(6):
        for side in ('repair','grow'):
            sample=page.evaluate(LOOP,dict(pose=cameras()[side],zoom=2,joined=side=='repair',changed=True))
            assert sample['canvas']==(mode=='canvas')
            samples.append(dict(side=side,ms=sample['first'][1],change=sample['switchMs']))
    prepared=page.evaluate('window.prepared')
    assert len(prepared)==2
    matches={}
    for key,config in frames():
        if not key.startswith(mode+'-') or not key.endswith('centre'):
            continue
        label='joined' if '-repair-' in key else 'grown'
        page.evaluate('bare=>exhibit(view,bare?ordinary.joinedTrayScene():ordinary)',label=='joined')
        snap=SNAP
        if mode=='canvas':
            snap=snap.replace('view.smoothSmallScreens=gpu.smoothSmallScreens=aa;', 'view.smoothSmallScreens=aa;')
            snap=snap.replace('gpu.lastView=null;', '').replace('gpu.stillReady=false;', '')
        data=b64decode(page.evaluate(snap,config))
        snapshot=Image.open(BytesIO(data)).convert('RGB')
        expected=ROOT/'views'/(label+'-'+key+'.webp')
        diff=pixels(snapshot,read(expected))
        assert diff['pixels']==0,(key,diff)
        matches[key]=sha256(expected.read_bytes()).hexdigest()
    assert page.evaluate('window.prepared.length')==2
    page.close()
    return dict(version=revision,prepared=prepared,samples=samples,photos=matches,first=stats(v['ms'] for v in samples))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('capture','verify'))
    ap.add_argument('--url',default='http://127.0.0.1:5081')
    ap.add_argument('--output',default=FILE,type=Path)
    args=ap.parse_args()
    if args.action=='capture':
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            data={mode:run(browser,args.url,mode) for mode in ('webgl','canvas')}
        args.output.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    data=json.loads(args.output.read_bytes())
    views=json.loads((ROOT/'views/views.json').read_bytes())
    for mode,run in data.items():
        assert run['version']==views['versions']['after']
        assert len(run['samples'])==12 and len(run['photos'])==4
        assert run['first']==stats(v['ms'] for v in run['samples'])
        for key,h in run['photos'].items():
            assert h==views['pairs'][key]['sha256']['joined' if '-repair-' in key else 'grown']
        print(mode,run['first'],run['prepared'])
