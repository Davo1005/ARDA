"""Walk both painted directions in Lisbon Explore and photograph the sign as seen on each approach."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


WEST_READ = [-4.75, 28.85]
EAST_READ = [4.95, 28.85]
SIGN = [.1, 31.42]
SHELTER = [-18, 21.55]
SEWING_ROOM = [11.9, 34.2]
WALK = [SHELTER, [-15.65, 21.55], [-9, 24.5], WEST_READ, [-2, 29.56], [2.25, 29.56],
        EAST_READ, [15.4, 28.5], [20.15, 28.5], [20.15, 30.85], [19.5, 30.85], [16.25, 30.85],
        [13, 30.85], [11.87, 30.85], [11.87, 32.1], SEWING_ROOM]


def check(browser, origin, output):
    page = browser.new_page(viewport={"width": 1040, "height": 760})
    page.goto(origin, wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    page.locator("#world").select_option("lisbon")
    # Observe the actual inspection camera. Every coordinate change below uses forward input and step().
    page.evaluate("""async () => {
      const {SoloCamera} = await import('/solo-camera.js');
      const step = SoloCamera.prototype.step;
      SoloCamera.prototype.step = function(...args) {
        window.walker = this;
        return step.apply(this, args);
      };
    }""")
    page.locator("#inspect-lobby").click()
    page.get_by_role("button", name="Visit Miradouro do Ascensor").click()
    page.wait_for_function("window.walker?.x === -18 && window.walker.z === 15.45")
    canvas = page.locator("#inspect-view")
    output.mkdir(parents=True, exist_ok=True)
    receipt = {}
    for direction, route, read_from in [("to-stair", WALK, WEST_READ),
                                       ("to-shelter", list(reversed(WALK)), EAST_READ)]:
        stops = []
        for target in route:
            pose = page.evaluate("""([x,z]) => {
              const c = window.walker;
              c.setKey("KeyW",true);
              try {
                for(let i=0;i<800;i++){
                  const dx=x-c.x, dz=z-c.z, left=Math.hypot(dx,dz);
                  if(left<.002)return [c.x,c.y,c.z];
                  c.turn(Math.atan2(dx,dz)-c.yaw);
                  c.step(Math.min(1/60,left/6));
                }
                throw new Error("Walking to "+[x,z]+" stopped at "+[c.x,c.y,c.z]);
              } finally { c.setKey("KeyW",false); }
            }""", target)
            stops.append(pose)
            if target == read_from:
                yaw = page.evaluate("""async ([x,z])=>{
                  const c=window.walker;
                  c.turn(Math.atan2(x-c.x,z-c.z)-c.yaw);
                  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                  return c.yaw;
                }""", SIGN)
                canvas.screenshot(path=output / f"{direction}.png")
                receipt[direction] = {"signFrom": pose, "yaw": yaw, "lookAt": SIGN}
        expected_height = 6.97 if direction == "to-stair" else 3.6
        assert abs(stops[-1][1] - expected_height) < .001, stops[-1]
        receipt[direction]["walked"] = stops
    (output / "explore-walk.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("output", type=Path)
    parser.add_argument("--channel", help="Installed Chromium channel, e.g. chrome")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        with playwright.chromium.launch(channel=args.channel, args=["--enable-unsafe-swiftshader"]) as browser:
            check(browser, args.origin, args.output)
