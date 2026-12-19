"""Check the optional outpost viewpoints and their saved cameras on touch and keyboard."""
import argparse
import math
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from frontline_render_check import write
from platform_tour_check import OBSERVE, WALK


STOPS = [
    dict(world='stockholm', city='Rime Ferry', route_action='Visit outpost', route_stop='Seed nursery',
         button='inspect-crew', origin='Winter ferry', name='Both banks',
         position=(-22.5, 0, -9, 1.77092), result='ferry-banks.json'),
    dict(world='stockholm', city='Rime Ferry', route_action=None, route_stop='Rime Ferry',
         button='inspect-machine', origin='Sluice lock', name='Hand release', position=(12.1, 0, -8.15, -1.1985654647482151),
         result='hand-release.json', next_action='Visit outpost', next_clues=('Seed nursery · ',)),
    dict(world='gyumri', city='Coalclay', route_action='Visit machine', route_stop='Charge bank',
         button='inspect-machine', origin='Power diversion', name='Cold kilns',
         position=(16.78, 1.4, -23, 1.577), result='cold-kilns.json'),
    dict(world='gyumri', city='Coalclay', route_action=None, route_stop='Coalclay',
         button='inspect-crew', origin='Mended jar', name='Drying yard', position=(-24.55, 0, -18.39, 4.023461),
         result='drying-yard.json', next_action='Visit machine', next_clues=('Charge bank · ',)),
    dict(world='melbourne', city='Ink Junction', route_action=None, route_stop='Ink Junction',
         button='inspect-machine', origin='Print embargo', name='On air',
         position=(3, 0, 17.65, 0), result='on-air.json',
         next_action='Visit outpost', next_clues=('Press van · The hand press', 'Gold-edged sheets')),
    dict(world='melbourne', city='Ink Junction', route_action='Visit outpost', route_stop='Press van',
         button='inspect-crew', origin='Last edition', name='Delivery lane',
         position=(-2.75, 0, -23.75, -.25), result='delivery-lane.json'),
    dict(world='montreal', city='Frostwheel', route_action=None, route_stop='Frostwheel',
         button='inspect-crew', origin='Market wheel', name='Market stoops',
         position=(-13, 0, -16.7, .77091), result='market-stoops.json',
         next_action='Visit machine', next_clues=('Stamping press · ', 'angular die', 'Four empty chassis moulds')),
    dict(world='montreal', city='Frostwheel', route_action='Visit machine', route_stop='Stamping press',
         button='inspect-machine', origin='Press cycle', name='Rescue steps',
         position=(13, 0, 9.25, -1.06795), result='rescue-steps.json'),
    dict(world='rio-de-janeiro', city='Resonance', route_action='Visit outpost', route_stop='Field radio',
         button='inspect-crew', origin='Five beats', name='Radio lane',
         position=(-7, 0, -13.5, .22), result='radio-lane.json'),
    dict(world='rio-de-janeiro', city='Resonance', route_action=None, route_stop='Resonance',
         button='inspect-machine', origin='Carrier loop', name='Centre strip',
         position=(-.125, 0, 16.75, 0), result='centre-strip.json',
         next_action='Visit outpost', next_clues=('Field radio · Five amber keys', 'five notes of different heights')),
    dict(world='lisbon', city='Cerulean Lift', route_action='Visit outpost', route_stop='Aid station',
         button='inspect-crew', origin='Lift steps', name='Clinic pulleys',
         position=(21.75, 0, -30, -.76093), result='clinic-pulleys.json'),
    dict(world='lisbon', city='Cerulean Lift', route_action=None, route_stop='Cerulean Lift',
         button='inspect-machine', origin='Lift brake', name='Brake drum',
         position=(22.6, 0, 20.3, -2.38743), result='brake-drum.json',
         next_action='Visit outpost', next_clues=('Aid station · Three gold steps', 'red cross')),
    dict(world='seoul', city='Glaze Circuit', route_action=None, route_stop='Glaze Circuit',
         button='inspect-crew', origin='Sprouting bowl', name='Seed tray',
         position=(-10.82, 0, -19.85, math.pi), result='seed-tray.json',
         next_action='Visit machine', next_clues=('Assembly arm · ',)),
    dict(world='seoul', city='Glaze Circuit', route_action='Visit machine', route_stop='Assembly arm',
         button='inspect-machine', origin='Reject lane', name='Sorting belt',
         position=(7.15, 0, 7.75, -1.36122), result='sorting-belt.json'),
    dict(world='tokyo', city='Coil Market', route_action=None, route_stop='Coil Market',
         button='inspect-crew', origin='Sealed letter', name='Locker row',
         position=(5, 0, -24, -.255), result='locker-row.json',
         next_action='Visit machine', next_clues=('Survey array · ',)),
    dict(world='tokyo', city='Coil Market', route_action='Visit machine', route_stop='Survey array',
         button='inspect-machine', origin='Parcel hold', name='Sorting tray',
         position=(6, 0, 21.1, math.pi), result='sorting-tray.json'),
    dict(world='harbor', city='Breakwater', route_action=None, route_stop='Breakwater',
         button='inspect-crew', origin='Water tug', name='Transfer hose',
         position=(-9.1, 0, -5, -2.95), result='transfer-hose.json',
         next_action='Visit machine', next_clues=('Charge bank · ',)),
    dict(world='harbor', city='Breakwater', route_action='Visit machine', route_stop='Charge bank',
         button='inspect-machine', origin='Tug reserve', name='Battery feed',
         position=(5, 0, -10.1, -.80), result='battery-feed.json'),
    dict(world='depot', city='Switchyard', route_action=None, route_stop='Switchyard',
         button='inspect-crew', origin='Last tram', name='Taped lens',
         position=(-5.8, 0, -2.5, 1.39), result='taped-lens.json',
         next_action='Visit machine', next_clues=('Assembly arm · ',)),
    dict(world='depot', city='Switchyard', route_action='Visit machine', route_stop='Assembly arm',
         button='inspect-machine', origin='Rail lock', name='Raised signal',
         position=(1.3, 0, -13.75, -.17), result='raised-signal.json'),
    dict(world='cinder-library', city='Cinder Library', route_action='Visit outpost', route_stop='Field radio',
         button='inspect-crew', origin='Binders’ stamp', name='Empty shelf',
         position=(4, 0, -26.4, 0), result='empty-shelf.json'),
    dict(world='cinder-library', city='Cinder Library', route_action=None, route_stop='Cinder Library',
         button='inspect-machine', origin='Index fault', name='Patched window',
         position=(-1.3, 0, -17, .43), result='patched-window.json',
         next_action='Visit outpost', next_clues=('Field radio · ',)),
    dict(world='kestrel-cableway', city='Kestrel Cableway', route_action=None, route_stop='Kestrel Cableway',
         button='inspect-crew', origin='Rescue gondola', name='Rescue watch',
         position=(7, 0, -30.5, .708), result='rescue-watch.json',
         next_action='Visit machine', next_clues=('Survey array · ',)),
    dict(world='kestrel-cableway', city='Kestrel Cableway', route_action='Visit machine', route_stop='Survey array',
         button='inspect-machine', origin='Stalled car', name='Return flash',
         position=(29.5, 0, 6.75, -2.791), result='return-flash.json'),
    dict(world='cape-town', city='Spindle Quay', route_action='Visit outpost', route_stop='Water point',
         button='inspect-crew', origin='Twin sails', name='Sail patches',
         position=(-2.65, 0, -13.8, -2.666), result='sail-patches.json'),
    dict(world='cape-town', city='Spindle Quay', route_action=None, route_stop='Spindle Quay',
         button='inspect-machine', origin='Dock carrier', name='Crane sling',
         position=(31, 0, -23, 2.495), result='crane-sling.json',
         next_action='Visit outpost', next_clues=('Water point · Three water sacks',)),
    dict(world='observatory', city='Parallax', route_action='Visit outpost', route_stop='Field radio',
         button='inspect-crew', origin='Listening dish', name='Mirror lane',
         position=(-4.4, 0, -7.1, .42), result='mirror-lane.json'),
    dict(world='observatory', city='Parallax', route_action=None, route_stop='Parallax',
         button='inspect-machine', origin='Blind interval', name='Star dial',
         position=(4.15, 0, -10.25, .375), result='star-dial.json',
         next_action='Visit outpost', next_clues=('Field radio · ',)),
    dict(world='kiln-arcade', city='Kiln Arcade', route_action='Visit outpost', route_stop='Aid station',
         button='inspect-crew', origin='Night furnaces', name='Shift signal',
         position=(-15.5, 0, -34.5, .39), result='shift-signal.json'),
    dict(world='kiln-arcade', city='Kiln Arcade', route_action=None, route_stop='Kiln Arcade',
         button='inspect-machine', origin='Casting queue', name='Trolley splint',
         position=(3.55, 0, 18.7, .425), result='trolley-splint.json',
         next_action='Visit outpost', next_clues=('Aid station · ',)),
    dict(world='rain-gardens', city='Rain Gardens', route_action=None, route_stop='Rain Gardens',
         button='inspect-crew', origin='Rain leaf', name='Hidden tray',
         position=(-1.32, 0, 8.86, -1.17), result='hidden-tray.json',
         next_action='Visit machine', next_clues=('Survey array · ',)),
    dict(world='rain-gardens', city='Rain Gardens', route_action='Visit machine', route_stop='Survey array',
         button='inspect-machine', origin='Missing tray', name='Rain gauge',
         position=(-7.8, 0, -34, .29), result='rain-gauge.json'),
    dict(world='cloudbell-conservatory', city='Cloudbell Conservatory', route_action='Visit outpost',
         route_stop='Water point', button='inspect-crew', origin='Glass dome', name='Twin gauges',
         position=(20.05, 0, 4.875, -1.5), result='twin-gauges.json'),
    dict(world='cloudbell-conservatory', city='Cloudbell Conservatory', route_action=None,
         route_stop='Cloudbell Conservatory', button='inspect-machine', origin='Pressure spike', name='Roof vent',
         position=(33, 0, 32, -2.37314201999875), result='roof-vent.json',
         next_action='Visit outpost', next_clues=('Water point · ',)),
    dict(world='marrakesh', city='Dyer’s Cut', route_action=None, route_stop='Dyer’s Cut',
         button='inspect-crew', origin='Heron seal', name='Hidden jars',
         position=(7.4, 0, -14.25, math.pi), result='hidden-jars.json',
         next_action='Visit machine', next_clues=('Survey array · ',)),
    dict(world='marrakesh', city='Dyer’s Cut', route_action='Visit machine', route_stop='Survey array',
         button='inspect-machine', origin='Water census', name='Census lens',
         position=(-8.64, 0, -27.54, .659), result='census-lens.json'),
    dict(world='salt-archive', city='Salt Archive', route_action='Visit outpost', route_stop='Field radio',
         button='inspect-crew', origin='Salt peaks', name='Paper drawer',
         position=(30.4, 0, -11.41, 0), result='paper-drawer.json'),
    dict(world='salt-archive', city='Salt Archive', route_action=None, route_stop='Salt Archive',
         button='inspect-machine', origin='Missing record', name='Dish reader',
         position=(35.5, 0, 12.5, -1.9391690133095505), result='dish-reader.json',
         next_action='Visit outpost', next_clues=('Field radio · ',)),
    dict(world='opal-viaduct', city='Opal Viaduct', route_action=None, route_stop='Opal Viaduct',
         button='inspect-crew', origin='Broken span', name='Footpath chart',
         position=(4.602, 0, -20.26, 0), result='footpath-chart.json',
         next_action='Visit machine', next_clues=('Survey array · ',)),
    dict(world='opal-viaduct', city='Opal Viaduct', route_action='Visit machine', route_stop='Survey array',
         button='inspect-machine', origin='Span survey', name='Stranded car',
         position=(14.45, 0, 22, math.pi + .095), result='stranded-car.json'),
    dict(world='tideglass-works', city='Tideglass Works', route_action=None, route_stop='Tideglass Works',
         button='inspect-crew', origin='Half gate', name='Sealed flasks',
         position=(-1.5, 0, -19.25, 0), result='sealed-flasks.json',
         next_action='Visit machine', next_clues=('Assembly arm · ',)),
    dict(world='tideglass-works', city='Tideglass Works', route_action='Visit machine', route_stop='Assembly arm',
         button='inspect-machine', origin='Gate fault', name='Half-raised gate',
         position=(3, 0, -37, math.pi + .146), result='half-raised-gate.json'),
    dict(world='reedline-conservatory', city='Reedline Conservatory', route_action='Visit outpost',
         route_stop='Seed nursery', button='inspect-crew', origin='Reed cuttings', name='Nursery lamp',
         position=(-20, 0, -2.4, math.pi), result='nursery-lamp.json'),
    dict(world='reedline-conservatory', city='Reedline Conservatory', route_action=None,
         route_stop='Reedline Conservatory', button='inspect-machine', origin='Nursery feed', name='Broken feed',
         position=(-26, 0, 15, -math.pi/2), result='broken-feed.json',
         next_action='Visit outpost', next_clues=('Seed nursery · ',)),
    dict(world='saffron-tideworks', city='Saffron Tideworks', route_action=None, route_stop='Saffron Tideworks',
         button='inspect-crew', origin='Clinic case', name='Open latch', position=(0, 0, -10.15, math.pi),
         result='open-latch.json', next_action='Visit machine', next_clues=('Charge bank · ',)),
    dict(world='saffron-tideworks', city='Saffron Tideworks', route_action='Visit machine', route_stop='Charge bank',
         button='inspect-machine', origin='Hoist hold', name='Missing vane', position=(15, 0, -2, 0),
         result='missing-vane.json'),
    dict(world='yerevan', city='Rosevault', route_action='Visit outpost', route_stop='Field radio',
         button='inspect-crew', origin='Station clock', name='Radio link', position=(.86, 0, -15, -math.pi/2),
         result='radio-link.json'),
    dict(world='yerevan', city='Rosevault', route_action=None, route_stop='Rosevault',
         button='inspect-machine', origin='Clock echo', name='Sorter pause', position=(-25.45, 0, 13, math.pi/2),
         result='sorter-pause.json', next_action='Visit outpost', next_clues=('Field radio · ',)),
]


def inspect(browser, url, output, width, stop):
    world = stop['world']
    muted = world in ('stockholm', 'gyumri', 'kiln-arcade', 'rain-gardens', 'cloudbell-conservatory', 'marrakesh', 'salt-archive',
                      'opal-viaduct', 'tideglass-works', 'reedline-conservatory', 'saffron-tideworks', 'yerevan')
    slug = stop['name'].lower().replace(' ', '-')
    postcard = f"{stop['city']} · {stop['name']}"
    touch = width == 320
    page = browser.new_page(viewport={'width': width, 'height': 568 if touch else 790},
                            is_mobile=touch, has_touch=touch, accept_downloads=True)
    page.set_default_timeout(30000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    if muted:
        page.add_init_script("""localStorage.setItem('prism-yard.game-audio.v1',
            JSON.stringify({muted:true,volume:.41}));""")
    page.goto(url.rstrip('/') + '/?world=' + world, wait_until='domcontentloaded')
    panel = page.locator('#inspect-platform')
    clue = page.locator('#inspect-arrival-text')
    zoom = page.locator('#inspect-magnify')

    def press(control):
        button = page.locator('#' + control)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            if control == 'inspect-platform':
                for _ in range(100):
                    if page.evaluate('document.activeElement.id') == control:
                        break
                    page.keyboard.press('Tab')
                expect(button).to_be_focused()
            button.press('Enter')

    def pose(magnified):
        page.wait_for_function('z=>window.visit?.zoom===z', arg=magnified)
        expect(zoom).to_have_attribute('aria-pressed', str(magnified).lower())
        return page.evaluate('visit')

    def restored(expected):
        # A zero turn can normalize the saved heading by one floating-point unit.
        page.wait_for_function("""p=>window.visit && Object.keys(p).every(k=>
            k==='yaw' ? Math.abs(Math.atan2(Math.sin(visit.yaw-p.yaw),Math.cos(visit.yaw-p.yaw)))<1e-12
                      : visit[k]===p[k])""", arg=expected)
        pose(expected['zoom'])

    def step_forward():
        start = pose(False)
        button = page.get_by_role('button', name='Walk forward')
        if touch:
            touch_input = page.context.new_cdp_session(page)
            box = button.bounding_box()
            point = {'x': box['x'] + box['width']/2, 'y': box['y'] + box['height']/2, 'id': 1}
            touch_input.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [point]})
        else:
            page.locator('#inspect-view').focus()
            page.keyboard.down('w')
        try:
            page.wait_for_function('p=>Math.hypot(visit.x-p.x,visit.z-p.z)>.18', arg=start)
        finally:
            if touch:
                touch_input.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
                touch_input.detach()
            else:
                page.keyboard.up('w')
        # Touch input and rendering can run at different frame rates. Wait for three
        # independently rendered, stationary frames before comparing the saved camera.
        page.wait_for_function("""()=>{
            const v=window.visit, last=window.stationaryFrames;
            if(!last || v!==last.frame){
                const same=last && v.x===last.frame.x && v.z===last.frame.z && v.yaw===last.frame.yaw;
                window.stationaryFrames={frame:v, count:same?last.count+1:1};
            }
            return window.stationaryFrames.count>=3;
        }""")
        return pose(False)

    press('arda-intro-skip')
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key', world)
    press('inspect-lobby')
    page.wait_for_function('world=>window.arena?.world===world && window.visit?.zoom===false', arg=world)
    press('inspect-magnify')
    entrance = pose(True)
    route = ['Visit front line']
    if stop['route_action']:
        route.extend(['Visit crossing', stop['route_action']])
    for action in route:
        expect(page.locator('#inspect-frontline')).to_have_text(action)
        press('inspect-frontline')
    expect(clue).to_contain_text(stop['route_stop'] + ' · ')
    expect(panel).to_be_hidden()
    press('inspect-magnify')
    outpost = pose(True)
    outpost_clue = clue.inner_text()
    if world == 'harbor':
        # The district postcard and the crew mark both say Water tug.
        press('inspect-district')
        expect(clue).to_contain_text('Water tug · Look past the pilot landing')
        expect(panel).to_be_hidden()
        press('inspect-district')
        restored(outpost)
        expect(clue).to_have_text(outpost_clue)
    press(stop['button'])
    expect(clue).to_contain_text(stop['origin'] + ' · ')
    origin_clue = clue.inner_text()
    expect(panel).to_have_text(stop['name'])
    press('inspect-magnify')
    origin = pose(True)
    if world == 'gyumri':
        cue = 'Three copper stitches' if stop['origin'] == 'Mended jar' else 'a reel pulls'
        expect(clue).to_contain_text(cue)
        page.screenshot(path=output / f'{slug}-bird-{width}.jpg', quality=91)
    press('inspect-platform')
    expect(clue).to_contain_text(stop['name'] + ' · ')
    expect(panel).to_have_text(stop['origin'])
    viewpoint = pose(False)
    x, height, z, yaw = stop['position']
    assert (viewpoint['x'], viewpoint['z']) == (x, z)
    assert math.isclose(viewpoint['y'], height, abs_tol=1e-6)
    assert abs(math.remainder(viewpoint['yaw'] - yaw, math.tau)) < 1e-6
    if stop['name'] == 'Hand release':
        expect(clue).to_contain_text('Both shutters are locked')
        expect(clue).to_contain_text('nursery crew')
        expect(clue).to_contain_text('brass lever')
    if stop['name'] == 'Drying yard':
        expect(clue).to_contain_text('AI cut kiln power')
        expect(clue).to_contain_text('gold seams like the two in the van')
    if stop['name'] == 'Cold kilns':
        expect(clue).to_contain_text('cut the kiln feed')
        expect(clue).to_contain_text('two orange contacts above the centre door')
    if stop['name'] == 'On air':
        expect(clue).to_contain_text('two brass horns')
    if stop['name'] == 'Delivery lane':
        expect(clue).to_contain_text('gold-edged sheet')
        expect(clue).to_contain_text('relay')
    if stop['name'] == 'Market stoops':
        assert 'gold-spoked wheel' in origin_clue
        expect(clue).to_contain_text('wheel above the market roof')
    if stop['name'] == 'Rescue steps':
        assert 'angular die' in origin_clue and 'four chassis moulds' in origin_clue
        expect(clue).to_contain_text('brick steps')
    if stop['name'] == 'Radio lane':
        assert 'Five amber lines' in origin_clue and 'radio buttons' in origin_clue
        expect(clue).to_contain_text('horn tower')
    if stop['name'] == 'Centre strip':
        assert 'Four identical cyan pulses' in origin_clue
        expect(clue).to_contain_text('One cyan strip')
    if stop['name'] == 'Clinic pulleys':
        assert 'Three gold steps' in origin_clue and 'red cross' in origin_clue
        expect(clue).to_contain_text('tiled entrance')
    if stop['name'] == 'Brake drum':
        assert 'red brake locks the cable drum' in origin_clue
        expect(clue).to_contain_text('red brake')
    if stop['name'] == 'Seed tray':
        expect(clue).to_contain_text('chipped blue rim')
    if stop['name'] == 'Sorting belt':
        expect(clue).to_contain_text('red X marks the clamp')
    if stop['name'] == 'Locker row':
        expect(clue).to_contain_text('gate 07')
        expect(clue).to_contain_text('gold seal')
    if stop['name'] == 'Sorting tray':
        expect(clue).to_contain_text('paper letter between two cyan envelope signals')
    if stop['name'] == 'Transfer hose':
        expect(clue).to_contain_text('gold stack')
        expect(clue).to_contain_text('red pump wheel')
    if stop['name'] == 'Battery feed':
        expect(clue).to_contain_text('orange bar')
        expect(clue).to_contain_text('roof tank')
    if stop['name'] == 'Taped lens':
        expect(clue).to_contain_text('Torn yellow tape')
    if stop['name'] == 'Raised signal':
        expect(clue).to_contain_text('amber padlock')
        expect(clue).to_contain_text('twin gold rails')
    if stop['name'] == 'Empty shelf':
        expect(clue).to_contain_text('Four teal spines')
        expect(clue).to_contain_text('fifth slot')
    if stop['name'] == 'Patched window':
        expect(clue).to_contain_text('gold ribbon')
        expect(clue).to_contain_text('braced window')
    if world == 'kestrel-cableway':
        expect(clue).to_contain_text('short, long, short')
    if stop['name'] == 'Sail patches':
        expect(clue).to_contain_text('two cream sails')
    if stop['name'] == 'Crane sling':
        expect(clue).to_contain_text('striped load')
    if stop['name'] == 'Mirror lane':
        expect(clue).to_contain_text('Three gold triangles')
    if stop['name'] == 'Star dial':
        expect(clue).to_contain_text('gap at one o’clock')
    if stop['name'] == 'Shift signal':
        expect(clue).to_contain_text('gold spark')
    if stop['name'] == 'Trolley splint':
        expect(clue).to_contain_text('white splint')
    if stop['name'] == 'Hidden tray':
        expect(clue).to_contain_text('blue drop')
    if stop['name'] == 'Rain gauge':
        expect(clue).to_contain_text('roof bowl')
    if stop['name'] == 'Twin gauges':
        expect(clue).to_contain_text('blue and red needles')
        expect(clue).to_contain_text('gold fill line')
    if stop['name'] == 'Roof vent':
        expect(clue).to_contain_text('gold strut')
    if stop['name'] == 'Hidden jars':
        expect(clue).to_contain_text('Three water jars')
    if stop['name'] == 'Census lens':
        expect(clue).to_contain_text('two blue drops')
        expect(clue).to_contain_text('hollow amber drop')
    if stop['name'] == 'Paper drawer':
        expect(clue).to_contain_text('twelve drawers')
        expect(clue).to_contain_text('folded paper corner')
    if stop['name'] == 'Dish reader':
        expect(clue).to_contain_text('eleven blue returns')
        expect(clue).to_contain_text('hollow amber mark')
    if stop['name'] == 'Nursery lamp':
        expect(clue).to_contain_text('Three cuttings share the portable bed')
        expect(clue).to_contain_text('middle emergency lamp still glows amber')
    if stop['name'] == 'Broken feed':
        expect(clue).to_contain_text('broken cable')
        expect(clue).to_contain_text('last amber signal')
    if stop['name'] == 'Radio link':
        expect(clue).to_contain_text('copper wire')
        expect(clue).to_contain_text('signal at four')
    if stop['name'] == 'Sorter pause':
        expect(clue).to_contain_text('four o’clock token in its jaws')
        expect(clue).to_contain_text('matching the radio clock')
    if stop['name'] == 'Open latch':
        expect(clue).to_contain_text('red latch is open')
        expect(clue).to_contain_text('two ivory stripes')
        expect(clue).to_contain_text('winch and hoist')
    if stop['name'] == 'Missing vane':
        expect(clue).to_contain_text('striped paddle near the top')
        expect(clue).to_contain_text('lower the clinic case by hand')
    if stop['name'] == 'Sealed flasks':
        expect(clue).to_contain_text('Three water flasks')
        expect(clue).to_contain_text('gold drop seal')
    if stop['name'] == 'Half-raised gate':
        expect(clue).to_contain_text('below the half-raised gate')
        expect(clue).to_contain_text('gold drop seal')
    if stop['name'] == 'Footpath chart':
        expect(clue).to_contain_text('red footpath under the arches')
        expect(clue).to_contain_text('rescue cradle')
    if stop['name'] == 'Stranded car':
        expect(clue).to_contain_text('last carriage for the rescue cradle')
        expect(clue).to_contain_text('cable hangs where the scanner drew a rail')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    travel = page.evaluate(WALK)
    assert travel['clearance'] >= .45 and travel['metres'] > .999 and abs(travel['rise'] - height) < 1e-6
    normal = f'{slug}-{width}.jpg'
    page.screenshot(path=output / normal, quality=91)
    photos = [normal]
    frames = []

    def record_frame(zoom_level):
        if muted:
            expect(page.locator('#mute-audio')).to_be_checked()
        if world in ('stockholm', 'gyumri', 'opal-viaduct', 'tideglass-works', 'reedline-conservatory', 'saffron-tideworks', 'yerevan') or (touch and world in (
                'rio-de-janeiro', 'lisbon', 'seoul', 'tokyo', 'harbor', 'depot', 'cinder-library',
                'kestrel-cableway', 'cape-town', 'observatory', 'kiln-arcade', 'rain-gardens',
                'cloudbell-conservatory', 'marrakesh', 'salt-archive')):
            canvas = page.locator('#inspect-view')
            filename = f'{slug}-{width}-{zoom_level}x.png'
            canvas.screenshot(path=output / filename)
            size = canvas.evaluate('c=>[c.width,c.height]')
            frames.append(dict(zoom=zoom_level, size=size, image=filename))
            photos.append(filename)

    record_frame(1)
    with page.expect_download() as download:
        press('inspect-postcard')
    assert download.value.failure() is None and download.value.suggested_filename == f'arda-{world}-postcard.png'
    expect(page.locator('#journal-postcard-label')).to_have_text(postcard)
    press('inspect-magnify')
    detail = pose(True)
    assert (detail['x'], detail['z'], detail['yaw']) == (viewpoint['x'], viewpoint['z'], viewpoint['yaw'])
    if stop['name'] in ('Seed tray', 'Trolley splint', 'Hidden tray', 'Twin gauges', 'Hidden jars', 'Paper drawer',
                         'Sealed flasks', 'Open latch', 'Radio link', 'Sorter pause', 'Drying yard', 'Hand release'):
        assert detail['crouch'] and not viewpoint['crouch']
    if stop['name'] == 'Battery feed':
        assert detail['y'] == 2.1
    if stop['name'] == 'Raised signal':
        assert detail['y'] == 2.85
    if world == 'kestrel-cableway':
        assert detail['y'] == 6.1
    if stop['name'] == 'Crane sling':
        assert detail['y'] == 7.8
    if stop['name'] == 'Star dial':
        assert detail['y'] == .56
    if stop['name'] == 'Shift signal':
        assert detail['y'] == 7.9
    if stop['name'] == 'Rain gauge':
        assert detail['y'] == 5.85
    if stop['name'] == 'Roof vent':
        assert detail['y'] == 9.8
    if stop['name'] == 'Census lens':
        assert detail['y'] == 4.55
    if stop['name'] == 'Dish reader':
        assert detail['y'] == 7.19
    if stop['name'] == 'Nursery lamp':
        assert detail['y'] == height and not detail['crouch']
    if stop['name'] == 'Broken feed':
        assert detail['y'] == 2.98
    if stop['name'] == 'Missing vane':
        assert detail['y'] == 8.58
    if stop['name'] == 'Half-raised gate':
        assert detail['y'] == 4.55
    if stop['name'] == 'Stranded car':
        assert detail['y'] == 11.5
    if stop['name'] == 'Clinic pulleys':
        assert detail['y'] == 4.45
    record_frame(2)
    press('inspect-scenic')
    expect(panel).to_be_hidden()
    press('inspect-scenic-return')
    restored(detail)
    press('inspect-platform')
    expect(clue).to_have_text(origin_clue)
    restored(origin)
    # Leave the authored camera on foot before saving a second return at normal zoom.
    press('inspect-magnify')
    moved = step_forward()
    moved_clue = clue.inner_text() if clue.is_visible() else None
    press('inspect-platform')
    restored(viewpoint)
    press('inspect-magnify')
    pose(True)
    press('inspect-platform')
    restored(moved)
    if moved_clue is None:
        expect(page.locator('#inspect-arrival')).to_be_hidden()
    else:
        expect(clue).to_have_text(moved_clue)
    press('inspect-platform')
    press('inspect-district')
    expect(panel).to_be_hidden()
    expect(clue).to_have_text(outpost_clue)
    restored(outpost)
    press(stop['button'])
    press('inspect-platform')
    press('inspect-frontline')
    expect(panel).to_be_hidden()
    if not stop['route_action']:
        # From the first outpost, direct advance still visits the crossing and
        # the opposite outpost before restoring the entrance camera.
        expect(clue).to_contain_text('Walk straight over')
        expect(page.locator('#inspect-frontline')).to_have_text(stop['next_action'])
        press('inspect-frontline')
        for fragment in stop['next_clues']:
            expect(clue).to_contain_text(fragment)
        press('inspect-frontline')
    restored(entrance)
    if muted:
        assert page.evaluate("JSON.parse(localStorage.getItem('prism-yard.game-audio.v1'))") == {
            'muted': True, 'volume': .41}
    assert not errors, errors
    revision = page.evaluate('arena.mapRevision')
    page.close()
    result = dict(width=width, touch=touch, revision=revision, world=world, destination=stop['name'],
                  travel=travel, photographs=photos, scenicReturn=True, directOutpostReturn=True,
                  directTourExit=True, postcard=postcard, pageErrors=errors)
    if frames:
        result['phoneFrames' if touch else 'desktopFrames'] = frames
    if muted:
        result['muted'] = True
    if stop['name'] == 'Both banks':
        result.update(bank=viewpoint, restoredMagnifiedCrew=origin, restoredMovedCrew=moved)
    elif stop['name'] == 'Cold kilns':
        result.update(deck=viewpoint, restoredMagnifiedMachine=origin, restoredMovedMachine=moved)
    elif stop['name'] == 'On air':
        result.update(clockHouse=viewpoint, restoredMagnifiedMachine=origin, restoredMovedMachine=moved)
    elif stop['name'] == 'Delivery lane':
        result.update(deliveryLane=viewpoint, restoredMagnifiedCrew=origin, restoredMovedCrew=moved)
    elif stop['name'] == 'Market stoops':
        result.update(stoops=viewpoint, restoredMagnifiedCrew=origin, restoredMovedCrew=moved)
    elif stop['name'] == 'Rescue steps':
        result.update(steps=viewpoint, restoredMagnifiedMachine=origin, restoredMovedMachine=moved)
    elif stop['button'] == 'inspect-crew':
        result.update(viewpoint=viewpoint, restoredMagnifiedCrew=origin, restoredMovedCrew=moved)
    else:
        result.update(viewpoint=viewpoint, restoredMagnifiedMachine=origin, restoredMovedMachine=moved)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('output', type=Path)
    parser.add_argument('--world', choices=sorted({stop['world'] for stop in STOPS}))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for stop in STOPS:
            if args.world and args.world != stop['world']:
                continue
            results = [inspect(browser, args.url, args.output, width, stop) for width in (320, 1120)]
            write(args.output / stop['result'], results)
            print(f"PASS {stop['name']} on touch and keyboard, two postcards, four outpost returns and both route exits.", flush=True)
