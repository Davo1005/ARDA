export const bakeryWalk = {
  city: "Lisbon", label: "Bakery walk", room: "padaria-do-mercado",
  progressKey: "arda.lisbon-bakery-walk.v1",
  finishClue(layout) {
    return layout.rooms?.some(room => room.id === "calcada-pavers-yard")
      ? "Head south to the foot of the market steps, then climb to the terrace. Look for PEDRA at the paver’s yard."
      : "You are back on the market street. The delivery lane runs behind the tiled houses.";
  },
  start: {x: -3, z: -20, yaw: 0},
  stops: [
    {
      name: "Market street", clue: "Cross the square and turn right through the market.",
      via: [
        {x: -3, z: -12}, {x: 6, z: -12},
        {x: 13, z: -12, clue: "Look for the loaf sign on the blue-tiled building."}
      ],
      x: 18, z: -8.1, floor: 0, radius: .65
    },
    {
      name: "Bread counter", clue: "Enter beneath the PADARIA sign and walk up to the bread counter.",
      via: [{x: 22.8, z: -8.1}, {x: 24.95, z: -8.1}],
      x: 25.55, z: -7.92, floor: 0, radius: .50
    },
    {
      name: "Delivery lane", clue: "Pass the tiled oven and leave through the back door.",
      via: [
        {x: 26.85, z: -8.55}, {x: 27.6, z: -10.7}, {x: 29.4, z: -10.7},
        {x: 31.16, z: -10.7, clue: "Turn left along the back of the houses. Follow the lane to its opening."},
        // Keep the arrow in the narrow passage as the next house projects into the lane.
        {x: 31.16, z: -6}, {x: 31.16, z: -3.8}, {x: 31.16, z: -2.6},
        {x: 31.16, z: 6.15, clue: "Turn left here to rejoin the market street."}
      ],
      x: 22.2, z: 6.15, floor: 0, radius: .75
    }
  ]
};
