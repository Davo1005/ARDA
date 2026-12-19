import {kilnWalk} from "./seoul-kiln-walk.js";
import {seedWalk} from "./rain-gardens-seed-walk.js";
import {glazeWalk} from "./kiln-glaze-walk.js";
import {bicycleWalk} from "./montreal-bicycle-walk.js";
import {courtyardWalk} from "./gyumri-courtyard-walk.js";
import {dyersWalk} from "./marrakesh-dyers-walk.js";
import {ferryWalk} from "./stockholm-ferry-walk.js";
import {bakeryWalk} from "./lisbon-bakery-walk.js";
import {harbourWalk} from "./cape-harbour-walk.js";
import {rehearsalWalk} from "./rio-rehearsal-walk.js";
import {bookWalk} from "./melbourne-book-walk.js";
import {marketWalk} from "./tokyo-market-walk.js";
import {stationWalk} from "./yerevan-station-walk.js";
import {carrierWalk} from "./kestrel-carrier-walk.js";
import {overflowWalk} from "./cloudbell-overflow-walk.js";
import {quayWalk} from "./harbor-quay-walk.js";
import {weaverWalk} from "./reedline-weaver-walk.js";
import {saltWalk} from "./saffron-salt-walk.js";
import {registerWalk} from "./archive-register-walk.js";
import {detourWalk} from "./opal-detour-walk.js";
import {keyWalk} from "./cinder-key-walk.js";
import {gaugeWalk} from "./tideglass-gauge-walk.js";

const walks = {
  tokyo: marketWalk,
  "rio-de-janeiro": rehearsalWalk,
  stockholm: ferryWalk,
  seoul: kilnWalk,
  melbourne: bookWalk,
  "cape-town": harbourWalk,
  montreal: bicycleWalk,
  marrakesh: dyersWalk,
  yerevan: stationWalk,
  lisbon: bakeryWalk,
  gyumri: courtyardWalk,
  "saffron-tideworks": saltWalk,
  "kestrel-cableway": carrierWalk,
  harbor: quayWalk,
  "cloudbell-conservatory": overflowWalk,
  "reedline-conservatory": weaverWalk,
  "kiln-arcade": glazeWalk,
  "rain-gardens": seedWalk,
  "salt-archive": registerWalk,
  "opal-viaduct": detourWalk,
  "cinder-library": keyWalk,
  "tideglass-works": gaugeWalk
};

export const walkDestinations = Object.entries(walks).map(([world, walk]) => ({world, city:walk.city}));

export function connectCityWalk({button, panel, stop, clue, bearing, arrow, distance, restart, cameraPose, focusView, onOpen}) {
  const progress = new Map();
  let walk;
  let reached;
  let finishClue;
  let placeCamera;
  let onPath = false;
  let turn = 0;
  let lastYaw;

  function progressFor(route) {
    if (!progress.has(route.progressKey)) {
      let saved;
      try { saved = JSON.parse(sessionStorage.getItem(route.progressKey)); } catch { /* Storage is optional. */ }
      const valid = Number.isInteger(saved) && saved >= 0 && saved <= route.stops.length;
      progress.set(route.progressKey, valid ? saved : null);
    }
    return progress.get(route.progressKey);
  }

  function record(count) {
    reached = count;
    turn = 0;
    progress.set(walk.progressKey, count);
    try { sessionStorage.setItem(walk.progressKey, String(count)); } catch { /* Keep progress in this page. */ }
  }

  function labelButton() {
    button.setAttribute("aria-expanded", String(!panel.hidden));
    if (!walk) return;
    if (!panel.hidden) button.textContent = "Hide walk";
    else if (reached === walk.stops.length) button.textContent = "Completed walk";
    else if (reached === null) button.textContent = walk.label;
    else button.textContent = onPath ? "Show walk" : "Resume walk";
  }

  function renderStop() {
    const next = walk.stops[reached];
    stop.textContent = next ? "Stop " + (reached + 1) + " of " + walk.stops.length + " · " + next.name : walk.label + " complete";
    const lastTurn = next?.via?.slice(0, turn).reverse().find(corner => corner.clue);
    clue.textContent = lastTurn?.clue ?? next?.clue ?? finishClue;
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
    if (!onPath || reached === walk.stops.length || (!walked && lastYaw === pose.yaw)) return;
    lastYaw = pose.yaw;
    let next = walk.stops[reached];
    if (walked && Math.abs(pose.y - next.floor) <= .18 && Math.hypot(next.x - pose.x, next.z - pose.z) <= next.radius) {
      record(reached + 1);
      renderStop();
      next = walk.stops[reached];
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
    onOpen();
    panel.hidden = false;
    if (reached === null) record(0);
    if (!onPath && reached < walk.stops.length) {
      const anchor = reached ? walk.stops[reached - 1] : walk.start;
      const next = walk.stops[reached].via?.[0] ?? walk.stops[reached];
      const yaw = reached ? Math.atan2(next.x - anchor.x, next.z - anchor.z) : walk.start.yaw;
      placeCamera({x:anchor.x, z:anchor.z, yaw});
      turn = 0;
      onPath = true;
    }
    lastYaw = null;
    renderStop();
    update(cameraPose(), false);
    focusView();
  }

  function hide() {
    panel.hidden = true;
    labelButton();
  }

  function leavePath() {
    onPath = false;
    lastYaw = null;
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
    ready(layout, place, moveCamera) {
      const route = walks[layout.world];
      if (!route || !place || !layout.rooms?.some(room => room.id === route.room)) return;
      walk = route;
      finishClue = typeof route.finishClue === "function" ? route.finishClue(layout) : route.finishClue;
      reached = progressFor(walk);
      panel.setAttribute("aria-label", walk.city + " " + walk.label.toLowerCase());
      placeCamera = moveCamera;
      button.hidden = false;
      labelButton();
    },
    describe(world) {
      const route = walks[world];
      if (!route) return null;
      const count = progressFor(route);
      const verb = count === null ? "Start" : count === route.stops.length ? "Repeat" : "Resume";
      return {label:route.label, stops:route.stops, reached:count ?? 0, verb, loaded:walk === route};
    },
    startFromJournal() {
      if (!walk) return false;
      if (reached === walk.stops.length) {
        record(0);
        onPath = false;
      }
      open();
      return true;
    },
    pauseForScenicView() {
      if (!walk || (!onPath && panel.hidden)) return null;
      const wasOnPath = onPath;
      const wasOpen = !panel.hidden;
      leavePath();
      return pose => {
        onPath = wasOnPath;
        panel.hidden = !wasOpen;
        renderStop();
        update(pose, false);
      };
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
      walk = null;
      button.hidden = true;
    }
  };
}
