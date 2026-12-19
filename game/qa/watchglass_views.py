"""Compare the Breakwater arrival races, guide views and moving silhouettes on both equipment faces."""

from lampline_check import ArrivalScenario, main

BREAKWATER = ArrivalScenario(
    world="harbor",
    release="watchglass",
    contact_name="breakwater",
    cyan_id="c2",
    amber_id="a3",
    additional_pairs=(("c3", "a2"),),
    photo_ticks=frozenset((0, 4, 5, 6, 7, 16, 17, 29, 30, 32, 33, 60)),
    equipment_description="the tug crew, charge bank and life ring locker",
    photograph_reentries=True,
    guide_stops=("crewView", "machineLog", "coverView"),
    entry_point="watchglass_views.py",
    posture_control_ticks=frozenset((4, 5, 16, 33)),
    occlusion_mesh="frontline-screen-4",
    occlusion_cases=tuple(
        f"{assignment}/a3/{roster}/{target}/{tick}"
        for assignment in ("c2A-a3B", "c2B-a3A")
        for roster, target in (("occupied", "c1"), ("recipient-alone", "c1"), ("occupied", "c2"))
        for tick in (5, 6)
    ),
)

if __name__ == "__main__":
    main(BREAKWATER)
