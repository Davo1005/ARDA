"""Trace two collision/visibility discrepancies using a published ARDA room and its browser renderer."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import base64

from PIL import Image
from playwright.sync_api import sync_playwright
from goldfold_checks_local import GROUPS
from goldspoke_checks_masks import ACTOR, SETUP, SOFTWARE, OPEN

QA = Path(__file__).resolve().parent
ARCHIVE = QA.parent / 'verification' / 'arda-worlds'
ROSE = 'yerevan'
COIL = 'tokyo'


def read(path):
    return json.loads(path.read_bytes())


def write(path, obj):
    path.write_bytes((json.dumps(obj, indent=2, ensure_ascii=False) + '\n').encode())


def fixtures():
    inputs = {}
    legacy = read(ARCHIVE / 'claywing/checks/regression.json')['rosevault']['offCentre']
    for key, row in legacy['blindDirections'].items():
        site, n, team = key.split('/')
        reverse = 'amber' if team == 'cyan' else 'cyan'
        hits = row['accepted']
        inputs[key] = dict(world=ROSE, team=team, observer=row['observer'], target=row['target'],
                           indices=[hits[0], hits[len(hits)//2], hits[-1]], sample=True, walk=True)
        inputs.setdefault(f'{site}/{n}/{reverse}', dict(world=ROSE, team=reverse,
                          observer=row['target'], target=row['observer'], indices=[], sample=True, walk=False))
    for i, (a, b) in enumerate(GROUPS['counter']):
        for team, start, end in [('amber', a, b), ('cyan', b, a)]:
            inputs[f'counter/{i}/{team}'] = dict(world=COIL, team=team, observer=start, target=end,
                                                indices=[], sample=i == 2, walk=i == 2)
    return inputs


def native(package, work):
    work.mkdir(parents=True, exist_ok=True)
    test = fixtures()
    write(work / 'fixtures.json', test)
    subprocess.run(['dotnet', 'build', str(QA / 'brassline_edges.csproj'), '-p:Publication=' + str(package),
                    '-c', 'Release', '--artifacts-path', str(work / 'obj'), '-o', str(work / 'room'), '-v:q'], check=True)
    subprocess.run(['dotnet', str(work / 'room/BotNavigationChecks.dll'), str(package),
                    str(work / 'fixtures.json'), str(work / 'room.json')], check=True)
    data = read(work / 'room.json')
    for name, item in test.items():
        for stance in ['SS','SC','CS','CC']:
            seq = data['sweeps'][f'{name}/{stance}/0']
            assert len(seq) == 109
            if item['indices']:
                assert seq[8] == '.' and all(seq[i] == '*' for i in item['indices'])
            elif item['world'] == COIL:
                assert set(seq) == {'.'}
    assert data['radius'] == .45 and all(q['slot'] == 19 for q in data['rows'].values())
    return data


# A read-only joint probe reuses the game's real rig, stance, hands and snapped boot soles.
JOINTS = """
export function brasslineJoints(actor,now,heightAt){
    const rig=rigFor(actor), mat=poseMatrices(actor,now,rig,heightAt);
    return rig.joints.flatMap((part,i)=>sceneDrawsHand(actor,part)?[]:[{
        id:part.id,faces:part.faces,vertices:part.vertices.map(v=>transformPoint(mat[i],v))}]);
}
"""


def hook(route, part):
    response = route.fetch()
    src = response.text()
    if 'world-renderer.js' in response.url:
        src += '\n' + JOINTS
    elif part != 'full':
        # Match Glint. Keep the slot, all hand pivots and boot soles.
        expr, other = 'base.faces.concat(faces)', 'if (!item) return part;'
        assert src.count(expr) == 1 and src.count(other) == 1
        if part == 'body':
            src = src.replace(expr, 'item === prop ? base.faces : ' + expr)
        else:
            src = src.replace(other, 'if (item !== prop) return {...part,mesh:{...part.mesh,faces:[]}};')
            src = src.replace(expr, 'faces')
    route.fulfill(response=response, body=src)


def configure(key, row):
    site, n, team, stance, step, i = key.split('/')
    x, _, z = row['source']
    u, _, v = row['goal']
    return dict(camera=dict(id='observer', x=x, y=0, z=z, yaw=row['yaw'], crouching=stance[0]=='C'),
                targets=[dict(x=u, z=v, crouching=stance[1]=='C')], model='wayfinder', slot=19,
                targetTeam=team, base=0, amount=0, phase=0, heading=row['heading'])


def capture(browser, data, url, area, part):
    page = browser.new_page()
    page.route('**/world-renderer.js*', lambda r: hook(r, part))
    if part != 'full':
        page.route('**/loadout-model.js*', lambda r: hook(r, part))
    page.goto(url.rstrip('/') + '/health')
    page.evaluate(OPEN)
    page.evaluate('part=>window.brassPart=part', part)
    revision = page.evaluate(SETUP.replace('montreal', area), [])['revision']
    assert revision == data['maps'][area]
    page.evaluate(SOFTWARE.replace('montreal', area))
    page.evaluate((QA / 'brassline_edges.js').read_text(encoding='utf-8'))
    page.evaluate('()=>{window.glProbe=' + ACTOR.replace('[1,.5,0]', '[1]').replace('[false,true]', '[false]') + '}')
    result = {}
    for key, row in data['rows'].items():
        if (area == COIL) != key.startswith('counter/'):
            continue
        cfg = configure(key, row)
        image = page.evaluate("""async ([r,c])=>{
          const scope=brassline(r,c);
          const [gl]=(await glProbe(c)).samples, [sw]=await frostActor(c);
          return {...scope, visible:[gl.visible,sw.visible]};
        }""", [row, cfg])
        result[key] = image
    page.close()
    return result


def probes(url, work, data):
    with sync_playwright() as p, p.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        for area in [COIL, ROSE]:
            for part in ['full', 'body', 'gear']:
                rows = capture(browser, data, url, area, part)
                write(work / f'{area}-{part}.json', rows)
                print(area, part, len(rows), 'probes', flush=True)

# Additional 640x360 photographs use ArenaView itself and the normal local
# weapon, unlike the 480x270 independent masks. No source hooks in this page.
def gallery(browser, url, data, folder):
    from prismline_art import FRAME, LOAD
    folder.mkdir(parents=True, exist_ok=True)
    frames = {}
    for label, base, step, idx in [('clock','clock/0/amber',16,96), ('relay','relay/5/cyan',16,94),
                                   ('north','north/9/cyan',-16,21), ('gate','fired/3/cyan',16,98)]:
        frames[label+'-edge'] = f'{base}/SS/0/{idx}'
        frames[label+'-step'] = f'{base}/SS/{step}/{idx}'
    for end, team in [('north','amber'),('south','cyan')]:
        for stance in ['SS','CC']:
            frames[f'counter-{end}-{stance.lower()}'] = f'counter/2/{team}/{stance}/0/8'
    files = {}
    for area in [COIL, ROSE]:
        page = browser.new_page(viewport=dict(width=640,height=360))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision = page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'), area)
        assert revision == data['maps'][area]
        for label, key in frames.items():
            if key.startswith('counter/') != (area == COIL):
                continue
            r = data['rows'][key]
            c = configure(key, r)
            actor = dict(y=0, modelId='wayfinder', grounded=True, activeSlot=19,
                         activeSkinId='m4a4-base', walkAmount=0, walkPhase=0)
            source = dict(actor, **{k:v for k,v in c['camera'].items() if k not in ('y','id')},
                          id=r['shooter'],team='amber' if r['shooter']=='a1' else 'cyan')
            target = dict(actor, **c['targets'][0], yaw=r['heading'], team=c['targetTeam'], id=r['target'])
            q = dict(camera=source,actors=[target],active=True,timeMs=4500)
            for mode in ('webgl','canvas'):
                snapshot = page.evaluate(FRAME, dict(q=q,gpu=mode=='webgl'))
                image = Image.open(io.BytesIO(base64.b64decode(snapshot['pixels']))).convert('RGB')
                path = folder / f'{label}-{mode}.webp'
                image.save(path,lossless=True,method=1)
                assert image.size == (640, 360) and image.tobytes() == Image.open(path).convert('RGB').tobytes()
                files[path.name] = dict(key=key, rgb=len(snapshot['support']), high=len(snapshot['salient']),
                                        sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        page.close()
    return files


def shell(browser, data, url, package):
    def open_map(area):
        page = browser.new_page()
        page.route('**/world-renderer.js*', lambda r: hook(r, 'full'))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        assert page.evaluate(SETUP.replace('montreal', area), [])['revision'] == data['maps'][area]
        page.evaluate((QA / 'brassline_edges.js').read_text(encoding='utf-8'))
        return page

    page = open_map(COIL)
    top = page.evaluate('()=>brassTop()')
    page.close()
    page = open_map(ROSE)
    blocks = read(package / 'wwwroot/assets/maps/yerevan.json')['blocks']
    info = {}
    for name, row in fixtures().items():
        if not row['indices']:
            continue
        for stance in ['SS','CS','SC','CC']:
            key = f'{name}/{stance}/0/8'
            shot = data['rows'][key]
            block = blocks[shot['index']]
            info[name+'/'+stance] = page.evaluate('cfg=>brassEnvelope(cfg)',
                                                dict(cfg=configure(key,shot),block=block))
    page.close()
    return dict(top=top, aroundNativeJamb=info)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seal(work, package, output):
    from collections import Counter
    data = read(work / 'room.json')
    final = read(work / 'final/room.json')
    for field in ('sweeps','rows','offsets','radius'):
        assert data[field] == final[field], field
    baseline = read(ARCHIVE / 'claywing/checks/regression.json')['rosevault']['offCentre']
    coil = read(ARCHIVE / 'goldfold/checks/regression.json')['coil']['masks']['standingCounter']
    assert baseline['offsets'] == data['offsets']
    rows = data['rows']
    masks = {}
    for area in [COIL, ROSE]:
        blocks = read(package / 'wwwroot/assets/maps' / (area+'.json'))['blocks']
        for part in ['full','body','gear']:
            for k,v in read(work / f'{area}-{part}.json').items():
                q = rows[k]
                if q['index'] is not None:
                    q['wall'] = blocks[q['index']]
                masks.setdefault(k,{})[part] = v
    assert len(masks) == len(rows) == 332
    info = read(work / 'shell.json')
    photos = read(work / 'photos.json')
    for f,item in photos.items():
        assert item['key'] in rows and sha(output / 'photos' / f) == item['sha256']
        if '-step-' in f:
            assert item['rgb'] > 0
        if '-edge-' in f:
            assert item['rgb'] == 0
    summary = dict(before=dict(server=data['server'],maps=data['maps']), after=dict(server=final['server'],maps=final['maps']),
                   exactRoomParity=True, shotsPerBuild=sum(map(len,data['sweeps'].values())),
                   contactRows=len(rows), matchedPoses=len(masks), independentPartProbes=3*len(masks),
                   images=len(photos))
    assert summary['shotsPerBuild'] == 23544
    blockers = Counter()
    hitBody = Counter()
    stats = Counter()
    for legacy, expected in baseline['angles'].items():
        path, idx = legacy.rsplit('/',1)
        k = f'{path}/0/{idx}'
        q,m = rows[k],masks[k]['full']
        assert q['recipient'] == q['target'] and not q['stopped'] and expected == m['visible']
        def ahead(name):
            return m[name] is not None and m[name]['d'] < q['entry']
        blocked = ahead('shotMesh')
        stats['drawnBeforeEntry'] += blocked
        stats['cameraMeshBeforeEntry'] += ahead('cameraMesh')
        stats['axisMissesLateralSpan'] += m['min'] > 0 or m['max'] < 0
        stats['visibleWebGL'] += bool(m['visible'][0])
        stats['visibleCanvas'] += bool(m['visible'][1])
        if blocked:
            blockers[m['shotMesh']['material']] += 1
        if m['body'] is not None:
            assert blocked and m['shotMesh']['d'] < m['body']['d']
            hitBody[legacy.split('/')[0]] += 1
        stats['touchesTargetMesh'] += m['body'] is not None
        stats['crosshairTouchesTargetMesh'] += m['crosshair'] is not None
        stats['noTrimNoActorIntersection'] += not blocked and not m['body']
    assert (stats['drawnBeforeEntry'],stats['touchesTargetMesh'],stats['visibleWebGL'],stats['visibleCanvas']) == (80,10,0,1)
    directions = {}
    for k,v in baseline['blindDirections'].items():
        i = v['accepted'][len(v['accepted'])//2]
        for stance in ['SS','SC','CS','CC']:
            seq = data['sweeps'][f'{k}/{stance}/0']
            assert [j for j,c in enumerate(seq) if c=='*'] == v['accepted']
        centre = rows[k+'/SS/0/8']
        sweep = {}
        for step in [-16,-10,-5,0,5,10,16]:
            key = f'{k}/SS/{step}/{i}'
            q = rows[key]
            assert q['walking'] == (step != 0)
            sweep[str(step)] = [q['recipient'], *masks[key]['full']['visible']]
        assert any(all(sweep[s]) for s in ['-16','16'])
        directions[k] = dict(block=centre['wall']['id'], accepted=len(v['accepted']),
                             sweepIndex=i, signedTicks=sweep,
                             clearsNative=info['aroundNativeJamb'][k+'/SS'])
    def walk_set(site, centre):
        selected = {k:v for k,v in rows.items() if v['step'] and
                    k.startswith('counter/') == (site == COIL) and k.endswith('/8') == centre}
        seen = {k for k in selected if all(masks[k]['full']['visible'])}
        hits = {k for k,q in selected.items() if q['target']==q['recipient']}
        return dict(total=len(selected), hits=len(hits), visibleBoth=len(seen),
                    hitsInvisibleBoth=sorted(k for k in hits if not any(masks[k]['full']['visible'])))

    steps = dict(centre=walk_set(ROSE,True), offset=walk_set(ROSE,False))
    assert steps['centre']['total'] == steps['offset']['total'] == 60
    assert (steps['centre']['hits'], steps['offset']['hits'], len(steps['offset']['hitsInvisibleBoth'])) == (19,32,3)
    assert steps['centre']['visibleBoth'] == steps['offset']['visibleBoth'] == 29
    assert len(photos)==24
    summary['rose'] = dict(legacy=len(baseline['angles']), steps=steps, **stats,
                           firstMaterials=dict(blockers), hiddenTorso=dict(hitBody), directions=directions)
    counter = {}
    for team in ['amber','cyan']:
        for stance in ['SS','CS','SC','CC']:
            k = f'counter/2/{team}/{stance}/0/8'
            q = rows[k]
            m = masks[k]['full']
            assert q['recipient'] is None and q['index']==90 and q['wall']['id']=='lantern-court-counter'
            if stance=='SS':
                assert m['visible']==coil[f'counter/2/{team}/S']
            x,y,z=m['tip']
            counter[team+'/'+stance] = dict(shooter=q['shooter'], wallMetres=q['first']['distance'],
                eye=m['eye'],tip=m['tip'],tipAboveTopMm=round(1000*(y-info['top']['y']),3),
                toNearEdgeMm=round(1000*((z+6.49) if team=='amber' else (-7.51-z)),3),
                eyeToTip=m['tipPath'],**{p:v['visible'] for p,v in masks[k].items()})
    counterSeq = [seq for name,seq in data['sweeps'].items() if name.startswith('counter/')]
    assert all(set(seq)=={'.'} for seq in counterSeq)
    coilSteps=walk_set(COIL,True)
    assert coilSteps['visibleBoth'] == coilSteps['total'] == 12 and not coilSteps['hits']
    summary['coil'] = dict(denied=sum(map(len,counterSeq)), steps=coilSteps, slab=info['top'], rows=counter)
    summary['photos'] = photos
    # Keep enough precision for the 0.44999 m tangent cases.
    archive = output/'traces.json.gz'
    payload = dict(data, visual=masks, fixtures=fixtures(), **info)
    archive.write_bytes(gzip.compress(json.dumps(payload,separators=(',',':')).encode(),mtime=0))
    summary['traceSha256'] = sha(archive)
    write(output / 'receipt.json', summary)
    print('Verified',summary['shotsPerBuild'],'room shots per build,',len(rows),'pose and ray controls,',len(photos),'photographs')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before',type=Path)
    parser.add_argument('url',help='Local URL serving the before publication')
    parser.add_argument('after',type=Path)
    parser.add_argument('--work',type=Path,default=Path('.local-check/brassline-edges'))
    parser.add_argument('--out',type=Path,default=Path('.local-check/brassline-edges/verified'))
    args = parser.parse_args()
    work=args.work.resolve()
    data=native(args.before.resolve(),work)
    native(args.after.resolve(),work/'final')
    probes(args.url,work,data)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        write(work/'shell.json',shell(browser,data,args.url,args.before))
        write(work/'photos.json',gallery(browser,args.url,data,args.out/'photos'))
    seal(work,args.before,args.out)


if __name__=='__main__':
    main()
