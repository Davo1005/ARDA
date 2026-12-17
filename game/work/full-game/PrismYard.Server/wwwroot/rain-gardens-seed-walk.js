export const seedWalk = {
  city: "Rain Gardens", label: "Seed walk", room: "seed-exchange",
  progressKey: "arda.rain-gardens-seed-walk.v1",
  start: {x: 23, z: 15, yaw: Math.atan2(4.75, 2.8)},
  stops: [
    {
      name: "Seed packet cabinet",
      clue: "Pass the west gate. Count the marks beneath the three flower drawings on the cabinet.",
      via: [{x: 24.15, z: 15}, {x: 26.15, z: 15}],
      x: 27.75, z: 14.92, floor: 0, radius: .30
    },
    {
      name: "Calendula · one mark",
      clue: "Turn right from the packets. Look for one mark on the orange calendula bed.",
      via: [{x: 28.45, z: 12.85}, {x: 28.68, z: 11.17}],
      x: 29.12, z: 10.84, floor: 0, radius: .28
    },
    {
      name: "Cornflower · two marks",
      clue: "Follow the bed ends to the first timber crossing. Two marks identify the blue cornflowers.",
      via: [{x: 29.66, z: 12.09}, {x: 29.66, z: 13.62}],
      x: 29.16, z: 14.68, floor: 0, radius: .28
    },
    {
      name: "Cosmos · three marks",
      clue: "Cross the boards. Round the blue bed and follow the second crossing to the pink cosmos.",
      via: [
        {x: 30.95, z: 14.64}, {x: 35.50, z: 14.64},
        {x: 36.65, z: 14.70, clue: "Turn left around the end of the blue bed."},
        {x: 36.65, z: 18.66},
        {x: 35.43, z: 18.68, clue: "Cross back over the boards toward the three-mark stake."},
        {x: 30.60, z: 18.68}, {x: 29.75, z: 19.04}
      ],
      x: 28.95, z: 19.07, floor: 0, radius: .28
    }
  ],
  finishClue: "Keep the three-mark cosmos bed on your right. Follow the paving north through the gate."
};
