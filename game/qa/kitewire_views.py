"""Compare Kitewire and its predecessor using the same Opal Viaduct actor controls.

Run ParallaxArrivals --world opal for each build first. The gallery uses
the same aiming samples and is captured separately by kitewire_gallery.py.
"""
from dataclasses import replace

from waypost_visibility import WAYPOST
from wildleaf_visibility import main


KITEWIRE = replace(
    WAYPOST, release="Kitewire", meshes=("kitewire-station",),
    original_meshes=("waypost-cues",),
    method=WAYPOST.method + " Isolate the new station first. For residual differences, "
    "restore the original Waypost markings from the baseline publication.",
)


if __name__ == "__main__":
    main(KITEWIRE, __doc__)
