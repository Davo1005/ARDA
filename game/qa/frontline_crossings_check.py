"""Verify the three front-line visits, walk the decks and compare native player frames."""
import argparse
import base64
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from frontline_render_check import FRAME, OPEN, PAIR, write


TRAVERSE = """async key=>{
  const {frontlineStops}=await import('/frontline-tour.js');
  const {SoloCamera,walkSurfaceHeight}=await import('/solo-camera.js');
  const a=await (await fetch('/api/arena?world='+key)).json();
  await view.setArena(a);
  const stops=frontlineStops(key,view.scene);
  if(stops.length!==3)throw Error('Missing front-line visits '+key);
  const clear=(x,z)=>Math.max(Math.abs(x),Math.abs(z))<=a.halfSize-.45 &&
    !a.blocks.some(b=>Math.abs(x-b.x)<b.w*.5+.45&&Math.abs(z-b.z)<b.d*.5+.45);
  for(const p of stops)if(!clear(p.x,p.z))throw Error('Arrival obstructed '+key+' '+p.name);
  const [ramp,deck,exit]=view.scene.frontline.walkSurfaces;
  const axis=deck.axis,start=stops[1];
  const ahead=Math.sign(deck[axis]-start[axis]);
  const end=ahead>0?exit:ramp;
  const limit=end[axis]+ahead*end[axis==='x'?'width':'depth']/2;
  const trips=[];
  const skirt=view.scene.meshes.find(m=>m.id==='frontline-crossing');
  const bottom=Math.min(...skirt.vertices.map(p=>p[1]));
  let lowestSurface=0;
  for(const [mode,code] of [['walk',''],['run','ShiftLeft'],['crouch','KeyC']]){
    const cam=new SoloCamera(a,start);
    cam.setKey('KeyW',true);
    if(code)cam.setKey(code,true);
    let peak=0,flat=0,p,frames=0;
    for(;frames<600;frames++){
      p=cam.step(1/60);
      if(!clear(p.x,p.z))throw Error('Lane collision '+key);
      const support=walkSurfaceHeight(a.walkSurfaces,p.x,p.z);
      const visual=view.floorAt.heightAt(p.x,p.z);
      lowestSurface=Math.min(lowestSurface,visual);
      if(Math.abs(p.y-(support??0))>1e-6 || (support!=null && Math.abs(p.y-visual)>1e-6))
        throw Error('Wrong ramp elevation '+key+' '+p.y+' '+support+' '+visual);
      if(visual<bottom)throw Error('Exposed underside '+key);
      peak=Math.max(peak,p.y);
      if(Math.abs(p.y-deck.startY)<1e-5)flat++;
      if((p[axis]-limit)*ahead>.04)break;
    }
    if(frames>=600||!flat||p.y>.004||Math.abs(peak-deck.startY)>.001)
       throw Error('Deck path '+key+' '+mode+' '+JSON.stringify({p,limit,peak}));
    trips.push({mode,frames:frames+1,levelFrames:flat,peakM:peak});
  }
  if(!(trips[1].frames<trips[0].frames&&trips[0].frames<trips[2].frames))throw Error('Stance speeds '+key);
  return {key,name:view.scene.atmosphere.name,stops,trips,axis,lowestSurface,bottom};
}"""


def capture(browser, current, prior, out, only):
    def viewer(url):
        page = browser.new_page()
        page.goto(url+'/health')
        page.evaluate(OPEN)
        return page
    page, old = viewer(current), viewer(prior)
    keys = page.evaluate("async()=>Object.keys((await import('/assets/sector-profiles.js')).approaches)")
    assert len(keys) == 24
    records = []
    for serial, key in enumerate(keys, 1):
        if only and key not in only:
            continue
        row = page.evaluate(TRAVERSE, key)
        pose = dict(y=0, **{k:row['stops'][1][k] for k in ('x','z','yaw')})
        args = dict(world=key, pose=pose, software=False, updated=True)
        latest = page.evaluate(FRAME, args)
        original = old.evaluate(FRAME, args)
        assert latest['revision'] != original['revision']
        pair = page.evaluate(PAIR, [original['jpeg'], latest['jpeg'], row['name']])
        image = f'crossing-{serial:02}.jpg'
        (out / image).write_bytes(base64.b64decode(pair))
        row.update(comparison=image, priorRevision=original['revision'], revision=latest['revision'])
        records.append(row)
        print('CROSS', row['name'], [r['frames'] for r in row['trips']], flush=True)
    old.close()
    page.close()
    write(out / 'crossings.json', dict(tool='game/qa/frontline_crossings_check.py',
          method='Native 800 × 450 frames from the same pose on both builds. SoloCamera held forward at 60 Hz from the approach to the far foot, in three stances.',
          sectors=records))


def inspect(browser, current, out, width):
    touch = width < 600
    page = browser.new_page(viewport={'width':width,'height':568 if touch else 780},
                            is_mobile=touch, has_touch=touch, accept_downloads=True)
    errors = []
    page.on('pageerror', lambda err: errors.append(str(err)))
    data = json.loads((out / 'crossings.json').read_bytes())
    def click(selector):
        button = page.locator(selector)
        if touch:
            button.tap()
        else:
            button.focus()
            page.keyboard.press('Enter')
    page.goto(current+'/?world=depot', wait_until='domcontentloaded')
    click('#arda-intro-skip')
    page.evaluate("""async()=>{
      const {ArenaView}=await import('/arena.js');
      const original=ArenaView.prototype.render;
      ArenaView.prototype.render=function(p,...args){
        const result=original.call(this,p,...args);
        if(this.canvas.id==='inspect-view')window.visit={world:this.world,x:p.x,z:p.z,y:p.y,yaw:p.yaw};
        return result;
      };
    }""")
    route = '#inspect-frontline'
    verified = []
    for row in data['sectors']:
        key = row['key']
        page.locator('#world').select_option(key)
        click('#inspect-lobby')
        page.wait_for_function("key=>window.visit?.world===key && !document.querySelector('#inspect-postcard').disabled", arg=key)
        click('#inspect-magnify')
        initial = page.evaluate('visit')
        for index, step in enumerate(row['stops']):
            expect(page.locator(route)).to_have_text(step['action'])
            click(route)
            expect(page.locator('#inspect-title')).to_have_text('Explore '+row['name'])
            expect(page.locator('#inspect-arrival-text')).to_have_text(step['arrivalClue'])
            expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed','false')
            pose = page.evaluate('visit')
            assert abs(pose['x']-step['x']) < 1e-5 and abs(pose['z']-step['z']) < 1e-5, (key,step,pose)
            if index==1 and key in ('harbor','stockholm','yerevan'):
                label=row['comparison'].split('-')[1].split('.')[0]
                page.screenshot(path=out/f"visit-{label}-{width}.png")
                click('#inspect-scenic')
                click('#inspect-scenic-return')
                assert page.evaluate('visit') == pose
                with page.expect_download() as result:
                    click('#inspect-postcard')
                assert result.value.failure() is None
                expect(page.locator('#journal-postcard-label')).to_have_text(row['name']+' · Raised crossing')
        expect(page.locator(route)).to_have_text('Return to start')
        click(route)
        assert page.evaluate('visit') == initial, key
        expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed','true')
        expect(page.locator(route)).to_have_text('Visit front line')
        click('#inspect-close')
        verified.append(key)
        print(width,key,flush=True)
    assert not errors, errors
    page.close()
    write(out / f'tour-{width}.json', dict(viewportWidth=width, touch=touch, sectors=verified,
          stops=len(verified)*3,originalCameraAndZoom=True, pageErrors=errors))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('current')
    p.add_argument('prior')
    p.add_argument('output', type=Path)
    p.add_argument('--only', nargs='+')
    p.add_argument('--channel', default='chrome')
    p.add_argument('--phase', choices=['all','frames','desktop','phone'], default='all')
    args = p.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as driver, driver.chromium.launch(channel=args.channel,
            args=['--enable-unsafe-swiftshader']) as browser:
        if args.phase in ('all','frames'):
            capture(browser, args.current, args.prior, args.output, args.only)
        for phase,width in [('desktop',1120),('phone',320)]:
            if args.phase in ('all',phase):
                inspect(browser, args.current, args.output, width)


if __name__=='__main__':
    main()
