// Alternate the registered exposures in the Explore view; both variants share lighting and collision.
export function connectPlateExposure(button, view, atReadingAisle, redraw) {
  const comparisonScene = view.scene?.plateComparisonScene;
  if (typeof comparisonScene !== "function") return null;

  let exposure = 1;
  function select(number) {
    if (exposure === number) return;
    const scene = comparisonScene(number);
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
    exposure = number;
    button.textContent = number === 1 ? "Exposure I" : "Exposure II";
    button.setAttribute("aria-pressed", String(number === 2));
  }

  function alternate() {
    if (button.hidden) return;
    select(exposure === 1 ? 2 : 1);
    redraw();
  }
  button.addEventListener("click", alternate);

  return {
    update(pose) {
      const hide = !atReadingAisle(pose);
      if (button.hidden === hide) return;
      if (hide) select(1);
      button.hidden = hide;
    },
    reset() { select(1); },
    close() {
      button.removeEventListener("click", alternate);
      select(1);
      button.hidden = true;
    }
  };
}
