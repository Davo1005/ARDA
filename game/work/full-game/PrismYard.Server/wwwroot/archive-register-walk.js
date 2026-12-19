export const registerWalk = {
  city: "Salt Archive", label: "Register walk", room: "core-gallery",
  progressKey: "arda.salt-archive-register-walk.v1",
  start: {x: 14.661, z: -21.4, yaw: 0},
  stops: [
    {
      name: "Salt peaks",
      clue: "Approach the field radio. Look for the crystal pressed into the paper between two heaps of salt.",
      x: 14.661, z: -15.86, floor: 0, radius: .36
    },
    {
      name: "Paper drawer",
      clue: "Follow the open lane past the radio. The crew left a second impression on a drawer.",
      via: [{x: 30.4, z: -15.86, clue: "Face the drawers. Look for a folded corner at the dark latch."}],
      x: 30.4, z: -11.41, floor: 0, radius: .36
    },
    {
      name: "Dish reader",
      clue: "Pass the drawers on the right. Keep the ramp to your right and stay on level ground.",
      via: [
        {x: 34.5, z: -11.41}, {x: 34.5, z: -6.15}, {x: 34.5, z: 1},
        {x: 34.5, z: 8.1, clue: "Beyond the ramp, turn toward the broken dish. One of its twelve signals is hollow."},
        {x: 38.6, z: 13.7}
      ],
      x: 35.5, z: 12.5, floor: 0, radius: .38
    },
    {
      name: "Missing record",
      clue: "Head past the end of the ramp. Follow the open lane toward the battery stack.",
      via: [
        {x: 34, z: 18.1}, {x: 22, z: 20.8},
        {x: 13.108, z: 21.8, clue: "Look back at the battery face. Compare its empty slot with the one on the dish."}
      ],
      x: 13.108, z: 18.192, floor: 0, radius: .38
    },
    {
      name: "Core Gallery",
      clue: "The machine counted eleven records. Walk to the middle salt core to find the layer the crew kept on paper.",
      via: [{x: 6.6, z: 18.192}],
      x: 6.6, z: 20.75, floor: 0, radius: .38
    }
  ],
  finishClue: "The paper copy survived. Match the red band on the middle core to the section drawing behind it."
};
