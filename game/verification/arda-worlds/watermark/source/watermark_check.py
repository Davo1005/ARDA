"""Check the Salt Archive opening racers and the three paper-register guide stops."""

from lampline_check import ArrivalScenario, main

SALT = ArrivalScenario(
    world="salt-archive",
    release="watermark",
    contact_name="salt",
    cyan_id="c4",
    amber_id="a2",
    additional_pairs=(("c7", "a2"),),
    photo_ticks=frozenset((0, 4, 5, 6, 7, 11, 12, 17, 18, 60)),
    equipment_description="the salt crew outpost, receiver and archive drawers",
    photograph_reentries=True,
    guide_stops=("crewView", "machineLog", "coverView"),
)

if __name__ == "__main__":
    main(SALT)
