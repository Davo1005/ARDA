// Map-specific starting views shared by the lobby card and walkable Explore.
const poses = new Map([
  ["prism-yard-yerevan", { x: -1.8, z: -21.1, yaw: 0.035 }],
  ["prism-yard-gyumri", { x: 8, z: -8.15, yaw: 0 }],
  ["prism-yard-tokyo", { x: -2, z: -12, yaw: 0.15 }],
  ["prism-yard-rio-de-janeiro", { x: 2, z: -12, yaw: 0.53 }],
  // Start clear of the aid station and on the quay beside the canal.
  ["prism-yard-montreal", { x: -8.15, z: -15.3, yaw: 0.56 }],
  ["prism-yard-stockholm", { x: 6.5, z: -4, yaw: 3.13 }],
  ["prism-yard-seoul", { x: -3.5, z: -23, yaw: 0 }],
  ["prism-yard-marrakesh", { x: -7.8, z: -25.6, yaw: 0.0634 }],
  // From the existing indoor starts, face through the doorway into the yard.
  ["prism-yard-salt-archive", { x: 0, z: -5, yaw: Math.PI / 2 }],
  ["prism-yard-reedline-conservatory", { x: 0, z: -5, yaw: Math.atan2(-10, -4) }],
  ["prism-yard-rain-gardens", { x: -20, z: -3, yaw: Math.PI / 2 }],
  ["prism-yard-tideglass-works", { x: -6, z: -16, yaw: 0 }],
  ["prism-yard-kestrel-cableway", { x: -3, z: -23, yaw: 0 }],
  ["prism-yard-saffron-tideworks", { x: -4, z: -12.49554, yaw: 0 }],
  ["prism-yard-cloudbell-conservatory", { x: -16.10127, z: -3.00003, yaw: 1.5708 }],
  ["prism-yard-cinder-library", { x: 17.20, z: 17.70, yaw: -1.15 }]
]);

export function lobbyLandmarkPose(mapId) {
  return poses.get(mapId);
}
