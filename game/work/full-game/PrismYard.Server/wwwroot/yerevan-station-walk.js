// Positions are metres in Yerevan Station. The approach to the shelf ends
// facing the pottery across the lane, with the house doorway at the visitor's back.
export const stationWalk = {
  city: "Yerevan", label: "Station walk", room: "station-clockmakers-room",
  progressKey: "arda.station-walk.v1",
  finishClue(layout) {
    const shelf = "You reached the pottery shelf in Potters’ lane.";
    return layout.rooms?.some(room => room.id === "karas-jar-yard")
      ? "Face the pottery shelf. The gate on your left leads to the karas yard."
      : shelf;
  },
  start: {x: -2, z: 12, yaw: 0},
  stops: [
    {
      name: "Platform exit",
      clue: "Keep the train on your right. Walk to the brass clock arrow at the end of the platform.",
      x: -2, z: 27, floor: 0, radius: 1.15
    },
    {
      name: "Clockmaker’s bench",
      clue: "Turn left at the brass clock. Cross the square to the green ԺԱՄԱԳՈՐԾ sign.",
      via: [{x: -16.7, z: 27, clue: "Enter the shop on your right and walk up to the enamel clock on the workbench."}, {x: -16.7, z: 29.45}, {x: -16.7, z: 30.65}],
      x: -15.85, z: 32.55, floor: 0, radius: 0.86
    },
    {
      name: "Potters’ lane",
      clue: "Leave by the side door to the left of the clockmaker’s bench.",
      via: [
        {x: -20, z: 32.55, clue: "Turn right outside, then left behind the clock tower. Look for the blue jug sign."}, {x: -21.75, z: 32.55}, {x: -21.75, z: 34.15},
        {x: -37.45, z: 33.95, clue: "Turn right at the blue jug and follow the shutters through the timber gate."}, {x: -37.45, z: 35.85}, {x: -37.45, z: 39, clue: "Follow the lane to the house door. The pottery shelf is opposite the door, on your left."},
        {x: -35.35, z: 54.7}, {x: -35.35, z: 57.15}
      ],
      x: -37.1, z: 57.15, floor: 0, radius: 0.65
    }
  ]
};
