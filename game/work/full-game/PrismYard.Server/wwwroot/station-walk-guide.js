import {stationWalk} from "./yerevan-station-walk.js";

const progressKey = "arda.station-walk.v1";
const {start, stops} = stationWalk;

export function connectStationWalk({button, panel, stop, clue, bearing, arrow, distance, restart, focusView, closeJournal}) {
  let reached = null;
  try {
    const saved = JSON.parse(sessionStorage.getItem(progressKey));
    if (Number.isInteger(saved) && saved >= 0 && saved <= stops.length) reached = saved;
  } catch { /* The guide also works when browser storage is unavailable. */ }

  let placeCamera;
  let onPath = false;
  let turn = 0;
  let lastPose;

  function record(count) {
    reached = count;
    turn = 0;
    try { sessionStorage.setItem(progressKey, String(count)); } catch { /* Keep progress in this page. */ }
  }

  function labelButton() {
    button.setAttribute("aria-expanded", String(!panel.hidden));
    if (!panel.hidden) button.textContent = "Hide walk";
    else if (reached === stops.length) button.textContent = "Completed walk";
    else if (reached === null) button.textContent = "Station walk";
    else button.textContent = onPath ? "Show walk" : "Resume walk";
  }

  function renderStop() {
    const next = stops[reached];
    stop.textContent = next ? "Stop " + (reached + 1) + " of " + stops.length + " · " + next.name : "Station walk complete";
    const lastTurn = next?.via?.slice(0, turn).reverse().find(corner => corner.clue);
    clue.textContent = lastTurn?.clue ?? next?.clue ?? "You reached the pottery shelf in Potters’ lane.";
    bearing.hidden = !next;
    restart.hidden = !!next;
    labelButton();
  }

  function pointTo(target, pose) {
    const dx = target.x - pose.x, dz = target.z - pose.z;
    const relative = Math.atan2(dx, dz) - pose.yaw;
    const degrees = Math.round(Math.atan2(Math.sin(relative), Math.cos(relative)) * 180 / Math.PI);
    const transform = "rotate(" + degrees + "deg)";
    if (arrow.style.transform !== transform) arrow.style.transform = transform;
    const metres = Math.round(Math.hypot(dx, dz));
    const label = metres + " m";
    if (distance.textContent !== label) distance.textContent = label;
    const direction = Math.abs(degrees) < 25 ? "Ahead" : Math.abs(degrees) > 155 ? "Behind you" : degrees < 0 ? "To your left" : "To your right";
    const text = direction + ", " + metres + " metres to the next point";
    if (bearing.getAttribute("aria-label") !== text) bearing.setAttribute("aria-label", text);
  }

  function update(pose, walked) {
    if (!onPath || reached === stops.length || (!walked && lastPose?.yaw === pose.yaw)) return;
    lastPose = pose;
    let next = stops[reached];
    if (walked && Math.abs(pose.y - next.floor) <= .18 && Math.hypot(next.x - pose.x, next.z - pose.z) <= next.radius) {
      record(reached + 1);
      renderStop();
      next = stops[reached];
      if (!next) return;
    }
    let corner = next.via?.[turn];
    if (corner && Math.hypot(corner.x - pose.x, corner.z - pose.z) <= .55) {
      turn++;
      if (corner.clue) clue.textContent = corner.clue;
      corner = next.via[turn];
    }
    if (!panel.hidden) pointTo(corner ?? next, pose);
  }

  function open() {
    closeJournal();
    panel.hidden = false;
    if (reached === null) record(0);
    if (!onPath && reached < stops.length) {
      const anchor = reached ? stops[reached - 1] : start;
      const next = stops[reached].via?.[0] ?? stops[reached];
      const yaw = reached ? Math.atan2(next.x - anchor.x, next.z - anchor.z) : start.yaw;
      placeCamera({x:anchor.x, z:anchor.z, yaw});
      turn = 0;
      onPath = true;
    }
    lastPose = null;
    renderStop();
    focusView();
  }

  function hide() {
    panel.hidden = true;
    labelButton();
  }

  function leavePath() {
    onPath = false;
    lastPose = null;
    hide();
  }

  button.addEventListener("click", () => {
    if (panel.hidden) open();
    else { hide(); focusView(); }
  });
  restart.addEventListener("click", () => {
    record(0);
    onPath = false;
    open();
  });

  return {
    ready(moveCamera) {
      placeCamera = moveCamera;
      button.hidden = false;
      labelButton();
    },
    update, hide, leavePath,
    escape() {
      if (panel.hidden) return false;
      hide();
      focusView();
      return true;
    },
    close() {
      leavePath();
      placeCamera = null;
      button.hidden = true;
    }
  };
}
