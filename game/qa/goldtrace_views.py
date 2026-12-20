"""Pair Sunletter cameras and both ends of the mirror rack in three render modes."""
from argparse import ArgumentParser
import base64
from hashlib import sha256
from io import BytesIO
import json
from math import atan2
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from foilmark_views import OPEN, LOAD, MODES, compare, MEASURE

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds'
OUT = ROOT/'goldtrace/views'
EYES = {}
for shot in json.loads((ROOT/'foilmark/parallax/photos.json').read_bytes())['runs'][0]['frames']:
    pose=shot['camera']
    EYES[shot['step']+('2' if pose['zoom'] else '1')]=pose
for key,z,end,first,last in [('south',-5.8,-3.6675,-5.125,.875),('north',1.96,-.0825,-3.4,1.34)]:
    for i in range(7):
        x=first+(last-first)*i/6
        EYES[key+str(i)]=dict(x=x,y=0,z=z,yaw=atan2(-2.125-x,end-z),zoom=False,crouch=False)

DRAW = MEASURE.replace('view.render(p,', 'view.exploreMagnified=p.zoom; view.render(p,')
FACES = """()=>{
  const m=view.scene.meshes.find(m=>m.id==='frontline-screen-2');
  const path=view.scene.meshes.find(m=>m.id==='parallax-alignment');
  const faces=mesh=>mesh.faces.map(f=>[f.material,...f.indices.map(i=>mesh.vertices[i])]);
  return {mesh:faces(m),snow:faces(path).filter(f=>f[0]==='apPath'),
    placement:view.scene.instances.filter(i=>i.mesh===m.id),block:view.layout.blocks[7]};
}"""


def geometry(first,last):
    for field in ('snow','placement','block'):
        assert first[field]==last[field]
    assert len(first['snow'])==7 and len(first['placement'])==1
    assert first['placement'][0]['scale']==[3.585,1.85,.75]
    gone=[f for f in first['mesh'] if f not in last['mesh']]
    added=[f for f in last['mesh'] if f not in first['mesh']]
    assert len(gone)==4 and len(added)==42
    assert len(first['mesh'])==602 and len(last['mesh'])==640
    assert [f for f in first['mesh'] if f not in gone]==[f for f in last['mesh'] if f not in added]
    def area(face):
        pts=face[1:]
        return sum(u[1]*v[2]-u[2]*v[1] for u,v in zip(pts,pts[1:]+pts[:1]))/2
    for side in (-1,1):
        steel,rubber=[f for f in gone if f[1][0]*side>0]
        assert steel[0]=='flSteel' and rubber[0]=='flRubber'
        assert all(v[0]==side*.5 for f in (steel,rubber) for v in f[1:])
        # The first nine replacement faces tile just the projected steel area.
        patch=[f for f in added if f[1][0]*side>0]
        assert len(patch)==21 and abs(area(steel)-sum(map(area,patch[:9])))<1e-10
        assert all(side*area(f)>0 for f in patch)
        assert all(.498<=side*x<=.5 and .11<y<.9 and abs(z)<=.43
                   for f in patch for x,y,z in f[1:])
        assert sum(f[0]=='slGold' for f in patch)==3
        assert all(side*x<.499 for f in patch[9:] for x,y,z in f[1:])
    return dict(before=602,after=640,retained=598,removed=len(gone),added=len(added),
                snow=len(first['snow']),block=first['block'],placement=first['placement'])


def probe(route,lit):
    # Only the six new triangles change colour. Read each position separately.
    response=route.fetch()
    body=response.text()
    token='tile("slGold",1,'
    assert body.count(token)==1 and body.count('const enamel={')==1
    colors=['#ff0000','#00ff00','#0000ff'] if lit else ['#000000']*3
    extra=','.join('gt%d:{color:"%s"}'%(i,color) for i,color in enumerate(colors))
    body=body.replace('const enamel={','const enamel={'+extra+',').replace(token,'tile("gt"+(k+1),1,')
    route.fulfill(response=response,body=body)


def photo(page,mode,p):
    w,h=MODES[mode]
    player=dict(p,id='mirror',crouching=p['crouch'])
    data=page.evaluate(DRAW,dict(p=player,width=w,height=h,canvas=mode=='canvas'))
    return Image.open(BytesIO(base64.b64decode(data))).convert('RGB')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def capture(browser,before,after,out):
    out.mkdir(exist_ok=True,parents=True)
    versions,files,meshes,shots={},{},{},{}
    for tag in ('before','after','black','lit'):
        page=browser.new_page()
        if tag in ('black','lit'):
            page.route('**/observatory/sunletter.js*',lambda route:probe(route,tag=='lit'))
        page.goto((before if tag=='before' else after).rstrip('/')+'/health')
        page.evaluate(OPEN)
        versions[tag]=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'observatory')
        if tag in ('before','after'):
            meshes[tag]=page.evaluate(FACES)
        shots[tag]={}
        for mode in MODES:
            for name,pose in EYES.items():
                img=photo(page,mode,pose)
                shots[tag][mode+'-'+name]=img
                if tag in ('before','after'):
                    assert img.tobytes()==photo(page,mode,pose).tobytes()
                    path=out/f'{mode}-{tag}-{name}.webp'
                    img.save(path,lossless=True,method=1)
                    files[path.name]=digest(path)
            print(tag,mode,flush=True)
        page.close()
    metrics={}
    for key,a in shots['before'].items():
        delta=ImageChops.subtract(shots['lit'][key],shots['black'][key])
        counts=[sum(img.histogram()[48:]) for img in delta.split()]
        metrics[key]=dict(compare(a,shots['after'][key]),markers=counts,focus=delta.getbbox())
    result=dict(versions=versions,poses=EYES,views=metrics,files=files,
                geometry=geometry(meshes['before'],meshes['after']))
    (out/'capture.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())


def verify(out):
    r=json.loads((out/'capture.json').read_bytes())
    v=r['versions']
    assert v['before']!=v['after']==v['black']==v['lit']
    assert r['poses']==EYES and len(r['files'])==2*len(EYES)*len(MODES)
    assert r['geometry']['snow']==7 and r['geometry']['retained']==598
    for file,expected in r['files'].items():
        assert digest(out/file)==expected
    for mode,size in MODES.items():
        for name in EYES:
            first,last=[Image.open(out/f'{mode}-{tag}-{name}.webp').convert('RGB') for tag in ('before','after')]
            row=r['views'][mode+'-'+name]
            assert first.size==last.size==size
            assert all(row[k]==v for k,v in compare(first,last).items())
            if name=='wax2':
                assert row['markers'][0]>0 and row['markers'][1:]==[0,0]
            else:
                assert min(row['markers'])>0, (mode,name,row)
        print(mode,len(EYES),'paired views, lane at 2x',r['views'][mode+'-lane2']['markers'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','verify'))
    parser.add_argument('--before')
    parser.add_argument('--after')
    parser.add_argument('--out',type=Path,default=OUT)
    args=parser.parse_args()
    if args.action=='capture':
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            capture(browser,args.before,args.after,args.out)
    verify(args.out)
