"""Verify the three front-line visits, walk the decks and compare native player frames."""
import argparse
import base64
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from frontline_render_check import FRAME, OPEN, PAIR, write


TRAVERSE = """async ([key,reverse])=>{
  const {frontlineStops,returnCrossing}=await import('/frontline-tour.js');
  const {SoloCamera,walkSurfaceHeight}=await import('/solo-camera.js');
  const a=await (await fetch('/api/arena?world='+key)).json();
  await view.setArena(a);
  const stops=frontlineStops(key,view.scene);
  if(stops.length!==3)throw Error('Missing front-line visits '+key);
  if(reverse)stops[1]=returnCrossing(key,view.scene);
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


def capture(browser, current, prior, out, only, both_sides=False, original=False, changed=None, include_unchanged=False, renderer_only=None):
    def viewer(url):
        page = browser.new_page()
        page.goto(url+'/health')
        page.evaluate(OPEN)
        return page
    page, old = viewer(current), viewer(prior)
    keys = page.evaluate("async()=>Object.keys((await import('/assets/sector-profiles.js')).approaches)")
    assert len(keys) == 24
    shared = set(renderer_only or ())
    if shared.intersection(changed or ()):
        raise ValueError('Renderer-only sectors require a separate list of changed sectors')
    revisions = set(changed or ()) | shared if changed or shared else set(keys)
    if not revisions.issubset(keys):
        raise ValueError(f'Unknown changed sectors: {revisions.difference(keys)}')
    records = []
    for serial, key in enumerate(keys, 1):
        if only and key not in only:
            continue
        def approach(reverse):
            row = page.evaluate(TRAVERSE, [key, reverse])
            pose = dict(y=0, **{k:row['stops'][1][k] for k in ('x','z','yaw')})
            args = dict(world=key, pose=pose, software=False, updated=True)
            latest = page.evaluate(FRAME, args)
            prior_frame = old.evaluate(FRAME, dict(args, updated=not original))
            revised = latest['revision'] != prior_frame['revision']
            assert revised == (key in revisions), f'Unexpected revision for {key}'
            if not revised or key in shared:
                assert latest['jpeg'] == prior_frame['jpeg'], f'Unexpected image change in {key}, reverse={reverse}'
                if key in shared:
                    row['rendererOnly'] = True
                row.update(comparison=None, priorRevision=prior_frame['revision'],
                           revision=latest['revision'], identicalJpeg=True)
                if not include_unchanged:
                    return row
            pair = page.evaluate(PAIR, [prior_frame['jpeg'], latest['jpeg'], row['name']])
            image = ('return' if reverse else 'crossing') + f'-{serial:02}.jpg'
            (out / image).write_bytes(base64.b64decode(pair))
            row.update(comparison=image, priorRevision=prior_frame['revision'], revision=latest['revision'])
            return row

        row = approach(False)
        if both_sides:
            other = approach(True)
            assert row['revision']==other['revision'] and row['priorRevision']==other['priorRevision']
            front, back = row['stops'][1], other['stops'][1]
            assert abs(abs(front['yaw']-back['yaw'])-3.141592653589793)<1e-6
            # A step landing on a slope endpoint can be a few ulps above the flat deck.
            for outbound, inbound in zip(row['trips'], other['trips']):
                assert abs(outbound['peakM']-inbound['peakM']) < 1e-9, (key, outbound, inbound)
            row['returnApproach'] = dict(stop=back, trips=other['trips'], comparison=other['comparison'],
                                         lowestSurface=other['lowestSurface'])
        records.append(row)
        print('CROSS', row['name'], [r['frames'] for r in row['trips']], flush=True)
    old.close()
    page.close()
    write(out / 'crossings.json', dict(tool='game/qa/frontline_crossings_check.py',
          method='Native 800 × 450 frames from the same pose on both builds. SoloCamera held forward at 60 Hz from the approach to the far foot, in three stances.',
          sectors=records))


def inspect(browser, current, out, width, districts=False, covers=False, crew=False, reference=None, machines=False, crew_reference=None):
    reference = reference or out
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
        if(this.canvas.id==='inspect-view')window.visit={world:this.world,x:p.x,z:p.z,y:p.y,yaw:p.yaw,crouching:!!p.crouching};
        return result;
      };
    }""")
    wide = {r['name']:r['pose'] for r in json.loads((reference / 'districts.json').read_bytes())} if districts else {}
    detours = []
    district = page.locator('#inspect-district')
    route = '#inspect-frontline'
    verified = []
    changes = []
    reverse = page.locator('#inspect-reverse')
    cover_stops = {r['key']: r['stop'] for r in json.loads((reference / 'cover.json').read_bytes())} if covers else {}
    cover_visits = []
    cover_button = page.locator('#inspect-cover')

    crew_stops = {r['key']: r['stop'] for r in json.loads(((crew_reference or out) / 'crew.json').read_bytes())} if crew else {}
    crew_visits = []
    machine_stops = {r['key']: r['stop'] for r in json.loads((out / 'machine.json').read_bytes())} if machines else {}
    machine_visits = []

    def inspect_mark(row, index, route_pose, kind, stops, visits):
        key = row['key']
        target = stops[key]
        selector = '#inspect-' + kind
        button = page.locator(selector)
        if target['index'] != index:
            expect(button).to_be_hidden()
            return
        expect(button).to_be_in_viewport()
        click(selector)
        expect(button).to_be_hidden()
        expect(cover_button).to_be_hidden()
        expect(district).to_have_text('Back to route')
        expect(page.locator('#inspect-arrival-text')).to_have_text(target['arrivalClue'])
        expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed','false')
        view = page.evaluate('visit')
        assert not view['crouching'] and all(abs(view[k]-target[k]) < 1e-5 for k in ('x','z','yaw'))
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        def verify_zoom(on):
            expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed',str(on).lower())
            now = page.evaluate('visit')
            # SoloCamera normalizes yaw through atan2 on each animation frame.
            assert abs(view['yaw']-now['yaw']) < 1e-10, (key,view,now)
            assert now == dict(view, crouching=on, yaw=now['yaw']), (key,view,now,on)
        click('#inspect-magnify')
        verify_zoom(True)
        if key in ('depot','yerevan','kiln-arcade','opal-viaduct'):
            page.screenshot(path=out/f"{kind}-{key}-{width}.png")
            with page.expect_download() as result:
                click('#inspect-postcard')
            assert result.value.failure() is None
            expect(page.locator('#journal-postcard-label')).to_have_text(row['name']+' · '+target['name'])
        click('#inspect-magnify')
        verify_zoom(False)
        click('#inspect-district')
        assert page.evaluate('visit') == route_pose
        expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed','true')
        expect(page.locator('#inspect-arrival-text')).to_have_text(row['stops'][index]['arrivalClue'])
        expect(button).to_be_visible()
        visits.append(dict(key=key,index=index,name=target['name']))

    def inspect_cover(row, route_pose, from_reverse):
        key = row['key']
        target = cover_stops[key]
        expect(cover_button).to_be_in_viewport()
        click('#inspect-cover')
        expect(cover_button).to_be_hidden()
        expect(reverse).to_be_hidden()
        expect(district).to_have_text('Back to route')
        expect(district).to_be_in_viewport()
        expect(page.locator('#inspect-arrival-text')).to_have_text(target['arrivalClue'])
        expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed','false')
        actual = page.evaluate('visit')
        assert all(abs(actual[k]-target[k]) < 1e-5 for k in ('x','z','yaw')), (key,target,actual)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        if from_reverse and key in ('saffron-tideworks','kiln-arcade'):
            page.screenshot(path=out/f"cover-{key}-{width}.png")
            with page.expect_download() as result:
                click('#inspect-postcard')
            assert result.value.failure() is None
            expect(page.locator('#journal-postcard-label')).to_have_text(row['name']+' · '+target['name'])
            click('#inspect-scenic')
            expect(cover_button).to_be_hidden()
            click('#inspect-scenic-return')
            assert page.evaluate('visit') == actual
            expect(page.locator('#inspect-arrival-text')).to_have_text(target['arrivalClue'])
        click('#inspect-district')
        expect(cover_button).to_be_visible()
        expect(reverse).to_have_text('First side' if from_reverse else 'Other side')
        expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed','true')
        assert page.evaluate('visit') == route_pose
        origin = row['returnApproach']['stop'] if from_reverse else row['stops'][1]
        expect(page.locator('#inspect-arrival-text')).to_have_text(origin['arrivalClue'])
        cover_visits.append(dict(key=key, reverse=from_reverse, name=target['name']))

    for ordinal, row in enumerate(data['sectors'], 1):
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
            if 'returnApproach' in row:
                if index!=1:
                    expect(reverse).to_be_hidden()
                    if covers:
                        expect(cover_button).to_be_hidden()
                else:
                    other = row['returnApproach']['stop']
                    expect(reverse).to_have_text('Other side')
                    expect(reverse).to_be_in_viewport()
                    click('#inspect-reverse')
                    expect(reverse).to_have_text('First side')
                    back = page.evaluate('visit')
                    assert all(abs(back[c]-other[c])<1e-5 for c in ('x','z','yaw')), (key,back,other)
                    expect(page.locator('#inspect-arrival-text')).to_have_text(other['arrivalClue'])
                    if key=='marrakesh':
                        page.screenshot(path=out/f"meter-{width}.png")
                        click('#inspect-scenic')
                        expect(reverse).to_be_hidden()
                        click('#inspect-scenic-return')
                        assert page.evaluate('visit') == back
                        with page.expect_download() as result:
                            click('#inspect-postcard')
                        assert result.value.failure() is None
                        expect(page.locator('#journal-postcard-label')).to_have_text(row['name']+' · Return crossing')
                    click('#inspect-magnify')
                    if covers:
                        inspect_cover(row, back, True)
                    click('#inspect-district')
                    expect(reverse).to_be_hidden()
                    click('#inspect-district')
                    expect(reverse).to_have_text('First side')
                    expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed','true')
                    assert page.evaluate('visit')==back
                    click('#inspect-reverse')
                    expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed','false')
                    expect(page.locator('#inspect-arrival-text')).to_have_text(step['arrivalClue'])
                    assert page.evaluate('visit')==pose
                    changes.append(row['name'])
                    if key=='marrakesh':
                        page.screenshot(path=out/f"heron-{width}.png")
            if districts:
                click('#inspect-magnify')
                if crew:
                    inspect_mark(row, index, pose, 'crew', crew_stops, crew_visits)
                if machines:
                    inspect_mark(row, index, pose, 'machine', machine_stops, machine_visits)
                if covers and index == 1:
                    inspect_cover(row, pose, False)
                expect(district).to_have_text('District view')
                expect(district).to_be_in_viewport()
                click('#inspect-district')
                expect(district).to_have_text('Back to route')
                expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed','false')
                expect(page.locator('#inspect-arrival-text')).to_be_visible()
                clue = page.locator('#inspect-arrival-text').inner_text()
                assert ' · ' in clue and clue != step['arrivalClue']
                view = page.evaluate('visit')
                target = wide[row['name']]
                assert all(abs(view[c]-target[c]) < 1e-5 for c in ('x','y','z','yaw')), (key,view,target)
                if key=='cinder-library' and index==0:
                    page.screenshot(path=out/f"district-hall-{width}.png")
                    click('#inspect-scenic')
                    expect(district).to_be_hidden()
                    click('#inspect-scenic-return')
                    assert page.evaluate('visit') == view
                    expect(page.locator('#inspect-arrival-text')).to_have_text(clue)
                    with page.expect_download() as result:
                        click('#inspect-postcard')
                    assert result.value.failure() is None
                    expect(page.locator('#journal-postcard-label')).to_have_text(row['name']+' · Reading hall')
                if key=='cinder-library' and index==1:
                    if touch:
                        page.locator('#inspect-panel [data-key="ArrowUp"]').click(delay=500)
                    else:
                        page.keyboard.down('w')
                        page.wait_for_function("v=>Math.hypot(visit.x-v.x,visit.z-v.z)>.05",arg=view,timeout=4000)
                        page.keyboard.up('w')
                    assert page.evaluate('visit') != view
                click('#inspect-district')
                assert page.evaluate('visit') == pose, key
                expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed','true')
                expect(page.locator('#inspect-arrival-text')).to_have_text(step['arrivalClue'])
                if index==0:
                    detours.append(dict(name=row['name'],clue=clue))
                else:
                    assert detours[-1]['clue']==clue
                if key=='cinder-library' and index>0:
                    # Advancing directly from the detour must still reach the next
                    # stop or the original magnified start, without a second back.
                    click('#inspect-district')
                    expect(district).to_have_text('Back to route')
            if index==1 and key in ('harbor','stockholm','yerevan'):
                label = row['comparison'].split('-')[1].split('.')[0] if row['comparison'] else f'{ordinal:02}'
                page.screenshot(path=out/f"visit-{label}-{width}.png")
                click('#inspect-scenic')
                click('#inspect-scenic-return')
                assert page.evaluate('visit') == pose
                with page.expect_download() as result:
                    click('#inspect-postcard')
                assert result.value.failure() is None
                expect(page.locator('#journal-postcard-label')).to_have_text(row['name']+' · Raised crossing')
            if 'returnApproach' in row and index==1 and key=='marrakesh':
                click('#inspect-reverse')
        expect(page.locator(route)).to_have_text('Return to start')
        click(route)
        assert page.evaluate('visit') == initial, key
        expect(page.locator('#inspect-magnify')).to_have_attribute('aria-pressed','true')
        expect(page.locator(route)).to_have_text('Visit front line')
        if districts:
            expect(district).to_be_hidden()
        click('#inspect-close')
        verified.append(key)
        print(width,key,flush=True)
    assert not errors, errors
    page.close()
    write(out / f'tour-{width}.json', dict(viewportWidth=width, touch=touch, sectors=verified,
          stops=len(verified)*3,originalCameraAndZoom=True, pageErrors=errors,
          **({'sideChanges':changes} if changes else {}),
          **({'machineVisits':machine_visits} if machines else {}),
          **({'crewVisits':crew_visits} if crew else {}),
          **({'coverVisits':cover_visits} if covers else {}),
          **({'districtViews':detours,'detourReturns':len(verified)*3} if districts else {})))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('current')
    p.add_argument('prior')
    p.add_argument('output', type=Path)
    p.add_argument('--only', nargs='+')
    p.add_argument('--renderer-only', nargs='+', help='Require a new revision and identical JPEGs for each listed sector')
    p.add_argument('--changed', nargs='+', help='Require new revisions only for these sectors and identical JPEGs elsewhere')
    p.add_argument('--include-unchanged', action='store_true', help='Also save pairs for byte-identical crossings')
    p.add_argument('--channel', default='chrome')
    p.add_argument('--phase', choices=['all','frames','desktop','phone'], default='all')
    p.add_argument('--districts', action='store_true', help='Check the detour against the wide photographs in districts.json')
    p.add_argument('--both-sides', action='store_true', help='Traverse and photograph both approaches')
    p.add_argument('--original', action='store_true', help='The prior build predates Frontlines')
    p.add_argument('--covers', action='store_true', help='Check both sides against cover.json during district visits')
    p.add_argument('--crew', action='store_true', help='Check crew.json at each human outpost, including zoom and return')
    p.add_argument('--machines', action='store_true', help='Check machine.json, display framing and return')
    p.add_argument('--crew-reference', type=Path, help='Use saved crew positions from this directory')
    p.add_argument('--reference', type=Path, help='Use saved district and cover poses from this directory')
    args = p.parse_args()
    if args.machines and not args.districts:
        p.error('--machines requires --districts')
    if args.crew and not args.districts:
        p.error('--crew requires --districts')
    if args.covers and not args.districts:
        p.error('--covers requires --districts')
    args.output.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as driver, driver.chromium.launch(channel=args.channel,
            args=['--enable-unsafe-swiftshader']) as browser:
        if args.phase in ('all','frames'):
            capture(browser, args.current, args.prior, args.output, args.only, args.both_sides, args.original,
                    args.changed, args.include_unchanged, args.renderer_only)
        for phase,width in [('desktop',1120),('phone',320)]:
            if args.phase in ('all',phase):
                inspect(browser, args.current, args.output, width, args.districts, args.covers, args.crew,
                        args.reference, args.machines, args.crew_reference)


if __name__=='__main__':
    main()
