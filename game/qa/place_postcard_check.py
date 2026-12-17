"""Download Explore postcards on both sides of real venues and compare the retained camera pixels."""
import argparse
import base64
import hashlib
import io
import json
import math
import re
import tempfile
from pathlib import Path
from statistics import median

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright


# The points straddle the actual entry plane. Most inside stops are deliberately
# near the doorway, well away from the journal stamp's discovery point.
DOORWAYS = [
    ("gyumri", "Gyumri Pottery Workshop", (8, -4.65), (8, -3.35)),
    ("gyumri", "Gyumri Coppersmith", (-6.45, -8.4), (-6.45, -13.1)),
    ("tokyo", "Lantern Court", (48.75, .05), (48.75, -1.33)),
    ("rio-de-janeiro", "Pátio do Choro", (-22.4, -6.13), (-22.4, -4.65)),
    ("stockholm", "Chartmaker’s Pavilion", (-6.8, -11.2), (-6.8, -9.76)),
    ("stockholm", "Stockholm Ferry Office", (-11.9, -17.75), (-13.5, -17.75)),
    ("seoul", "Moon Jar Studio", (-13.3, 5.85), (-14.7, 5.85)),
    ("melbourne", "Feather Press", (19.45, 12.7), (19.45, 11.3)),
    ("melbourne", "Colour Works Ink Room", (18.55, -20.6), (19.76, -13.32)),
    ("cape-town", "Quay Sail Loft", (-19, -18.7), (-19, -17.3)),
    ("cape-town", "Quay Ice House", (-21.85, 11.95), (-18.3, 15.45)),
    ("montreal", "Atelier du Vélo", (22.15, 6.8), (22.15, 8.2)),
    ("marrakesh", "Indigo Dye Court", (22.5, -12.9), (22.5, -11.5)),
    ("marrakesh", "Souk Weaving Room", (-5.30, -2.77), (-12.15, -1.92)),
    ("yerevan", "Station Clockmaker", (-16.7, 28.75), (-16.7, 30.15)),
    ("yerevan", "Station Waiting Room", (-3.2, 30.30), (-3.2, 32.15)),
    ("lisbon", "Miradouro do Ascensor", (-18, 17.9), (-18, 19.3)),
    ("lisbon", "Oficina do Azulejo", (3.25, -2.95), (.87, .2)),
    ("lisbon", "Padaria do Mercado", (23.16, -8.1), (24.65, -8.1)),
    ("melbourne", "Tram Lane Book Exchange", (-22.1, 6.18), (-22.1, 4.78)),
    ("reedline-conservatory", "Sedge Pool Bird Hide", (6.65, 29.15), (7.8, 39.6)),
]


# A second opening on the other side of each venue, 2 cm either side of its
# threshold. Open-sided pavilions use the line between their side posts.
SIDE_THRESHOLDS = {
    "Gyumri Pottery Workshop": ((12,4.98), (12,5.02)),
    "Gyumri Coppersmith": ((-4.72,-16.1), (-4.68,-16.1)),
    "Lantern Court": ((52.08,-3.66), (52.12,-3.66)),
    "Pátio do Choro": ((-25.32,-.15), (-25.36,-.15)),
    "Chartmaker’s Pavilion": ((-8.70,-7.8), (-8.74,-7.8)),
    "Stockholm Ferry Office": ((-14.78,-15.22), (-14.78,-15.18)),
    "Moon Jar Studio": ((-15.7,11.03), (-15.7,11.07)),
    "Feather Press": ((20.98,-1), (21.02,-1)),
    "Colour Works Ink Room": ((20.88,-7.55), (20.92,-7.55)),
    "Quay Sail Loft": ((-20.15,-10.02), (-20.15,-9.98)),
    "Quay Ice House": ((-14.16,17), (-14.12,17)),
    "Atelier du Vélo": ((23.6,16.48), (23.6,16.52)),
    "Indigo Dye Court": ((23.5,-2.82), (23.5,-2.78)),
    "Souk Weaving Room": ((-16.84,.55), (-16.88,.55)),
    "Station Clockmaker": ((-19.98,32.55), (-20.02,32.55)),
    "Station Waiting Room": ((-9.23,34.2), (-9.27,34.2)),
    "Miradouro do Ascensor": ((-15.67,21.55), (-15.63,21.55)),
    "Oficina do Azulejo": ((4.95,2.25), (4.99,2.25)),
    "Padaria do Mercado": ((30.08,-10.7), (30.12,-10.7)),
    "Tram Lane Book Exchange": ((-21.3,-2.43), (-21.3,-2.47)),
    "Sedge Pool Bird Hide": ((4.81,38.92), (4.77,38.92)),
}


# These rooms share a city with a journal landmark. Reach them via their own
# walking guides and keep their downloads distinct from the journal venue.
EXTRA_VISITS = {
    "Quay Ice House": {
        "room": "quay-ice-house", "prefix": "ice-house",
        "approach": [(0,-8),(0,-10.1),(-12.8,-10.1),(-12.8,7.5),(-21.3,7.5)],
        "exit": [(-17.15,14.9),(-16.45,16.37),(-15.35,17),(-14.14,17),(-12.8,17)],
        "headings": {"street": .32},
    },
    "Gyumri Coppersmith": {
        "room": "gyumri-coppersmith", "prefix": "coppersmith",
        "approach": [(0,-8),(-3.3,-8)],
        "exit": [(-6.45,-15.05),(-6.18,-16.1),(-4.7,-16.1),(-3.25,-16.1)],
        "headings": {"street": -2.82},
    },
    "Souk Weaving Room": {
        "room": "souk-weaving-room", "prefix": "weaving-room",
        "start": "#inspect-scenic", "approach": [(-7,-8),(-7,-3.5)],
        "frontThreshold": ((-10.16,-1.75), (-10.12,-1.75)),
        "exit": [(-13.46,-.55),(-15.55,.55),(-16.86,.55),(-18.65,.55),(-22.3,-.95)],
        "headings": {"street": -1.36, "inside": -.39, "exit": 1.30},
    },
    "Station Waiting Room": {
        "room": "station-waiting-room", "prefix": "waiting-room",
        "approach": [(-2,27),(-3.2,29.4)],
        "exit": [(-3.2,33),(-4.15,34.75),(-7.3,34.2),(-9.25,34.2),(-10.55,34.2)],
    },
    "Oficina do Azulejo": {
        "room": "oficina-do-azulejo", "prefix": "tile-studio",
        "approach": [(-3,-12),(-2.5,-6.49),(2.8,-7.25),(4.3,-10),(6,-12),(7.6,-12),(7.6,-3),(5.7,-2.87)],
        "exit": [(.36,1.1),(2.15,2.25),(4.97,2.25),(6.75,2.25)],
        "headings": {"street": -1.10},
    },
    "Padaria do Mercado": {
        "room": "padaria-do-mercado", "prefix": "bakery",
        "approach": [(-3,-12),(6,-12),(13,-12),(18,-8.1)],
        "exit": [(25.55,-7.92),(26.85,-8.55),(27.6,-10.7),(29.4,-10.7),(31.1,-10.7)],
        "headings": {"inside": .64},
    },
    "Colour Works Ink Room": {
        "room": "colour-mixing-room", "prefix": "colour-works",
        "start": "#inspect-scenic", "approach": [(14.7,2.5),(14.7,-17.3)],
        "frontThreshold": ((19.12,-14.38), (19.12,-14.42)),
        "exit": [(19.34,-10.4),(19.36,-7.55),(20.9,-7.55),(22.46,-7.55),(23.35,-3.73)],
        "headings": {"street": .085, "inside": -.60, "exit": -2.57},
    },
    "Sedge Pool Bird Hide": {
        "room": "sedge-pool-bird-hide", "prefix": "bird-hide",
        "start": "#inspect-place", "approach": [],
        "frontThreshold": ((7.8,35.02), (7.8,34.98)),
        "exit": [(7.8,38.92),(4.79,38.92),(2,38.92),(.2,36.8)],
        "headings": {"street": .19, "inside": 0, "exit": 1.14},
    },
    "Tram Lane Book Exchange": {
        "room": "book-exchange", "prefix": "book-exchange",
        "approach": [(-13.55,20.2),(-13.55,14.85),(-22.1,14.85)],
    },
    "Stockholm Ferry Office": {
        "room": "stockholm-ferry-office", "prefix": "ferry-office",
        "approach": [(-10,-17.75)],
        "exit": [(-14.85,-17.85),(-14.78,-15.2),(-14.78,-13.65)],
        "headings": {"inside": -1.5},
    },
}


def check_volume(page, place):
    visit = EXTRA_VISITS.get(place, {})
    thresholds = [SIDE_THRESHOLDS[place]]
    if "frontThreshold" in visit:
        thresholds.append(visit["frontThreshold"])
    result = page.evaluate("""async ([roomId, thresholds]) => {
        const {locatePostcardPlaces} = await import('/postcard-places.js');
        const {journalPlaceForWorld} = await import('/field-journal.js');
        const layout = window.postcardLayout, landmark = window.postcardLandmark;
        const active = locatePostcardPlaces(layout, landmark);
        const [x,y,z] = window.postcardPose;
        const id = roomId ?? journalPlaceForWorld(layout.world).room;
        const earlier = {...layout, rooms:layout.rooms.filter(room=>room.id!==id)};
        const sideCaption = ([x,z]) => active({x,y,z}) ?? null;
        return [thresholds.map(pair => pair.map(sideCaption)), active({x,y:y+.3,z}),
                active({x,y:y-.4,z}) ?? null, active({x,y:y+7,z}) ?? null,
                locatePostcardPlaces(earlier,landmark)({x,y,z}) ?? null];
    }""", [visit.get("room"), thresholds])
    assert result == [[[place, None]] * len(thresholds), place, None, None, None], (place, result)


def walk(page, dest):
    page.locator("#inspect-view").focus()
    # Sample and release keys on the same browser frame. Under software rendering
    # a Playwright round trip can span several strides and skip the stop entirely.
    pose = page.evaluate("""async ([tx, tz]) => {
      const view = document.querySelector('#inspect-view');
      const frame = () => new Promise(resolve => requestAnimationFrame(resolve));
      const held = new Set();
      function setKey(code, down) {
        if (held.has(code) === down) return;
        if (down) held.add(code);
        else held.delete(code);
        view.dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', {code, bubbles:true}));
      }
      const release = () => { for (const key of held) setKey(key, false); };
      const deadline = performance.now() + 24000;
      try {
        while (performance.now() < deadline) {
          const [x, , z, yaw] = window.postcardPose;
          const dx = tx - x, dz = tz - z, distance = Math.hypot(dx, dz);
          if (distance < .20) {
            release();
            await frame();
            await frame();
            const [atX, , atZ] = window.postcardPose;
            if (Math.hypot(atX - tx, atZ - tz) < .25) return null;
            continue;
          }
          const forward = (dx * Math.sin(yaw) + dz * Math.cos(yaw)) / distance;
          const right = (dx * Math.cos(yaw) - dz * Math.sin(yaw)) / distance;
          setKey('KeyC', distance < 1);
          setKey('KeyW', forward > .40);
          setKey('KeyS', forward < -.40);
          setKey('KeyD', right > .40);
          setKey('KeyA', right < -.40);
          await frame();
        }
        return window.postcardPose;
      } finally {
        release();
      }
    }""", dest)
    assert pose is None, f"Could not walk to {dest}; feet {pose}"


def face(page, heading):
    page.locator("#inspect-view").focus()
    settled = page.evaluate("""async goal => {
        const view = document.querySelector('#inspect-view');
        const angle = () => Math.atan2(Math.sin(goal - postcardPose[3]), Math.cos(goal - postcardPose[3]));
        const distance = angle();
        if (Math.abs(distance) <= .10) return true;
        const direction = Math.sign(distance);
        const code = direction > 0 ? 'ArrowRight' : 'ArrowLeft';
        view.dispatchEvent(new KeyboardEvent('keydown', {code, bubbles:true}));
        const deadline = performance.now() + 8000;
        try {
            while (performance.now() < deadline) {
                await new Promise(requestAnimationFrame);
                if (direction * angle() <= .10) return Math.abs(angle()) < .15;
            }
            return false;
        } finally {
            view.dispatchEvent(new KeyboardEvent('keyup', {code, bubbles:true}));
        }
    }""", heading)
    assert settled, (heading, page.evaluate("postcardPose"))


def ready(page, world):
    page.wait_for_function("""world => window.postcardWorld === world &&
        !document.querySelector('#inspect-postcard').disabled""", arg=world)


def travel(page, world):
    page.locator("#journal-toggle").click()
    page.locator(f'button[data-destination="{world}"]').click()
    ready(page, world)


def open_archive(page, world, place):
    page.locator("#inspect-close").click()
    if not page.locator(f'#world option[value="{world}"]').count():
        page.locator("#world-archive").click()
    page.locator("#world").select_option(world)
    page.locator("#inspect-lobby").click()
    ready(page,world)
    assert page.locator("#inspect-place").inner_text() == "Visit " + place


def image_from_page(encoded):
    return Image.open(io.BytesIO(base64.b64decode(encoded.split(",", 1)[1]))).convert("RGB")


def download_journal_copy(page, original, activate):
    button = page.get_by_role("button", name="Download PNG", exact=True)
    with page.expect_download() as pending:
        activate(button)
    copy = pending.value
    assert copy.failure() is None
    assert copy.suggested_filename == f"arda-{original['world']}-postcard.png"
    assert hashlib.sha256(copy.path().read_bytes()).hexdigest() == original["sha256"]
    assert page.locator("#postcard-preview").is_visible()
    return copy.suggested_filename


def download(page, world, place, path, trigger=None):
    with page.expect_download() as pending:
        if trigger is None:
            page.locator("#inspect-postcard").click()
        else:
            trigger()
    file = pending.value
    assert file.suggested_filename == f"arda-{world}-postcard.png" and file.failure() is None
    file.save_as(path)
    frame = image_from_page(page.evaluate("postcardSource"))
    actual = Image.open(path)
    assert actual.format == "PNG"
    actual = actual.convert("RGB")
    w, h = frame.size
    pasted = actual.crop((0, 0, w, h))
    assert ImageChops.difference(frame, pasted).getbbox() is None
    footer = max(38, math.floor(w * .052 + .5))
    extension = max(21, math.floor(footer * .5 + .5)) if place else 0
    assert actual.size == (w, h + footer + extension), (path.name, actual.size, place, page.evaluate("postcardCapturedPose"), page.evaluate("postcardText"))
    city = page.locator("#inspect-title").inner_text().removeprefix("Explore ")
    text = page.evaluate("postcardText")
    assert [t[0] for t in text] == ["ARDA", city] + ([place] if place else []), (text, place)
    # Both city and brand rows must match the original city-only footer,
    # including text metrics and colors, wherever the new line is absent.
    reference = image_from_page(page.evaluate("""([w,h,city]) => {
      const c = document.createElement('canvas'); c.width=w; c.height=h;
      const p=c.getContext('2d'), inset=Math.round(h*.45);
      p.fillStyle='#22282b';p.fillRect(0,0,w,h);p.textBaseline='middle';
      p.font='bold '+Math.round(h*.29)+'px sans-serif';p.textAlign='right';p.fillStyle='#99dcce';
      p.fillText('ARDA',w-inset,h/2);
      const brand=p.measureText('ARDA').width;
      p.font='600 '+Math.round(h*.45)+'px Georgia, serif';p.textAlign='left';p.fillStyle='#fff8e8';
      p.fillText(city,inset,h/2,Math.max(1,w-3*inset-brand));return c.toDataURL();
    }""", [w, footer, city]))
    if not place:
        assert ImageChops.difference(reference, actual.crop((0, h, w, h + footer))).getbbox() is None
    else:
        assert text[2][1] > text[1][1]
        lower = actual.crop((0, math.ceil((text[1][1] + text[2][1]) / 2), w, actual.height))
        assert ImageChops.difference(lower, Image.new("RGB", lower.size, (34, 40, 43))).getbbox()
    return {"file":path.name, "world":world, "caption":place, "frame":[w,h], "exactFrame":True,
            "pose":page.evaluate("postcardCapturedPose"), "sha256":hashlib.sha256(path.read_bytes()).hexdigest()}


def check_footbridge(page, renderer, out):
    world, place = "saffron-tideworks", "Salt Pan Footbridge"
    open_archive(page,world,place)
    journal_before = page.locator("#journal-progress").inner_text()
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]+16.5,postcardPose[2]+12)<.02")
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    assert abs(math.remainder(page.evaluate("postcardPose[3]") + math.pi/2, math.tau)) < .02
    records = []
    samples = [
        (-16.5,"east-bank",False), (-23,"east-ramp",False), (-30.5,"deck",True),
        (-38,"west-ramp",False), (-44,"west-bank",False), (-38,None,False),
        (-30.5,"deck-return",True), (-23,None,False), (-16.5,None,False),
    ]
    for target, label, on_deck in samples:
        walk(page,(target,-12))
        x,y,_,_ = page.evaluate("postcardPose")
        ground = max(0, min(2, (x + 41)/3, (-20 - x)/3))
        assert abs(y - ground) < .005, (x,y,ground)
        if label == "west-bank":
            face(page, math.pi / 2)
        actual = page.evaluate("""async () => {
            const {locatePostcardPlaces} = await import('/postcard-places.js');
            const [x,y,z] = postcardPose;
            return locatePostcardPlaces(postcardLayout,postcardLandmark)({x,y,z}) ?? null;
        }""")
        assert actual == (place if on_deck else None), (x,y,actual)
        if label:
            records.append(download(page,world,actual,out/("footbridge-"+label+".png")))
        if label == "deck":
            # Check both level endpoints, both rail edges, the apron under the
            # platform, and old layouts that lack the deck surface or room.
            bounds = page.evaluate("""async () => {
                const {locatePostcardPlaces} = await import('/postcard-places.js');
                const at = locatePostcardPlaces(postcardLayout,postcardLandmark);
                const removedRoom = {...postcardLayout,rooms:postcardLayout.rooms.filter(r=>r.id!=='salt-pan-footbridge')};
                const removedDeck = {...postcardLayout,walkSurfaces:postcardLayout.walkSurfaces.filter(s=>s.startY!==s.endY)};
                return [
                    ...[-35.02,-35,-34.98,-26.02,-26,-25.98].map(x=>at({x,y:2,z:-12}) ?? null),
                    ...[-13.82,-13.78,-10.22,-10.18].map(z=>at({x:-30.5,y:2,z}) ?? null),
                    ...[0,1.7,2.3].map(y=>at({x:-30.5,y,z:-12}) ?? null),
                    ...[removedRoom,removedDeck].map(map=>locatePostcardPlaces(map,postcardLandmark)({x:-30.5,y:2,z:-12}) ?? null)
                ];
            }""")
            assert bounds == [None,place,place,place,place,None,None,place,place,None,
                              None,None,None,None,None], bounds
            records[-1]["deckEdgesHeightAndArchiveChecks"] = True
    page.locator("#inspect-scenic").click()
    records.append(download(page,world,"Tide tracing drum",out/"footbridge-drum.png"))
    assert page.locator("#journal-progress").inner_text() == journal_before
    print(f"PASS {renderer} {place}",flush=True)
    return records


def check_carrier(page, renderer, out):
    world, place = "kestrel-cableway", "Parked Inspection Carrier"
    open_archive(page,world,place)
    journal_before = page.locator("#journal-progress").inner_text()
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-28.1,postcardPose[2]-9.2)<.02")
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    records = []
    stops = [
        (28.1,7.1,0,"south-yard",None), (28.1,11.3,0,"south-plate",None),
        (28.1,14.2,-2.143944,"west-window",place), (27.23,12.74,.97,"folding-seat",place),
        (28.1,14.2,None,None,place), (28.1,17.1,math.pi,"north-plate",None),
        (28.9,21,-2.96,"north-yard",None), (28.1,17.1,None,None,None),
        (28.1,14.2,math.pi,"return",place), (28.1,11.3,None,None,None), (28.1,9.2,None,None,None),
    ]
    for x,z,heading,label,caption in stops:
        walk(page,(x,z))
        _,feet,at_z,_ = page.evaluate("postcardPose")
        expected = max(0, min(.24, (at_z-10.7)*.2, (17.7-at_z)*.2))
        assert abs(feet-expected) < .005, (at_z,feet,expected)
        if heading is not None:
            face(page,heading)
        if label:
            records.append(download(page,world,caption,out/("carrier-"+label+".png")))
        if label == "west-window":
            result = page.evaluate("""async () => {
                const {locatePostcardPlaces} = await import('/postcard-places.js');
                const layout=postcardLayout;
                const caption = locatePostcardPlaces(layout,postcardLandmark);
                const earlier = {...layout,rooms:layout.rooms.filter(r=>r.id!=='parked-inspection-carrier')};
                const groundOnly = {...layout,walkSurfaces:[]};
                const floor = {x:28.1,y:.24,z:14.2};
                return [
                    ...[11.88,11.9,11.92,16.48,16.5,16.52].map(z=>caption({...floor,z}) ?? null),
                    ...[26.29,26.31,29.89,29.91].map(x=>caption({...floor,x}) ?? null),
                    ...[0,.20,.28,.75].map(y=>caption({...floor,y}) ?? null),
                    ...[earlier,groundOnly].map(map=>locatePostcardPlaces(map,postcardLandmark)(floor) ?? null)
                ];
            }""")
            assert result == [None,None,place,place,None,None,None,place,place,None,
                              None,None,None,None,None,None], result
            records[-1]["carrierDoorsFloorAndArchiveChecks"] = True
            # Drive into the seat and the observation guard from the aisle.
            for direction, stop_x in [(math.pi/2,28.55),(-math.pi/2,26.75)]:
                face(page,direction)
                page.keyboard.down("ArrowUp")
                try:
                    page.wait_for_function("x => Math.abs(postcardPose[0]-x)<.025", arg=stop_x)
                    page.wait_for_timeout(180)
                finally:
                    page.keyboard.up("ArrowUp")
                at_x,y,_,_ = page.evaluate("postcardPose")
                assert abs(at_x-stop_x) < .025 and abs(y-.24) < .005
    page.locator("#inspect-scenic").click()
    records.append(download(page,world,"Haul-rope splice",out/"carrier-splice.png"))
    assert page.locator("#journal-progress").inner_text() == journal_before
    print(f"PASS {renderer} {place}", flush=True)
    return records


def check_rain_motion(page):
    page.emulate_media(reduced_motion="no-preference")
    try:
        page.evaluate("""async () => {
            const {worldScene} = await import('/assets/worlds/cloudbell-conservatory/scene.js');
            const {rainChainDrops} = await import('/assets/worlds/cloudbell-conservatory/rain-chain-vessels.js');
            const bowl = rainChainDrops.at(-1);
            window.rainFrame = ms => worldScene.viewFaces(bowl, 1.62, {now:ms, yaw:0});
            const heights = rainChainDrops.map(() => new Set());
            const ringSizes = new Set();
            for (let ms=0; ms<3000; ms+=40) {
                for (const face of rainFrame(ms)) {
                    const ys = face.points.map(p => p[1]);
                    const y = (Math.min(...ys) + Math.max(...ys)) / 2;
                    const gap = rainChainDrops.findIndex(g => g.bottom < y && y < g.top);
                    if (gap >= 0 && Math.max(...ys) > Math.min(...ys)) heights[gap].add(y);
                    if (Math.abs(y-bowl.bottom) < .015 && Math.max(...ys) === Math.min(...ys)) {
                        ringSizes.add(Math.max(...face.points.map(([x,,z]) => Math.hypot(x-bowl.x,z-bowl.z))));
                    }
                }
            }
            if (heights.length !== 3 || heights.some(h => h.size < 2) || ringSizes.size < 3)
                throw Error('Expected moving water in each cup gap and spreading rings on the bowl');
        }""")
        page.emulate_media(reduced_motion="reduce")
        assert page.evaluate("rainFrame(120).length > 0 && JSON.stringify(rainFrame(120)) === JSON.stringify(rainFrame(900))")
    finally:
        page.emulate_media(reduced_motion="null")


def ground_caption(page):
    return page.evaluate("""async () => {
        const {locatePostcardPlaces} = await import('/postcard-places.js');
        const [x,y,z] = postcardPose;
        return [y,locatePostcardPlaces(postcardLayout,postcardLandmark)({x,y,z}) ?? null];
    }""")


def check_court_edges(page, place, room_id, module, export, solids, standing, edge_count=8):
    result = page.evaluate("""async ([roomId,module,exportName,solids,standing]) => {
        const {locatePostcardPlaces} = await import('/postcard-places.js');
        const outline = (await import(module))[exportName];
        const layout=postcardLayout, at=locatePostcardPlaces(layout,postcardLandmark);
        const earlier={...layout,rooms:layout.rooms.filter(r=>r.id!==roomId)};
        const edges=outline.map(([ax,az],i)=>{
            const [bx,bz]=outline[(i+1)%outline.length];
            const dx=bx-ax,dz=bz-az,length=Math.hypot(dx,dz);
            return [-.02,0,.02].map(n=>at({x:(ax+bx)/2+dz*n/length,
                y:0,z:(az+bz)/2-dx*n/length}) ?? null);
        });
        const [x,z]=standing;
        return [edges,solids.map(([x,z])=>at({x,y:0,z}) ?? null),[-.1,.1].map(y=>at({x,y,z}) ?? null),
            locatePostcardPlaces(earlier,postcardLandmark)({x,y:0,z}) ?? null];
    }""", [room_id,module,export,solids,standing])
    assert result == [[[None,None,place]]*edge_count,[None]*len(solids),[None,None],None], (place,result)


def check_rain_court(page, renderer, out):
    world, place = "cloudbell-conservatory", "Rain Chain Court"
    open_archive(page,world,place)
    journal_before = page.locator("#journal-progress").inner_text()
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-21.8,postcardPose[2]-13.5)<.02")
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    records = []
    stops = [
        (21.8,13.5,-.75,"south",None), (20.1,16.05,-.87,"cups",place),
        (18.9,18.5,None,None,place), (18.36,20.15,.75,"cistern",place),
        (18.4,22.1,-.12,"trough",place), (18.8,23.8,None,None,place),
        (20.9,25.65,None,None,place), (21.5,27.4,None,None,place),
        (21.7,30.7,-2.67,"north",None), (23.95,28.8,None,None,None),
        (22.9,28.6,-2.55,"return",place), (21.5,27.4,None,None,place),
        (20.9,25.65,None,None,place), (18.8,23.8,None,None,place),
        (18.8,22,None,None,place), (18.7,20.3,None,None,place),
        (18.9,18.5,None,None,place), (20.1,16,None,None,place), (21.8,13.5,None,None,None),
    ]
    for x,z,heading,label,expected in stops:
        walk(page,(x,z))
        actual = ground_caption(page)
        assert actual == [0,expected], (x,z,actual)
        if label:
            face(page,heading)
            records.append(download(page,world,expected,out/("rain-court-"+label+".png")))
        if label == "cups":
            check_court_edges(page, place, "rain-chain-court",
                              "/assets/worlds/cloudbell-conservatory/rain-court-outline.js", "rainCourtOutline",
                              [[16.6,19.1],[21.3,23.3],[17.8,27]], [18.8,22])
            records[-1]["courtPavingVesselsAndArchiveChecks"] = True
    page.locator("#inspect-scenic").click()
    records.append(download(page,world,"Fog chimes",out/"rain-court-chimes.png"))
    check_rain_motion(page)
    assert page.locator("#journal-progress").inner_text() == journal_before
    print(f"PASS {renderer} {place}", flush=True)
    return records


def check_obscura(page, renderer, out):
    world, place = "opal-viaduct", "Viaduct Camera Obscura"
    open_archive(page,world,place)
    journal_before = page.locator("#journal-progress").inner_text()
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-24,postcardPose[2]-17.1)<.02")
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    records = []
    stops = [
        (24,13.75,0,"south",None), (24,18.4,None,None,None), (24,19.34,0,"south-screen",place),
        (24,19.83,None,None,place),
        (22.05,19.83,None,None,place), (22.05,20.83,None,None,place), (23.32,21.6,None,None,place),
        (22.85,22.42,-math.pi/2,"table",place), (23.4,22.55,None,None,place),
        (22.8,24.4,None,None,place), (22.75,25.2,None,None,place), (20.5,25.2,None,None,place),
        (20.5,26.8,None,None,None), (20.96,28.95,0,"arcade",None),
        (20,30.4,3.02,"north",None), (20.5,26.8,None,None,None), (20.5,25.65,math.pi,"north-screen",place),
        (20.5,25.2,None,None,place),
        (22.75,25.2,None,None,place), (22.8,24.4,None,None,place), (23.4,22.55,None,None,place),
        (23.32,21.6,None,None,place), (22.05,20.83,None,None,place), (22.05,19.83,None,None,place),
        (24,19.83,None,None,place), (24,17.1,None,None,None),
    ]
    barriers = {"south-screen": (0,2,20.13), "table": (-math.pi/2,0,22.26),
                "north-screen": (math.pi,2,24.74)}
    for x,z,heading,label,expected in stops:
        walk(page,(x,z))
        caption = ground_caption(page)
        assert caption == [0,expected], (x,z,caption)
        if label:
            face(page,heading)
            records.append(download(page,world,expected,out/("obscura-"+label+".png")))
        if label == "table":
            bounds = page.evaluate("""async () => {
                const {locatePostcardPlaces} = await import('/postcard-places.js');
                const layout=postcardLayout, at=locatePostcardPlaces(layout,postcardLandmark);
                const earlier={...layout,rooms:layout.rooms.filter(room=>room.id!=='viaduct-camera-obscura')};
                return [
                    ...[18.98,19,19.02].map(z=>at({x:24,y:0,z}) ?? null),
                    ...[25.98,26,26.02].map(z=>at({x:20.5,y:0,z}) ?? null),
                    ...[18.08,18.12,26.88,26.92].map(x=>at({x,y:0,z:22.5}) ?? null),
                    ...[[20.96,22.42],[24.98,20.67],[19.92,24.2],[20.5,19.02],[24,25.98],[20.96,31.25]]
                        .map(([x,z])=>at({x,y:0,z}) ?? null),
                    ...[-.1,.3,3.36].map(y=>at({x:23.4,y,z:22.55}) ?? null),
                    locatePostcardPlaces(earlier,postcardLandmark)({x:23.4,y:0,z:22.55}) ?? null
                ];
            }""")
            assert bounds == [None,None,place,place,None,None,None,place,place,None,
                              None,None,None,None,None,None,None,place,None,None], bounds
            records[-1]["obscuraDoorsScreensAndArchiveChecks"] = True
        if label in barriers:
            direction, axis, limit = barriers[label]
            face(page,direction)
            page.keyboard.down("ArrowUp")
            try:
                page.wait_for_function("([i,v]) => Math.abs(postcardPose[i]-v)<.025",arg=[axis,limit])
                page.wait_for_timeout(180)
            finally:
                page.keyboard.up("ArrowUp")
            assert abs(page.evaluate("postcardPose")[axis]-limit) < .025, label
            walk(page,(x,z))
    page.locator("#inspect-scenic").click()
    records.append(download(page,world,"Bridge bearing",out/"obscura-bearing.png"))
    assert page.locator("#journal-progress").inner_text() == journal_before
    print(f"PASS {renderer} {place}", flush=True)
    return records


def check_tracing_yard(page, renderer, out):
    world, place = "opal-viaduct", "Arch Tracing Yard"
    open_archive(page, world, "Viaduct Camera Obscura")
    page.get_by_role("button", name="Visit " + place, exact=True).click()
    assert ground_caption(page) == [0, None]
    for point in [(18.2, 10.68), (19.22, 10.68), (22, 11.55)]:
        walk(page, point)
    face(page, math.pi)
    assert ground_caption(page) == [0, place]
    records = [download(page, world, place, out/"tracing-bench.png")]
    for point in [(23.85, 11.62), (23.85, 12.4), (23.85, 13.46)]:
        walk(page, point)
    face(page, math.pi)
    assert ground_caption(page) == [0, None]
    records.append(download(page, world, None, out/"tracing-north-gate.png"))
    print(f"PASS {renderer} {place}", flush=True)
    return records


def check_endpaper_court(page, renderer, out):
    world, place = "cinder-library", "Marbled Endpaper Court"
    open_archive(page,world,place)
    progress = page.locator("#journal-progress").inner_text()
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-8.8,postcardPose[2]-20)<.02")
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    records = []
    stops = [
        (8.8,20,-1.107,"approach",None), (6.3,20.4,None,None,place),
        (4.4,19.7,0,"bath",place), (2,20.7,None,None,place),
        (.05,22.15,-.10,"west-print",place), (1.7,23.35,None,None,place),
        (2,24.1,.64,"north-print",place), (1.99,25.62,None,None,place),
        (1,27.1,None,None,place), (1,29.2,math.pi,"yard",None),
        (1,27.1,None,None,place), (1.99,25.62,None,None,place), (2,24.1,None,None,place),
        (1.7,23.35,None,None,place), (2,20.7,None,None,place), (6.3,20.4,None,None,place),
        (8.8,20,None,None,None), (11,20,None,None,None), (14.3,20,-.85,"bindery",None),
    ]
    for x,z,heading,label,expected in stops:
        walk(page,(x,z))
        actual = ground_caption(page)
        assert actual == [0,expected], (x,z,actual)
        if label:
            face(page,heading)
            records.append(download(page,world,expected,out/("endpaper-"+label+".png")))
        if label == "bath":
            check_court_edges(page, place, "marbled-endpaper-court",
                              "/assets/worlds/cinder-library/endpaper-court-outline.js", "endpaperCourtOutline",
                              [[4.4,22.2],[-.6,24.8],[4.1,26.6]], [1.7,23.35])
            records[-1]["courtPavingRacksAndArchiveChecks"] = True
    page.locator("#inspect-scenic").click()
    records.append(download(page,world,"Bindery sewing frame",out/"endpaper-sewing-frame.png"))
    assert page.locator("#journal-progress").inner_text() == progress
    print(f"PASS {renderer} {place}", flush=True)
    return records


def magnified_postcard(page, world, place, path, pose):
    wide = image_from_page(page.evaluate("postcardSource"))
    magnify = page.locator("#inspect-magnify")
    magnify.click()
    assert magnify.get_attribute("aria-pressed") == "true"
    closeup = download(page,world,place,path)
    # Both renderers redraw geometry at 2×. Downsample to compare the composition across edge sampling.
    sample_size = (96,64)
    enlarged = image_from_page(page.evaluate("postcardSource")).resize(sample_size,Image.Resampling.BILINEAR)
    w,h = wide.size
    def error(box):
        reference = wide.resize(sample_size,Image.Resampling.BILINEAR,box=box)
        return sum(ImageStat.Stat(ImageChops.difference(reference,enlarged)).mean)/3
    original_error = error(None)
    crop_error = error((w/4,h/4,3*w/4,3*h/4))
    # SoloCamera normalizes yaw on every idle frame; atan2 can move it by a few floating-point units.
    heading_delta = math.remainder(closeup["pose"][3] - pose[3], math.tau)
    assert closeup["pose"][:3] == pose[:3] and abs(heading_delta) < 1e-12, (pose,closeup["pose"])
    assert crop_error < .4 * original_error, (crop_error,original_error)
    magnify.click()
    assert magnify.get_attribute("aria-pressed") == "false"
    return closeup, crop_error


def check_glaze_yard(page, renderer, out):
    world, place = "kiln-arcade", "Glaze Test Yard"
    open_archive(page,world,place)
    progress = page.locator("#journal-progress").inner_text()
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-12,postcardPose[2]-18)<.02")
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    records = []
    stops = [
        (12,18,.48,"approach",None), (14,19.56,0,"greenware",place), (16.25,20.5,None,None,place),
        (18.65,21.45,0,"fired",place), (18.65,23.18,0,"green",place),
        (16.4,23.25,None,None,place), (16,23.65,None,None,place), (16,25.85,None,None,place),
        (16.1,27,None,None,place), (17.05,27.85,-1.86,"sagger",place), (17.7,29.3,-2.14,"north",None),
        (16.1,27,None,None,place), (16,25.85,None,None,place), (16,23.65,None,None,place),
        (16.4,23.25,None,None,place), (16.25,20.5,None,None,place), (14.05,19.6,None,None,place),
        (12,18,None,None,None), (10,16,None,None,None), (0,16,None,None,None),
        (0,12,None,None,None), (0,6,math.pi,"hall",None),
    ]
    for x,z,heading,label,expected in stops:
        walk(page,(x,z))
        actual = ground_caption(page)
        assert actual == [0,expected], (x,z,actual)
        if label:
            face(page,heading)
            records.append(download(page,world,expected,out/("glaze-"+label+".png")))
        if label == "greenware":
            check_court_edges(page, place, "glaze-test-yard", "/assets/worlds/kiln-arcade/glaze-yard-outline.js",
                              "glazeYardOutline", [[14,21.8],[18.65,24.9],[14.1,27]], [16.4,23.25], edge_count=9)
            records[-1]["glazeYardEdgesSolidsAndArchiveChecks"] = True
        if label == "green":
            closeup, error = magnified_postcard(page,world,place,out/"glaze-green-2x.png",records[-1]["pose"])
            closeup["greenTileCenteredCropError"] = error
            records.append(closeup)
    page.locator("#inspect-scenic").click()
    records.append(download(page,world,"Firing cone rack",out/"glaze-cones.png"))
    assert page.locator("#journal-progress").inner_text() == progress
    print(f"PASS {renderer} {place}", flush=True)
    return records


def check_seed_exchange(page, renderer, out):
    world, place = "rain-gardens", "Seed Exchange"
    open_archive(page,world,place)
    progress = page.locator("#journal-progress").inner_text()
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-23,postcardPose[2]-15)<.02")
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    records = []
    stops = [
        (23,15,1.038,"approach",None), (26.35,12.86,.276,"cabinet",place),
        (28.3,11.1,.735,"beds",place), (27.75,15.2,None,None,place), (27.75,16.06,0,"packet",place),
        (29.35,15.4,None,None,place), (29.7,14.55,2.1,"calendula",place), (32,14.55,None,None,place),
        (35.95,14.55,-.95,"cornflower",place), (35.95,18.55,None,None,place),
        (33.4,18.5,-.206,"cosmos",place), (30.15,19,None,None,place), (29.9,20.8,None,None,place),
        (29.9,23.1,None,None,place), (32,24.7,3.1,"north",None),
        (29.9,23.1,None,None,place), (29.9,20.8,None,None,place), (30.15,19,None,None,place),
        (32.2,18.55,None,None,place), (35.95,18.55,None,None,place), (35.95,14.55,None,None,place),
        (32,14.55,None,None,place), (29.35,15.4,None,None,place), (27.75,15.2,None,None,place),
        (26.4,15.3,None,None,place), (23,15,None,None,None), (8,15,None,None,None),
        (8,8,None,None,None), (8,3,-math.pi/2,"seed-hall",None), (0,3,None,None,None),
        (-7,3,None,None,None), (-7,-3,-math.pi/2,"measuring-hall",None),
    ]
    for x,z,heading,label,expected in stops:
        walk(page,(x,z))
        actual = ground_caption(page)
        assert actual == [0,expected], (x,z,actual)
        if label:
            face(page,heading)
            records.append(download(page,world,expected,out/("exchange-"+label+".png")))
        if label == "cabinet":
            check_court_edges(page,place,"seed-exchange","/assets/worlds/rain-gardens/exchange-yard-outline.js",
                              "seedExchangeOutline",[[27.75,17.8],[33,12.6],[33,16.65],[33,20.7]], [29.35,15.4])
            records[-1]["seedExchangeEdgesBedsAndArchiveChecks"] = True
        if label == "packet":
            closeup, error = magnified_postcard(page,world,place,out/"exchange-packet-2x.png",records[-1]["pose"])
            closeup["seedPacketCenteredCropError"] = error
            records.append(closeup)
    page.locator("#inspect-scenic").click()
    records.append(download(page,world,"Rainfall stilling well",out/"exchange-well.png"))
    assert page.locator("#journal-progress").inner_text() == progress
    print(f"PASS {renderer} {place}", flush=True)
    return records


def check_core_gallery(page, renderer, out):
    world, place = "salt-archive", "Core Gallery"
    open_archive(page,world,place)
    progress = page.locator("#journal-progress").inner_text()
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-12,postcardPose[2]-19.5)<.02")
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    records = []
    stops = [
        (12,19.5,-1.009,"approach",None), (6.6,15.4,0,"cores",None),
        (9.7,20.75,0,"three",place), (6.6,20.55,0,"two",place), (3.5,20.75,0,"one",place),
        (2.05,21.3,None,None,place), (2.03,24.3,None,None,place), (3.45,24.75,None,None,place),
        (6.6,24.75,None,None,place), (6.6,23.96,0,"mark-two",place),
        (9.85,25.05,None,None,place), (11.1,24.6,None,None,place), (12.12,22.25,-.89,"section",place),
        (10.78,25.09,None,None,place), (10.6,27.1,None,None,place), (10.6,29.2,math.pi,"north",None),
        (10.6,27.1,None,None,place), (9.85,25.05,None,None,place), (6.6,24.75,None,None,place),
        (3.45,24.75,None,None,place), (2.03,24.3,None,None,place), (2.05,21.3,None,None,place),
        (3.5,20.75,None,None,place), (6.6,20.75,None,None,place), (9.7,20.75,None,None,place),
        (12,19.5,None,None,None), (13,16,None,None,None), (18,16,None,None,None), (18,5,None,None,None),
        (12,5,None,None,None), (-6,5,math.pi/2,"imprint-hall",None),
        (-6,0,None,None,None), (-6,-5,math.pi/2,"sample-hall",None),
    ]
    for x,z,heading,label,expected in stops:
        walk(page,(x,z))
        actual = ground_caption(page)
        assert actual == [0,expected], (x,z,actual)
        if label:
            face(page,heading)
            records.append(download(page,world,expected,out/("core-"+label+".png")))
        if label == "three":
            check_court_edges(page,place,"core-gallery","/assets/worlds/salt-archive/core-gallery-outline.js",
                              "coreGalleryOutline", [[3.5,22.9],[6.6,22.9],[9.7,22.9],[6.6,26.8]], [6.6,20.75])
            records[-1]["galleryEdgesCoresAndArchiveChecks"] = True
        if label in ("two","mark-two"):
            path = out/("core-"+label+"-2x.png")
            closeup, error = magnified_postcard(page,world,place,path,records[-1]["pose"])
            closeup["coreCenteredCropError"] = error
            records.append(closeup)
    page.locator("#inspect-scenic").click()
    records.append(download(page,world,"Halite specimen case",out/"core-halite.png"))
    assert page.locator("#journal-progress").inner_text() == progress
    print(f"PASS {renderer} {place}", flush=True)
    return records


def check_channel_surfaces(page, place):
    # The real north/south seams are at -19 and -22. The deck edges are 0.825 m from the centre.
    samples = [(-26.1,-23.36,0),(-26.1,-23.2,0),(-26.1,-22.9,.06),(-26.1,-22.6,.12),
               (-26.1,-22,.24),(-26.1,-20.5,.24),(-26.1,-19,.24),(-26.1,-18.7,.18),
               (-26.1,-18.4,.12),(-26.1,-17.8,0),(-26.1,-17.55,0),
               (-25.285,-22.6,.12),(-25.265,-22.6,0),(-26.915,-18.4,.12),(-26.935,-18.4,0)]
    results = page.evaluate("""async samples=>{
        const {locatePostcardPlaces}=await import('/postcard-places.js');
        const at=locatePostcardPlaces(postcardLayout,postcardLandmark);
        const previous={...postcardLayout,rooms:postcardLayout.rooms.filter(r=>r.id!=='float-gauging-channel'),
                        walkSurfaces:[]};
        const old=locatePostcardPlaces(previous,postcardLandmark);
        return samples.map(([x,z,h])=>[...[-.06,0,.06].map(d=>at({x,y:h+d,z}) ?? null),old({x,y:h,z}) ?? null]);
    }""", samples)
    assert results == [[None,place,None,None]]*len(samples), results
    outside = page.evaluate("""async () => {
        const {locatePostcardPlaces}=await import('/postcard-places.js');
        const at=locatePostcardPlaces(postcardLayout,postcardLandmark);
        return [[-18,-16],[-22,-26]].map(([x,z])=>at({x,z,y:0}) ?? null);
    }""")
    assert outside == [None,None], outside


def check_float_channel(page, renderer, out):
    world, place = "tideglass-works", "Float Gauging Channel"
    open_archive(page,world,place)
    progress = page.locator("#journal-progress").inner_text()
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]+26.1,postcardPose[2]+30.5)<.02")
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    records = []
    stops = [
        (-26.1,-30.5,0,"approach",None), (-29.14,-27.1,.055,"low",place),
        (-26.1,-25.1,None,None,place), (-23.03,-26.8,.06,"high",place),
        (-26.1,-25.1,None,None,place), (-26.1,-23.4,None,None,place),
        (-26.1,-22.6,0,"south-ramp",place), (-26.1,-21.4,None,None,place),
        (-26.1,-20.1,-1.91,"bridge-low",place), (-26.1,-20.1,1.91,"bridge-high",place),
        (-26.1,-19.7,None,None,place), (-26.1,-18.4,math.pi,"north-ramp",place),
        (-26.1,-17.6,None,None,place), (-23.1,-16.7,None,None,place), (-18,-16,-1.92,"quay",None),
        (-23.1,-16.7,None,None,place), (-26.1,-17.6,None,None,place), (-26.1,-18.4,None,None,place),
        (-26.1,-19.7,None,None,place), (-26.1,-20.5,None,None,place), (-26.1,-21.4,None,None,place),
        (-26.1,-22.6,None,None,place), (-26.1,-23.4,None,None,place), (-29.15,-24.45,None,None,place),
        (-26.1,-25.1,None,None,place), (-23.05,-24.45,None,None,place), (-21.65,-26.4,-.76,"slipway",None),
        (-17,-26,None,None,None), (-17,-16,None,None,None), (-6,-16,None,None,None),
        (-6,-10,None,None,None), (-6,-6,0,"float-hall",None), (-6,3,None,None,None),
        (0,3,None,None,None), (6,3,math.pi/2,"chart-loft",None),
    ]
    for x,z,heading,label,expected in stops:
        walk(page,(x,z))
        actual_y, actual_name = ground_caption(page)
        px,_,pz,_ = page.evaluate("postcardPose")
        on_crossing = abs(px+26.1) <= .825 and -23.2 <= pz <= -17.8
        grade = min(.24, (pz+23.2)*.2, (-17.8-pz)*.2) if on_crossing else 0
        assert abs(actual_y-grade) < .001 and actual_name == expected, (px,pz,actual_y,grade,actual_name,expected)
        if label:
            face(page,heading)
            records.append(download(page,world,expected,out/("channel-"+label+".png")))
        if label in ("low","high"):
            closeup, error = magnified_postcard(page,world,place,out/("channel-"+label+"-2x.png"),records[-1]["pose"])
            closeup["gaugeCenteredCropError"] = error
            records.append(closeup)
        if label == "bridge-low":
            check_court_edges(page,place,"float-gauging-channel","/assets/worlds/tideglass-works/float-channel-outline.js",
                              "floatChannelOutline",[[-29.15,-20.5],[-23.05,-20.5]],[-26.1,-25.1])
            check_channel_surfaces(page,place)
            records[-1]["channelRampsDeckTanksAndArchiveChecks"] = True
    page.locator("#inspect-scenic").click()
    records.append(download(page,world,"Prism comparator",out/"channel-prism.png"))
    assert page.locator("#journal-progress").inner_text() == progress
    print(f"PASS {renderer} {place}", flush=True)
    return records


def check_mounting_house(page, renderer, out):
    world, house, hide = "reedline-conservatory", "Sedge Mounting House", "Sedge Pool Bird Hide"
    open_archive(page,world,hide)
    progress = page.locator("#journal-progress").inner_text()
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-7.8,postcardPose[2]-32.8)<.02")
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    records = []
    # Continue from the public hide Visit without a camera jump. Return to the garden fork after each pass.
    stops = [
        (7.8,32.8,0,"hide-approach",None), (7.8,36.4,None,None,hide), (7.8,39.6,0,"hide",hide),
        (7.8,38.92,None,None,hide), (2,38.92,math.pi/2,"hide-exit",None), (2,21,None,None,None),
        (-16,21,None,None,None), (-16,16.7,-math.pi/2,"fork",None), (-22.7,16.7,None,None,None),
        (-22.7,8,None,None,None), (-22.03,6.92,-1.04,"garden-door",None), (-22.7,8,None,None,None),
        (-24.94,8,None,None,house), (-25.22,9.42,None,None,house), (-27.98,9.62,-1.568,"aisle",house),
        (-25.9,8.50,-math.pi/2,"sheet-one",house), (-25.9,10.71,-math.pi/2,"sheet-two",house),
        (-27.92,10.5,math.pi,"bed",house), (-28.77,10.5,math.pi,"live-one",house),
        (-27.03,10.5,math.pi,"live-two",house), (-26.25,11.3,None,None,house),
        (-26.25,15.1,math.pi,"meadow-door",None), (-26.25,16.7,None,None,None),
        (-22.7,16.7,None,None,None), (-16,16.7,None,None,None), (-22.7,16.7,None,None,None),
        (-26.25,16.7,None,None,None), (-26.25,15.1,None,None,None), (-26.25,11.3,None,None,house),
        (-28.1,11.32,None,None,house), (-30.13,10.59,None,None,house), (-29.8,8.53,None,None,house),
        (-27.75,9.65,None,None,house), (-25.22,9.42,None,None,house), (-24.94,8,None,None,house),
        (-22.7,8,None,None,None), (-22.7,16.7,None,None,None), (-16,16.7,None,None,None),
        (-16,-9,None,None,None), (-10,-9,None,None,None), (-6,-9,math.pi/2,"seed-library",None),
        (3,-9,None,None,None), (3,0,None,None,None), (3,6,0,"mist-gallery",None),
    ]
    for x,z,heading,label,expected in stops:
        walk(page,(x,z))
        actual = ground_caption(page)
        assert actual == [0,expected], (x,z,actual,expected)
        if label:
            face(page,heading)
            records.append(download(page,world,expected,out/("mount-"+label+".png")))
        if label == "aisle":
            result = page.evaluate("""async () => {
                const {locatePostcardPlaces} = await import('/postcard-places.js');
                const layout=postcardLayout, at=locatePostcardPlaces(layout,postcardLandmark);
                const before={...layout,rooms:layout.rooms.filter(r=>r.id!=='sedge-mounting-house')};
                const old=locatePostcardPlaces(before,postcardLandmark);
                return [
                    ...[-23.88,-23.90,-23.92].map(x=>at({x,y:0,z:8}) ?? null),
                    ...[12.88,12.90,12.92].map(z=>at({x:-26.25,y:0,z}) ?? null),
                    ...[[-31.75,9.65],[-31.60,9.65],[-26,5.45],[-26,5.60],
                        [-23.93,6.1],[-29.6,12.87],[-27.9,7.3]].map(([x,z])=>at({x,y:0,z}) ?? null),
                    ...[-.1,.35,2.71].map(y=>at({x:-27.75,y,z:9.65}) ?? null),
                    old({x:-27.75,y:0,z:9.65}) ?? null, old({x:7.8,y:0,z:39.6}) ?? null
                ];
            }""")
            assert result == [None,None,house,house,None,None,None,house,None,house,None,None,None,
                              None,house,None,None,hide], result
            records[-1]["mountingDoorsWallsBedArchiveAndHideChecks"] = True
        if label in ("sheet-one","sheet-two","live-one","live-two"):
            closeup, error = magnified_postcard(page,world,house,out/("mount-"+label+"-2x.png"),records[-1]["pose"])
            closeup["specimenCenteredCropError"] = error
            records.append(closeup)
    page.locator("#inspect-scenic").click()
    records.append(download(page,world,"Pressed reed herbarium",out/"mount-scenic.png"))
    assert page.locator("#journal-progress").inner_text() == progress
    print(f"PASS {renderer} {house}", flush=True)
    return records


def check_net_mending_shed(page, renderer, out):
    world, place = "harbor", "Net Mending Shed"
    open_archive(page,world,place)
    progress = page.locator("#journal-progress").inner_text()
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-10,postcardPose[2]+5.4)<.02")
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    stops = [
        (10,-5.4,0,"south",None), (10,-3.98,None,None,None), (10,-3.16,None,None,place),
        (10.1,-2.6,None,None,place), (9.13,0,math.pi/2,"frames",place),
        (11.4,-1.6,math.pi/2,"torn",place), (11.4,1.6,math.pi/2,"mended",place),
        (10.2,2.6,None,None,place), (10,3.16,None,None,place), (10,3.98,None,None,None),
        (10,5.3,math.pi,"north",None), (10,3.16,None,None,place), (11.5,1.55,None,None,place),
        (11.5,0,None,None,place), (11.5,-1.55,None,None,place), (10.1,-2.6,None,None,place),
        (10,-3.16,None,None,place), (10,-3.98,None,None,None), (10,-5.4,None,None,None),
    ]
    records = []
    for x,z,heading,label,expected in stops:
        walk(page,(x,z))
        actual = ground_caption(page)
        assert actual == [0,expected], (x,z,actual,expected)
        if label:
            face(page,heading)
            records.append(download(page,world,expected,out/("net-"+label+".png")))
        if label == "frames":
            probes = page.evaluate("""async () => {
                const {locatePostcardPlaces} = await import('/postcard-places.js');
                const layout=postcardLayout, at=locatePostcardPlaces(layout,postcardLandmark);
                const map=await (await fetch('/assets/maps/harbor.json')).json();
                const old=locatePostcardPlaces({...layout,rooms:[],blocks:map.blocks.filter(b=>!b.id.startsWith('mending-'))},postcardLandmark);
                const wallIds=['mending-display-wall','mending-west-wall','mending-south-left',
                    'mending-south-right','mending-north-left','mending-north-right'];
                return [
                    ...[-3.62,-3.60,-3.58,3.58,3.60,3.62].map(z=>at({x:10,y:0,z}) ?? null),
                    ...[8.30,8.48,12.90,13.38].map(x=>at({x,y:0,z:0}) ?? null),
                    ...[-.1,0,1.3,2.81].map(y=>at({x:11.5,y,z:0}) ?? null),
                    ...wallIds.map(id=>{const p=map.blocks.find(b=>b.id===id);return at({...p,y:0}) ?? null}),
                    old({x:11.5,y:0,z:0}) ?? null
                ];
            }""")
            assert probes == [None,None,place,place,None,None,None,place,place,None,None,place,place,None]+[None]*7, probes
            records[-1]["netShedDoorFloorWallAndArchiveChecks"] = True
        if label in ("torn","mended"):
            closeup, error = magnified_postcard(page,world,place,out/("net-"+label+"-2x.png"),records[-1]["pose"])
            closeup["netCenteredCropError"] = error
            # Inside the center of the mesh only the replacement cord is coral; the torn ends are flax.
            with Image.open(out/closeup["file"]) as photo:
                w,h = closeup["frame"]
                sample = photo.crop((w//5,h//4,4*w//5,3*h//4)).convert("RGB")
                pixels = sample.resize((120,80),Image.Resampling.NEAREST).load()
            coral = 0
            for column in range(120):
                for row in range(80):
                    r,g,b = pixels[column,row]
                    coral += r > 1.55*g and r-g > 29 and g > 1.12*b
            fraction = coral / (120*80)
            closeup["coralRepairFraction"] = fraction
            if label == "torn":
                assert fraction < .006, fraction
            else:
                assert fraction > .012, fraction
            records.append(closeup)
    page.locator("#inspect-scenic").click()
    records.append(download(page,world,"Breakwater range mark",out/"net-scenic.png"))
    assert page.locator("#journal-progress").inner_text() == progress
    print(f"PASS {renderer} {place}", flush=True)
    return records


def check_plate_cabinet(page, renderer, out):
    world, place = "observatory", "Photographic Plate Cabinet"
    exposure = page.locator("#inspect-exposure")
    open_archive(page,world,place)
    progress = page.locator("#journal-progress").inner_text()
    records = []

    def check_switch(second=False):
        assert exposure.is_visible()
        assert exposure.get_attribute("aria-label") == "Compare photographic exposures"
        assert exposure.get_attribute("aria-pressed") == str(second).lower()
        assert exposure.inner_text() == ("Exposure II" if second else "Exposure I")

    def plate_photo(label, caption=place, trigger=None):
        record = download(page,world,caption,out/("plate-"+label+".png"),trigger)
        records.append(record)
        return record

    def alternate_and_save():
        # A single browser task captures the same frame a player sees immediately after pressing the switch.
        page.evaluate("""() => {
            document.querySelector('#inspect-exposure').click();
            document.querySelector('#inspect-postcard').click();
        }""")

    def compare(first, level):
        second = plate_photo("ii-"+level,trigger=alternate_and_save)
        check_switch(True)
        restored = plate_photo("restored-"+level,trigger=alternate_and_save)
        check_switch()
        assert all(r["pose"] == first["pose"] for r in (second,restored))
        assert first["sha256"] == restored["sha256"] != second["sha256"]
        with Image.open(out/first["file"]) as a, Image.open(out/second["file"]) as b:
            a,b = a.convert("RGB"),b.convert("RGB")
            dimmed,brightened = ImageChops.subtract(a,b).getbbox(),ImageChops.subtract(b,a).getbbox()
            delta = ImageChops.difference(a,b).convert("L")
            box = delta.getbbox()
            changed = delta.width*delta.height - delta.histogram()[0]
        w,h = first["frame"]
        assert box and 0 < box[0] < box[2] < w and 0 < box[1] < box[3] < h, box
        assert 8 < changed < .015*w*h and (box[2]-box[0])*(box[3]-box[1]) < .10*w*h, (changed,box)
        # On the second exposure the same star appears to the right and below its first position.
        assert dimmed and brightened and dimmed[2] < brightened[0] and dimmed[3] < brightened[1]
        for axis in (0,1):
            assert abs((dimmed[axis+2]-dimmed[axis])-(brightened[axis+2]-brightened[axis])) <= 3
        restored["starBeforeAfterBounds"] = [list(dimmed),list(brightened)]
        restored["exposureChangedPixels"] = changed
        restored["exposureChangeBounds"] = list(box)

    page.locator("#inspect-scenic").click()
    assert exposure.is_hidden()
    plate_photo("meridian","Meridian dial")
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]+7.27,postcardPose[2]-3.9)<.02")
    check_switch()
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    plate_photo("visit")
    walk(page,(-9.95,3.9))
    assert ground_caption(page) == [0,None] and exposure.is_hidden()
    walk(page,(-9.95,6.28))
    face(page,math.pi/2)
    plate_photo("west",None)
    walk(page,(-9.95,3.9))
    walk(page,(-7.27,3.9))
    walk(page,(-7.27,3.05))
    face(page,0)
    assert ground_caption(page) == [0,place]
    check_switch()
    first = plate_photo("i-1x")
    probes = page.evaluate("""async () => {
        const {locatePostcardPlaces}=await import('/postcard-places.js');
        const {connectPlateExposure}=await import('/plate-exposure.js');
        const layout=postcardLayout, place=postcardLandmark, at=locatePostcardPlaces(layout,place);
        const pose={x:-6.25,y:0,z:3.9};
        return [
            ...[-9.46,-9.45,-9.44,-3.06,-3.05,-3.04].map(x=>at({...pose,x}) ?? null),
            ...[2.54,2.55,2.56,5.90,5.915,5.93,6.28].map(z=>at({...pose,z}) ?? null),
            ...[-.1,0,.1].map(y=>at({...pose,y}) ?? null),
            locatePostcardPlaces({...layout,rooms:[]},place)(pose) ?? null,
            locatePostcardPlaces({...layout,blocks:layout.blocks.filter(b=>b.z!==6.28)},place)(pose) ?? null,
            locatePostcardPlaces(layout,null)(pose) ?? null,
            connectPlateExposure(document.createElement('button'),{scene:{}},()=>true,()=>{}) === null
        ];
    }""")
    assert probes == [None,None,place,place,None,None, None,None,place,place,None,None,None,
                      None,place,None,None,None,None,True], probes
    first["aisleCabinetArchiveAndControlChecks"] = True
    compare(first,"1x")
    zoomed,error = magnified_postcard(page,world,place,out/"plate-i-2x.png",first["pose"])
    zoomed["plateCenteredCropError"] = error
    records.append(zoomed)
    magnify = page.locator("#inspect-magnify")
    magnify.click()
    compare(zoomed,"2x")
    magnify.click()

    # The right-hand reference exposure stays fixed. Step outside from each end of the aisle.
    walk(page,(-5.23,3.05))
    face(page,0)
    reference = plate_photo("reference")
    closeup,error = magnified_postcard(page,world,place,out/"plate-reference-2x.png",reference["pose"])
    closeup["plateCenteredCropError"] = error
    records.append(closeup)
    magnify.click()
    fixed = plate_photo("reference-ii-2x",trigger=alternate_and_save)
    check_switch(True)
    assert fixed["sha256"] == closeup["sha256"] and fixed["pose"] == closeup["pose"]
    magnify.click()
    walk(page,(-5.23,3.9))
    walk(page,(-2.65,3.9))
    assert exposure.is_hidden() and ground_caption(page) == [0,None]
    walk(page,(-2.65,6.28))
    face(page,-math.pi/2)
    plate_photo("east",None)
    for point in [(-2.65,3.9),(-5.23,3.9),(-6.25,3.9),(-7.27,3.9)]:
        walk(page,point)
    check_switch()
    exposure.click()
    check_switch(True)
    page.locator("#inspect-place").click()
    check_switch()
    exposure.click()
    page.locator("#inspect-close").click()
    page.locator("#inspect-lobby").click()
    ready(page,world)
    page.locator("#inspect-place").click()
    check_switch()
    page.locator("#inspect-scenic").click()
    assert exposure.is_hidden() and page.locator("#journal-progress").inner_text() == progress

    # Replay the pre-cabinet API shape while loading the current client and scene.
    def archived_layout(route):
        response = route.fetch()
        layout = response.json()
        layout["blocks"] = [b for b in layout["blocks"] if b["z"] != 6.28]
        layout["rooms"] = [r for r in layout["rooms"] if r["id"] != "plate-cabinet-aisle"]
        layout["mapRevision"] = "before-photographic-plate-cabinet"
        route.fulfill(response=response,json=layout)

    page.locator("#inspect-close").click()
    url = "**/api/arena?world=observatory"
    page.route(url,archived_layout)
    try:
        page.locator("#inspect-lobby").click()
        page.wait_for_function("postcardLayout.mapRevision === 'before-photographic-plate-cabinet'")
        ready(page,world)
        page.locator("#inspect-scenic").click()
        for point in [(0,-7.30),(0,3.90),(-7.27,3.90)]:
            walk(page,point)
        assert exposure.is_hidden() and ground_caption(page) == [0,None]
    finally:
        page.unroute(url,archived_layout)
    print(f"PASS {renderer} {place}", flush=True)
    return records


# Start at the Letterpress type sampler, cross south of the gallery and go around the parked tram.
BLIND_APPROACH = [(14.7,2.5),(14.7,-20.6),(10,-20.6),(6,-20.6),(-14.9,-20.6),
                  (-14.9,-12.05),(-22.27,-12.05),(-22.27,-20)]


def check_destination_blind(page, renderer, out):
    world, workshop = "melbourne", "Destination Blind Workshop"
    control = page.get_by_role("button",name="Turn destination blind")
    magnify = page.locator("#inspect-magnify")
    records = []

    def state(feather):
        assert control.is_visible() and control.inner_text() == "Turn blind"
        assert control.get_attribute("aria-pressed") == str(feather).lower()
        assert ("Feather Press" if feather else "Glasswing Arcade") in control.get_attribute("title")

    def photo(label, caption=workshop, trigger=None):
        item = download(page,world,caption,out/("blind-"+label+".png"),trigger)
        records.append(item)
        return item

    def alternate_and_save():
        page.evaluate("""() => {
            document.querySelector('#inspect-blind').click();
            document.querySelector('#inspect-postcard').click();
        }""")

    def compare(first, level):
        second = photo("feather-"+level,trigger=alternate_and_save)
        state(True)
        restored = photo("restored-"+level,trigger=alternate_and_save)
        state(False)
        assert all(item["pose"][:3] == first["pose"][:3] and
                   abs(math.remainder(item["pose"][3]-first["pose"][3],math.tau)) < 1e-12 for item in (second,restored))
        assert first["sha256"] == restored["sha256"] != second["sha256"]
        with Image.open(out/first["file"]) as a, Image.open(out/second["file"]) as b:
            delta = ImageChops.difference(a.convert("RGB"),b.convert("RGB")).convert("L")
            bounds = delta.getbbox()
            changed = delta.width*delta.height - delta.histogram()[0]
        w,h = first["frame"]
        assert bounds and 0 <= bounds[0] < bounds[2] <= w and 0 < bounds[1] < bounds[3] < h
        assert .003*w*h < changed < .50*w*h and bounds[3]-bounds[1] < .70*h, (changed,bounds,w,h)
        restored["printedClothChangedPixels"] = changed
        restored["printedClothChangeBounds"] = list(bounds)

    open_archive(page,world,"Feather Press")
    progress = page.locator("#journal-progress").inner_text()
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    page.locator("#inspect-place").click()
    assert control.is_hidden()
    for pt in [(19.45,14.1),(19.45,11.30)]:
        walk(page,pt)
    face(page,math.pi)
    photo("press","Feather Press")
    page.locator("#inspect-scenic").click()
    photo("sampler","Letterpress type sampler")
    assert control.is_hidden()
    for pt in [BLIND_APPROACH[0],(14.7,-17.3),(19.12,-16.7),(19.12,-13.32)]:
        walk(page,pt)
    face(page,-.6)
    photo("ink","Colour Works Ink Room")
    for pt in [(19.12,-16.7),*BLIND_APPROACH[1:]]:
        walk(page,pt)
    face(page,-math.pi/2)
    photo("east",None)
    walk(page,(-24.6,-20))
    assert ground_caption(page) == [0,workshop]
    walk(page,(-24.03,-22.06))
    face(page,-1.64)
    state(False)
    first = photo("glasswing-1x")
    compare(first,"1x")
    zoomed,error = magnified_postcard(page,world,workshop,out/"blind-glasswing-2x.png",first["pose"])
    zoomed["blindCenteredCropError"] = error
    records.append(zoomed)
    magnify.click()
    compare(zoomed,"2x")
    magnify.click()
    checks = page.evaluate("""async () => {
        const {locatePostcardPlaces,atDestinationBlind}=await import('/postcard-places.js');
        const layout=postcardLayout, at=locatePostcardPlaces(layout,postcardLandmark);
        const before=locatePostcardPlaces({...layout,rooms:layout.rooms.filter(r=>r.id!=='destination-blind-workshop')},postcardLandmark);
        const missing=locatePostcardPlaces({...layout,blocks:layout.blocks.filter(b=>Math.abs(b.x+27.2)>.001)},postcardLandmark);
        const here={x:-24.42,y:0,z:-22};
        return [
            ...[-23.38,-23.40,-23.42].map(x=>at({x,y:0,z:-20}) ?? null),
            ...[-25.77,-25.75,-25.73].map(z=>at({x:-25.50,y:0,z}) ?? null),
            ...[[-27.2,-22],[-27.68,-20],[-26.1,-18.62],[-25.5,-24.9]].map(([x,z])=>at({x,y:0,z}) ?? null),
            ...[-.1,0,3.01].map(y=>at({...here,y}) ?? null),
            before(here) ?? null,missing(here) ?? null,
            ...[[19.45,11.3],[-22.10,3.35],[19.76,-13.32]].map(([x,z])=>before({x,y:0,z}) ?? null),
            ...[[-24.42,-22],[-24.3,-22],[-25.66,-19.32],[-23.41,-20],[-25.5,-25.70],
                [-25.5,-24.90],[-27.20,-22]].map(([x,z])=>atDestinationBlind({x,y:0,z})),
            atDestinationBlind({...here,y:.1})
        ];
    }""")
    assert checks == [None,None,workshop,None,None,workshop,None,None,None,workshop,None,workshop,None,None,None,
                      "Feather Press","Tram Lane Book Exchange","Colour Works Ink Room",True,True,True,False,False,False,False,False], checks
    first["doorsWallsCaseArchiveAndOperatingFloor"] = True
    control.click()
    for pt in [(-25.1,-23.57),(-25.5,-24.83)]:
        walk(page,pt)
    assert control.is_hidden() and ground_caption(page) == [0,workshop]
    walk(page,(-25.5,-27.18))
    face(page,0)
    photo("south",None)
    for pt in [(-25.5,-24.83),(-25.1,-23.57),(-24.42,-22)]:
        walk(page,pt)
    state(False)
    control.click()
    for pt in [(-24.6,-20),(-22.27,-20),(-22.27,-12.05),(-21.35,-2.92),(-21.35,-1.75),(-21.35,2.8)]:
        walk(page,pt)
    assert control.is_hidden()
    face(page,-math.pi/2)
    photo("book","Tram Lane Book Exchange")
    page.locator("#inspect-place").click()
    assert control.is_hidden() and page.locator("#inspect-place").inner_text() == "Visit Feather Press"

    def archived_layout(route):
        response = route.fetch()
        layout = response.json()
        layout["rooms"] = [r for r in layout["rooms"] if r["id"] != "destination-blind-workshop"]
        layout["blocks"] = [b for b in layout["blocks"] if not (-28 <= b["x"] <= -23 and -26 <= b["z"] <= -18.5)]
        layout["mapRevision"] = "before-destination-blind-workshop"
        route.fulfill(response=response,json=layout)

    page.locator("#inspect-close").click()
    url = "**/api/arena?world=melbourne"
    page.route(url,archived_layout)
    try:
        page.locator("#inspect-lobby").click()
        page.wait_for_function("postcardLayout.mapRevision === 'before-destination-blind-workshop'")
        ready(page,world)
        page.locator("#inspect-scenic").click()
        for pt in BLIND_APPROACH+[(-24.6,-20),(-24.42,-22)]:
            walk(page,pt)
        assert control.is_hidden() and ground_caption(page) == [0,None]
        assert page.locator("#journal-progress").inner_text() == progress
    finally:
        page.unroute(url,archived_layout)
    print(f"PASS {renderer} {workshop}", flush=True)
    return records


def check_umbrella_yard(page, renderer, out):
    world, yard = "tokyo", "Paper Umbrella Repair Yard"
    open_archive(page,world,"Lantern Court")
    progress = page.locator("#journal-progress").inner_text()
    records = []

    def photo(label, caption):
        item = download(page,world,caption,out/("umbrella-"+label+".png"))
        records.append(item)
        return item

    page.locator("#inspect-scenic").click()
    photo("scenic","Tea-house lanterns")
    page.locator("#inspect-place").click()
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    page.wait_for_function("Math.hypot(postcardPose[0]-48.75,postcardPose[2]-2.6)<.02")
    # Walk the restaurant's loading lane and both gates. Turn back from inside the market fish hall.
    stops = [
        (48.75,2.6,math.pi,"lantern-door",None), (48.75,-3.45,math.pi,"lantern","Lantern Court"),
        (50.5,-3.66,None,None,"Lantern Court"), (53.12,-3.66,math.pi,None,None),
        (53.12,-11.36,-math.pi/2,"loading",None), (51.28,-11.36,None,None,yard),
        (50.28,-10.56,math.pi,"paper",yard), (51.44,-10.59,-2.49,"pair",yard),
        (48.72,-10.75,None,None,yard), (47.15,-10.56,math.pi,"bamboo",yard), (46.50,-11.36,None,None,yard),
        (43.95,-11.36,math.pi/2,"fish-gate",None), (39,-11.36,None,None,None),
        (39,-9,None,None,None), (39,-4.5,0,"fish-hall",None),
        (39,-11.36,None,None,None), (43.95,-11.36,None,None,None), (46.5,-11.36,None,None,yard),
        (47.15,-10.75,None,None,yard), (48.72,-10.75,None,None,yard),(50.28,-10.75,None,None,yard),
        (51.28,-11.36,None,None,yard),(53.12,-11.36,0,None,None),(53.12,-3.66,None,None,None),
        (50.5,-3.66,None,None,"Lantern Court"),(48.75,-3.45,None,None,"Lantern Court"),
    ]
    for x,z,heading,label,expected in stops:
        walk(page,(x,z))
        assert ground_caption(page) == [0,expected], (x,z,ground_caption(page),expected)
        if heading is not None:
            face(page,heading)
        if label:
            item = photo(label,expected)
        if label in ("bamboo","paper"):
            closeup,error = magnified_postcard(page,world,yard,out/("umbrella-"+label+"-2x.png"),item["pose"])
            closeup["umbrellaCenteredCropError"] = error
            # The finished canopy covers the center with vermilion paper. Open bamboo ribs show the dark backing.
            with Image.open(out/closeup["file"]) as image:
                w,h = closeup["frame"]
                center = ImageStat.Stat(image.crop((w//5,h//5,4*w//5,4*h//5)).convert("RGB"))
            red,green,_ = center.mean
            ratio = red/green
            assert center.stddev[0] > 15 and (ratio > 1.7 if label == "paper" else 1 < ratio < 1.5), (label,ratio)
            closeup["centralRedGreenRatio"] = ratio
            records.append(closeup)
        if label == "pair":
            result = page.evaluate("""async () => {
                const {locatePostcardPlaces}=await import('/postcard-places.js');
                const layout=postcardLayout, at=locatePostcardPlaces(layout,postcardLandmark);
                const pose={x:48.72,y:0,z:-10.75};
                const old=locatePostcardPlaces({...layout,rooms:layout.rooms.filter(r=>r.id!=='umbrella-repair-yard')},postcardLandmark);
                return [
                    ...[45.43,45.45,45.47,52.03,52.05,52.07].map(x=>at({x,y:0,z:-11.36}) ?? null),
                    ...[-13.73,-13.72,-13.71,-9.96,-9.95,-9.94].map(z=>at({...pose,z}) ?? null),
                    ...[[47.15,-13.05],[50.28,-13.05],[45.48,-13.14],[52.03,-13.14]].map(([x,z])=>at({x,y:0,z}) ?? null),
                    ...[-.1,0,.1].map(y=>at({...pose,y}) ?? null),
                    old(pose) ?? null, old({x:48.75,y:0,z:-3.45}) ?? null,
                    ...[47.15,50.28].map(x=>locatePostcardPlaces({...layout,blocks:layout.blocks.filter(b=>b.x!==x || b.z!==-13.05)},postcardLandmark)(pose) ?? null)
                ];
            }""")
            assert result == [None,None,yard,yard,None,None,None,None,yard,yard,None,None,
                              None,None,None,None,None,yard,None,None,"Lantern Court",None,None], result
            item["bothGatesFloorFixturesAndOldCourt"] = True

    def archived_layout(route):
        response = route.fetch()
        layout = response.json()
        layout["rooms"] = [r for r in layout["rooms"] if r["id"] != "umbrella-repair-yard"]
        layout["blocks"] = [b for b in layout["blocks"] if not (45.45 <= b["x"] <= 52.05 and -13.81 <= b["z"] <= -10.145)]
        layout["mapRevision"] = "before-umbrella-repair-yard"
        route.fulfill(response=response,json=layout)

    page.locator("#inspect-close").click()
    url = "**/api/arena?world=tokyo"
    page.route(url,archived_layout)
    try:
        page.locator("#inspect-lobby").click()
        page.wait_for_function("postcardLayout.mapRevision === 'before-umbrella-repair-yard'")
        ready(page,world)
        page.locator("#inspect-place").click()
        for pt in [(48.75,-3.45),(50.5,-3.66),(53.12,-3.66),(53.12,-11.36),(48.72,-11.36)]:
            walk(page,pt)
        assert ground_caption(page) == [0,None]
        assert page.locator("#journal-progress").inner_text() == progress
    finally:
        page.unroute(url,archived_layout)
    print(f"PASS {renderer} {yard}",flush=True)
    return records


def check_karas_yard(page, renderer, out):
    world, yard = "yerevan", "Karas Pottery Yard"
    study = Path(__file__).resolve().parents[1] / "verification/arda-worlds/yerevan-karas-yard/karas-route.json"
    route = json.loads(study.read_bytes())
    open_archive(page, world, "Station Clockmaker")
    records = []

    def photo(label, caption, target=None):
        if target:
            x, _, z, _ = page.evaluate("postcardPose")
            face(page, math.atan2(target[0] - x, target[1] - z))
        item = download(page, world, caption, out / f"karas-{label}.png")
        records.append(item)
        return item

    page.locator("#inspect-scenic").click()
    photo("station", "Station winged wheel")
    page.locator("#station-walk-toggle").click()
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    for pt in route["foundersStationWalk"]:
        walk(page, pt)
        if pt == [-15.85, 32.55]:
            photo("clockmaker", "Station Clockmaker")
    page.wait_for_function("document.querySelector('#station-walk-stop').textContent === 'Station walk complete'")
    assert "karas yard" in page.locator("#station-walk-clue").inner_text().lower()
    photo("shelf", None, (-39.65, 57.15))
    page.locator("#station-walk-toggle").click()

    # The north gate opens onto the original lane beyond a short public passage.
    # The yard name ends at the paving edge, before the turn in that passage.
    loop = route["routeFixture"]["walk"]
    for points, outward in [(loop, True), (list(reversed(loop[:-1])), False)]:
        for x, z in points:
            walk(page, (x, z))
            if x in (-39.65, -36.55) and z in (53.60, 60):
                continue  # The stepping tolerance can settle on either side of the plane.
            caption = yard if x < -39.65 and 52.55 < z < 60 else None
            assert ground_caption(page) == [0, caption], (x, z, ground_caption(page))
            if not outward:
                continue
            if [x, z] == loop[0]:
                photo("shelf-gate", None, (-40.8, 53.6))
            elif [x, z] == loop[-1]:
                walk(page, (-36.55, 56.60))
                photo("north-gate", None, (-36.55, 61.25))
            elif x == -41.15 and z == 56.34:
                photo("pair", yard, (-45.75, 56.34))
            elif x == -43.48:
                label = "coils" if z == 55 else "fired"
                item = photo(label, yard, (-45.75, z))
                closeup, error = magnified_postcard(page, world, yard, out / f"karas-{label}-2x.png", item["pose"])
                closeup["centeredCropError"] = error
                records.append(closeup)
    for pt in route["houseContinuation"]:
        walk(page, pt)
    photo("house-return", None, (-36.55, 57.15))

    checks = page.evaluate("""async () => {
        const {locatePostcardPlaces} = await import('/postcard-places.js');
        const {stationWalk} = await import('/yerevan-station-walk.js');
        const layout = postcardLayout, at = locatePostcardPlaces(layout, postcardLandmark);
        const old = {...layout, rooms:layout.rooms.filter(r => r.id !== 'karas-jar-yard')};
        const prior = locatePostcardPlaces(old, postcardLandmark);
        const sample = ([x,z,y=0]) => at({x,y,z}) ?? null;
        return [
            [[-39.67,53.6],[-39.65,53.6],[-39.63,53.6],[-42.6,59.98],[-42.6,60],[-42.6,60.02],
             [-36.55,59.98],[-36.55,60.02],[-46.77,53],[-46.78,53],[-42.6,52.54],[-42.6,52.56]].map(sample),
            [[-45.75,55],[-45.75,57.68],[-46.68,56.34],[-43.48,55,-.1],[-43.48,55,.1]].map(sample),
            [[-43.48,55],[-43.48,57.68],[-16.7,30.65],[-3.2,32.15]].map(([x,z]) => prior({x,y:0,z}) ?? null),
            stationWalk.finishClue(old)
        ];
    }""")
    assert checks == [[yard,None,None,yard,None,None,None,None,yard,None,None,yard], [None]*5,
                      [None,None,"Station Clockmaker","Station Waiting Room"],
                      "You reached the pottery shelf in Potters’ lane."], checks
    records[-1]["gatesPlinthsAndArchiveChecked"] = True
    print(f"PASS {renderer} {yard}", flush=True)
    return records


def check_cavaquinho_detail(path, frame, detail):
    width, height = frame
    with Image.open(path) as image:
        pixels = image.convert("RGB").load()
    brace_rows, string_rows = [], 0
    for y in range(height):
        row = [pixels[x, y] for x in range(width//12, 11*width//12)]
        if detail == "braces":
            # The three light brace faces cut across the darker interior of the open back.
            mask = bytes(r > 199 and g > 172 and r-b > 63 for r,g,b in row)
            brace_rows.append(any(m.end()-m.start() > width*.045 for m in re.finditer(b"\x01+", mask)))
        else:
            # Four pale wire highlights run in parallel over the dark fingerboard and soundhole.
            mask = bytes(g > 115 and 0 <= g-r <= 12 and g-b >= 15 for r,g,b in row)
            runs = list(re.finditer(b"\x01+", mask))
            if len(runs) == 4:
                spacing = [b.start()-a.start() for a,b in zip(runs,runs[1:])]
                separate = max(m.end()-m.start() for m in runs) < min(spacing)
                if separate and max(spacing)-min(spacing) <= max(2, min(spacing)*.35):
                    string_rows += 1
    if detail == "braces":
        bands = [m.span() for m in re.finditer(b"\x01{2,}", bytes(brace_rows))]
        assert len(bands) == 3, (path.name, bands)
        return {"visibleBraceBands":bands}
    assert string_rows > height*.07, (path.name, string_rows)
    return {"rowsShowingFourStrings":string_rows}


def check_instrument_bench(page, renderer, out):
    world, courtyard, workshop = "rio-de-janeiro", "Pátio do Choro", "Instrument Maker’s Bench"
    fixtures = Path(__file__).resolve().parents[1] / "work/full-game/checks/CityDistrictRoutes/place-routes.json"
    route = json.loads(fixtures.read_bytes())["rio-instrument-makers-bench"]
    open_archive(page, world, courtyard)
    records = []

    def photo(label, caption, target=None):
        if target:
            x, _, z, _ = page.evaluate("postcardPose")
            face(page, math.atan2(target[0] - x, target[1] - z))
        card = download(page, world, caption, out / f"rio-bench-{label}.png")
        records.append(card)
        return card

    page.locator("#inspect-scenic").click()
    photo("scenic", "Roda de choro sign")
    page.locator("#station-walk-toggle").click()
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    approach = route["cyan"]
    # The third point is the public Rehearsal walk's start on the market side.
    for point in approach[2:]:
        walk(page, point)
        if point == [-23.54, -.6]:
            assert "luthier" in page.locator("#station-walk-clue").inner_text()
            photo("score", courtyard, (-23.54, .34))
            page.locator("#station-walk-toggle").click()
        if point == [-27.65, 5.2]:
            walk(page, (-28.22, 4.50))
            photo("beco", None, (-25.3, 5.30))
            walk(page, (-27.65, 5.2))

    passage = route["walk"]
    for outward, points in [(True, passage), (False, reversed(passage[:-1]))]:
        for x,z in points:
            walk(page, (x,4.58 if outward and z == 4.43 else z))
            if (x,z) in [(-25.3,5.2), (-21.14,7.53)]:
                continue
            inside = -25.3 < x < -19.8 and 2.55 < z < 7.53
            assert ground_caption(page) == [0, workshop if inside else None], (x,z,ground_caption(page))
            if outward and x in [-23.48, -21.62]:
                label = "braces" if x == -23.48 else "strings"
                near = z < 5
                card = photo(label if near else label+"-wide", workshop, (x,3.59))
                if near:
                    close, error = magnified_postcard(page, world, workshop, out/f"rio-bench-{label}-2x.png", card["pose"])
                    close["centeredCropError"] = error
                    close.update(check_cavaquinho_detail(out/close["file"], close["frame"], label))
                    records.append(close)
            elif outward and [x,z] == [-22.55,6.38]:
                photo("pair", workshop, (-22.55,3.59))
            elif outward and [x,z] == passage[-1]:
                walk(page, (-21.14,11.55))
                photo("cross-street", None, (-21.14,7.53))

    for point in [[-27.65,5.2], [-27.65,-.15], [-25.34,-.15], [-24.3,-.15], [-23.54,-.6]]:
        walk(page, point)
    photo("back-to-courtyard", courtyard, (-23.54,.34))
    boundary = page.evaluate("""async () => {
      const {locatePostcardPlaces}=await import('/postcard-places.js');
      const {rehearsalWalk}=await import('/rio-rehearsal-walk.js');
      const layout=postcardLayout, at=locatePostcardPlaces(layout,postcardLandmark);
      const old={...layout,rooms:layout.rooms.filter(r=>r.id!=='instrument-makers-bench')};
      const earlier=locatePostcardPlaces(old,postcardLandmark);
      return [
        [[-25.32,5.2],[-25.3,5.2],[-25.28,5.2],[-21.14,7.51],[-21.14,7.53],[-21.14,7.55],
         [-22.55,3.24],[-25.3,3.35],[-19.8,5.08],[-22.55,5.65,.1],[-22.55,5.65,-.1]]
          .map(([x,z,y=0])=>at({x,y,z})??null),
        [[-23.48,4.43],[-21.62,4.43],[-23.54,-.6]].map(([x,z])=>earlier({x,y:0,z})??null),
        rehearsalWalk.finishClue(old)
      ];
    }""")
    assert boundary == [[None,None,workshop,workshop,None,None]+[None]*5, [None,None,courtyard],
                        "Facing the open score, take the side gate on your left into the western lane."], boundary
    records[-1]["bothGatesBenchGroundAndArchiveChecked"] = True
    print(f"PASS {renderer} {workshop}", flush=True)
    return records


def print_registration_marks(path, frame, pose, printed, centres):
    width, height = frame
    focal = 2 * min(.77*width, 1.25*height)
    px, py, pz, yaw = pose
    side, depth = (-1, .007) if printed else (1, .032)
    cx = -6.09 if printed else -7.73
    pitch = .315
    up = math.sqrt(1-pitch*pitch)
    with Image.open(path) as image:
        picture = image.convert("RGB")

    def sample(u, v):
        # Project the artwork at its actual tilt from the visitor's photographed pose.
        dx = cx + side*u - px
        dz = -2.715 - pitch*v + up*depth - pz
        distance = dx*math.sin(yaw) + dz*math.cos(yaw)
        x = round(width/2 + focal*(dx*math.cos(yaw)-dz*math.sin(yaw))/distance - .5)
        y = round(height/2 - focal*(1.34 + up*v + pitch*depth - (py+1.33))/distance - .5)
        assert 0 <= x < width and 0 <= y < height, (path.name, x, y)
        return (x,y), sum(picture.getpixel((x,y)))

    visible = []
    for u, v in centres:
        arms = [sample(u+du,v+dv)[1] for du,dv in [(0,0),(.017,0),(-.017,0),(0,.017),(0,-.017)]]
        corners = [sample(u+a*.017,v+b*.017)[1] for a,b in [(1,1),(1,-1),(-1,1),(-1,-1)]]
        contrast = min(corners)-max(arms) if printed else min(arms)-max(corners)
        assert contrast > (95 if printed else 40), (path.name,u,v,contrast)
        visible.append({"centre":sample(u,v)[0], "minimumRgbSumContrast":contrast})
    assert len(visible) == 3
    return visible


def check_chart_print_room(page, renderer, out):
    world, room = "stockholm", "Chart Print Room"
    pavilion, office = "Chartmaker’s Pavilion", "Stockholm Ferry Office"
    game = Path(__file__).resolve().parents[1]
    fixtures = game / "work/full-game/checks/CityDistrictRoutes/place-routes.json"
    passage = json.loads(fixtures.read_bytes())["stockholm-chart-print-room"]["walk"]
    study = game / "verification/arda-worlds/stockholm-chart-print-room/chart-study.json"
    centres = json.loads(study.read_bytes())["geometry"]["registrationCrossesOnBlockLocalMetres"]
    open_archive(page, world, pavilion)
    records = []

    def photo(label, caption, target=None):
        if target:
            x, _, z, _ = page.evaluate("postcardPose")
            face(page, math.atan2(target[0]-x, target[1]-z))
        card = download(page, world, caption, out/f"chart-print-{label}.png")
        records.append(card)
        return card

    page.locator("#inspect-scenic").click()
    photo("gauge", "Ferry water gauge")
    page.locator("#station-walk-toggle").click()
    assert page.evaluate("postcardSoftware") == (renderer == "software")
    stops = page.evaluate("async () => (await import('/stockholm-ferry-walk.js')).ferryWalk.stops")
    for stop in stops:
        for point in [*stop.get("via", []), stop]:
            walk(page, (point["x"], point["z"]))
        if stop["name"] == "Ticket window":
            photo("ticket", office, (-16.86,-19.075))
    assert "print room" in page.locator("#station-walk-clue").inner_text().lower()
    photo("table", pavilion, (-6.85,-4.25))
    page.locator("#station-walk-toggle").click()
    # Keep the visitor on the quay side of the middle pavilion post.
    pavilion_exit = [(-7.1,-7.8),(-7.8,-8.12),(-9.46,-8.12),(-10.3,-7.8)]
    for pt in [*pavilion_exit, passage[0]]:
        walk(page, pt)
    walk(page, (-12.0,-1.54))
    photo("quay", None, (-8.81,-.52))

    for outward, points in [(True, passage), (False, reversed(passage[:-1]))]:
        for x,z in points:
            walk(page, (x,z))
            if (x,z) in [(-8.81,-.52), (-6.28,2.03)]:
                continue
            expected = room if -8.81 < x < -5.01 and -3.58 < z < 2.03 else None
            assert ground_caption(page) == [0,expected], (x,z,ground_caption(page))
            if outward and z == -.93:
                label = "paper" if x > -6.9 else "wood"
                photo(label+"-wide", room, (x,-2.715))
                walk(page, (x,-.32))
                card = photo(label, room, (x,-2.715))
                close, error = magnified_postcard(page, world, room, out/f"chart-print-{label}-2x.png", card["pose"])
                close["centeredCropError"] = error
                close["threeRegistrationMarks"] = print_registration_marks(out/close["file"], close["frame"],
                                                                           close["pose"], label=="paper", centres)
                records.append(close)
            elif outward and [x,z] == [-6.91,.62]:
                photo("pair", room, (-6.91,-2.715))
            elif outward and [x,z] == passage[-1]:
                walk(page, (-8.38,3.81))
                photo("bridge", None, (-6.28,2.03))
                walk(page, (x,z))

    for pt in [*reversed(pavilion_exit),(-6.8,-6.3)]:
        walk(page, pt)
    photo("returned-table", pavilion, (-6.85,-4.25))
    boundary = page.evaluate("""async () => {
      const {locatePostcardPlaces}=await import('/postcard-places.js');
      const {ferryWalk}=await import('/stockholm-ferry-walk.js');
      const layout=postcardLayout, at=locatePostcardPlaces(layout,postcardLandmark);
      const old={...layout,rooms:layout.rooms.filter(r=>r.id!=='stockholm-chart-print-room')};
      const prior=locatePostcardPlaces(old,postcardLandmark);
      return [
        [[-8.83,-.52],[-8.81,-.52],[-8.79,-.52],[-6.28,2.01],[-6.28,2.03],[-6.28,2.05],
         [-6.91,-2.97],[-5.01,-.73],[-8.81,1.31],[-6.91,.62,-.1],[-6.91,.62,.1]]
          .map(([x,z,y=0])=>at({x,y,z})??null),
        [[-7.73,-.32],[-6.09,-.32],[-6.8,-6.3],[-14.85,-17.85]].map(([x,z])=>prior({x,y:0,z})??null),
        ferryWalk.finishClue(old)
      ];
    }""")
    assert boundary == [[None,None,room,room,None,None]+[None]*5,[None,None,pavilion,office],
                        "You reached the chart table. The open side of the pavilion leads back to the quay."], boundary
    records[-1]["gatesGroundBenchAndArchiveChecked"] = True
    print(f"PASS {renderer} {room}", flush=True)
    return records


def sieve_openings(path, frame, pose):
    """Count visible bright wires beside dark apertures in each real 2× screen."""
    width, height = frame
    focal = 2*min(.77*width, 1.25*height)
    px, py, pz, yaw = pose
    with Image.open(path) as image:
        pixels = image.convert("RGB")
    counts = []
    for columns,pitch,centre,v in [(14,.049,1.564,0), (37,.0185,1.154,.00925)]:
        rise = math.sqrt(1-.56**2)
        dy = centre+.56*v+rise*.004-py-1.33
        dz = -2.363+rise*v-.56*.004-pz
        def light(column):
            dx = -17.38 + (column-columns/2)*pitch-px
            depth = dx*math.sin(yaw)+dz*math.cos(yaw)
            x = round(width/2 + focal*(dx*math.cos(yaw)-dz*math.sin(yaw))/depth - .5)
            y = round(height/2 - focal*dy/depth - .5)
            return sum(pixels.getpixel((x,y)))
        clear = sum(light(i)-light(i+.5)>38 for i in range(1,columns-1))
        assert clear >= (columns-2)*.6, (path.name,columns,clear)
        counts.append(clear)
    return counts


def grain_span(path, frame):
    """Measure horizontal spans of naturally lit salt faces inside the actual postcard."""
    width, height = frame
    with Image.open(path) as image:
        pixels = image.convert("RGB").load()
    spans = []
    for y in range(height//5,4*height//5):
        row = (pixels[x,y] for x in range(width//14,13*width//14))
        salt = bytes(150<=r<=180 and 150<=g<=180 and 126<=b<=165 and -2<=g-r<15 and g-b>=12 for r,g,b in row)
        spans.extend(m.end()-m.start() for m in re.finditer(b"\x01{2,}",salt))
    assert len(spans) > height*.18, (path.name,len(spans))
    return median(spans)


def check_salt_grading_shed(page, renderer, out):
    world, room, bridge = "saffron-tideworks", "Salt Grading Shed", "Salt Pan Footbridge"
    game = Path(__file__).resolve().parents[1]
    fixtures = game / "work/full-game/checks/CityDistrictRoutes/place-routes.json"
    passage = json.loads(fixtures.read_bytes())["saffron-salt-grading-shed"]["walk"]
    study = game / "verification/arda-worlds/saffron-salt-grading-shed/route-study.json"
    exits = json.loads(study.read_bytes())["continuations"]
    records, grains = [], []
    open_archive(page,world,bridge)

    def photo(label, caption, heading=None):
        if heading is not None:
            face(page, heading)
        card = download(page,world,caption,out/f"salt-grading-{label}.png")
        records.append(card)
        return card

    page.locator("#inspect-scenic").click()
    photo("drum","Tide tracing drum")
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]+16.5,postcardPose[2]+12)<.02")
    assert page.evaluate("postcardSoftware") == (renderer=="software")
    walk(page,(-18.1,-12))
    photo("landing",None,0)

    for x,z in passage:
        walk(page,(x,z))
        if (x,z) in [(-18.1,-8.64),(-12.05,-5.09)]:
            continue
        expected = room if -19.75<x<-12.05 and -8.64<z<-1.27 else None
        assert ground_caption(page) == [0,expected], (x,z,ground_caption(page))
        if [x,z] == [-15.84,-6.5]:
            photo("room",room,0)
        if z != -3.59:
            continue
        screen = x == -17.38
        label = {-17.38:"sieves",-15.8:"coarse",-14.76:"medium",-13.73:"fine"}[x]
        walk(page,(x,-4.42 if screen else -3.87))
        px,_,pz,_ = page.evaluate("postcardPose")
        card = photo(label,room,math.atan2(x-px,-2.36-pz))
        close,error = magnified_postcard(page,world,room,out/f"salt-grading-{label}-2x.png",card["pose"])
        close["centeredCropError"] = error
        if screen:
            close["visibleWireAperturePairs"] = sieve_openings(out/close["file"],close["frame"],close["pose"])
        else:
            close["medianGrainSpanPixels"] = grain_span(out/close["file"],close["frame"])
            grains.append(close["medianGrainSpanPixels"])
        records.append(close)
    assert grains[0]>1.6*grains[1] and grains[1]>1.55*grains[2], grains
    photo("hall-door",None,-math.pi/2)
    hall = exits["fromHallDoorThroughGaugeHall"]
    # Stay clear of the masonry corner in the narrow passage beside the hall.
    hall = [(-11.12,-7), (-11.12,-8.55), *hall]
    for pt in hall:
        walk(page,pt)
        if pt == [-4,4]:
            photo("gauge-hall",None,math.pi/2)
    for pt in [*reversed(hall[:-1]),*reversed(passage),*exits["fromPanDoorAcrossFootbridge"]]:
        walk(page,pt)
        if pt == [-30.5,-12]:
            assert ground_caption(page) == [2,bridge]
            photo("bridge",bridge,-math.pi/2)
    photo("west-bank",None,math.pi/2)
    limits = page.evaluate("""async () => {
      const {locatePostcardPlaces}=await import('/postcard-places.js');
      const layout=postcardLayout, at=locatePostcardPlaces(layout,postcardLandmark);
      const old=locatePostcardPlaces({...layout,rooms:layout.rooms.filter(r=>r.id!=='salt-grading-shed')},postcardLandmark);
      return [[[-18.1,-8.66],[-18.1,-8.64],[-18.1,-8.62],[-12.07,-5.09],[-12.05,-5.09],[-12.03,-5.09],
        [-15.84,-2.24],[-19.75,-4.95],[-15.84,-6.5,.1],[-15.84,-6.5,-.1]].map(([x,z,y=0])=>at({x,y,z})??null),
        [[-15.84,-6.5,0],[-30.5,-12,2],[-4,4,0]].map(([x,z,y])=>old({x,y,z})??null)];
    }""")
    assert limits == [[None,None,room,room,None,None]+[None]*4,[None,bridge,None]], limits
    records[-1]["gatesBenchGroundArchiveAndOriginalBridgeChecked"] = True
    print(f"PASS {renderer} {room}", flush=True)
    return records


def projected_samples(path, frame, pose, samples, zoom=2):
    """Read native pixels at authored points from the captured player's actual camera."""
    px,py,pz,yaw = pose
    width,height = frame
    focal = zoom*min(.77*width,1.25*height)
    with Image.open(path) as image:
        image = image.convert("RGB")
    readings = {}
    for name,(x,y,z) in samples.items():
        dx,dz = x-px,z-pz
        depth = dx*math.sin(yaw)+dz*math.cos(yaw)
        assert depth>0, (path.name,name,depth)
        sx = round(width/2+focal*(dx*math.cos(yaw)-dz*math.sin(yaw))/depth-.5)
        sy = round(height/2-focal*(y-py-1.33)/depth-.5)
        assert 1<=sx<width-1 and 1<=sy<height-1, (path.name,name,sx,sy)
        rgb = ImageStat.Stat(image.crop((sx-1,sy-1,sx+2,sy+2))).median
        readings[name] = {"pixel":[sx,sy],"rgb":rgb}
    return readings


def paver_stones(path, frame, pose, finished):
    """Read the empty socket and the two basalt keys from the native magnified frame."""
    samples = ({"seated key": (6.747741,5.027560,27.192050), "limestone": (6.735822,5.129731,27.246653)}
               if finished else {"empty socket": (4.727741,4.999036,27.234498), "loose key": (5.169709,4.992307,27.168360)})
    readings = projected_samples(path,frame,pose,samples)
    for name,reading in readings.items():
        rgb = reading["rgb"]
        if name.endswith("key"):
            assert max(rgb)<115 and max(rgb)-min(rgb)<22, (name,rgb)
        else:
            assert min(rgb)>90 and rgb[0]-rgb[2]>18, (name,rgb)
    return readings


def check_pavers_yard(page, renderer, out):
    world, yard, lookout = "lisbon", "Calçada Paver’s Yard", "Miradouro do Ascensor"
    game = Path(__file__).resolve().parents[1]
    fixtures = game / "work/full-game/checks/CityDistrictRoutes/place-routes.json"
    fixture = json.loads(fixtures.read_bytes())["lisbon-calcada-pavers-yard"]
    passage = fixture["walk"]
    exits = json.loads((game/"verification/arda-worlds/lisbon-calcada-pavers-yard/route-study.json").read_bytes())["continuations"]
    records = []
    open_archive(page,world,lookout)

    def photo(label,caption,heading=None):
        if heading is not None:
            face(page,heading)
        card = download(page,world,caption,out/f"calcada-{label}.png")
        records.append(card)
        return card

    page.locator("#inspect-scenic").click()
    photo("caravel","Caravel azulejos")
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]+18,postcardPose[2]-15.45)<.02")
    assert page.evaluate("postcardSoftware") == (renderer=="software")
    # Follow the original painted direction signs to Casa and return through its balcony stair.
    from lisbon_wayfinding_check import EAST_READ, SIGN, WALK, WEST_READ
    approach = [(-18,18.6),*WALK[:WALK.index(EAST_READ)+1],(7.98,28.8),(9,28.75),*fixture["amber"]]
    for pt in approach:
        if pt==[2.25,29.56]:
            face(page,math.pi/2)
            for tx in [-1.5,-.75,0,.75,1.5]:
                walk(page,(tx,29.56))
        # Recenter between the close rails before stepping off the balcony stair.
        if pt==[20.15,30.85]:
            for tx in [17.75,18.75,19.25,19.75]:
                walk(page,(tx,30.85))
        walk(page,pt)
        if pt in [WEST_READ,EAST_READ]:
            px,_,pz,_ = page.evaluate("postcardPose")
            photo("sign-west" if pt==WEST_READ else "sign-east",None,math.atan2(SIGN[0]-px,SIGN[1]-pz))
        if list(pt)==[11.87,31.6]:
            y,place = ground_caption(page)
            assert abs(y-6.97)<.025 and place is None, (pt,y,place)
            photo("casa-balcony",None,math.pi/2)
    photo("lane-gate",None,-math.pi/2)
    for x,z in passage:
        walk(page,(x,z))
        if (x,z) in [(7.98,25.61),(4.58,22.64)]:
            continue
        expected = yard if 3.32<x<7.98 and 22.64<z<28.01 else None
        y,place = ground_caption(page)
        assert abs(y-3.6)<.025 and place==expected, (x,z,y,place)
        if (x,z)==(5.65,23.93):
            photo("pair",yard,0)
        if z!=24.68:
            continue
        finished = x>5.65
        label = "finished" if finished else "working"
        photo(label+"-panel",yard,0)
        cx = 6.88 if finished else 4.85
        walk(page,(cx,25.45))
        px,_,pz,_ = page.evaluate("postcardPose")
        card = photo(label,yard,math.atan2(cx-px,27.22-pz))
        close,error = magnified_postcard(page,world,yard,out/f"calcada-{label}-2x.png",card["pose"])
        close["centeredCropError"] = error
        close["stoneSamples"] = paver_stones(out/close["file"],close["frame"],close["pose"],finished)
        records.append(close)
    photo("square-gate",None,0)
    street = exits["fromSquareGateThroughLookoutToStreet"]
    for pt in street:
        walk(page,pt)
        if pt==[-18,21.55]:
            photo("lookout",lookout,math.pi)
    assert ground_caption(page)==[0,None],ground_caption(page)
    for pt in [*reversed(street[:-1]),*reversed(passage),*exits["fromCalcadaGateThroughTileStudioToStreet"]]:
        walk(page,pt)
        if pt==[.36,1.1]:
            photo("studio","Oficina do Azulejo",math.pi/2)
    photo("market-street",None,0)
    limits = page.evaluate("""async () => {
      const {locatePostcardPlaces}=await import('/postcard-places.js');
      const layout=postcardLayout,at=locatePostcardPlaces(layout,postcardLandmark);
      const previous=locatePostcardPlaces({...layout,rooms:layout.rooms.filter(r=>r.id!=='calcada-pavers-yard')},postcardLandmark);
      return [[[8,25.61],[7.98,25.61],[7.96,25.61],[4.58,22.66],[4.58,22.64],[4.58,22.62],
        [5.65,27.22],[3.32,25.32],[5.65,23.93,0],[5.65,23.93,3.65],[5.65,23.93,3.55]]
        .map(([x,z,y=3.6])=>at({x,y,z})??null),
        [[4.85,25.45,3.6],[-18,21.55,3.6],[.36,1.1,0],[11.87,31.6,6.97]].map(([x,z,y])=>previous({x,y,z})??null)];
    }""")
    assert limits==[[None,None,yard,yard,None,None]+[None]*5,[None,lookout,"Oficina do Azulejo",None]],limits
    records[-1]["gatesBenchFloorAndArchiveChecked"] = True
    print(f"PASS {renderer} {yard}",flush=True)
    return records


def wheel_samples(path, frame, pose, finished):
    points = ({"seated spoke": (.77097,1.415,7.75553), "iron tyre": (.37529,1.415,7.68867)}
              if finished else {"mortise bottom": (-1.53877,1.415,7.77709), "loose tenon": (-1.76904,1.175,7.61094)})
    observed = projected_samples(path,frame,pose,points)
    if finished:
        wood,iron = (observed[key]["rgb"] for key in ("seated spoke","iron tyre"))
        assert wood[0]-wood[2]>45 and max(iron)-min(iron)<25 and max(iron)<145,observed
    else:
        floor,tenon = (observed[key]["rgb"] for key in ("mortise bottom","loose tenon"))
        assert floor[0]<95 and floor[0]>floor[2] and tenon[0]-floor[0]>65 and tenon[0]-tenon[2]>42,observed
    return observed


def check_wheelwrights_yard(page, renderer, out):
    world,yard,pottery,copper = "gyumri","Wheelwright’s Yard","Gyumri Pottery Workshop","Gyumri Coppersmith"
    game = Path(__file__).resolve().parents[1]
    fixtures = game/"work/full-game/checks/CityDistrictRoutes/place-routes.json"
    fixture = json.loads(fixtures.read_bytes())["gyumri-wheelwrights-yard"]
    study = game/"verification/arda-worlds/gyumri-wheelwrights-yard/route-study.json"
    exits = json.loads(study.read_bytes())["continuations"]
    records = []
    open_archive(page,world,pottery)

    def photo(label,caption,target=None):
        if target:
            px,_,pz,_ = page.evaluate("postcardPose")
            face(page,math.atan2(target[0]-px,target[1]-pz))
        card = download(page,world,caption,out/f"wheelwright-{label}.png")
        records.append(card)
        return card

    page.locator("#inspect-scenic").click()
    photo("rosette","Stonecutters’ rosette")
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-8,postcardPose[2]+8.15)<.02")
    assert page.evaluate("postcardSoftware") == (renderer=="software")
    photo("pottery-entrance",None,(8,-4))
    walk(page,(0,-8.85))
    photo("workshop-sign",None,(0,-6.34))
    for pt in fixture["cyan"]:
        if list(pt)==[3.35,3.3]:
            walk(page,(3.35,2.55))
            photo("arch-gate",None,(.26,3.79))
        walk(page,pt)
        if list(pt)==[-5,-8]:
            photo("carriage-arch",None,(0,-8))
    for x,z in fixture["walk"]:
        walk(page,(x,z))
        if (x,z) in [(2.1,3.9),(3.45,6.19)]:
            continue
        expected = yard if -3.55<x<3.45 and 3.90<z<8.68 else None
        assert ground_caption(page)==[0,expected], (x,z,ground_caption(page))
        if (x,z)==(-.08,4.7):
            photo("pair",yard,(-.08,7.81))
        if (x,z)==(2.45,6.19):
            photo("arch-return-sign",yard,(.26,4.01))
        if (x,z)==(-.08,4.7):
            photo("apricot-return-sign",yard,(3.34,7.90))
        if z==5.15:
            photo("loose-wheel" if x<0 else "finished-wheel",yard,(x,7.81))
        if z==6.43 and x in [-2.3,1.23]:
            complete = x>0
            label = "seated" if complete else "open"
            card = photo(label,yard,(.55,7.75) if complete else (-1.549,7.792))
            close,error = magnified_postcard(page,world,yard,out/f"wheelwright-{label}-2x.png",card["pose"])
            close["centeredCropError"] = error
            close["wheelSurfaces"] = wheel_samples(out/close["file"],close["frame"],close["pose"],complete)
            records.append(close)
    court = exits["fromApricotGateThroughPotteryToArch"]
    for pt in court:
        walk(page,pt)
        if pt==[4.6,9.2]:
            walk(page,(6.3,9.2))
            photo("court-gate",None,(3.56,7.90))
            photo("apricot",None,(8.2,10.7))
        if pt==[9.8,.3]:
            photo("potter",pottery,(7.06,.73))
    # Return along the public path through the apricot courtyard, then leave by the arch gate.
    # Give the tree's stone ring room on the return, including when turning from the potter's wheel.
    for pt in [(0,-8),(8,-8),(17.5,-8),(17.5,3.2),(19,5),(19,10),(12,8.2),(8.2,8.1),
               (6.2,8.2),(4.6,9.2),*reversed(fixture["walk"]),*exits["fromArchGateThroughCoppersmithToLane"]]:
        walk(page,pt)
        if pt==[-6.45,-15.05]:
            photo("coppersmith",copper,(-7.9,-16.1))
    photo("copper-lane",None,(-4.7,-16.1))
    limits = page.evaluate("""async () => {
      const {locatePostcardPlaces}=await import('/postcard-places.js');
      const layout=postcardLayout,at=locatePostcardPlaces(layout,postcardLandmark);
      const prior=locatePostcardPlaces({...layout,rooms:layout.rooms.filter(r=>r.id!=='wheelwrights-yard')},postcardLandmark);
      return [[[2.1,3.88],[2.1,3.9],[2.1,3.92],[3.43,6.19],[3.45,6.19],[3.47,6.19],
        [-.08,7.81],[-3.55,6.29],[-.08,4.7,.1],[-.08,4.7,-.1]].map(([x,z,y=0])=>at({x,y,z})??null),
        [[-.08,4.7],[9.8,.3],[-6.45,-15.05],[0,-8]].map(([x,z])=>prior({x,y:0,z})??null)];
    }""")
    assert limits==[[None,None,yard,yard,None,None]+[None]*4,[None,pottery,copper,None]],limits
    records[-1]["checkedBothGatesBenchHeightAndArchive"] = True
    print(f"PASS {renderer} {yard}",flush=True)
    return records


def dispatch_reference(path, frame, pose, summit):
    # The station base has a solid patch that stays legible on the tiny engraved reference.
    station = (28.70,1.209,27.661) if summit else (25.3185,1.0895,27.661)
    plate = (27.903,.8043,27.13) if summit else (25.55,.80593,27.13)
    samples = projected_samples(path,frame,pose,{"station":station,"reference engraving":plate},zoom=1)
    pigment = samples["station"]["rgb"]
    assert 45<pigment[0]<85 and pigment[1]>pigment[0], samples
    x,y = samples["reference engraving"]["pixel"]
    with Image.open(path) as image:
        patch = image.convert("RGB").crop((x-2,y-2,x+3,y+3))
    # At handheld resolution the engraving is only a few pixels wide; MSAA blends its edges.
    pixels = (patch.getpixel((i,j)) for i in range(5) for j in range(5))
    matches = sum(max(abs(a-b) for a,b in zip(rgb,pigment))<=8 for rgb in pixels)
    assert matches>=2, (path.name,samples,matches)
    samples["matchingEngravingPixels"] = matches
    return samples


def dispatch_samples(path, frame, pose, summit):
    x,y = (28.25,1.44) if summit else (25.95,1.19)
    station = (28.6274,1.4807,27.661) if summit else (25.3185,1.0895,27.661)
    observed = projected_samples(path,frame,pose,{
        "brass cabin":(x,y,27.343), "recessed window":(x-.03,y+.04,27.348), "station silhouette":station})
    brass,window,profile = (observed[k]["rgb"] for k in ("brass cabin","recessed window","station silhouette"))
    assert brass[0]-brass[2]>45 and brass[0]-window[0]>45, observed
    assert profile[1]>profile[0] and max(profile)<160, observed
    return observed


def check_dispatch_office(page, renderer, out):
    world,office,carrier = "kestrel-cableway","Cableway Dispatch Office","Parked Inspection Carrier"
    game = Path(__file__).resolve().parents[1]
    fixtures = game/"work/full-game/checks/CityDistrictRoutes/place-routes.json"
    route = json.loads(fixtures.read_bytes())["kestrel-cableway-dispatch-office"]
    study = game/"verification/arda-worlds/kestrel-cableway-dispatch-office/route-study.json"
    exits = json.loads(study.read_bytes())["continuations"]
    records = []
    open_archive(page,world,carrier)

    def photo(label,caption,target=None):
        if target:
            px,_,pz,_ = page.evaluate("postcardPose")
            face(page,math.atan2(target[0]-px,target[1]-pz))
        card = download(page,world,caption,out/f"dispatch-{label}.png")
        records.append(card)
        return card

    page.locator("#inspect-scenic").click()
    photo("rope-splice","Haul-rope splice")
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-28.1,postcardPose[2]-9.2)<.02")
    assert page.evaluate("postcardSoftware")==(renderer=="software")
    action = page.locator("#inspect-dispatch")
    for pt in route["amber"][route["amber"].index([28.1,9.85]):]:
        walk(page,pt)
        if pt==[28.5,14.2]:
            assert abs(ground_caption(page)[0]-.24)<.005
            photo("carrier-window",carrier,(1,-3.5))
        if pt==[28.1,17.7]:
            photo("carrier-gate",None,(28.1,22.5))
    for x,z in route["walk"]:
        walk(page,(x,z))
        if (x,z) in [(28.1,22.5),(23.9,24.5)]:
            continue
        expected = office if 23.90<x<31.10 and 22.50<z<28.50 else None
        assert ground_caption(page)==[0,expected], (x,z,ground_caption(page))
        if (x,z)==(27.1,24.55):
            photo("model",office,(27.1,27.65))
        if (x,z)==(25.95,26.32):
            photo("carrier-return-sign",office,(30.14,22.66))
        if (x,z)==(28.25,26.32):
            photo("winch-return-sign",office,(24.06,26.60))
        if z!=25.32:
            continue
        summit = x>27.1
        label = "summit" if summit else "valley"
        walk(page,(x,25.77))
        assert action.is_visible() and action.inner_text()=="Send to summit"
        if summit:
            action.click()
            assert action.inner_text()=="Return to valley"
        walk(page,(x,25.32))
        wide = photo(label+"-station",office,(x,27.65))
        wide["stationAndReference"] = dispatch_reference(out/wide["file"],wide["frame"],wide["pose"],summit)
        walk(page,(x,25.77))
        target = (x+(.24 if summit else -.30),27.75)
        card = photo(label,office,target)
        close,error = magnified_postcard(page,world,office,out/f"dispatch-{label}-2x.png",card["pose"])
        close["centeredCropError"] = error
        close["modelSamples"] = dispatch_samples(out/close["file"],close["frame"],close["pose"],summit)
        records.append(close)
        if summit:
            action.click()
            assert action.inner_text()=="Send to summit"
    hall = exits["fromWestDoorThroughWinchHallToSouthStreet"]
    for pt in hall:
        walk(page,pt)
        if pt==[13,3]:
            photo("hall-directions",None,(9.49,6.38))
        if pt==[18,24.5]:
            photo("winch-gate",None,(23.9,24.5))
        if pt==[-3,3]:
            photo("winch-hall",None,(3,-2))
    for pt in [*reversed(hall[:-1]),*reversed(route["walk"]),*exits["fromSouthDoorThroughParkedCarrierToWinchExit"]]:
        walk(page,pt)
        if pt==[28.5,14.2]:
            photo("carrier-return",carrier,(28.1,11.9))
    limits = page.evaluate("""async () => {
      const {locatePostcardPlaces}=await import('/postcard-places.js');
      const layout=postcardLayout,at=locatePostcardPlaces(layout,postcardLandmark);
      const prior=locatePostcardPlaces({...layout,rooms:layout.rooms.filter(r=>r.id!=='cableway-dispatch-office')},postcardLandmark);
      const noCounter=locatePostcardPlaces({...layout,blocks:layout.blocks.filter(b=>b.x!==27.1||b.z!==27.65)},postcardLandmark);
      return [[[28.1,22.48],[28.1,22.50],[28.1,22.52],[23.92,24.5],[23.90,24.5],[23.88,24.5],
        [27.1,27.65],[31.1,25.5],[27.1,24.55,.1],[27.1,24.55,-.1]].map(([x,z,y=0])=>at({x,y,z})??null),
        [[27.1,24.55,0],[28.1,14.2,.24],[-3,3,0]].map(([x,z,y])=>prior({x,y,z})??null),
        noCounter({x:27.1,y:0,z:24.55})??null];
    }""")
    assert limits==[[None,None,office,office,None,None]+[None]*4,[None,carrier,None],None],limits
    records[-1]["gatesFloorCounterAndOriginalEditionChecked"] = True
    print(f"PASS {renderer} {office}",flush=True)
    return records


def rush_readings(path, frame, pose, state):
    """Measure the reeds at adjacent intersections on the actual standing player's postcard."""
    if state == "finished":
        readings = projected_samples(path,frame,pose,{"red row":(-13.356,1.4734,30.5407),
            "straw row":(-13.356,1.3438,30.3679)})
        assert readings["red row"]["rgb"][0]-readings["red row"]["rgb"][1]>27,readings
        r,g,b = readings["straw row"]["rgb"]
        assert r>g+7 and g>b+25 and r-g<36,readings
    else:
        crossing = (-15.896,1.4734,30.5407) if state=="woven" else (-15.896,1.4630,30.5485)
        readings = projected_samples(path,frame,pose,{"crossing":crossing,"next warp":(-15.788,1.4630,30.5485)})
        r,g,_ = readings["crossing"]["rgb"]
        assert (r-g>26 if state=="woven" else g>r+4),readings
        r,g,_ = readings["next warp"]["rgb"]
        assert g>r+4,readings
    return readings


def check_rush_weavers_shelter(page, renderer, out):
    world,place = "reedline-conservatory","Rush Weaver’s Shelter"
    hide,house = "Sedge Pool Bird Hide","Sedge Mounting House"
    game = Path(__file__).resolve().parents[1]
    route = json.loads((game/"work/full-game/checks/CityDistrictRoutes/place-routes.json").read_bytes())["reedline-rush-weavers-shelter"]
    study = game/"verification/arda-worlds/reedline-rush-weavers-shelter/route-study.json"
    paths = json.loads(study.read_bytes())["continuations"]
    records = []
    open_archive(page,world,hide)
    action = page.locator("#inspect-weave")

    def photo(label,name,target=None):
        if target:
            x,_,z,_ = page.evaluate("postcardPose")
            face(page,math.atan2(target[0]-x,target[1]-z))
        card = download(page,world,name,out/f"rush-{label}.png")
        records.append(card)
        return card

    def sample(label,target=None):
        card = photo(label,place,target)
        enlarged,error = magnified_postcard(page,world,place,out/f"rush-{label}-2x.png",card["pose"])
        enlarged["centeredCropError"] = error
        enlarged["reedIntersections"] = rush_readings(out/enlarged["file"],enlarged["frame"],enlarged["pose"],label)
        records.append(enlarged)
        return card

    page.locator("#inspect-scenic").click()
    photo("herbarium","Pressed reed herbarium")
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-7.8,postcardPose[2]-32.8)<.02")
    assert page.evaluate("postcardSoftware") == (renderer=="software")
    for pt in route["amber"][route["amber"].index([7.8,32.8]):]:
        walk(page,pt)
        if pt==[7.8,39.6]:
            photo("pool",hide,(7.8,43))
        if pt==[2,36]:
            photo("hide-directions",None,(4.633,37))
    for x,z in route["walk"]:
        walk(page,(x,z))
        if (x,z) not in [(-11.3,28.72),(-16.7,25.6)]:
            expected = place if x<-11.3 and z>25.6 else None
            assert ground_caption(page)==[0,expected],(x,z,ground_caption(page))
        if (x,z)==(-9.98,28.72):
            walk(page,(-8.55,29.38))
            photo("garden-gate",None,(-11.18,26.82))
            walk(page,(x,z))
        if (x,z)==(-13.68,28):
            assert action.is_hidden()
            walk(page,(-14.65,27.58))
            sample("finished",(-13.36,30.38))
        if (x,z)==(-14.95,27.4):
            walk(page,(-14.95,26.40))
            photo("bench",place,(-14.95,30.38))
        if (x,z)==(-16.22,28):
            walk(page,(-17.14,27.94))
            assert action.is_visible() and action.inner_text()=="Weave strip"
            original = sample("loose",(-15.86,30.38))
            action.click()
            assert action.inner_text()=="Lift strip" and action.get_attribute("aria-pressed")=="true"
            woven = sample("woven")
            assert original["pose"][:3]==woven["pose"][:3] and abs(math.remainder(original["pose"][3]-woven["pose"][3],math.tau))<1e-12
            assert original["sha256"]!=woven["sha256"]
            action.click()
            restored = photo("loose-restored",place)
            assert restored["sha256"]==original["sha256"] and action.inner_text()=="Weave strip"
        if (x,z)==(-16.70,24.48):
            assert action.is_hidden()
            walk(page,(-17.28,22.95))
            photo("meadow-gate",None,(-14.82,25.48))
    mount = paths["fromMeadowGateThroughMountingHouseToGardenFork"]
    for pt in mount:
        walk(page,pt)
        if pt==[-26.25,16.7]:
            photo("house-directions",None,(-28.16,13.04))
        if pt==[-27.75,9.65]:
            photo("mounted-sedges",house,(-31.64,9.61))
    for pt in [*reversed(mount[:-1]),*reversed(route["walk"]),*paths["fromGardenGateThroughBirdHideToMistGallery"]]:
        walk(page,pt)
        if pt==[7.8,36.4]:
            photo("hide-return",hide,(7.8,41.4))
    photo("mist-gallery",None,(2,0))
    limits = page.evaluate("""async () => {
      const {locatePostcardPlaces}=await import('/postcard-places.js');
      const layout=postcardLayout,at=locatePostcardPlaces(layout,postcardLandmark);
      const old=locatePostcardPlaces({...layout,rooms:layout.rooms.filter(r=>r.id!=='rush-weavers-shelter')},postcardLandmark);
      const bare=locatePostcardPlaces({...layout,blocks:layout.blocks.filter(b=>b.x!==-14.95||b.z!==30.38)},postcardLandmark);
      return [[[-11.28,28.72],[-11.30,28.72],[-11.32,28.72],[-16.7,25.62],[-16.7,25.60],[-16.7,25.58],
        [-14.95,30.38],[-11.3,26.68],[-14.95,27.4,.1],[-14.95,27.4,-.1]].map(([x,z,y=0])=>at({x,y,z})??null),
        [[-14.95,27.4],[7.8,39.6],[-27.75,9.65]].map(([x,z])=>old({x,y:0,z})??null),bare({x:-14.95,y:0,z:27.4})??null];
    }""")
    assert limits==[[None,None,place,place,None,None]+[None]*4,[None,hide,house],None],limits
    print(f"PASS {renderer} {place}",flush=True)
    return records


def pilot_tide_bands(path, frame, pose, shore_staff, zoom=2):
    x,z = (1.7082,-13.9829) if shore_staff else (2.8,-23.153)
    lift = 3 if shore_staff else 0
    samples = projected_samples(path,frame,pose,{label:(x,level+lift,z)
        for label,level in [("upper record",-.74),("lower record",-1.10),("wet line",-1.52)]},zoom)
    high,low,wet = samples.values()
    assert high["pixel"][1]<low["pixel"][1]<wet["pixel"][1],samples
    assert high["rgb"][1]>low["rgb"][1]+5 and low["rgb"][0]>low["rgb"][1]+8,samples
    if not shore_staff:
        # The distant wet edge spans only one pixel row on a small phone. Its 3×3
        # median mixes dry and submerged timber, so read a registered edge pixel.
        sx,sy = wet["pixel"]
        with Image.open(path) as image:
            neighborhood = [(image.getpixel((x,y))[:3],x,y) for x in range(sx-3,sx+4) for y in range(sy-1,sy+2)]
        edge = [p for p in neighborhood if p[0][1]>p[0][0]+8 and p[0][2]>p[0][0]+4 and p[0][1]>104]
        assert edge,(samples,neighborhood)
        rgb,x,y = min(edge,key=lambda p:math.dist(p[0],(107,141,129)))
        assert math.dist(rgb,(107,141,129))<61,(samples,rgb)
        wet.update(pixel=[x,y],rgb=list(rgb))
    assert wet["rgb"][1]>wet["rgb"][0]+8 and wet["rgb"][2]>wet["rgb"][0]+4,samples
    return samples


def check_pilot_landing(page, renderer, out):
    world,landing,shed = "harbor","Pilot Landing","Net Mending Shed"
    game = Path(__file__).resolve().parents[1]
    route = json.loads((game/"work/full-game/checks/CityDistrictRoutes/place-routes.json").read_bytes())["harbor-pilot-landing"]
    study = game/"verification/arda-worlds/harbor-pilot-landing/route-study.json"
    exits = json.loads(study.read_bytes())["continuations"]
    open_archive(page,world,shed)
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-10,postcardPose[2]+5.4)<.02")
    assert page.evaluate("postcardSoftware")==(renderer=="software")
    records = []

    def photo(label,place,target=None):
        if target:
            x,_,z,_ = page.evaluate("postcardPose")
            face(page,math.atan2(target[0]-x,target[1]-z))
        card = download(page,world,place,out/f"pilot-{label}.png")
        records.append(card)
        return card

    def read_post(label,place,target,shore_staff):
        wide = photo(label,place,target)
        enlarged,error = magnified_postcard(page,world,place,out/f"pilot-{label}-2x.png",wide["pose"])
        enlarged["centeredCropError"] = error
        enlarged["bands"] = pilot_tide_bands(out/enlarged["file"],enlarged["frame"],enlarged["pose"],shore_staff)
        records.append(enlarged)

    shed_to_mark = exits["eastReturnThroughShedToBreakwaterMark"]
    for pt in shed_to_mark[shed_to_mark.index([10,-5]):]:
        walk(page,pt)
        if pt==[11.5,-1.55]:
            photo("original-torn-net",shed,(13.23,-1.60))
    face(page,.48833)
    photo("range-mark","Breakwater range mark")
    for pt in route["amber"]:
        walk(page,pt)
    def check_floor():
        x,y,z,_ = page.evaluate("postcardPose")
        if 1.42<=x<=3.42 and -12.50<z<-8.5:
            grade = .54*(-8.5-z)/4
        elif 4.60<x<8.4 and -14.46<z<-12.64:
            grade = .54*(8.4-x)/3.8
        else:
            grade = .54 if 1.20<x<4.60 and -14.60<z<-12.50 else 0
        assert abs(y-grade)<.001 and ground_caption(page)[1]==(landing if grade==.54 else None),(x,y,z,grade)
    for x,z in route["walk"]:
        walk(page,(x,z))
        check_floor()
        if (x,z)==(2.42,-7.86):
            photo("gangway",None,(2.42,-15))
        if (x,z)==(2.42,-10.5):
            photo("north-ramp",None,(1.63,-14.01))
        if (x,z)==(3.05,-13.58):
            photo("deck",landing,(-2.3,-22.8))
        if (x,z)==(3.47,-13.58):
            walk(page,(4.43,-13.37))
            read_post("staff",landing,(1.63,-14.01),True)
        if (x,z)==(6.5,-13.55):
            photo("east-ramp",None,(1.63,-14.01))
    walk(page,(14.25,-13.65))
    read_post("witness",None,(2.8,-23.153),False)
    walk(page,(9.21,-13.55))
    for pt in shed_to_mark:
        walk(page,pt)
        if pt==[11.5,1.55]:
            photo("mended-net",shed,(13.23,1.60))
    for pt in [*reversed(shed_to_mark[:-1]),*reversed(route["walk"])]:
        walk(page,pt)
        if pt in route["walk"]:check_floor()
    walk(page,(2.42,-7.08))
    for pt in exits["northGangwayToBreakwaterAndBackThroughShed"]:
        walk(page,pt)
    photo("quay-return",None,(10,-2))
    limits = page.evaluate("""async () => {
      const {locatePostcardPlaces}=await import('/postcard-places.js');
      const layout=postcardLayout, at=locatePostcardPlaces(layout,postcardLandmark);
      const absent=change=>locatePostcardPlaces({...layout,...change},postcardLandmark);
      const noRoom=absent({rooms:layout.rooms.filter(r=>r.id!=='pilot-landing')});
      const noDeck=absent({walkSurfaces:layout.walkSurfaces.filter(s=>s.startY!==s.endY)});
      const noStaff=absent({blocks:layout.blocks.filter(b=>b.x!==1.63||b.z!==-14.01)});
      return [[[2.42,-12.52,.54],[2.42,-12.48,.5373],[4.58,-13.55,.54],[4.62,-13.55,.5372],
       [3.05,-13.58,0],[3.05,-13.58,.60],[1.63,-14.01,.54],[4.03,-12.49,.54],[2.42,-7.86,0],
       [9.21,-13.55,0],[11.5,0,0]].map(([x,z,y])=>at({x,y,z})??null),
       [noRoom,noDeck,noStaff].map(lookup=>lookup({x:3.05,y:.54,z:-13.58})??null)];
    }""")
    assert limits==[[landing,None,landing,None]+[None]*6+[shed],[None]*3],limits
    print(f"PASS {renderer} {landing}",flush=True)
    return records


def fern_readings(path, frame, pose, frond, zoom):
    points = ({"left leaflet":(10.6782,1.3579,27.9638),"right leaflet":(11.1506,1.3547,27.9371)}
              if frond else {"curled stem":(9.0527,1.4621,27.9083),"central opening":(9.17,1.419,27.937)})
    samples = projected_samples(path,frame,pose,points,zoom)
    for name,point in samples.items():
        r,g,b = point["rgb"]
        green = g>r+10 and g>b+25
        assert green==(name!="central opening"),(path.name,name,samples)
    return samples


def check_fern_nursery(page, renderer, out):
    world,nursery,court = "cloudbell-conservatory","Fern Propagation Nursery","Rain Chain Court"
    game = Path(__file__).resolve().parents[1]
    route = json.loads((game/"work/full-game/checks/CityDistrictRoutes/place-routes.json").read_bytes())["cloudbell-fern-nursery"]
    study = game/"verification/arda-worlds/cloudbell-fern-nursery/route-study.json"
    exits = json.loads(study.read_bytes())["continuations"]
    open_archive(page,world,court)
    page.locator("#inspect-place").click()
    page.wait_for_function("Math.hypot(postcardPose[0]-21.8,postcardPose[2]-13.5)<.02")
    assert page.evaluate("postcardSoftware")==(renderer=="software")
    records = []

    def photo(label,name,target=None):
        if target:
            x,_,z,_ = page.evaluate("postcardPose")
            face(page,math.atan2(target[0]-x,target[1]-z))
        card = download(page,world,name,out/f"fern-{label}.png")
        records.append(card)
        return card

    for pt in route["amber"][route["amber"].index([21.8,13.5]):]:
        walk(page,pt)
        if pt==[20.1,16]:
            photo("copper-chain",court,(16.6,19.1))
        if pt==[16.12,28.5]:
            photo("overflow",court,(13.53,25.68))
    for x,z in route["walk"]:
        walk(page,(x,z))
        if (x,z) not in [(13.4,27.12),(9.48,22.4)]:
            expected = nursery if x<13.4 and z>22.4 else None
            assert ground_caption(page)==[0,expected],(x,z,ground_caption(page))
        if (x,z)==(10,24.72):
            photo("both-pots",nursery,(10,27.97))
        if x in (9.11,10.89):
            frond = x>10
            label = "open-frond" if frond else "fiddlehead"
            walk(page,(x,25.10 if frond else 25.58))
            wide = photo(label,nursery,(x+.05,27.97))
            close,error = magnified_postcard(page,world,nursery,out/f"fern-{label}-2x.png",wide["pose"])
            close["centeredCropError"] = error
            for card,zoom in [(wide,1),(close,2)]:
                card["specimen"] = fern_readings(out/card["file"],card["frame"],card["pose"],frond,zoom)
            records.append(close)
    hall = exits["conservatoryToFogChimes"]
    for pt in hall:
        walk(page,pt)
        if pt==[9.48,18.7]:
            photo("conservatory-gate",None,(10.91,22.27))
        if pt==[-16.25,-.7]:
            face(page,1.05947)
            photo("fog-chimes","Fog chimes")
    for pt in [*reversed(hall[:-1]),*reversed(route["walk"]),*exits["overflowToRainCourtAndSeedHall"]]:
        walk(page,pt)
        if pt==[18.7,20.3]:
            photo("court-return",court,(16.6,19.1))
    face(page,1.05947)
    photo("seed-hall","Fog chimes")
    limits = page.evaluate("""async () => {
      const {locatePostcardPlaces}=await import('/postcard-places.js');
      const layout=postcardLayout, at=locatePostcardPlaces(layout,postcardLandmark);
      const noBench=locatePostcardPlaces({...layout,blocks:layout.blocks.filter(b=>b.x!==10||b.z!==27.97)},postcardLandmark);
      const old=locatePostcardPlaces({...layout,rooms:layout.rooms.filter(r=>r.id!=='fern-nursery')},postcardLandmark);
      return [[[13.42,27.12],[13.40,27.12],[13.38,27.12],[9.48,22.42],[9.48,22.40],[9.48,22.38],
        [10,27.97],[13.4,24.195],[6.48,25.585],[10,24.72,-.1],[10,24.72,.1]].map(([x,z,y=0])=>at({x,y,z})??null),
        noBench({x:10,y:0,z:24.72})??null,old({x:10,y:0,z:24.72})??null,old({x:18.8,y:0,z:22})??null];
    }""")
    assert limits==[[None,None,nursery,nursery,None,None]+[None]*5,None,None,court],limits
    print(f"PASS {renderer} {nursery}",flush=True)
    return records


def install_postcard_observer(page):
    page.evaluate("""async () => {
      const {ArenaView}=await import('/arena.js'), render=ArenaView.prototype.render;
      ArenaView.prototype.render=function(player,...args){
        const result=render.call(this,player,...args);
        if(this.canvas.id==='inspect-view') {
          window.postcardWorld=this.world; window.postcardSoftware=!!this.software;
          window.postcardLayout=this.layout; window.postcardLandmark=this.scene?.explorePlace;
          window.postcardPose=[player.x,player.y,player.z,player.yaw];
        }
        return result;
      };
      const text=CanvasRenderingContext2D.prototype.fillText;
      CanvasRenderingContext2D.prototype.fillText=function(str,x,y,...args){
        if (!this.canvas.isConnected) (this.canvas.capturedCaption ??= []).push([str,y]);
        return text.call(this,str,x,y,...args);
      };
      const toBlob=HTMLCanvasElement.prototype.toBlob;
      HTMLCanvasElement.prototype.toBlob=function(...args){
        window.postcardText=this.capturedCaption ?? [];
        return toBlob.apply(this,args);
      };
      document.addEventListener('click', e=>{
        if(e.target.id!=='inspect-postcard') return;
        window.postcardCapturedPose=window.postcardPose.slice();
        window.postcardSource=document.querySelector('#inspect-view').toDataURL();
        window.postcardText=[];
      },true);
    }""")


def check(browser, origin, renderer, out):
    context = browser.new_context(viewport={"width":790,"height":620}, accept_downloads=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(origin, wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    install_postcard_observer(page)
    page.locator("#world").select_option("seoul")
    page.locator("#inspect-lobby").click()
    ready(page,"seoul")
    records = []
    for world, place, outside, inside in DOORWAYS:
        if world == "reedline-conservatory":
            open_archive(page,world,place)
            journal_before = page.locator("#journal-progress").inner_text()
        else:
            travel(page,world)
        visit = EXTRA_VISITS.get(place, {})
        prefix = visit.get("prefix", world)
        if visit:
            page.locator(visit.get("start", "#station-walk-toggle")).click()
            if world == "reedline-conservatory":
                page.wait_for_function("Math.hypot(postcardPose[0]-7.8, postcardPose[2]-32.8) < .02")
            for point in visit["approach"]:
                walk(page, point)
        for label, position, caption in [("street",outside,None),("inside",inside,place),("exit",outside,None)]:
            points = visit.get("exit", [position]) if label == "exit" else [position]
            for point in points:
                walk(page, point)
            heading = visit.get("headings", {}).get(label)
            if heading is not None:
                # Turn at the designated photo stop to frame the doorway or interior.
                face(page, heading)
            assert page.evaluate("postcardSoftware") == (renderer == "software")
            name = prefix + "-" + label + ".png"
            records.append(download(page,world,caption,out/name))
            if label == "inside":
                check_volume(page,place)
                records[-1]["sideDoorFloorAndArchiveChecks"] = True
                if world == "reedline-conservatory":
                    walk(page,(8.10,38.15))
                    face(page,.66)
                    records.append(download(page,world,place,out/"bird-hide-sketch.png"))
            if place == "Quay Sail Loft" and label == "inside":
                saved = page.evaluate("postcardPose")
                assert abs(saved[1]-1.6) < .01
                travel(page,"stockholm")
                page.locator("#journal-city-return").click()
                ready(page,world)
                assert page.evaluate("postcardPose") == saved
                records.append(download(page,world,place,out/"cape-town-return.png"))
                page.locator("#inspect-place").click()
                page.wait_for_function("postcardPose[2] < -30")
                records.append(download(page,world,None,out/"cape-town-revisit.png"))
        if place == "Colour Works Ink Room":
            for point in [(22.46,-1),(21,-1),(19.68,-1)]:
                walk(page, point)
            face(page, -.27)
            records.append(download(page,world,"Feather Press",out/"colour-works-press.png"))
        if world == "reedline-conservatory":
            page.locator("#inspect-scenic").click()
            records.append(download(page,world,"Pressed reed herbarium",out/"bird-hide-herbarium.png"))
            assert page.locator("#journal-progress").inner_text() == journal_before
        print(f"PASS {renderer} {place}", flush=True)
    records.extend(check_footbridge(page,renderer,out))
    records.extend(check_carrier(page,renderer,out))
    records.extend(check_rain_court(page,renderer,out))
    records.extend(check_obscura(page,renderer,out))
    records.extend(check_tracing_yard(page,renderer,out))
    records.extend(check_endpaper_court(page,renderer,out))
    records.extend(check_glaze_yard(page,renderer,out))
    records.extend(check_seed_exchange(page,renderer,out))
    records.extend(check_core_gallery(page,renderer,out))
    records.extend(check_float_channel(page,renderer,out))
    records.extend(check_mounting_house(page,renderer,out))
    records.extend(check_net_mending_shed(page,renderer,out))
    records.extend(check_plate_cabinet(page,renderer,out))
    records.extend(check_destination_blind(page,renderer,out))
    records.extend(check_umbrella_yard(page,renderer,out))
    records.extend(check_karas_yard(page,renderer,out))
    records.extend(check_instrument_bench(page,renderer,out))
    records.extend(check_chart_print_room(page,renderer,out))
    records.extend(check_salt_grading_shed(page,renderer,out))
    records.extend(check_pavers_yard(page,renderer,out))
    records.extend(check_wheelwrights_yard(page,renderer,out))
    records.extend(check_dispatch_office(page,renderer,out))
    records.extend(check_rush_weavers_shelter(page,renderer,out))
    records.extend(check_pilot_landing(page,renderer,out))
    records.extend(check_fern_nursery(page,renderer,out))
    assert not errors, errors
    (out/"results.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
    context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--channel")
    parser.add_argument("--renderer", choices=["normal","software","both"], default="both")
    parser.add_argument("--evidence",type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        for mode in (["normal","software"] if args.renderer == "both" else [args.renderer]):
            folder=(args.evidence or Path(temp))/mode
            folder.mkdir(parents=True,exist_ok=True)
            flags=["--enable-unsafe-swiftshader"] if mode=="normal" else ["--disable-webgl"]
            with pw.chromium.launch(channel=args.channel,args=flags) as browser:
                check(browser,args.origin,mode,folder)
