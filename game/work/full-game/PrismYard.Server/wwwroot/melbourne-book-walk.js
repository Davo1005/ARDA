export const bookWalk = {
  city: "Melbourne", label: "Book walk", room: "book-exchange",
  progressKey: "arda.melbourne-book-walk.v1",
  finishClue(layout) {
    const tram = "Look across the tracks for the green tram.";
    return layout.rooms?.some(room => room.id === "destination-blind-workshop")
      ? tram + " On this side of the tracks, the workshop door just south of the stop leads to the destination blind."
      : "You reached the tram stop. " + tram;
  },
  start: {x: -14, z: 20.2, yaw: -Math.PI / 2},
  stops: [
    {
      name: "Bookbinder’s workroom", clue: "Enter the bookbinder’s house and walk through the kitchen to the workroom.",
      via: [{x: -17.85, z: 20.2}, {x: -19.15, z: 20.2}],
      x: -19.15, z: 24, floor: 0, radius: .7
    },
    {
      name: "Tram Lane Book Exchange", clue: "Return through the kitchen and step outside the house.",
      via: [
        {x: -19.15, z: 20.2}, {x: -13.40, z: 20.2, clue: "Turn right into the lane, then right again around the end of the block."},
        {x: -13.55, z: 14.85}, {x: -19.3, z: 14.85, clue: "Follow the tram lane south to the covered book exchange."},
        {x: -19.3, z: 3.35, clue: "Turn right and step under the roof to see the illustrated covers."}
      ],
      x: -21.55, z: 3.35, floor: 0, radius: .45
    },
    {
      name: "Green tram stop", clue: "Leave the shelf and pass the reading bench on the track side.",
      via: [
        {x: -21.3, z: 1}, {x: -21.3, z: -2.3, clue: "Keep walking along the tracks to the green tram."},
        {x: -22.7, z: -15.1, clue: "Pass the stop sign on the pavement side, then look across the tracks."},
        {x: -22.7, z: -18.4}
      ],
      x: -22.05, z: -18.5, floor: 0, radius: .85
    }
  ]
};
