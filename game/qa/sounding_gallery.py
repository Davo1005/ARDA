"""Photograph the pilots’ pennant and the false signal at the six signed cameras."""
import argparse
from pathlib import Path

from paired_inspection import inspect_views
from watchglass_gallery import CAMERAS, GEOMETRY, SELECT


def compare(before_url, after_url, output):
    photos, materials, old, new = inspect_views(
        before_url, after_url, output, world="harbor", weather="rain", cameras=CAMERAS,
        geometry=GEOMETRY, shaders={"fish": "snFish", "hook": "snHook"},
        selection=SELECT, editions=("handline", "sounding"))
    assert old.keys() == new.keys()
    for mesh in old:
        assert old[mesh]["bounds"] == new[mesh]["bounds"], mesh
    assert len(photos) == 12
    for photo in photos:
        assert photo["changed"] > 0, photo

    for rows in materials.values():
        for row in rows:
            material = "fish" if row["name"] in ("crew", "pump", "locker") else "hook"
            assert row[material] > 0, row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare(args.before_url, args.after_url, args.output)
