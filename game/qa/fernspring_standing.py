"""Cinder standing silhouette. All exclusions take place inside the diagnostic browser."""
import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from moonwake_time import MODES, SOURCE, c5, digest, pose_set, replay
from lantern_readability import LIBRARY, PROBE, scene
from skiff_readability import sample


# A second module instance exports the unmodified renderer's joint transforms.
# Use only referenced vertices. The weapon shares a mesh with the hand.
EXTRACT = """async queries=>{
  const {rigFor,poseMatrices,transformPoint}=await import('/world-renderer.js?standing-parts');
  const result={};
  for(const [key,q] of Object.entries(queries)){
    const actor=q.actors.find(a=>a.id===q.target),rig=rigFor(actor);
    const matrices=poseMatrices(actor,q.timeMs,rig,view.floorAt.heightAt);
    const parts={};
    rig.joints.forEach(({id,vertices,faces},i)=>{
      for(const {indices,material} of faces){
        const name=material.startsWith('equipment-'+id+'-')?'gear':id+'/'+material;
        const part=parts[name]??={};
        for(const j of indices)part[j]??=transformPoint(matrices[i],vertices[j]);
      }
    });
    result[key]={eye:boardingEyeHeight(q.camera),parts:Object.fromEntries(
      Object.entries(parts).map(([id,v])=>[id,Object.values(v)]))};
  }
  return result;
}"""


def extract(route):
    response = route.fetch()
    source = response.text() + '\nexport {rigFor,poseMatrices,transformPoint};\n'
    token = 'return {indices,normal,color,emitterLight,grainMaterial};'
    assert source.count(token)==1
    source = source.replace(token, token.replace('indices,', 'indices,material,'))
    route.fulfill(response=response, body=source)


def measure(url, queries, revision):
    photos = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page, rev = scene(browser, url, LIBRARY)
        assert rev == revision
        page.evaluate(PROBE)
        page.route('**/world-renderer.js?standing-parts', extract)
        parts = page.evaluate(EXTRACT, queries)
        rows = sample(page, queries, queries, photos)
        shelf = page.evaluate("""()=>{
          const s=view.scene,t=s.instances.filter(i=>i.position[0]===4&&Math.abs(i.position[2]+19.0725)<1e-6);
          if(t.length!==1)throw Error('Missing shelf');
          view.depot.setScene({...s,instances:s.instances.filter(i=>i!==t[0])},'cinder-library');
          return [t[0],s.meshes.find(m=>m.id===t[0].mesh)];
        }""")
        assert shelf[0]['mesh']=='frontline-screen-1'
        probes = {k+'/lift':v for k,v in queries.items()}
        removed = sample(page, probes, probes, photos)
        page.evaluate("()=>view.depot.setScene(view.scene,'cinder-library')")
        assert sample(page, queries, [], {}) == rows
        return dict(chrome=browser.version, rows=rows, lifted=removed, shelf=shelf, parts=parts), photos


def poses(data, ref):
    q, _ = pose_set(data, ref)
    names = [f'{stance}/{tick}/0/0' for stance in ('SS','CS') for tick in (11,12)]
    return {k:q[k] for k in names}


def actual_post(shelf):
    inst, mesh = shelf
    assert inst['position'] == [4, 0, -19.0725] and inst['rotationY'] == 0
    vs = [tuple(round(x + a*b, 7) for x, a, b in zip(inst['position'], pt, inst['scale']))
          for pt in mesh['vertices']]
    post = {(2.1, y, -18.645625) for y in (.239575, 1.743625)}
    assert any(f['material']=='flSteel' and post.issubset(vs[i] for i in f['indices'])
               for f in mesh['faces'])
    return sorted(post)


def analyze(q, captured, post, edges):
    cam, target = q['camera'], c5(q)
    x, z, yaw = cam['x'], cam['z'], cam['yaw']
    eye = captured['eye']
    corner, front = 2.1, -18.625
    dx, dz = x-corner, z-front
    tx, tz = target['x'], target['z']
    theta = math.atan2(x-tx,z-tz)
    extent = math.asin(.45/math.hypot(x-tx,z-tz))
    lateral = abs((tx-x)*math.cos(yaw)-(tz-z)*math.sin(yaw))
    assert round(lateral,3)==.324

    # Width in destination pixels, before raster samples and downsampling.
    def screen(a,c):
        right = (a-x)*math.cos(yaw)-(c-z)*math.sin(yaw)
        depth = (a-x)*math.sin(yaw)+(c-z)*math.cos(yaw)
        return 255*right/depth

    # Positive on the open side. Keep the plane distance distinct from the
    # perpendicular to a line through the corner and the shooter.
    def clearance(a,c):
        return 1000*(dz*(x-a)/(z-c)-dx)

    centre = clearance(tx,tz)
    shot = 1000*(dz*math.tan(yaw)-dx)
    assert round(centre,4)==edges['nativeCentreMm'] and round(shot,4)==edges['shelfMm']
    gap = (dz*(x-tx)-dx*(z-tz))/math.hypot(dx,dz)
    parts = {}
    for name, vertices in captured['parts'].items():
        a,b,c = max(vertices,key=lambda pos:clearance(pos[0],pos[2]))
        height = eye + (b-eye)*(z-post[0][2])/(z-c)
        if name in ('torso/hem','torso/coat','upperArmL/coat','gear'):
            assert post[0][1]<height<post[1][1]
        parts[name] = dict(extreme=[round(v,7) for v in (a,b,c)],
                           postYM=round(height,6),cornerMm=round(clearance(a,c),4),
                           cornerPx=round(screen(a,c)-screen(corner,front),5),
                           postPx=round(screen(a,c)-screen(corner,post[0][2]),5))
    return dict(eye=eye, centreMm=round(centre,4), pulseMm=round(shot,4),
                lineDistanceMm=round(1000*lateral,4), radiusSlackMm=round(450-1000*lateral,4),
                cylinderTangentMm=round(1000*(dz*math.tan(theta+extent)-dx),4),
                centreNormalMm=round(gap*1000,4), radiusBeyondNormalMm=round(450+gap*1000,4),
                parts=parts)


def contact_sheet(output, photos):
    # Unaltered destination samples at left, categorical depth masks at right.
    cells = Image.new('RGB',(976,562),'#0d1520')
    pen = ImageDraw.Draw(cells)
    title = ImageFont.load_default(size=17)
    small = ImageFont.load_default(size=13)
    white, muted, body, prop = '#f2f3ec', '#aec0d6', '#6bf2dc', '#ffc96a'
    pen.text((15,10),'Cinder Library   /   Standing C5 at shelf 19',white,font=title)
    pen.text((564,12),'Body support',body,font=small)
    pen.text((684,12),'Held item alone',prop,font=small)
    pen.text((811,12),'No support',muted,font=small)
    for i in range(4):
        label = 'Tick '+str(11+i//2)+('   /   lifted' if i%2 else '   /   in place')
        pen.text((108+215*i,44),label,white,font=small)
    for row,(stance,mode) in enumerate((s,m) for s in ('SS','CS') for m in MODES):
        top = 70+122*row
        pen.text((15,top+14),'Stand' if stance=='SS' else 'Crouch',white,font=small)
        pen.text((15,top+34),'Smooth '+mode,muted,font=small)
        for col,(tick,lift) in enumerate((t,e) for t in (11,12) for e in ('','/lift')):
            image, rec = photos[f'{stance}/{tick}/0/0{lift}',mode]
            mask = Image.new('RGB',(20,18),'#202e40')
            marks = ImageDraw.Draw(mask)
            for index,alpha,support,*_ in rec['pixels']:
                u,v = index%360-170, index//360-93
                assert 0<=u<20 and 0<=v<18 and alpha
                marks.point((u,v),body if support else prop)
            assert sum(px[2]>0 for px in rec['pixels'])==rec['b']
            left = 108+215*col
            for i,raw in enumerate((image.crop((170,93,190,111)), mask)):
                cells.paste(raw.resize((100,90),Image.Resampling.NEAREST),(left+i*103,top))
            pen.text((left,top+92),f"{rec['bodyRGB']} body RGB",muted,font=small)
            pen.text((left+103,top+92),f"{rec['b']} + {rec['n']-rec['b']} mask",muted,font=small)
    cells.save(output/'cinder.png')


def report(r, photos, data, ref, queries, output):
    output.mkdir(parents=True,exist_ok=True)
    post = actual_post(r['shelf'])
    source = (SOURCE.parent/'moonwake/cinder/time.json').read_bytes()
    history = json.loads(source)
    assert history['revision']==data['revision'] and history['feedSha256']==ref['feedSha256']
    for k in queries:
        for mode in MODES:
            old = history['rows'][mode][k]
            assert r['rows'][mode][k]==old
            assert old['b']==old['bodyRGB']==(0 if '/11/' in k else (3 if mode=='off' else 12))
            assert r['lifted'][mode][k+'/lift']['bodyRGB']>0
    metrics = {k:analyze(q,r['parts'][k],post,ref['edges']['14/'+str((int(k[3:5])-11)*50)])
               for k,q in queries.items()}
    for k,m in metrics.items():
        p = m['parts']
        assert m['radiusSlackMm']>0 and m['centreMm']<0<m['pulseMm']<m['cylinderTangentMm']
        if '/11/' in k:
            assert {name for name,v in p.items() if v['cornerMm']>0}=={
                'torso/mantle','torso/hem','torso/hood','gear'}
            assert p['torso/coat']['postPx']<0<p['upperArmL/coat']['postPx']<.1
            assert 0<p['torso/hem']['cornerPx']<.1 and 0<p['torso/hem']['postPx']<.2
        else:
            assert p['upperArmL/coat']['cornerMm']>0
        print(k, 'body pixels off/on', [r['rows'][mode][k]['bodyRGB'] for mode in MODES],
              'shelf lifted', [r['lifted'][mode][k+'/lift']['bodyRGB'] for mode in MODES])
    summary = dict(revision=data['revision'], feedSha256=ref['feedSha256'], moonwakeSha256=digest(source),
                   accepted=ref['accepted'], totals=ref['totals'], chrome=r['chrome'], restoration=True,
                   instance=r['shelf'][0], steel=post, corner=[2.1,-18.625], radiusMm=450,
                   keys='A7 C5 stances / tick / position lag / phase lag', focalPx=255,
                   geometry=metrics, ordinary=r['rows'], withoutShelf=r['lifted'])
    contact_sheet(output, photos)
    (output/'standing.json').write_text(json.dumps(summary, separators=(',',':'))+'\n',encoding='utf8')


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('url')
    cli.add_argument('output',type=Path)
    args = cli.parse_args()
    data, ref, _ = replay(args.output, None)
    selected = poses(data,ref)
    captured, photos = measure(args.url, selected, data['revision'])
    report(captured, photos, data, ref, selected, args.output)
