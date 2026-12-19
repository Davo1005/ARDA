"""Run the paired Ink Junction C5/A7 race and active-rival equipment checks."""

from lampline_check import ArrivalScenario, main

INK = ArrivalScenario(
    world="melbourne",
    release="broadsheet",
    contact_name="ink",
    cyan_id="c5",
    amber_id="a7",
    photo_ticks=frozenset((0, 1, 2, 3, 5, 30, 60)),
    photograph_reentries=True,
    equipment_description="the Last edition press, Print embargo receiver and Printer's wall",
)

if __name__ == "__main__":
    main(INK)
