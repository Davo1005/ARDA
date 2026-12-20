"""Replay the Waypost and Kitewire actor walks with Rivetline's added edge trim.

Use ParallaxArrivals --world opal for both builds before collecting screenshots.
"""
from dataclasses import replace
from unittest.mock import patch

import wildleaf_visibility
from lampline_check import write
from waypost_visibility import WAYPOST
from wildleaf_visibility import main, measure


RIVETLINE = replace(
    WAYPOST, release="Rivetline", meshes=("rivetline-trim",),
    method=WAYPOST.method + " Alpha isolates the actor against the solid geometry. The paired "
    "natural RGB passes include viewFaces lights and preserve boot shadows. Remove only the "
    "trim and its translucent survey lights, then restore both to reproduce the new reading.",
)


def isolate_trim(page, controls, dest, survey=RIVETLINE):
    """Replay every changed sample through both the static and per-frame renderer paths."""
    faces = page.evaluate("""([id,world])=>{
        const scene=view.scene;
        const parts=scene.meshes.filter(m=>m.id===id);
        if(parts.length!==1 || !parts[0].decoration || !parts[0].faces.length)
            throw Error('Missing decorative edge trim');
        const meshes=scene.meshes.map(m=>m.id===id?{...m,faces:[]}:m);
        window.edgeScene=scene;
        window.edgeLightCount=0;
        view.scene={...scene,meshes,viewFaces(...args){
            return scene.viewFaces(...args).filter(f=>{
                if(f.rivet===undefined)return true;
                if(!Number.isInteger(f.rivet) || !(f.opacity>0 && f.opacity<1))
                    throw Error('Expected translucent light on a known fixture');
                edgeLightCount++;
                return false;
            });
        }};
        view.depot.setScene(view.scene,world);
        return parts[0].faces.length;
    }""", [survey.meshes[0], survey.world])
    poses = {k: case[0] for k, case in controls.items()}
    hidden = measure(page, poses)
    suppressed = page.evaluate("""world=>{
        view.scene=edgeScene;
        view.depot.setScene(view.scene,world);
        return edgeLightCount;
    }""", survey.world)
    restored = measure(page, poses)
    failures = [k for k, (_, a, b) in controls.items() if hidden[k] != a or restored[k] != b]
    print(dest.name, "changed", len(poses), "unexplained", len(failures), flush=True)
    write(dest / "controls.json", dict(faces=faces, changes=len(poses), failures=failures,
                                       suppressedFaceDraws=suppressed))


if __name__ == "__main__":
    # The shared survey handles static additions only. Scope the light-aware control
    # to this command, leaving the comparison and all earlier releases unchanged.
    with patch.object(wildleaf_visibility, "isolate", isolate_trim):
        main(RIVETLINE, __doc__)
