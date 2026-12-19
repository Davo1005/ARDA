"""Measure the two Resonance opening races and the radio, carrier and speaker approaches."""

from lampline_check import ArrivalScenario, main

RESONANCE = ArrivalScenario(
    world="rio-de-janeiro",
    release="downbeat",
    contact_name="resonance",
    cyan_id="c6",
    amber_id="a1",
    additional_pairs=(("c2", "a1"),),
    photo_ticks=frozenset((0, 60)),
    equipment_description="the field radio, carrier receiver and speaker bank",
    guide_stops=("crewView", "machineLog", "coverView"),
    entry_point="downbeat_views.py",
    posture_control_ticks=frozenset((0, 12, 13, 14, 15, 60)),
    compact_gallery=True,
    photograph_presentation_delay=True,
)

if __name__ == "__main__":
    main(RESONANCE)
