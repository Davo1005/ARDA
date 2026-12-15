export const harbourWalk = {
  label: "Harbour walk",
  city: "Cape Town",
  room: "harbour-sail-repair-loft",
  progressKey: "arda.cape-harbour-walk.v1",
  finishClue: "You reached the quay. For the ice house, follow the ICE arrows with the water on your left.",
  start: {x: 0, z: -2.8, yaw: Math.PI},
  stops: [
    {
      name: "Market ramp",
      clue: "Leave the market by the door beside the painted sail. Turn right across the cobbles.",
      via: [
        {x: 0, z: -8}, {x: 0, z: -10.1, clue: "Keep the market wall on your right. Look for the LOFT sign beside the timber ramp."},
        {x: -11.4, z: -10.1}
      ],
      x: -13.3, z: -8.9, floor: 0, radius: 0.53
    },
    {
      name: "Stitched sail",
      clue: "Climb the narrow ramp to the landing with the life ring.",
      via: [
        {x: -14.2, z: -8.9}, {x: -16.6, z: -8.9}, {x: -19, z: -8.9},
        {x: -20.15, z: -8.9, clue: "Turn left into the loft. Follow the windows to the far end, then turn back towards the sewing bench."},
        {x: -20.15, z: -10}, {x: -19.75, z: -12.4}, {x: -19.24, z: -16.62, clue: "Walk towards the blue patch on the striped sail above the bench."}
      ],
      x: -18.05, z: -14.55, floor: 1.6, radius: 0.39
    },
    {
      name: "Quay landing",
      clue: "Turn around at the sail. Go out through the doorway marked QUAY and down the long ramp.",
      via: [
        {x: -19, z: -17.1}, {x: -19, z: -18}, {x: -19, z: -21},
        {x: -19, z: -24, clue: "Step off the timber and walk towards the stone parapet beside the water."}
      ],
      x: -20.88, z: -25.30, floor: 0, radius: 0.56
    }
  ]
};
