"""Replay the Wellmark 8v8 tape and compare the final in-game canvas, untimed."""
import argparse
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

TAPE = Path(__file__).resolve().parents[1] / "verification/arda-worlds/wellmark/salt-archive.json.gz"
INDICES = (57, 58, 59, 77, 78, 79, 82, 83, 84)
MODES = ("webgl", "canvas")
SIZE = (800, 450)

# Match frontline_replay_probe.js through the initial draw and asynchronous
# image barrier. Use the final opaque canvas, without any of its audit passes.
REPLAY = """async ({tape, indices, mode}) => {
  const NativeImage = window.Image, pending = [];
  window.Image = class extends NativeImage {
    constructor(...args) {
      super(...args);
      const loaded = new Promise(resolve => {
        this.addEventListener('load', () => setTimeout(resolve, 0), {once:true});
      });
      pending.push({image:this, loaded});
    }
  };
  const {ArenaView} = await import('/arena.js');
  const canvas = document.createElement('canvas');
  const [width, height] = tape.size;
  canvas.style.cssText = 'width:'+width+'px;height:'+height+'px';
  document.body.replaceChildren(canvas);
  const layout = await (await fetch('/api/arena?world='+tape.world)).json();
  if (layout.world !== tape.world) throw Error('Unexpected arena');
  const view = new ArenaView(canvas);
  await view.setArena(layout);
  view.environmentDetail = tape.detail;
  const gl = view.depot?.gl;
  if (!!gl !== (mode === 'webgl')) throw Error('Unexpected renderer');
  const unpack = frame => frame.args.map(id => id === -1 ? undefined : tape.refs[id]);
  view.render(...unpack(tape.frames[0]));
  await Promise.all(pending.filter(p => p.image.src).map(p => Promise.all([p.image.decode(), p.loaded])));
  await new Promise(resolve => requestAnimationFrame(resolve));
  window.Image = NativeImage;
  gl?.finish();

  const frames = [];
  for (const [i, frame] of tape.frames.entries()) {
    const args = unpack(frame);
    view.render(...args);
    gl?.finish();
    if (canvas.width !== width || canvas.height !== height ||
        (!!view.software !== (mode === 'canvas'))) throw Error('Frame switch '+i);
    if (!indices.includes(i)) continue;
    const [player, roster, yaw, now, active] = args;
    if (!active || player.activeSlot !== 19 || roster.length !== 16 || now !== frame.now)
      throw Error('Inconsistent replay input at '+i);
    const png = canvas.toDataURL('image/png').split(',')[1];
    const data = view.ctx.getImageData(0, 0, width, height).data;
    frames.push({index:i, png, digest:crypto.subtle.digest('SHA-256', data)});
  }
  if (gl && (gl.isContextLost() || gl.getError() !== gl.NO_ERROR)) throw Error('WebGL issue');
  for (const row of frames) {
    row.rgbaSha256 = Array.from(new Uint8Array(await row.digest),
                                b => b.toString(16).padStart(2,'0')).join('');
    delete row.digest;
  }
  const surface = (view.software || view.depot).surface;
  return {mapRevision:layout.mapRevision, worldSize:[surface.width,surface.height], frames};
}"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_tape():
    payload = gzip.decompress(TAPE.read_bytes())
    tape = json.loads(payload)["capture"]
    assert tuple(tape["size"]) == SIZE and tape["detail"] == 1
    assert len(tape["frames"]) == 106 and tape["world"] == "salt-archive"
    assert all(f["bots"] == 15 and f["count"] == 16 for f in tape["frames"])
    return tape, sha(payload)


def capture(pw, url, edition, output, tape):
    path = output / edition
    path.mkdir(parents=True, exist_ok=True)
    with urlopen(url.rstrip("/") + "/world-renderer.js", timeout=30) as response:
        report = {"worldRendererSha256": sha(response.read())}
    for mode in MODES:
        args = ["--mute-audio"]
        if mode == "canvas":
            args.append("--disable-webgl")
        with pw.chromium.launch(channel="chrome", args=args) as browser:
            page = browser.new_page(viewport={"width": 1040, "height": 760}, device_scale_factor=1)
            page.goto(url.rstrip("/") + "/health")
            batch = page.evaluate(REPLAY, {"tape": tape, "indices": INDICES, "mode": mode})
            batch["chrome"] = browser.version
        rows = batch.pop("frames")
        assert [r["index"] for r in rows] == list(INDICES)
        assert batch["worldSize"] == ([800, 450] if mode == "webgl" else [640, 360])
        frames = {}
        for row in rows:
            image = Image.open(io.BytesIO(base64.b64decode(row.pop("png")))).convert("RGBA")
            assert image.size == SIZE and sha(image.tobytes()) == row["rgbaSha256"]
            i = row["index"]
            filename = path / f"{mode}-{i}.webp"
            image.save(filename, lossless=True, method=4)
            restored = Image.open(filename).convert("RGBA")
            assert restored.tobytes() == image.tobytes()
            frames[str(i)] = dict(row, webpSha256=sha(filename.read_bytes()),
                                  file=filename.relative_to(output).as_posix())
        report[mode] = dict(batch, frames=frames)
        print(edition, mode, batch["mapRevision"][:12], len(rows), "verified frames", flush=True)
    assert report["webgl"]["mapRevision"] == report["canvas"]["mapRevision"]
    return report


def compare(report, output):
    changes = {}
    for mode in MODES:
        changes[mode] = {}
        for side in ("before", "after"):
            rows = report[side][mode]["frames"]
            assert len({r["rgbaSha256"] for r in rows.values()}) == len(INDICES), "Duplicate replay image"
        for i in INDICES:
            rows = [report[edition][mode]["frames"][str(i)] for edition in ("before", "after")]
            images = [Image.open(output / row["file"]).convert("RGBA") for row in rows]
            for row, image in zip(rows, images):
                assert sha(image.tobytes()) == row["rgbaSha256"]
                assert sha((output / row["file"]).read_bytes()) == row["webpSha256"]
            channels = ImageChops.difference(*images).split()
            peak = channels[0]
            for channel in channels[1:]:
                peak = ImageChops.lighter(peak, channel)
            n = SIZE[0] * SIZE[1] - peak.histogram()[0]
            changes[mode][str(i)] = dict(changedPixels=n, maxDelta=peak.getextrema()[1],
                                          boundsLTRB=peak.getbbox())
            assert (n == 0) == (rows[0]["rgbaSha256"] == rows[1]["rgbaSha256"])
    report["changes"] = changes
    report["exactPairs"] = sum(row["changedPixels"] == 0 for group in changes.values() for row in group.values())
    (output / "comparison.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{report['exactPairs']}/{len(INDICES)*len(MODES)} byte-identical RGBA pairs")
    assert report["exactPairs"] == len(INDICES) * len(MODES), changes


def metadata(tape, digest):
    poses = {}
    for i in INDICES:
        frame = tape["frames"][i]
        player, _, yaw = [tape["refs"][key] for key in frame["args"][:3]]
        poses[str(i)] = dict(timeMs=frame["now"], elapsedMs=round(frame["now"] - tape["frames"][0]["now"], 2),
                             x=player["x"], y=player["y"], z=player["z"], yaw=yaw,
                             model=player["modelId"], activeSlot=player["activeSlot"], crouch=player["crouching"])
    return dict(world=tape["world"], tapeSha256=digest, tapeRevision=tape["revision"],
                tier="High", size=list(SIZE), frames=len(tape["frames"]), bots=15,
                indices=list(INDICES), poses=poses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    tape, digest = read_tape()
    report = metadata(tape, digest)
    with sync_playwright() as pw:
        for name in ("before", "after"):
            report[name] = capture(pw, getattr(args, name), name, args.output, tape)
    compare(report, args.output)


if __name__ == "__main__":
    main()
