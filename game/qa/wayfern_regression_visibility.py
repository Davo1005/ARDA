"""Compare existing Cloudbell viewpoints while isolating both painted meshes."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from sys import argv
from playwright.sync_api import sync_playwright

from coalclay_motion_check import OPEN, write, load
from petal_visibility import PETAL
from wildleaf_visibility import main

MESHES = ('frontline-screen-1', 'cloudbell-glass-seed-hall')
WAYFERN = replace(PETAL, meshes=(), original_meshes=MESHES, release='Wayfern')


def read_surface(url, work, edition, preview=False):
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=640, height=360))
        if preview:
            folder = Path('game/work/full-game/PrismYard.Server/wwwroot/assets/worlds') / PETAL.world
            for name in ['scene.js', 'wayfern.js']:
                page.route('**/worlds/'+PETAL.world+'/'+name+'*', lambda r, request, p=folder/name: r.fulfill(
                    body=p.read_bytes(), content_type='application/javascript'))
        page.goto(url.rstrip('/')+'/health')
        revision = page.evaluate(OPEN.replace('gyumri', PETAL.world))
        meshes = page.evaluate('ids=>view.scene.meshes.filter(m=>ids.includes(m.id))', list(MESHES))
        assert sorted(m['id'] for m in meshes) == sorted(MESHES)
        readings = page.evaluate("""()=>{
          const out=[];
          for(let x=0;x<=240;x++)for(let z=-20;z<=100;z++)
            out.push([x,z,view.floorAt(x/20,z/20),view.floorAt.heightAt(x/20,z/20)]);
          return out;
        }""")
        if edition == 'before':
            write(work/'before-faces.json', dict(revision=revision, meshes=meshes))
        data = json.dumps(readings, separators=(',', ':'), allow_nan=False).encode()
        report = dict(revision=revision, faces={m['id']:len(m['faces']) for m in meshes}, samples=len(readings),
                      stepMetres=.05, xrange=[0,12], zrange=[-1,5], sha256=hashlib.sha256(data).hexdigest())
        print(report, flush=True)
        write(work/(edition+'-surface.json'), report)
        if edition != 'before':
            original = load(work/'before-surface.json')
            assert original['sha256']==report['sha256'], 'Floor material or height changed around the east door'


def changed_pixels(url, work):
    """Repeat each strict mismatch with a single restored mesh at a time."""
    import struct
    from wildleaf_visibility import probe_path, local_views, VIEWS

    original = load(work / 'before-faces.json')
    equipment = load(work / 'after-equipment.json')
    risks = load(work / 'sealed/wayfern-sight.json')['alphaOrLostPlayer']
    results = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        poses = None
        for mode, (width, height, smooth) in VIEWS.items():
            keys = [k for m,k in risks if m == mode]
            if not keys:
                continue
            page = browser.new_page(viewport=dict(width=width, height=height))
            page.goto(url.rstrip('/')+'/health')
            assert page.evaluate(OPEN.replace('gyumri', PETAL.world)) == equipment['revision']
            page.evaluate(probe_path().read_text('utf-8-sig'),dict(width=width,height=height,smooth=smooth))
            if poses is None:
                poses, _ = local_views(page, equipment)
            rows = {}
            for trial, saved in [('before', MESHES), ('hallOnly', MESHES[:1]),
                                 ('cabinetOnly', MESHES[1:]), ('after', ())]:
                args = [PETAL.world, [m for m in original['meshes'] if m['id'] in saved],
                        {k: poses[k] for k in keys}]
                rows[trial] = page.evaluate("""([world, original, q])=>{
                    const scene=view.scene, prior=new Map(original.map(m=>[m.id,m]));
                    view.depot.setScene({...scene, meshes:scene.meshes.map(m=>prior.get(m.id)??m)},world);
                    return Object.fromEntries(Object.entries(q).map(([k,p])=>[k, stepSample(p).v]));
                }""",args)
                if trial in ('before','after'):
                    recorded = load(work/trial/mode/'equipment.json')['observations']
                    for k, v in rows[trial].items():
                        raw = struct.pack(f'<{len(v)}I',*v)
                        assert hashlib.sha256(raw).hexdigest() == recorded[k]['bodyHash'], (mode,trial,k)
            for key in keys:
                a,h,c,b = (rows[t][key] for t in rows)
                changed = ('hall' if a==c and b==h else 'cabinet' if a==h and b==c else 'combined')
                old, new = ({v//256:v%256 for v in values} for values in (a,b))
                pixels = [[p%width,p//width,old.get(p,0),new.get(p,0)]
                          for p in sorted(old.keys() | new.keys()) if old.get(p)!=new.get(p)]
                results.append(dict(mode=mode,key=key,attribution=changed,xyBeforeAfterAlpha=pixels))
            page.close()
    write(work/'pixels.json', results)
    print('Reproduced both hashes for',len(results),'independent actor controls')


if __name__ == '__main__':
    if argv[1:2] == ['--pixels']:
        changed_pixels(argv[2],Path(argv[3]))
    elif argv[1:2] == ['--floor']:
        read_surface(argv[2],Path(argv[3]),argv[4],argv[4]=='preview')
    else:
        main(WAYFERN, __doc__)
