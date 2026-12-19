from pathlib import Path
import json
def load(path):return json.loads(path.read_bytes())
def recorded(repo):
    root = repo / "game/verification/arda-worlds"
    remaining = load(root / "pinwheel/remaining.json")
    old = load(root / "sightglass/coil-native.json")
    corner = load(root / "sightglass/corner.json")
    controls = load(root / "pinwheel/coil-controls.json")
    three = load(root / "sightglass/coil-three-way.json")
    by_name = {r["pose"]:r for r in remaining["locker"]+remaining["teammate"]}
    angles = [(i*54/1000,"legacy") for i in range(-8,9)]
    angles += [(i/100,"chord") for i in range(-45,46) if i != 0]+[(-.44999,"chord"),(.44999,"chord")]
    names = [("locker",r["pose"])for r in remaining["locker"]]+[("smoothed410",three["pose"])]
    assert len(names)==32 and len(corner["order"])==54 and corner["treatmentCount"]==31
    assert len(controls["a1VisibleControlsAfter"])==28
    names += [("a1",n)for n in controls["a1VisibleControlsAfter"]]
    names += [("a2","a2>c2/"+stance+"/105")for stance in ("SS","SC","CS","CC")]
    result=[]
    for group,name in names:
        pair,stance,index=name.split("/"); sh,aim=pair.split(">"); index=int(index)
        metres,sweep=angles[index]
        if name in by_name:
            assert abs(by_name[name]["metres"]-metres)<1e-10 and by_name[name]["sweep"]==sweep
            assert old["samples"][name]["allNineRoomsHitC8"]
        result.append(dict(pose=name,group=group,sh=sh,aim=aim,sweep=sweep,metres=metres,aimIndex=index))
    return result
