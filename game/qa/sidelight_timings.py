"""Time matching inspection views across published ARDA maps."""
import argparse
import math
import statistics
from pathlib import Path

from playwright.sync_api import sync_playwright

from equipment_comparison import OPEN, LOAD, write
from sidelight_check import CAMERAS, WAYBILL_GEOMETRY


RENDER = """({pose, zoom, first, count, readback}) => {
  const renderer=view.depot, gl=renderer.gl;
  view.environmentDetail=1;
  view.exploreMagnified=zoom===2;
  const frame={...pose, id:'sidelight-camera', crouching:zoom===2,...(zoom===2?pose.closeup:null)};
  // Close-ups can submit faster than the clock resolution. Synchronise
  // both builds to a single pixel when readback is enabled.
  const pixel=readback?new Uint8Array(4):null;
  const samples=[];
  for(let i=first;i<first+count;i++){
    const yaw=pose.yaw+.03*Math.sin(i*.26);
    renderer.lastView=null;
    renderer.stillReady=false;
    const start=performance.now();
    view.render(frame,[],yaw,4500+i*1000/60,false);
    gl.finish();
    if(pixel)gl.readPixels(400,225,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
    samples.push(performance.now()-start);
  }
  if(gl.getError()!==gl.NO_ERROR || view.canvas.width!==800 || view.canvas.height!==450)
    throw Error('Invalid station render');
  return samples;
}"""


def measure(before_url, after_url, target, switchyard=False, lastpost=False, foldline=False, twinfare=False, hemside=False, postbell=False, kilnthread=False, eastwind=False, flaskline=False, lampline=False, broadsheet=False, fourfold=False, splice=False, watermark=False, watchglass=False, quill=False, downbeat=False, goldleaf=False, handline=False, parallax=False, rime=False, slipmark=False, register=False, tideprint=False, wildleaf=False, vellum=False, brinefold=False, waypost=False, dewmark=False, petal=False, spokeline=False, archlight=False, tidemark=False, rebate=False, fender=False, wickglass=False, rivetline=False):
    if fender:
        world, weather = 'cape-town', 'rain'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['south',11.3,-5.4,11.5,-.5],['west',8.1,-.5,11.5,-.5],
              ['corner',9.18,-3.38,10.8,-2.05],['east',15.1,-.5,11.5,-.5],
              ['cyan',14.001160,-6.385407,8.799482,.696097],
              ['amber',8.799482,.696097,14.001160,-6.385407]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif rebate:
        world, weather = 'cape-town', 'rain'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['street',12,3,7.25,3],['hall',3.5,3,7.25,3],
              ['south',9.25,-1.3,7.25,.4],['north',9.25,7.9,7.25,6.03],
              ['amber',7.330404407,10.392538594,7.211733402,-18.557755784],
              ['cyan',7.211733402,-18.557755784,7.330404407,10.392538594]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif tidemark:
        world, weather = 'cape-town', 'rain'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['market',14.03,-4.15,7.25,-4.15],['boat',21,-11.91,21,2.5],
              ['north',19.75,1.59,19.75,-4.75],['south',19.75,-12.79,19.75,-4.75],
              ['crane',31,-23,45.667,-42.48],['basin',34.63,-28.1,60,-28.1]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif archlight:
        world, weather = 'montreal', 'snow'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['court',19,3,14,3],['hall',10,3,14,3],
              ['south-post',15.75,-.6,14.244,1],['north-post',15.75,6.4,14.244,5],
              ['amber',14.394003,8.520899,14.127129,-19.592042],
              ['cyan',14.127129,-19.592042,14.394003,8.520899]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif spokeline:
        world, weather = 'montreal', 'snow'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['press',25.47,-6.86,14.24,-3.07],['mural',21.96,6.54,21.5,-9],
                                     ['signs',11.65,-14.23,11.65,-7],['west',8.1,-15,18,-15],
                                     ['arrows',10.65,-12.31,10.65,-7],['north',5.73,10.5,5.73,7.25]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif petal:
        world, weather = 'cloudbell-conservatory', 'pollen'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['trace',10.98,13.25,10.98,9],['wheel',-3.66,13.25,-3.66,9],
                                     ['dials',3.66,13.25,3.66,9],['portal',19.8,3,12,3],
                                     ['west',-16.25,7.827,-12,7.827],['butterfly',-10.98,13.25,-10.98,9]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif dewmark:
        world, weather = 'rain-gardens', 'rain'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['count',-11,16.18,-11,8.25],['bird',-5.5,19.4,-5.5,8.25],
                                     ['meter',-12,14.856,-12,11],['crest',-21.72,4.95,-14.25,4.95],
                                     ['marks',-17.375,5.41,-17.375,9],['cloth',-9.94,-3.7,-.25,-3.7]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif rivetline:
        world, weather = 'opal-viaduct', 'dust'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['crew',8,-12.99,8,-10.875],['lens',8,-8.01,8,-10.125],
              ['van',-8.99,-15.39,-8.99,-13.6],['gate',-2.22,-17.77,-2.22,-15.59],
              ['locker',-1.88,18.42,-1.88,16.215],['outer',1.48,26.05,.2,27.34],
              ['pair',2.37,-4.22,1.15,-5.6]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif waypost:
        world, weather = 'opal-viaduct', 'dust'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['gate',4.37,-19.84,4.37,-14.2],['eye',0,20.5,0,14.2],
                                     ['ticket',.65,0,5.8,0],['outer',-.125,31.86,-.125,27.75],
                                     ['pair',.9,-10.08,.9,-6],['path',-.65,5.5,-5.8,5.5]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif brinefold:
        world, weather = 'salt-archive', 'dust'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['wall',18.91,0,12.3,0],['eye',21.2,-7.5,24.6,-7.5],
                                     ['fox',35.73,-6.15,32.287,-6.15],['case',30.4,-11.41,30.4,-6.15],
                                     ['band',30.447,1,35.625,1],['cold',32.34,7.5,28.434,7.5]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif vellum:
        world, weather = 'cinder-library', 'ash'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['shelf',4,-26.4,4,-19],['moth',6.9,-25.36,6.9,-21.4],
                                     ['key',2.63,-20.9,6.325,-20.9],['trap',11.15,-20.9,7.475,-20.9],
                                     ['reader',14.22,-10.5,10.5,-10.5],['bird',17.12,-5.86,8.2,-5.86]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif wildleaf:
        world, weather = 'reedline-conservatory', 'pollen'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['notice',-6.5,23.45,-6.5,15.2],['pipe',-9.925,18.7,-9.925,15.4],
                                     ['moth',-15.7,8.2,-10.2,8.2],['pollen',-27.85,-.9,-27.85,5.3],
                                     ['bells',-36.5,11.48,-31.9,11.48],['vault',-29.72,20.55,-29.72,13]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif tideprint:
        world, weather = 'saffron-tideworks', 'dust'
        cameras = """const poses={};
          for(const [key,x,z,u,v] of [['south',6,-20.62,6,-16.5],['north',6,-12.45,6,-16.5],
                                     ['trap',7.541,-19.5,7.541,-17.0075],['cases',22.3,-14.75,18.125,-14.75],
                                     ['rampSouth',20.2,-21.85,18.125,-18.2],['rampNorth',21.20,-8.45,18.125,-11.1]])
            poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
        geometry = "const shapes={};"
    elif register:
        world, weather = 'melbourne', 'rain'
        cameras = """const poses={};
          for(const [key,x,z] of [['south',-.25,8.25],['north',-.25,16.25],['end',3.80,12.25],
                                 ['northeast',1.89,14.63],['southeast',2.35,9.90],['latch',3.27,12.48]])
            poses[key]={x,y:0,z,yaw:Math.atan2(-.25-x,12.25-z)};"""
        geometry = "const shapes={};"
    elif slipmark:
        world, weather = 'kiln-arcade', 'ash'
        cameras = """const poses={};
          for(const [name,z] of [['entry',-12],['inside',0],['exit',12]])
            for(const side of [-1,1])poses[name+side]={x:0,y:0,z:z+side*6,yaw:side<0?0:Math.PI};"""
        geometry = "const shapes={};"
    elif rime:
        from rime_catkin_check import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'stockholm', 'snow'
    elif parallax:
        from parallax_sweep_check import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'observatory', 'snow'
    elif wickglass:
        world, weather = 'lisbon', 'rain'
        cameras = """const poses={
           corner:{x:11.55,z:-25.1,y:.62,yaw:-Math.PI/4},
           arrows:{x:6.55,z:-22.65,y:-1.11,yaw:0},
           seal:{x:9.10,z:-20.1,y:-1.11,yaw:-Math.PI/2},
           lamp:{x:6.55,z:-22.65,y:2.14,yaw:0},
           tiles:{x:10.95,z:-6.55,y:1.72,yaw:-Math.PI/2}
        };
        for(const pose of Object.values(poses)){
           pose.closeup={crouching:false,y:pose.y};
           pose.y=0;
        }"""
        geometry = "const shapes={};"
    elif handline:
        from handline_gallery import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'lisbon', 'rain'
    elif goldleaf:
        from goldleaf_gallery import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'seoul', 'ash'
    elif downbeat:
        from downbeat_gallery import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'rio-de-janeiro', 'pollen'
    elif quill:
        from quill_gallery import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'marrakesh', 'dust'
    elif watchglass:
        from watchglass_gallery import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'harbor', 'rain'
    elif watermark:
        from watermark_views import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'salt-archive', 'dust'
    elif splice:
        from splice_views import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'opal-viaduct', 'dust'
    elif fourfold:
        from fourfold_views import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'yerevan', 'dust'
    elif broadsheet:
        from broadsheet_views import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'melbourne', 'rain'
    elif lampline:
        from lampline_views import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'kestrel-cableway', 'snow'
    elif flaskline:
        from flaskline_views import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'tideglass-works', 'rain'
    elif eastwind:
        from eastwind_views import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'gyumri', 'snow'
    elif kilnthread:
        from kilnthread_check import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'gyumri', 'snow'
    elif hemside:
        from hemside_check import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'tokyo', 'rain'
    elif twinfare:
        from twinfare_check import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'depot', 'ash'
    elif switchyard:
        from flagman_check import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'depot', 'ash'
    elif foldline:
        from foldline_check import CAMERAS as cameras, GEOMETRY as geometry
        world, weather = 'tokyo', 'rain'
    else:
        cameras, geometry = CAMERAS, WAYBILL_GEOMETRY
        world, weather = 'yerevan', 'dust'
        if lastpost:
            from lastpost_check import CAMERAS as cameras
        if postbell:
            from postbell_check import CAMERAS as cameras
    readback = rivetline or wickglass or fender or rebate or tidemark or archlight or spokeline or petal or dewmark or waypost or brinefold or vellum or wildleaf or tideprint or register or slipmark or rime or parallax or handline or goldleaf or downbeat or quill or watchglass or watermark or splice or fourfold or broadsheet or lampline or flaskline or eastwind or kilnthread or postbell or hemside or twinfare or switchyard or lastpost or foldline
    setup = LOAD.replace('/* CAMERAS */', cameras).replace('/* GEOMETRY */', geometry)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        pages = [browser.new_page() for _ in range(2)]
        info = []
        for page, url in zip(pages, (before_url, after_url)):
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            info.append(page.evaluate(setup, dict(world=world, weather=weather)))
        assert info[0]['revision'] != info[1]['revision']
        assert info[0]['cover'] == info[1]['cover']
        results = []
        for name, pose in info[0]['poses'].items():
            assert all(pose[k] == info[1]['poses'][name][k] for k in ('x', 'y', 'z', 'yaw'))
            for zoom in (1, 2):
                for page in pages:
                    page.evaluate(RENDER, dict(pose=pose, zoom=zoom, first=-4, count=4, readback=readback))
                # Each edition leads two blocks. Both see identical timestamps.
                values = [[], []]
                for i in range(4):
                    for edition in ((0, 1) if i % 2 == 0 else (1, 0)):
                        samples = pages[edition].evaluate(
                            RENDER, dict(pose=pose, zoom=zoom, first=i*6, count=6, readback=readback))
                        values[edition].extend(samples)
                results.append(dict(stop=name, zoom=zoom, beforeMs=values[0], afterMs=values[1]))
        stats = {}
        for edition in ('beforeMs', 'afterMs'):
            values = sorted(t for row in results for t in row[edition])
            assert len(values) == 48 * len(info[0]["poses"]) and min(values) > 0
            stats[edition] = dict(samples=len(values), median=round(statistics.median(values), 3),
                                  p95=round(values[math.ceil(.95 * len(values)) - 1], 3))
        sync = 'WebGL finish and one-pixel readback' if readback else 'WebGL finish'
        write(target, dict(browser=browser.version, before=info[0]['revision'], after=info[1]['revision'],
                           method='800 × 450 High, empty inspection view. Four warmup frames per pose. '
                                  'Four six-frame blocks with alternating lead, slight yaw movement, '
                                  f'no still-frame reuse. CPU wall time through {sync} in ms. '
                                  'Shared desktop timing includes scheduling delays.',
                           stats=stats, blocks=results))
        print(stats)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before_url')
    parser.add_argument('after_url')
    parser.add_argument('report', type=Path)
    views = parser.add_mutually_exclusive_group()
    views.add_argument('--switchyard', action='store_true')
    views.add_argument('--parallax', action='store_true')
    views.add_argument('--dewmark', action='store_true')
    views.add_argument('--petal', action='store_true')
    views.add_argument('--tidemark', action='store_true')
    views.add_argument('--rebate', action='store_true')
    views.add_argument('--wickglass', action='store_true')
    views.add_argument('--fender', action='store_true')
    views.add_argument('--archlight', action='store_true')
    views.add_argument('--spokeline', action='store_true')
    views.add_argument('--rivetline', action='store_true')
    views.add_argument('--waypost', action='store_true')
    views.add_argument('--brinefold', action='store_true')
    views.add_argument('--vellum', action='store_true')
    views.add_argument('--wildleaf', action='store_true')
    views.add_argument('--tideprint', action='store_true')
    views.add_argument('--register', action='store_true')
    views.add_argument('--slipmark', action='store_true')
    views.add_argument('--rime', action='store_true')
    views.add_argument('--handline', action='store_true')
    views.add_argument('--goldleaf', action='store_true')
    views.add_argument('--downbeat', action='store_true')
    views.add_argument('--quill', action='store_true')
    views.add_argument('--watchglass', action='store_true')
    views.add_argument('--watermark', action='store_true')
    views.add_argument('--splice', action='store_true')
    views.add_argument('--fourfold', action='store_true')
    views.add_argument('--broadsheet', action='store_true')
    views.add_argument('--lampline', action='store_true')
    views.add_argument('--flaskline', action='store_true')
    views.add_argument('--eastwind', action='store_true')
    views.add_argument('--kilnthread', action='store_true')
    views.add_argument('--postbell', action='store_true')
    views.add_argument('--lastpost', action='store_true')
    views.add_argument('--foldline', action='store_true')
    views.add_argument('--twinfare', action='store_true')
    views.add_argument('--hemside', action='store_true')
    args = parser.parse_args()
    measure(args.before_url, args.after_url, args.report, args.switchyard, args.lastpost, args.foldline, args.twinfare, args.hemside, args.postbell, args.kilnthread, args.eastwind, args.flaskline, args.lampline, args.broadsheet, args.fourfold, args.splice, args.watermark, args.watchglass, args.quill, args.downbeat, args.goldleaf, args.handline, args.parallax, args.rime, args.slipmark, args.register, args.tideprint, args.wildleaf, args.vellum, args.brinefold, args.waypost, args.dewmark, args.petal, args.spokeline, args.archlight, args.tidemark, args.rebate, args.fender, args.wickglass, args.rivetline)
