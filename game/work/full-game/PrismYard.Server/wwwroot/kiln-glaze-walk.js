export const glazeWalk = {
  city: "Kiln Arcade", label: "Glaze walk", room: "mosaic-setters-workshop",
  progressKey: "arda.kiln-glaze-walk.v1",
  start: {x: 12, z: 18, yaw: Math.atan2(2, 3.8)},
  stops: [
    {
      name: "Stamped greenware",
      clue: "Walk to the low board. Face north to find the rosette, leaves and waves pressed into the clay.",
      via: [{x: 13.90, z: 18.72}],
      x: 14, z: 19.35, floor: 0, radius: .33
    },
    {
      name: "Fired glaze samples",
      clue: "Pass the right end of the low board. The upright rack shows the same three stamps in honey, green and blue glaze.",
      via: [{x: 16.32, z: 20.13}, {x: 18.45, z: 21.12}],
      x: 18.65, z: 22.31, floor: 0, radius: .33
    },
    {
      name: "Left mosaic workboard",
      clue: "Turn right from the fired rack. Follow the blue-and-honey floor arrows east to the matching MOSAIC door.",
      via: [
        {x: 19.46, z: 22.28, clue: "Match the blue-and-honey tiles underfoot to the plaque beside the MOSAIC door."},
        {x: 21.30, z: 22.18}, {x: 22.45, z: 22.10}, {x: 23.75, z: 21.73},
        {x: 25.46, z: 20.48, clue: "Turn toward the left board. The loose honey petal rests on the dark ledge."}
      ],
      x: 25.61, z: 21.72, floor: 0, radius: .30
    }
  ],
  finishClue: "Face the left board. Use Seat petal to fit the honey tile, then Lift petal to reveal the tool marks."
};
