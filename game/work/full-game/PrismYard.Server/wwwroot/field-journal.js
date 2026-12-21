import {journalMatcher, landmarkRows} from "./journal-landmarks.js";
import {walkDestinations} from "./city-walk-guide.js";

// Each stamp uses the authored room centre from the current arena. A separate
// key for each room lets two tabs collect different stamps independently.
const places = [
  {world:"tokyo", room:"lantern-court", city:"Tokyo", name:"Lantern Court", clue:"Follow the lanterns into the dining court beside the flowering tree."},
  {world:"rio-de-janeiro", room:"patio-do-choro", city:"Rio de Janeiro", name:"Pátio do Choro", clue:"Enter the courtyard and find the stringed instruments above the workbench."},
  {world:"stockholm", room:"chartmakers-pavilion", city:"Stockholm", name:"Chartmaker’s Pavilion", clue:"Walk beneath the SJÖKORT sign toward the chart of islands."},
  {world:"seoul", room:"moon-jar-studio", city:"Seoul", name:"Moon Jar Studio", clue:"Through the Kiln Street doors, find the glazed moon jars."},
  {world:"melbourne", room:"feather-letterpress-floor", city:"Melbourne", name:"Feather Press", clue:"Through the shopfront behind the painted lane, find the platen press."},
  {world:"cape-town", room:"harbour-sail-repair-loft", city:"Cape Town", name:"Quay Sail Loft", clue:"Climb the quay ramp beneath the striped sail and find the hand-stitched canvas."},
  {world:"montreal", room:"atelier-du-velo", city:"Montréal", name:"Atelier du Vélo", clue:"Enter the carriage-house arch opposite the market and find the bicycle on the repair stand."},
  {world:"marrakesh", room:"indigo-dye-court", city:"Marrakesh", name:"Indigo Dye Court", clue:"Follow the tiled aisle between the drying cloths to the indigo and madder vats."},
  {world:"yerevan", room:"station-clockmakers-room", city:"Yerevan", name:"Station Clockmaker", clue:"Look for the enamel clock face on the repair bench beside the station market."},
  {world:"lisbon", room:"miradouro-do-ascensor", city:"Lisbon", name:"Miradouro do Ascensor", clue:"Follow the twin rails up the western lane to the departure board beneath the green shelter."},
  {world:"gyumri", room:"gyumri-pottery", city:"Gyumri", name:"Gyumri Pottery Workshop", clue:"Enter the pottery workshop from the tuff street and find the potter’s wheel beside the kiln."}
];

export function journalPlaceForWorld(world) {
  return places.find(place => place.world === world);
}

const prefix = "arda.field-journal.v1.";
const stampKey = place => prefix + place.world + "." + place.room;

export function connectFieldJournal({button, panel, list, progress, status, filter, landmarkSearch, walkSearch, instruction, empty, latestPostcard, photoViewer, travel, describeWalk}) {
  let stamps = new Set();
  const sessionOnly = new Set();
  let currentWorld, currentCity, hasScenicView, target, sceneReady, loadFailed, destinations;

  function readStamps() {
    const saved = new Set(sessionOnly);
    try {
      for (const place of places) {
        if (localStorage.getItem(stampKey(place)) === "stamped") saved.add(place.room);
      }
      stamps = saved;
    } catch {
      // Keep stamps earned during this page visit if the browser denies storage.
    }
  }

  function render() {
    const focused = list.contains(document.activeElement) ? document.activeElement.dataset : {};
    const walksOnly = filter.value === "walks";
    progress.textContent = stamps.size + "/" + places.length;
    button.setAttribute("aria-label", "Field journal, " + stamps.size + " of " + places.length + " places stamped");
    const album = filter.value === "album";
    latestPostcard.hidden = filter.value !== "postcard";
    list.hidden = !latestPostcard.hidden;
    panel.classList.toggle("journal-walks", walksOnly);
    const landmarksOnly = filter.value === "landmarks";
    panel.classList.toggle("journal-landmarks", landmarksOnly);
    landmarkSearch.hidden = !landmarksOnly;
    walkSearch.hidden = !walksOnly;
    list.classList.toggle("journal-album", album);
    instruction.hidden = walksOnly || landmarksOnly || !latestPostcard.hidden;
    if (!latestPostcard.hidden) {
      empty.hidden = true;
      return;
    }
    if (landmarksOnly) {
      const worlds = destinations ?? new Map([[currentWorld, currentCity]]);
      const canVisitCurrent = sceneReady ? hasScenicView : Boolean(loadFailed && destinations) || null;
      const rows = landmarkRows(worlds, currentWorld, canVisitCurrent, travel, landmarkSearch.value);
      list.replaceChildren(...rows);
      empty.hidden = rows.length > 0;
      if (!rows.length) empty.textContent = landmarkSearch.value.trim() ? "No matching landmarks." : "No landmarks are available here.";
      if (focused.landmark) {
        const next = list.querySelector('[data-landmark="' + CSS.escape(focused.landmark) + '"]');
        (next?.disabled ? filter : next ?? filter).focus({preventScroll:true});
      }
      return;
    }
    let visible = places;
    if (walksOnly) {
      visible = walkDestinations.filter(p => p.world === currentWorld || destinations?.has(p.world));
      if (walkSearch.value.trim()) {
        const matches = journalMatcher(walkSearch.value);
        visible = visible.filter(place => {
          const walk = describeWalk(place.world);
          return matches([place.city, walk.label, ...walk.stops.map(stop => stop.name)].join(" "));
        });
      }
    }
    if (album) visible = places.filter(place => stamps.has(place.room));
    if (filter.value === "remaining") visible = places.filter(place => !stamps.has(place.room));
    const rows = visible.map(place => {
      const row = document.createElement("li");
      const title = document.createElement("strong");
      const stamped = stamps.has(place.room);
      const here = place.world === currentWorld;
      if (here) row.setAttribute("aria-current", "location");
      const walk = describeWalk(place.world);
      row.classList.toggle("journal-stamped", stamped && !walksOnly);
      title.textContent = place.city + " · " + (walksOnly ? walk.label : here && target ? target.name : place.name);
      if (album) {
        const photo = document.createElement("img");
        photo.src = "./assets/field-journal/" + place.world + ".webp";
        photo.alt = ""; // The place name below the photograph is its caption.
        photo.width = 552;
        photo.height = 260;
        photo.loading = "lazy";
        const opener = document.createElement("button");
        opener.type = "button";
        opener.dataset.photo = place.world;
        opener.setAttribute("aria-haspopup", "dialog");
        opener.setAttribute("aria-controls", "postcard-preview");
        opener.setAttribute("aria-label", "Enlarge photograph · " + title.textContent);
        opener.append(photo);
        opener.addEventListener("click", () => {
          const offset = opener.getBoundingClientRect().top - panel.getBoundingClientRect().top;
          photoViewer.show({
            src:"./assets/field-journal/full/" + place.world + ".webp", fallback:photo.src,
            label:title.textContent, alt:place.name + " in " + place.city, album:true,
            restoreFocus() {
              // A new stamp in another tab can replace this grid while the viewer is open.
              const current = list.querySelector('[data-photo="' + CSS.escape(place.world) + '"]');
              if (current) panel.scrollTop += current.getBoundingClientRect().top - panel.getBoundingClientRect().top - offset;
              (current ?? filter).focus({preventScroll:true});
            }
          });
        });
        row.append(opener, title);
      } else {
        const state = document.createElement("span");
        const clue = document.createElement("p");
        if (walksOnly) {
          state.textContent = here && sceneReady && !walk.loaded ? "Unavailable in this edition" : walk.reached + "/" + walk.stops.length + " stops";
          clue.textContent = walk.stops.map(stop => stop.name).join(" · ");
        } else {
          state.textContent = stamped ? "Stamped" : here && sceneReady && !target ? "Unavailable here" : "Unvisited";
          clue.textContent = place.clue;
        }
        row.append(title, state, clue);
      }
      const actions = document.createElement("div");
      actions.className = "journal-actions";
      if (!walksOnly && destinations?.has(place.world) && (!here || target)) {
        const go = document.createElement("button");
        go.type = "button";
        go.className = "dark-button";
        go.dataset.destination = place.world;
        go.textContent = stamped ? "Revisit" : "Go to entrance";
        go.setAttribute("aria-label", go.textContent + " · " + place.name + ", " + place.city);
        go.addEventListener("click", () => travel(place.world));
        actions.append(go);
      }
      const retry = here && loadFailed && destinations?.has(place.world);
      if (!album && walk && (retry || (here ? walk.loaded : destinations?.has(place.world)))) {
        const start = document.createElement("button");
        start.type = "button";
        start.className = "dark-button";
        start.dataset.walk = place.world;
        const verb = retry ? "Retry" : walk.verb;
        start.textContent = verb + " " + (walksOnly ? "walk" : walk.label);
        start.setAttribute("aria-label", verb + " " + walk.label + " · " + place.city);
        start.addEventListener("click", () => travel(place.world, "walk"));
        actions.append(start);
      }
      if (actions.childElementCount) row.append(actions);
      return row;
    });
    list.replaceChildren(...rows);
    empty.hidden = rows.length > 0;
    if (!rows.length) {
      if (walksOnly) empty.textContent = walkSearch.value.trim() ? "No matching walks." : "No guided walks are available here.";
      else empty.textContent = album ? "Earn a stamp to add its photograph to your album." : "You have a stamp from every place in the journal.";
    }
    for (const key of ["photo", "walk", "destination"]) {
      if (focused[key]) {
        const next = list.querySelector('[data-' + key + '="' + CSS.escape(focused[key]) + '"]');
        (next ?? panel).focus({preventScroll:true});
        break;
      }
    }
  }

  function collapse() {
    panel.hidden = true;
    button.setAttribute("aria-expanded", "false");
  }

  filter.addEventListener("change", () => {
    render();
    // A pinned row or a long list can leave the next filter scrolled past its controls.
    panel.scrollTop = 0;
  });
  landmarkSearch.addEventListener("input", render);
  walkSearch.addEventListener("input", render);
  button.addEventListener("click", () => {
    if (!panel.hidden) { collapse(); return; }
    readStamps();
    panel.hidden = false;
    render();
    if (!latestPostcard.hidden) panel.scrollTop = 0;
    button.setAttribute("aria-expanded", "true");
    panel.focus({preventScroll:true});
  });

  window.addEventListener("storage", event => {
    if (event.key !== null && !event.key.startsWith(prefix)) return;
    if (!currentWorld) return;
    readStamps();
    render();
  });

  return {
    begin(world, city, availableDestinations) {
      target = null;
      currentWorld = world;
      currentCity = city;
      hasScenicView = false;
      destinations = availableDestinations;
      sceneReady = false;
      loadFailed = false;
      status.textContent = "";
      collapse();
      readStamps();
      render();
    },
    failed() {
      loadFailed = true;
      render();
    },
    locate(layout, landmark, groundHeight, scenicView) {
      hasScenicView = Boolean(scenicView);
      const place = journalPlaceForWorld(layout.world);
      const room = place && layout.rooms?.find(item => item.id === place.room);
      sceneReady = true;
      if (landmark && Number.isFinite(room?.x) && Number.isFinite(room?.z)) {
        target = {place, x:room.x, z:room.z, y:groundHeight(layout.walkSurfaces, room.x, room.z) ?? 0, name:landmark.name};
      }
      render();
      return target?.place.clue;
    },
    moved(pose) {
      if (!target || stamps.has(target.place.room) || Math.abs(pose.y-target.y) > .18) return;
      const dx = pose.x-target.x, dz = pose.z-target.z;
      if (dx*dx + dz*dz > 1.1*1.1) return;
      stamps.add(target.place.room);
      let message = "Stamp earned · " + target.name;
      try {
        localStorage.setItem(stampKey(target.place), "stamped");
      } catch {
        sessionOnly.add(target.place.room);
        message += " · This visit only";
      }
      status.textContent = message;
      render();
    },
    escape() {
      if (panel.hidden) return false;
      collapse();
      button.focus({preventScroll:true});
      return true;
    },
    close() {
      collapse();
      currentWorld = null;
      target = null;
      status.textContent = "";
    }
  };
}
