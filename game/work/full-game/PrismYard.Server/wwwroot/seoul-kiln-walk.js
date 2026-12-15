export const kilnWalk = {
  label: "Kiln walk",
  city: "Seoul",
  room: "moon-jar-studio",
  progressKey: "arda.seoul-kiln-walk.v1",
  start: {x: -3.5, z: -9, yaw: 0},
  finishClue: "From the courtyard, look back for the indigo curtain at the studio door.",
  stops: [
    {
      name: "Paper hall",
      clue: "Enter the paper hall through the wide street doorway.",
      via: [{x: -3.5, z: -4}],
      x: -3.5, z: 1, floor: 0, radius: .65
    },
    {
      name: "Moon-jar studio",
      clue: "Cross the hall to the courtyard doorway.",
      via: [
        {x: -1.9, z: 4}, {x: -1.9, z: 7}, {x: -1.9, z: 8.8, clue: "Turn left along the outer wall of the paper hall."},
        {x: -10.4, z: 8.8, clue: "Turn into the lane between the hall and the studio."},
        {x: -10.4, z: 5.85, clue: "Enter the studio. Look across the floor for the white moon jar."},
        {x: -14, z: 5.85}
      ],
      x: -16.35, z: 5.85, floor: 0, radius: .65
    },
    {
      name: "Drying rack",
      clue: "Turn toward the courtyard door. The drying rack on your right holds the unfired clay bowls.",
      x: -15.9, z: 8.8, floor: 0, radius: .5
    },
    {
      name: "Kiln courtyard",
      clue: "Follow the rack to the indigo curtain and pass through the doorway.",
      via: [{x: -15.7, z: 11.05}],
      x: -15.7, z: 13, floor: 0, radius: .65
    }
  ]
};
