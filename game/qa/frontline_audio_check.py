"""Exercise the opt-in district mix from the actual settings screen and walk into Float Hall."""
import argparse
import json
import secrets
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from place_postcard_check import install_postcard_observer, walk


OBSERVE = """async () => {
    const {SectorAudio}=await import('/sector-audio.js');
    const update=SectorAudio.prototype.update, strike=SectorAudio.prototype.strike;
    window.footfalls=[];
    SectorAudio.prototype.update=function(view,player,yaw,active) {
        window.mix=this; window.walkView=view; window.listenerPose=player;
        return update.apply(this,arguments);
    };
    SectorAudio.prototype.strike=function(surface,quiet) {
        footfalls.push(surface);
        return strike.apply(this,arguments);
    };
    document.addEventListener('visibilitychange',()=>{
        if(document.hidden)sessionStorage.setItem('audio-hidden-test',JSON.stringify({
            hidden:document.hidden, nodes:mix.nodes.length, sources:mix.sources.length, footsteps:mix.strikes.size
        }));
    });
}"""


def check(page, origin):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin + "/?world=tideglass-works", wait_until="domcontentloaded")
    locate = page.locator
    locate("#arda-intro-skip").click()
    page.evaluate(OBSERVE)
    install_postcard_observer(page)
    settings = locate("button[data-pane=settings]")
    play = locate("button[data-pane=play]")
    explore = locate("#inspect-lobby")
    close = locate("#inspect-close")
    bed, steps = locate("#sector-bed"), locate("#sector-steps")

    settings.click()
    assert not bed.is_checked() and not steps.is_checked()
    play.click()
    explore.click()
    page.wait_for_function("window.mix && !mix.scene && !mix.sources.length")
    close.click()
    settings.click()
    bed.check()
    steps.check()
    play.click()
    explore.click()
    page.wait_for_function("mix.scene && mix.game.context.state==='running' && mix.game.cues")
    page.evaluate("""() => {
        const analyser=mix.game.context.createAnalyser();
        analyser.fftSize=512;
        mix.bus.connect(analyser);
        window.peak=()=>{
            const data=new Float32Array(analyser.fftSize);
            analyser.getFloatTimeDomainData(data);
            return Math.max(...data.map(Math.abs));
        };
    }""")
    page.wait_for_function("peak()>.0005")
    report = {"defaults":{"bed":False, "steps":False}, "environmentSources":page.evaluate("mix.sources.length"),
              "peakLinearAtBus":page.evaluate("peak()")}
    assert report["environmentSources"] == 3
    locate("#station-walk-toggle").click()
    page.wait_for_function("Math.abs(postcardPose[0]+26.1)<.02")
    page.wait_for_function("Math.abs(mix.motorPan.pan.value)>.35")
    initial_pan = page.evaluate("mix.motorPan.pan.value")
    page.keyboard.down("ArrowRight")
    try:
        page.wait_for_function("Math.cos(postcardPose[3])<-.99")
    finally:
        page.keyboard.up("ArrowRight")
    page.wait_for_function("old => old*mix.motorPan.pan.value<-.10", arg=initial_pan)
    report["motorPanBeforeAndAfterTurn"] = [initial_pan, page.evaluate("mix.motorPan.pan.value")]
    locate("#inspect-heading").click()
    observed_steps = page.evaluate("footfalls.length")
    page.wait_for_timeout(350)
    assert page.evaluate("footfalls.length") == observed_steps

    report["duck"] = page.evaluate("""async () => {
        const before=mix.bus.gain.value, listener={id:'test',x:0,y:0,z:0,yaw:0};
        mix.game.play('swap',listener,listener);
        await new Promise(resolve=>setTimeout(resolve,45));
        return {before,underCue:mix.bus.gain.value};
    }""")
    assert report["duck"]["underCue"] < report["duck"]["before"] * .86
    def room_mix():
        return page.evaluate("""() => ({sheltered:walkView.sheltered, returnGain:mix.room.gain.value,
            weatherCutoffHz:Math.round(mix.weatherTone.frequency.value)})""")

    report["southApproach"] = room_mix()
    route = page.evaluate("async () => (await import('/tideglass-gauge-walk.js')).gaugeWalk")
    for stop in route["stops"]:
        for point in [*stop["via"], stop]:
            walk(page, (point["x"], point["z"]))
    expect(locate("#station-walk-stop")).to_have_text("Gauge walk complete")
    page.wait_for_function("walkView.sheltered && mix.room.gain.value>.16")
    report["floatHall"] = room_mix()
    report["footsteps"] = page.evaluate("({count:footfalls.length, surfaces:[...new Set(footfalls)]})")
    assert report["footsteps"]["count"] > 0 and len(report["footsteps"]["surfaces"]) >= 2
    assert not report["southApproach"]["sheltered"] and report["floatHall"]["sheltered"]
    assert report["floatHall"]["weatherCutoffHz"] < report["southApproach"]["weatherCutoffHz"]

    close.click()
    assert page.evaluate("!mix.scene && !mix.nodes.length && !mix.sources.length && !mix.strikes.size")
    settings.click()
    locate("#lobby-mute").check()
    play.click()
    explore.click()
    page.wait_for_function("mix.game.muted && !mix.scene")
    close.click()
    settings.click()
    locate("#lobby-mute").uncheck()
    bed.uncheck()
    play.click()
    explore.click()
    page.wait_for_function("mix.scene && !mix.sources.length && mix.steps")
    close.click()
    settings.click()
    bed.check()
    play.click()
    explore.click()
    page.wait_for_function("mix.scene && mix.sources.length===3")
    page.goto(origin + "/health")
    report["hiddenOnNavigation"] = json.loads(page.evaluate("sessionStorage.getItem('audio-hidden-test')"))
    assert report["hiddenOnNavigation"] == {"hidden":True,"nodes":0,"sources":0,"footsteps":0}

    page.goto(origin + "/?world=tideglass-works", wait_until="domcontentloaded")
    if locate("#arda-intro-skip").is_visible():
        locate("#arda-intro-skip").click()
    settings.click()
    assert bed.is_checked() and steps.is_checked()
    report.update(persisted=True, stepsOnlyHasNoBedSources=True, mutedMixStops=True,
                  turnWithoutFootsteps=True, pageErrors=errors)
    assert not errors, errors
    return report


def check_waiting_room(page, origin):
    """Create a solo practice room using the development server's local mailbox."""
    assert urlsplit(origin).hostname in {"127.0.0.1", "localhost", "::1"}
    page.goto(origin + "/?world=tideglass-works", wait_until="domcontentloaded")
    locate = page.locator
    locate("#arda-intro-skip").click()
    assert page.evaluate("""async () => {
        await fetch('/api/profile',{method:'POST'});
        return (await fetch('/api/identity/local-mail')).ok;
    }"""), "Run --waiting-room on a local QA server with the loopback mail transport"
    locate("#player-name").fill("SoundCheck")
    locate("#lobby-register").click()
    locate("#account-email").fill("arda.local.sound." + secrets.token_hex(7) + "@gmail.com")
    locate("#account-password").fill(secrets.token_urlsafe(24))
    locate("#access-submit").click()
    locate("#local-mail").click()
    locate("#mail-link").click()
    locate("#confirm-proof button").click()
    expect(locate("#join")).to_be_visible()
    # The lobby can stay playable after its friends panel encounters a server error.
    # Check the signed-in profile before accepting this test server as healthy.
    profile = page.request.get(origin + "/api/social/me")
    assert profile.ok, (
        f"Waiting-room profile returned HTTP {profile.status}. "
        "Keep SOCIAL_DB_PATH separate from the ranked SQLite file."
    )
    assert profile.json()["friends"] == [], "Expected a fresh waiting-room account"
    page.evaluate(OBSERVE)
    page.evaluate("""async () => {
        const {SectorAudio}=await import('/sector-audio.js');
        const update=SectorAudio.prototype.update;
        window.audioCameras=new Set();
        SectorAudio.prototype.update=function(view,...args){
            audioCameras.add(view.canvas.id);
            return update.call(this,view,...args);
        };
    }""")
    locate("button[data-pane=settings]").click()
    locate("#sector-bed").check()
    locate("button[data-pane=play]").click()
    locate("#new-code").click()
    locate("#join").click()
    expect(locate("#inspect-waiting")).to_be_visible()
    locate("#inspect-waiting").click()
    page.wait_for_function("window.mix && mix.scene && mix.sources.length===3")
    page.wait_for_timeout(350)
    cameras = page.evaluate("[...audioCameras]")
    assert cameras == ["inspect-view"], cameras
    locate("#inspect-close").click()
    page.wait_for_timeout(350)
    assert page.evaluate("!mix.scene && !mix.sources.length && !mix.nodes.length")
    locate("#leave").click()
    return {"audioCameraIds":cameras, "roomAfterClosingExplore":"silent", "profileStatus":profile.status}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origin")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--channel", default="chrome")
    parser.add_argument("--waiting-room", action="store_true", help="Create a test account and room on a loopback-mail QA server")
    args = parser.parse_args()
    with sync_playwright() as driver, driver.chromium.launch(
        channel=args.channel, args=["--enable-unsafe-swiftshader"]
    ) as browser:
        report = check(browser.new_page(viewport={"width":930,"height":730}), args.origin.rstrip("/"))
        if args.waiting_room:
            report["waitingRoom"] = check_waiting_room(browser.new_page(), args.origin.rstrip("/"))
        report["browser"] = browser.version
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("PASS opt-in settings, stereo, footsteps, weather, cue ducking, indoor return, mute and hidden-page cutoff")
