export function connectExploreTouch(group, pace) {
  const actions = new Map();
  for (const button of group.querySelectorAll("button[data-key]")) {
    const state = { pointers: new Map(), until: 0 };
    actions.set(button.dataset.key, state);
    button.addEventListener("pointerdown", event => {
      if (event.button !== 0) return;
      event.preventDefault();
      button.setPointerCapture(event.pointerId);
      state.pointers.set(event.pointerId, performance.now());
    });
    button.addEventListener("pointerup", event => {
      const start = state.pointers.get(event.pointerId);
      if (start === undefined) return;
      state.pointers.delete(event.pointerId);
      // A quick tap still produces a small step between animation frames.
      state.until = Math.max(state.until, start + 125);
    });
    for (const signal of ["pointercancel", "lostpointercapture"]) {
      button.addEventListener(signal, event => state.pointers.delete(event.pointerId));
    }
    button.addEventListener("click", event => {
      if (event.detail === 0) state.until = performance.now() + 125;
    });
  }
  return {
    get pace() { return pace.value; },
    has(code) {
      const state = actions.get(code);
      return state !== undefined && (state.pointers.size > 0 || performance.now() < state.until);
    },
    clear() {
      for (const state of actions.values()) {
        state.pointers.clear();
        state.until = 0;
      }
    }
  };
}

export function connectExploreDragLook(view, turn, magnify, tap) {
  let origin;
  let pointerId = null;
  let previousX;
  let pinchDistance = null;

  function releaseDrag() {
    if (pointerId === null) return;
    const captured = pointerId;
    pointerId = null;
    delete view.dataset.dragging;
    if (view.hasPointerCapture(captured)) view.releasePointerCapture(captured);
  }

  function separation(touches) {
    const [a, b] = touches;
    return Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
  }

  view.addEventListener("touchstart", event => {
    if (event.targetTouches.length === 2) {
      releaseDrag();
      pinchDistance = separation(event.targetTouches);
    }
  }, {passive: true});

  view.addEventListener("touchmove", event => {
    // Suppress browser fling so the next tap reaches the game.
    if (event.cancelable) event.preventDefault();
    if (pinchDistance === null || event.targetTouches.length !== 2) return;
    const distance = separation(event.targetTouches);
    const change = distance - pinchDistance;
    if (Math.abs(change) < Math.max(14, pinchDistance * .18)) return;
    magnify(change > 0);
    pinchDistance = distance;
  }, {passive: false});
  for (const signal of ["touchend", "touchcancel"]) {
    view.addEventListener(signal, event => {
      if (event.targetTouches.length !== 2) pinchDistance = null;
    });
  }
  view.addEventListener("wheel", event => {
    if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey ||
        !event.deltaY || Math.abs(event.deltaX) > Math.abs(event.deltaY)) return;
    event.preventDefault();
    magnify(event.deltaY < 0);
  }, {passive: false});

  view.addEventListener("pointerdown", event => {
    if (pointerId !== null || pinchDistance !== null || event.button !== 0) return;
    event.preventDefault();
    view.focus({preventScroll: true});
    view.setPointerCapture(event.pointerId);
    pointerId = event.pointerId;
    previousX = event.clientX;
    origin = {x: event.clientX, y: event.clientY};
    view.dataset.dragging = "";
  });
  view.addEventListener("pointermove", event => {
    if (event.pointerId !== pointerId) return;
    if (origin && Math.hypot(event.clientX - origin.x, event.clientY - origin.y) > 7) origin = null;
    const dx = event.clientX - previousX;
    previousX = event.clientX;
    if (dx && view.clientWidth) turn(Math.PI * dx / view.clientWidth);
  });
  for (const signal of ["pointerup", "pointercancel", "lostpointercapture"]) {
    view.addEventListener(signal, event => {
      if (event.pointerId !== pointerId) return;
      const hit = signal === "pointerup" && origin &&
        Math.hypot(event.clientX - origin.x, event.clientY - origin.y) <= 7;
      releaseDrag();
      if (hit) tap?.(event);
    });
  }
  return () => {
    releaseDrag();
    pinchDistance = null;
  };
}
