"""Walk from Kiln Arcade’s glaze yard and compare the removable tile in native postcards."""
import argparse
import json
import math
import time
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import expect, sync_playwright

from place_postcard_check import download, ground_caption, install_postcard_observer, projected_samples
from world_scenic_check import hold


WORLD = "kiln-arcade"
WORKSHOP = "Mosaic Setter’s Workshop"
GLAZE = "Glaze Test Yard"
SOCKET = (25.4692, 1.5445, 23.2087)
SEATED = (25.4692, 1.5630, 23.1789)
RACK = (26.0750, 1.4121, 23.0689)
REFERENCE = (27.6692, 1.5630, 23.1789)


def rotate(page, cdp, heading):
    for _ in range(16):
        yaw = page.evaluate("postcardPose[3]")
        delta = math.remainder(heading - yaw, math.tau)
        if abs(delta) < (.02 if cdp else .085):
            return
        if cdp:
            # A real canvas swipe can make a finer adjustment than a tap on the arrow.
            canvas = page.locator("#inspect-view")
            bounds = canvas.bounding_box()
            width = canvas.evaluate("c=>c.clientWidth")
            sx, sy = bounds["x"] + bounds["width"]/2, bounds["y"] + bounds["height"]/2
            pixels = round(max(-.40,min(.40,delta/math.pi))*width)
            for kind,x in [("touchStart",sx),("touchMove",sx+pixels)]:
                cdp.send("Input.dispatchTouchEvent",{"type":kind,"touchPoints":[{"x":x,"y":sy,"id":1}]})
            cdp.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]})
            page.wait_for_timeout(35)
            continue
        direction = 1 if delta > 0 else -1
        hold(page, cdp, "ArrowRight" if direction > 0 else "ArrowLeft", """([start,sign,amount])=>{
            const d=postcardPose[3]-start;
            return sign*Math.atan2(Math.sin(d),Math.cos(d))>=amount;
        }""", [yaw, direction, min(1.3, abs(delta) - .042)])
    raise AssertionError(("Could not face heading", heading, page.evaluate("postcardPose")))


def walk_to(page, cdp, target):
    deadline = time.monotonic() + 35
    while time.monotonic() < deadline:
        x, y, z, yaw = page.evaluate("postcardPose")
        dx, dz = target[0] - x, target[1] - z
        distance = math.hypot(dx, dz)
        if distance < .22:
            assert abs(y) < .001
            return [round(x,3), round(y,3), round(z,3)]
        heading = math.atan2(dx, dz)
        backwards = abs(math.remainder(heading-yaw, math.tau)) > math.pi/2
        rotate(page, cdp, heading + (math.pi if backwards else 0))
        hold(page, cdp, "ArrowDown" if backwards else "ArrowUp",
             "([x,z,n])=>Math.hypot(postcardPose[0]-x,postcardPose[2]-z)>=n",
             [x,z,min(2.0, max(.09,distance-.135))])
    raise AssertionError(("Could not walk to", target, page.evaluate("postcardPose")))


def check(browser, origin, output, device):
    touch = device == "touch"
    width, height = (320,568) if touch else (900,690)
    context = browser.new_context(viewport={"width":width,"height":height}, has_touch=touch,
                                  is_mobile=touch, accept_downloads=True)
    page = context.new_page()
    cdp = context.new_cdp_session(page) if touch else None
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    output.mkdir(parents=True, exist_ok=True)
    study = Path(__file__).resolve().parents[1]/"verification/arda-worlds/kiln-mosaic-setters-workshop/route-study.json"
    route = json.loads(study.read_bytes())
    fixture = route["routeFixture"]
    steps = []
    cards = {}
    samples = {}

    def press(control):
        if touch:
            control.tap()
        else:
            control.focus()
            page.keyboard.press("Enter")

    def go(point):
        steps.append(walk_to(page,cdp,point))

    def face_point(x,z):
        px,_,pz,_ = page.evaluate("postcardPose")
        rotate(page,cdp,math.atan2(x-px,z-pz))

    def photo(name,caption):
        card = download(page,WORLD,caption,output/(name+".png"),trigger=lambda:press(page.locator("#inspect-postcard")))
        cards[name] = card
        return card

    def probe(card, points):
        return projected_samples(output/card["file"],card["frame"],card["pose"],points)

    page.goto(origin+"/?world="+WORLD,wait_until="domcontentloaded")
    press(page.locator("#arda-intro-skip"))
    install_postcard_observer(page)
    expect(page.locator("#world")).to_have_value(WORLD)
    press(page.locator("#inspect-lobby"))
    zoom = page.locator("#inspect-magnify")
    action = page.locator("#inspect-petal")
    expect(zoom).to_be_enabled()
    expect(action).to_be_hidden()
    press(page.get_by_role("button",name="Visit "+GLAZE))
    page.wait_for_function("Math.hypot(postcardPose[0]-12,postcardPose[2]-18)<.02")
    revision = page.evaluate("postcardLayout.mapRevision")
    assert page.evaluate("postcardSoftware")==(device=="software")
    dismiss = page.locator("#inspect-arrival-dismiss")
    if dismiss.is_visible():
        press(dismiss)

    for pt in fixture["amber"][fixture["amber"].index([12,18]):]:
        go(pt)
        if pt==[18.65,22.65]:
            face_point(18.65,24.9)
            photo("fired-samples",GLAZE)
    face_point(25.25,23.1)
    photo("west-door",None)
    for pt in fixture["walk"][1:4]:
        go(pt)
    go((25.55,21.12))
    face_point(25.75,23.14)
    expect(action).to_have_text("Seat petal")
    expect(action).to_have_attribute("aria-pressed","false")
    assert ground_caption(page)==[0,WORKSHOP]
    if touch:
        assert action.evaluate("""b=>{const r=b.getBoundingClientRect();
            return r.width>=44&&r.height>=44&&b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}""")
    photo("worktable",WORKSHOP)
    press(zoom)
    expect(zoom).to_have_attribute("aria-pressed","true")
    loose = photo("loose",WORKSHOP)
    press(action)
    expect(action).to_have_text("Lift petal")
    expect(action).to_have_attribute("aria-pressed","true")
    seated = photo("seated",WORKSHOP)
    page.screenshot(path=output/"seated-view.png")
    press(action)
    expect(action).to_have_text("Seat petal")
    lifted = photo("lifted",WORKSHOP)
    expect(zoom).to_have_attribute("aria-pressed","true")
    for card in (seated,lifted):
        assert card["pose"][:3]==loose["pose"][:3] and abs(math.remainder(card["pose"][3]-loose["pose"][3],math.tau))<1e-12
    assert loose["sha256"]==lifted["sha256"] and seated["sha256"]!=loose["sha256"]
    samples["loose"] = probe(loose,{"empty socket":SOCKET,"loose tile":RACK})
    samples["seated"] = probe(seated,{"fitted tile":SEATED,"empty rack":RACK})
    assert max(samples["loose"]["empty socket"]["rgb"])<105,samples
    def amber(rgb):
        r,g,b = rgb
        return r>g+30 and g>b+40
    assert amber(samples["loose"]["loose tile"]["rgb"]) and amber(samples["seated"]["fitted tile"]["rgb"]),samples
    assert math.dist(samples["loose"]["loose tile"]["rgb"],samples["seated"]["empty rack"]["rgb"])>35,samples

    # From the left corner, a single 2× frame can contain both the working tile and the reference.
    go((24.40,21.06))
    face_point(26.24,23.17)
    expect(action).to_have_text("Seat petal")
    reference_before = photo("reference-before",WORKSHOP)
    press(action)
    reference_after = photo("reference-after",WORKSHOP)
    samples["fixed reference"] = probe(reference_before,{"matching petal":REFERENCE})
    fixed = samples["fixed reference"]["matching petal"]
    assert amber(fixed["rgb"]),fixed
    px,py = fixed["pixel"]
    patch = (px-4,py-4,px+5,py+5)
    with Image.open(output/reference_before["file"]) as a, Image.open(output/reference_after["file"]) as b:
        assert ImageChops.difference(a.crop(patch).convert("RGB"),b.crop(patch).convert("RGB")).getbbox() is None
        delta = ImageChops.difference(a.convert("RGB"),b.convert("RGB")).convert("L")
        assert delta.width*delta.height-delta.histogram()[0]>40
    # Keep the action in reach while looking east at the complete rosette.
    face_point(27.76,23.10)
    comparison = photo("complete-seated",WORKSHOP)
    press(action)
    expect(action).to_have_text("Seat petal")
    unchanged = photo("complete-loose",WORKSHOP)
    w,h = comparison["frame"]
    with Image.open(output/comparison["file"]) as a, Image.open(output/unchanged["file"]) as b:
        # The right panel lies entirely away from the thin left edge where the loose rack may enter.
        reference_frame = (w//5,0,w,h)
        assert ImageChops.difference(a.crop(reference_frame).convert("RGB"),b.crop(reference_frame).convert("RGB")).getbbox() is None
    press(action)
    press(zoom)
    go((26.35,20.25))
    expect(action).to_be_hidden()
    face_point(26.35,23.1)
    photo("both-rosettes",WORKSHOP)
    go((27.45,21.02))
    face_point(27.45,23.1)
    press(zoom)
    completed = photo("finished-rosette",WORKSHOP)
    assert amber(probe(completed,{"matching petal":REFERENCE})["matching petal"]["rgb"])
    press(zoom)
    for pt in fixture["walk"][6:]:
        go(pt)
    assert ground_caption(page)==[0,None]
    face_point(25.05,16.82)
    photo("south-door",None)
    for pt in route["continuations"]["arcadeToConeRackAndCoolingHall"]:
        go(pt)
        if pt==[-3.3,-16.15]:
            rotate(page,cdp,-.32098)
            photo("cone-rack","Firing cone rack")
    # Return by the arcade doorway, pass the reset workbench and leave at the fired tiles.
    for pt in [(10,16),(12,15.2),(20.05,15.2),*reversed(fixture["walk"])]:
        go(pt)
        if tuple(pt)==(25.25,21.72):
            expect(action).to_have_text("Seat petal")
            expect(action).to_have_attribute("aria-pressed","false")
    for pt in route["continuations"]["glazeDoorToFiredTilesAndGlazeYard"][:2]:
        go(pt)
    face_point(18.65,24.9)
    photo("fired-samples-return",GLAZE)
    expect(action).to_be_hidden()
    assert not errors,errors
    evidence = {"device":device,"renderer":"Canvas" if device=="software" else "WebGL","viewport":[width,height],
                "revision":revision,"waypoints":steps,"postcards":list(cards.values()),"pigments":samples,
                "restoredPngIdentical":True,"referencePatchUnchanged":list(patch),"referenceFrameUnchanged":list(reference_frame),"browserErrors":errors}
    (output/"result.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n","utf8",newline="\n")
    context.close()
    print(f"PASS {device} mosaic workshop: {len(steps)} stops, {len(cards)} native postcards",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("output",type=Path)
    parser.add_argument("--device",choices=["keyboard","touch","software"],required=True)
    parser.add_argument("--channel",default="chrome")
    args = parser.parse_args()
    flag = "--disable-webgl" if args.device=="software" else "--enable-unsafe-swiftshader"
    with sync_playwright() as pw, pw.chromium.launch(channel=args.channel,args=[flag]) as browser:
        check(browser,args.origin,args.output,args.device)
