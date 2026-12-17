export const rehearsalWalk = {
  label: "Rehearsal walk",
  city: "Rio de Janeiro",
  room: "patio-do-choro",
  progressKey: "arda.rio-rehearsal-walk.v1",
  finishClue(layout) {
    return layout.rooms?.some(room => room.id === "instrument-makers-bench")
      ? "At the score, take the left gate. Turn right up Beco to the luthier."
      : "Facing the open score, take the side gate on your left into the western lane.";
  },
  start: {x: -26.4, z: -15.7, yaw: Math.atan2(4,10.47)},
  stops: [
    {
      name: "Tiled gate",
      clue: "Cross the market towards the striped green awning. Look for the blue and white tiles on either side of the gate.",
      via: [{x: -25.1, z: -11.9}],
      x: -22.4, z: -5.23, floor: 0, radius: 0.64
    },
    {
      name: "Band’s chairs",
      clue: "Walk inside and look right for the cane chair beside the green chair and the hand drum.",
      via: [
        {x: -22.4, z: -4.44}, {x: -24.72, z: -4.18, clue: "Turn towards the two chairs facing the shaded rehearsal space."}
      ],
      x: -23.86, z: -3.65, floor: 0, radius: 0.44
    },
    {
      name: "Music stand",
      clue: "Turn towards the hanging instruments and walk up to the open score on the tripod stand.",
      via: [{x: -22.4, z: -2.4}, {x: -23.54, z: -1.85}],
      x: -23.54, z: -0.60, floor: 0, radius: 0.50
    }
  ]
};
