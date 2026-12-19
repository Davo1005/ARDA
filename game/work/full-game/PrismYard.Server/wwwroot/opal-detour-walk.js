export const detourWalk = {
  city: "Opal Viaduct", label: "Detour walk", room: "bridge-passage",
  progressKey: "arda.opal-detour-walk.v1",
  start: {x: 0, z: -23, yaw: 0},
  stops: [
    {
      name: "Kite chart",
      clue: "Look right of the arch. A red kite flies above the footpath chart.",
      x: 4.37, z: -19.84, floor: 0, radius: .42
    },
    {
      name: "Hall post",
      clue: "Turn left through the arch. Find the two holes in the gold plate on the post.",
      via: [{x: 0, z: -17}, {x: 0, z: -12}],
      x: .9, z: -8.38, floor: 0, radius: .37
    },
    {
      name: "Kite ticket",
      clue: "Pass left of the post. Match its two holes to the ticket on the right wall.",
      via: [{x: -.55, z: -6}, {x: -.55, z: -3}],
      x: .65, z: 0, floor: 0, radius: .41
    },
    {
      name: "Broken rail",
      clue: "Turn towards the far gate. Find the gold arrow on the left wall before the scanner.",
      x: -.65, z: 5.5, floor: 0, radius: .42
    }
  ],
  finishClue: "The arrow runs under the broken rail. Pass the scanner on your right and leave through the north gate."
};
