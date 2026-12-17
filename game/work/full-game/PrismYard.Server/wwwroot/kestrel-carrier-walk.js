export const carrierWalk = {
  city: "Kestrel Cableway", label: "Carrier walk", room: "cableway-dispatch-office",
  progressKey: "arda.kestrel-carrier-walk.v1",
  finishClue: "Send the carrier to the summit. Leave by the WINCH door.",
  start: {x: 28.1, z: 9.2, yaw: 0},
  stops: [
    {
      name: "Carrier window",
      clue: "Board the parked inspection car. Through the left window you can see the red drive sheave.",
      x: 28.1, z: 14.2, floor: .24, radius: .48
    },
    {
      name: "Dispatch doorway",
      clue: "Continue through the car and down the far ramp. Follow the arrow to DISPATCH.",
      via: [{x: 28.1, z: 18.8}, {x: 28.1, z: 21.3}],
      x: 28.1, z: 23.65, floor: 0, radius: .48
    },
    {
      name: "Valley station model",
      clue: "Turn toward the long counter. The miniature valley station is at the left end of the cable.",
      via: [{x: 27.1, z: 24.55}],
      x: 25.95, z: 25.86, floor: 0, radius: .42
    }
  ]
};
