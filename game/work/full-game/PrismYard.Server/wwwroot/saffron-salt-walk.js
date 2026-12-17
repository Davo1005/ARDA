export const saltWalk = {
  city: "Saffron Tideworks", label: "Salt walk", room: "salt-grading-shed",
  progressKey: "arda.saffron-salt-walk.v1",
  finishClue: "The gauge marks the water level. The east doorway opens onto the tidal apron.",
  start: {x: -43, z: -12, yaw: Math.PI / 2},
  stops: [
    {
      name: "Pan bridge", clue: "Climb the timber ramp to the viewing deck above the salt pans.",
      via: [{x: -40, z: -12}],
      x: -30.5, z: -12, floor: 2, radius: .6
    },
    {
      name: "Grading screens", clue: "Continue down the east ramp. Follow the three-grain arrow to the SALT door.",
      via: [
        {x: -18.1, z: -12},
        {x: -18.1, z: -8.64, clue: "Go through the door. The two wire screens are on the left end of the bench."}
      ],
      x: -17.38, z: -3.75, floor: 0, radius: .55
    },
    {
      name: "Salt trays", clue: "Follow the sample trays along the bench. Compare the coarse salt with the fine grains at the far end.",
      x: -14.76, z: -3.75, floor: 0, radius: .5
    },
    {
      name: "Tide gauge", clue: "Leave through the HALL door. Turn right into the service lane.",
      via: [
        {x: -13.26, z: -5.09}, {x: -12.05, z: -5.09},
        // Get the whole player past the shed jamb before turning alongside the hall.
        {x: -10.73, z: -5.09}, {x: -10.9, z: -7.5},
        {x: -10.9, z: -10, clue: "Round the corner and follow the hall wall to its open entrance."},
        {x: -4, z: -10}, {x: -4, z: -6, clue: "Walk into the hall toward the tall gauge beside the central pier."}
      ],
      x: -4, z: 4, floor: 0, radius: .6
    }
  ]
};
