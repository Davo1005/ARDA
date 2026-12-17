export const courtyardWalk = {
  label: "Courtyard walk",
  city: "Gyumri",
  room: "gyumri-pottery",
  progressKey: "arda.gyumri-courtyard-walk.v1",
  finishClue(layout) {
    return layout.rooms?.some(room=>room.id==="wheelwrights-yard")
      ? "Follow the wheel sign west from the apricot courtyard. At WHEELS, try fitting the loose spoke into the unfinished wheel."
      : "The apricot tree grows inside the stone ring. The wooden balcony overlooks the courtyard.";
  },
  start: {x: -5, z: -8, yaw: Math.PI / 2},
  stops: [
    {
      name: "Carriage arch",
      clue: "Follow the tuff street under the stone carriage arch.",
      x: 0, z: -8, floor: 0, radius: .65
    },
    {
      name: "Potter’s wheel",
      clue: "Continue along the street to the pottery doors on your left.",
      via: [
        {x: 8, z: -8, clue: "Turn into the workshop. The potter’s wheel stands beside the kiln."},
        {x: 8, z: -5.5}, {x: 8, z: -4}, {x: 8, z: -2.5}
      ],
      x: 9.8, z: .3, floor: 0, radius: .65
    },
    {
      name: "Apricot courtyard",
      clue: "Pass the glazed pots on your right and head for the back door.",
      via: [
        {x: 11.9, z: 2.75, clue: "Walk out into the courtyard with the apricot tree."},
        {x: 12, z: 5}, {x: 12, z: 6.5}
      ],
      x: 12, z: 9.5, floor: 0, radius: .65
    }
  ]
};
