"""Compare the two Rosevault opening pairs, occupied interceptors and moving equipment controls."""

from lampline_check import ArrivalScenario, main

ROSEVAULT = ArrivalScenario(
    world="yerevan",
    release="fourfold",
    contact_name="rosevault",
    cyan_id="c1",
    amber_id="a7",
    additional_pairs=(("c5", "a7"),),
    photo_ticks=frozenset((0, 1, 2, 3, 5, 9, 10, 20, 21, 25, 26, 30, 60)),
    equipment_description="the Station clock, Platform relay and Clock echo",
    photograph_reentries=True,
)

if __name__ == "__main__":
    main(ROSEVAULT)
