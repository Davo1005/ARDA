export const bicycleWalk = {
  label: "Bicycle walk",
  city: "Montréal",
  room: "atelier-du-velo",
  progressKey: "arda.montreal-bicycle-walk.v1",
  start: {x: -3, z: -2, yaw: Math.PI / 2},
  finishClue(layout) {
    return layout.rooms?.some(room=>room.id==="transom-studio")
      ? "Go west, then north to the ATELIER maple leaf. The amber lamp marks the mechanic."
      : "From the delivery yard, the amber lamp marks the way back to the mechanic.";
  },
  stops: [
    {
      name: "Market aisle",
      clue: "Pass under the glass canopy into the covered market.",
      via: [{x: 0, z: -2}, {x: 7, z: -2, clue: "Turn into the tiled aisle between produce and flowers."}],
      x: 7, z: 0, floor: 0, radius: .65
    },
    {
      name: "Workshop lane",
      clue: "Follow the tile border to the open freight doors.",
      via: [{x: 7, z: 3}, {x: 14, z: 3, clue: "Cross the lane toward the wheel sign at the carriage house."}],
      x: 22.15, z: 3, floor: 0, radius: .65
    },
    {
      name: "Repair stand",
      clue: "Turn under the carriage arch. Find the red bicycle on the mechanic’s stand.",
      via: [{x: 22.65, z: 7.5}, {x: 22.65, z: 9.35}],
      x: 22.55, z: 10.5, floor: 0, radius: .65
    },
    {
      name: "Delivery yard",
      clue: "Walk between the repair stand and the wheel bench.",
      via: [
        {x: 22.55, z: 13.35, clue: "Go through the teal back door under the amber lamp."},
        {x: 23.62, z: 14.6}, {x: 23.62, z: 16.5},
        {x: 23.62, z: 18.6, clue: "Turn left along the back of the carriage house."}
      ],
      x: 19.8, z: 18.6, floor: 0, radius: .65
    }
  ]
};
