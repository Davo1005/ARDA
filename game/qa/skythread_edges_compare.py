"""Verify matched runs and count actual sky exposure, separately from natural RGB edges."""
import argparse
from hashlib import sha256
import json
from pathlib import Path


def pose(row):
    return tuple(row[k] for k in ("w", "h", "zoom", "d", "x0"))


def measure(rows):
    return {
        "frames":len(rows),
        "partialFrames":sum(row["partial"]>0 for row in rows),
        "partialPixels":sum(row["partial"] for row in rows),
        "minAlpha":min(row["min"] for row in rows),
        "partialAtWrap":sum(row["near"] for row in rows),
        "leakFrames":sum(row["leak"]>0 for row in rows),
        "leakAtWrap":sum(row["leak"] for row in rows),
        "leakElsewhere":sum(row["away"] for row in rows),
        "peakUnderlayResponse":max(row["leakPeak"] for row in rows),
    }


def check(folder, suffix):
    pairing = {}
    before, after = [json.loads((folder / (name+suffix+".json")).read_bytes())
                     for name in ("before","after")]
    a, b = before["checks"], after["checks"]
    assert a.keys()==b.keys() and len(a)==13
    assert before["source"] != after["source"] and before["chrome"] == after["chrome"]
    for version in (a,b):
        assert len({v["revision"] for v in version.values() if "revision" in v}) == 1
    device = a["webgl-normal"]["device"]
    for key, sample in a.items():
        old, new = sample["rows"], b[key]["rows"]
        assert list(map(pose, old)) == list(map(pose, new))
        assert len(old) == (2 if "decode" in key else 3 if key in ("sky-canvas","sky-reject")
                            else 234 if key.startswith("sky-") else 20)
        assert not any(row["missing"] for row in old)
        assert not any(row["partial"] or row["leak"] or row["away"] for row in new)
        exact = sum(x["sha"]==y["sha"] for x,y in zip(old,new))
        if not key.startswith("sky-"):
            assert sample["device"] == b[key]["device"] == device
            if key.endswith("-decode"):
                assert exact==len(old)
                for version in (a,b):
                    assert version[key]["instances"] > version[key.replace("-decode","-normal")]["instances"]
        pairing[key]={"before":measure(old),"after":measure(new),"sameFrameHashes":exact}
    assert pairing["webgl-normal"]["before"]["leakAtWrap"]>0
    assert pairing["sky-normal"]["before"]["partialAtWrap"]>0
    report = {"device":device, "before":a["webgl-normal"]["revision"],
              "after":b["webgl-normal"]["revision"], "checks":pairing}
    plain = folder/("plain"+suffix+".json")

    trial = json.loads(plain.read_bytes())
    assert trial["source"] == after["source"] and trial["plainSky"]
    assert trial["devices"] == after["devices"]
    controls = {}
    for k, row in trial["checks"].items():
        m = measure(row["rows"])
        assert not m["partialPixels"] and m["frames"]==234
        assert list(map(pose, row["rows"])) == list(map(pose, b[k]["rows"]))
        m["artChangedFrames"]=sum(x["sha"]!=y["sha"] for x,y in zip(row["rows"],b[k]["rows"]))
        assert m["artChangedFrames"]>0
        controls[k]=m
    assert len(controls)==3
    report["plain"]=controls
    print(device,report["after"][:12],"PASS")
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    root=p.parse_args().folder
    report={k:check(root,suffix) for k,suffix in (("default",""),("high","-high"))}
    assert report["default"]["device"] != report["high"]["device"]
    for side in ("before","after"):
        assert report["default"][side] == report["high"][side]
    report["files"]={f.name:sha256(f.read_bytes()).hexdigest() for f in sorted(root.glob("*.json"))
                     if f.name!="comparison.json"}
    (root/"comparison.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())
