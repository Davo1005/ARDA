// Both Explore and match controls accept either side of the keyboard.
export const stanceKeys = ["KeyC", "ControlLeft", "ControlRight", "ShiftLeft", "ShiftRight"];
export const crouchDrop = .38;
export const crouchHeld = keys => keys.has("KeyC") || keys.has("ControlLeft") || keys.has("ControlRight");
export const sprintHeld = keys => keys.has("ShiftLeft") || keys.has("ShiftRight");
export const eyeHeight = player => (player.y ?? 0) + 1.33 - crouchDrop * (player.crouchFraction ?? Number(Boolean(player.crouching)));
