"""Measure the first second of two Dyer's Cut races and the three heron and census installations."""

from lampline_check import ArrivalScenario, main

DYER = ArrivalScenario(
    world="marrakesh",
    release="quill",
    contact_name="dyer",
    cyan_id="c6",
    amber_id="a6",
    additional_pairs=(("c5", "a5"),),
    photo_ticks=frozenset((0, 10, 11, 60)),
    equipment_description="the heron outpost, census bank and dyed screens",
    guide_stops=("crewView", "machineLog", "coverView"),
    entry_point="quill_views.py",
    posture_control_ticks=frozenset((10, 11, 23, 34, 47)),
    compact_gallery=True,
)

if __name__ == "__main__":
    main(DYER)
