export const marketWalk = {
  label: "Market walk",
  city: "Tokyo",
  room: "lantern-court",
  progressKey: "arda.tokyo-market-walk.v1",
  finishClue(layout) {
    const exit = "Leave by the white lantern to the left of the counter to reach the market lane.";
    return layout.rooms?.some(room => room.id === "umbrella-repair-yard")
      ? exit + " Follow the lane around the back of Lantern Court to the umbrella yard."
      : exit;
  },
  start: {x: 39, z: -12.05, yaw: 0},
  stops: [
    {
      name: "Fish counter",
      clue: "Enter the hall by the blue fish sign. Follow the centre aisle to the hanging scale.",
      via: [
        {x: 39, z: -9}, {x: 39, z: -4.4, clue: "Turn left to see the fish on ice beneath the scale."}
      ],
      x: 37.85, z: -4.4, floor: 0, radius: 0.64
    },
    {
      name: "Indigo curtains",
      clue: "Keep the fish counter on your left and walk out through the far doorway.",
      via: [
        {x: 39, z: -1.15}, {x: 39, z: 0.70, clue: "Turn right along the market street. Look for the indigo curtains beside the flowering tree."},
        {x: 39, z: 2.6}, {x: 48.75, z: 2.6, clue: "Turn right into Lantern Court and pass beneath the split curtains."}
      ],
      x: 48.75, z: -1.52, floor: 0, radius: 0.52
    },
    {
      name: "Soba kitchen",
      clue: "Walk between the tree and the stone lantern to the noodle bowls on the service counter.",
      x: 48.75, z: -5.05, floor: 0, radius: 0.56
    }
  ]
};
