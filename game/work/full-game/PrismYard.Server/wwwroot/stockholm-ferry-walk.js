export const ferryWalk = {
  city: "Stockholm", label: "Ferry walk", room: "stockholm-ferry-office",
  progressKey: "arda.stockholm-ferry-walk.v1",
  finishClue(layout) {
    return layout.rooms?.some(room => room.id === "stockholm-chart-print-room")
      ? "Follow the island arrow onto the quay. Look for TRYCK on the print room door."
      : "You reached the chart table. The open side of the pavilion leads back to the quay.";
  },
  start: {x: -10, z: -21.8, yaw: 0},
  stops: [
    {
      name: "Ticket window", clue: "Follow the quay to the ferry office, then turn left through its street door.",
      via: [{x: -10, z: -17.75}, {x: -12.65, z: -17.75, clue: "Walk up to the ticket window and read the destinations."}],
      x: -14.85, z: -17.85, floor: 0, radius: .5
    },
    {
      name: "Waiting porch", clue: "Leave the ticket window through the side door onto the covered porch.",
      via: [{x: -14.78, z: -15.2}],
      x: -14.78, z: -13.65, floor: 0, radius: .48
    },
    {
      name: "Chart table", clue: "Turn right off the porch and look for the chart pavilion beside the canal.",
      via: [
        {x: -12.65, z: -13.65}, {x: -10, z: -13}, {x: -6.8, z: -12.8},
        {x: -6.8, z: -10.45, clue: "Step beneath the roof and follow the chart table to the back of the pavilion."}
      ],
      x: -6.8, z: -6.3, floor: 0, radius: .55
    }
  ]
};
