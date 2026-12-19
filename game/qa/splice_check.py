"""Check the first second of C8 versus A1 and both faces of the Opal survey installations."""

from lampline_check import ArrivalScenario, main

OPAL = ArrivalScenario(
    world="opal-viaduct",
    release="splice",
    contact_name="opal",
    cyan_id="c8",
    amber_id="a1",
    photo_ticks=frozenset((0, 2, 3, 4, 45, 46, 60)),
    equipment_description="the survey van, scanner and survey panels at the passage",
    photograph_reentries=True,
    guide_stops=("crewView", "machineLog", "coverView"),
)

if __name__ == "__main__":
    main(OPAL)
