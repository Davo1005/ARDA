export function showExhibit(view, scene) {
  if (view.depot) {
    try {
      view.depot.setScene(scene, view.world);
    } catch {
      // ArenaView will draw the selected scene with its Canvas fallback.
      view.depot = null;
    }
  }
  view.scene = scene;
  view.software = null;
}

// Each position is a complete scene. The switch keeps the current camera, zoom and render instant.
export function connectExhibitSwitch(button, view, sceneAt, canOperate, describe, redraw) {
  if (typeof sceneAt !== "function") return null;
  let position = 1;
  function select(number) {
    if (position === number) return;
    const scene = sceneAt(number);
    showExhibit(view, scene);
    position = number;
    describe(number);
    button.setAttribute("aria-pressed", String(number === 2));
  }

  function alternate() {
    if (button.hidden) return;
    select(position === 1 ? 2 : 1);
    redraw();
  }
  button.addEventListener("click", alternate);

  return {
    update(pose) {
      const hide = !canOperate(pose);
      if (button.hidden === hide) return;
      if (hide) select(1);
      button.hidden = hide;
    },
    restoreAlternate() { select(2); },
    reset() { select(1); },
    close() {
      button.removeEventListener("click", alternate);
      select(1);
      button.hidden = true;
    }
  };
}
