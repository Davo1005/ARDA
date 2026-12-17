export const overflowWalk = {
  city: "Cloudbell Conservatory", label: "Overflow walk", room: "fern-nursery",
  progressKey: "arda.cloudbell-overflow-walk.v1",
  finishClue: "Look north at the two pots. Count eight pairs of leaflets on the open frond. The south gate returns to the conservatory.",
  start: {x: 21.8, z: 13.5, yaw: Math.atan2(16.6-21.8, 19.1-13.5)},
  stops: [
    {
      name: "Copper cups",
      clue: "Follow the hanging cups down to their bowl. Stand beside the stone channel.",
      x: 18.65, z: 19.05, floor: 0, radius: .45
    },
    {
      name: "Trough overflow",
      clue: "Follow the channel past the cistern and around the end of the long trough.",
      via: [{x: 18.65, z: 23.65}, {x: 20.94, z: 25.67},
        {x: 21.5, z: 28.9, clue: "Walk along the far side of the trough. Look for the small grate in its wall."}],
      x: 16.12, z: 28.65, floor: 0, radius: .42
    },
    {
      name: "Propagation bench",
      clue: "Follow the bronze covers from the grate through the east gate. The bench holds two pots.",
      via: [{x: 14.56, z: 28.62}, {x: 14.38, z: 27.12}, {x: 12.08, z: 27.12}],
      x: 10.89, z: 25.75, floor: 0, radius: .42
    }
  ]
};
