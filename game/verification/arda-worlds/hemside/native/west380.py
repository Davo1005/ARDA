"""Run just the signed CC/99 westward follow-up, using the matching CoilFoot DLL."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("phase", choices=("before", "after", "foldline"))
parser.add_argument("publication", type=Path)
parser.add_argument("label")
parser.add_argument("--binary", type=Path)
args = parser.parse_args()
out = Path(__file__).resolve().parent
repo = next(p for p in out.parents if (p / "game/qa/CoilFoot/LockerStep.csproj").is_file())
source = repo / "game/qa/CoilFoot"
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
from signed_cases import recorded

pub = args.publication.resolve()
binary = args.binary or out / (args.phase + "-bin/BotNavigationChecks.dll")
signed = [r for r in recorded(repo) if r["pose"] == "a8>c8/CC/99"]
assert len(signed) == 1 and signed[0]["metres"] == .38
with TemporaryDirectory(prefix=args.phase + "-focus-", dir=out) as work:
    scratch = Path(work)
    cases, raw, composed = [scratch / n for n in ("cases.json", "raw.json", "frames.json")]
    cases.write_text(json.dumps(signed), encoding="utf8")
    subprocess.run(["dotnet", binary.resolve(), pub, cases, raw, args.label, "45"], check=True)
    subprocess.run(["node", source / "render-poses.mjs", pub, raw, composed], check=True)
    data = json.loads(composed.read_bytes())
    data["frames"] = [r for r in data["frames"] if r["side"] == "west"]
assert not data["controls"] and [r["tick"] for r in data["frames"]] == list(range(46))
for r in data["frames"]:
    assert r["camera"]["grounded"] and r["camera"]["wallContactSequence"] == 0
    assert r["camera"]["yaw"] == r["shots"]["occupied"]["yaw"]
    assert all(s["accepted"] for model in r["nativeByModel"].values() for s in model.values())
payload = (json.dumps(data, separators=(",", ":")) + "\n").encode()
name = args.phase + "-west380.json"
(out / name).write_bytes(payload)
(out / "sealed").mkdir(exist_ok=True)
(out / "sealed" / (name + ".gz")).write_bytes(gzip.compress(payload, mtime=0))
print(args.label, len(data["frames"]), "west frames, X =", data["frames"][-1]["camera"]["x"])
