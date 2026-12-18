export const gaugeWalk = {
  city: "Tideglass Works", label: "Gauge walk", room: "float-gauging-channel",
  progressKey: "arda.tideglass-gauge-walk.v1",
  start: {x: -26.1, z: -30.5, yaw: 0},
  stops: [
    {
      name: "Sea-green float · 60 cm",
      clue: "Walk to the sea-green float on the left. Its bronze belt meets the 60 cm line. Use 2× to read the staff.",
      via: [{x: -28.89, z: -29.6}, {x: -28.89, z: -27.1}],
      x: -28.89, z: -26.1, floor: 0, radius: .28
    },
    {
      name: "Amber float · 110 cm",
      clue: "Cross the apron to the amber float. Follow its pointer to 110 cm on the staff.",
      via: [{x: -24.25, z: -28.65}, {x: -22.79, z: -28.65}, {x: -22.79, z: -26.99}],
      x: -22.79, z: -25.63, floor: 0, radius: .28
    },
    {
      name: "Timber crossing",
      clue: "Turn left toward the gap between the tanks. Walk up the short ramp and stop halfway along the timber deck.",
      via: [{x: -26.1, z: -24}, {x: -26.1, z: -23.2}, {x: -26.1, z: -22.6}],
      x: -26.1, z: -20.5, floor: .24, radius: .28
    },
    {
      name: "Float Hall",
      clue: "Descend the far ramp. On the level apron, turn right toward the hall.",
      via: [
        {x: -26.1, z: -19}, {x: -26.1, z: -18.4}, {x: -26.1, z: -17.6},
        {x: -26.1, z: -16.85, clue: "The boards end here. Bear right toward the hall entrance."},
        {x: -17, z: -16}, {x: -6, z: -16, clue: "Turn left through the wide south door."},
        {x: -6, z: -10}
      ],
      x: -6, z: -8.4, floor: 0, radius: .4
    }
  ],
  finishClue: "You reached Float Hall. Continue through the opening on the right to Chart Loft, or go back across the tanks."
};
