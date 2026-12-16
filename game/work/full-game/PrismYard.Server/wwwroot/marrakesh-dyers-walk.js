export const dyersWalk = {
  label: "Dyers’ walk",
  city: "Marrakesh",
  room: "indigo-dye-court",
  progressKey: "arda.marrakesh-dyers-walk.v1",
  finishClue: "Turn back towards the service gate and follow the LOOM arrow west. At the second arrow, turn right under the striped awnings. The TAPIS door is on your left.",
  start: {x: 20.9, z: 5.7, yaw: -2.95},
  stops: [
    {
      name: "Market arch",
      clue: "Walk past the striped spice stall on your right. At its far end, turn left towards the green-tiled arch.",
      via: [{x: 20.9, z: 1.65}, {x: 23.5, z: -0.58, clue: "Go straight through the arch towards the hanging cloth."}],
      x: 23.5, z: -2.4, floor: 0, radius: 0.58
    },
    {
      name: "Hanging indigo",
      clue: "Follow the tiled aisle under the pair of blue cloths with white stripes.",
      via: [{x: 23.5, z: -4.35}],
      x: 23.05, z: -6.48, floor: 0, radius: 0.55
    },
    {
      name: "Dye vats",
      clue: "Follow the tiles between the round vats. Look for madder red on your left and indigo blue on your right.",
      x: 22.5, z: -8.3, floor: 0, radius: 0.53
    },
    {
      name: "Service lane",
      clue: "Walk on between the vats. Pass under the yellow sun above the service gate and step out into the lane.",
      via: [{x: 22.5, z: -12.2}],
      x: 22.5, z: -15.4, floor: 0, radius: 0.62
    }
  ]
};
