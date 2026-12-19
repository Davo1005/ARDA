export const keyWalk = {
  city: "Cinder Library", label: "Key walk", room: "open-courtyard",
  progressKey: "arda.cinder-key-walk.v1",
  start: {x: 4, z: -31, yaw: 0},
  stops: [
    {
      name: "Empty slot",
      clue: "Walk up to the long shelf. Four teal volumes flank an empty slot.",
      x: 4, z: -24.58, floor: 0, radius: .4
    },
    {
      name: "Paper moth",
      clue: "Sidestep right and find the paper moth on the short case.",
      x: 6.9, z: -24.58, floor: 0, radius: .37
    },
    {
      name: "Diamond key",
      clue: "Go right past the case. Turn back to see the diamond key on its end.",
      via: [{x: 11.6, z: -24.58}],
      x: 11.6, z: -20.9, floor: 0, radius: .41
    },
    {
      name: "Starling",
      clue: "Head north past the last bookcase. Follow the gold tiles left to the bird.",
      via: [{x: 14, z: -19}, {x: 14, z: -12.4}, {x: 14, z: -5.86}],
      x: 12.54, z: -5.86, floor: 0, radius: .39
    }
  ],
  finishClue: "The starling carries a round key. Find its twin on the west end of the moth case."
};
