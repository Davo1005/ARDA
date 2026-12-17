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

export function connectExploreDragLook(view, turn) {
  let pointerId = null;
  let previousX;

  // A quick camera swipe must not start a browser fling and swallow the next tap.
  view.addEventListener("touchmove", event => {
    if (event.cancelable) event.preventDefault();
  }, {passive: false});

  function release() {
    if (pointerId === null) return;
    const captured = pointerId;
    pointerId = null;
    delete view.dataset.dragging;
    if (view.hasPointerCapture(captured)) view.releasePointerCapture(captured);
  }

  view.addEventListener("pointerdown", event => {
    if (pointerId !== null || event.button !== 0) return;
    event.preventDefault();
    view.focus({preventScroll: true});
    view.setPointerCapture(event.pointerId);
    pointerId = event.pointerId;
    previousX = event.clientX;
    view.dataset.dragging = "";
  });
  view.addEventListener("pointermove", event => {
    if (event.pointerId !== pointerId) return;
    const dx = event.clientX - previousX;
    previousX = event.clientX;
    if (dx && view.clientWidth) turn(Math.PI * dx / view.clientWidth);
  });
  for (const signal of ["pointerup", "pointercancel", "lostpointercapture"]) {
    view.addEventListener(signal, event => {
      if (event.pointerId === pointerId) release();
    });
  }
  return release;
}
