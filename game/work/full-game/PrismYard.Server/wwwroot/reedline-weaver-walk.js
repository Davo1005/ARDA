export const weaverWalk = {
  city: "Reedline Conservatory", label: "Weaver walk", room: "rush-weavers-shelter",
  progressKey: "arda.reedline-weaver-walk.v1",
  finishClue: "Weave the loose strip. The SEDGE gate leads to the mounting house.",
  start: {x: 7.8, z: 32.8, yaw: 0},
  stops: [
    {
      name: "Hide shutters",
      clue: "Follow the bronze footprints into the bird hide. Look through the shutters for the heron.",
      x: 7.8, z: 39.1, floor: 0, radius: .48
    },
    {
      name: "Garden gate",
      clue: "Leave by the side door and turn left onto the boardwalk.",
      via: [{x: 4.79, z: 38.92}, {x: 2, z: 38.92},
        {x: 2, z: 28.72, clue: "Turn off the boardwalk at WEAVE. The garden gate is straight ahead."}],
      x: -12.18, z: 28.72, floor: 0, radius: .48
    },
    {
      name: "Unfinished mat",
      clue: "Walk along the bench to the left mat. Look for the curled end of the loose strip.",
      via: [{x: -14.95, z: 27.68}],
      x: -16.22, z: 28.70, floor: 0, radius: .44
    }
  ]
};
