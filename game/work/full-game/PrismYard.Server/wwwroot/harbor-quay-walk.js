export const quayWalk = {
  city: "Harbor", label: "Quay walk", room: "pilot-landing",
  progressKey: "arda.harbor-quay-walk.v1",
  finishClue: "Look southwest for the pilot boat. Two pale bands sit above the dark wet line. The east ramp leads back to the shed.",
  start: {x: 10, z: -5.4, yaw: 0},
  stops: [
    {
      name: "Torn net",
      clue: "Enter the shed at NETS. The first net on the right has a hole in its mesh.",
      via: [{x: 10, z: -2.58}],
      x: 11.55, z: -1.60, floor: 0, radius: .44
    },
    {
      name: "North gangway",
      clue: "Leave by the same door and head across the quay toward PILOT.",
      via: [{x: 10.05, z: -2.56}, {x: 10, z: -4.76},
        {x: 10, z: -7.85, clue: "Follow the quay west to the foot of the timber gangway."}],
      x: 2.42, z: -7.85, floor: 0, radius: .42
    },
    {
      name: "Tide staff",
      clue: "Climb between the rails. At the top, look toward the pilot boat. The tide staff stands beside the seaward rail.",
      via: [{x: 2.42, z: -10.65}, {x: 2.42, z: -13.12}],
      x: 3.05, z: -13.58, floor: .54, radius: .40
    }
  ]
};
