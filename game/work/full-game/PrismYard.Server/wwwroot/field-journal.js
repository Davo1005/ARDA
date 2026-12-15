// Each stamp uses the authored room centre from the current arena. A separate
// key for each room lets two tabs collect different stamps independently.
const places = [
  {world:"tokyo", room:"lantern-court", city:"Tokyo", name:"Lantern Court", clue:"Follow the lanterns into the dining court beside the flowering tree."},
  {world:"rio-de-janeiro", room:"patio-do-choro", city:"Rio de Janeiro", name:"Pátio do Choro", clue:"Enter the courtyard and find the stringed instruments above the workbench."},
  {world:"stockholm", room:"chartmakers-pavilion", city:"Stockholm", name:"Chartmaker’s Pavilion", clue:"Walk beneath the SJÖKORT sign toward the chart of islands."},
  {world:"seoul", room:"moon-jar-studio", city:"Seoul", name:"Moon Jar Studio", clue:"Through the Kiln Street doors, find the glazed moon jars."},
  {world:"melbourne", room:"feather-letterpress-floor", city:"Melbourne", name:"Feather Press", clue:"Through the shopfront behind the painted lane, find the platen press."}
];

const prefix = "arda.field-journal.v1.";
const stampKey = place => prefix + place.world + "." + place.room;

export function connectFieldJournal({button, panel, list, progress, status}) {
  let stamps = new Set();
  const sessionOnly = new Set();
  let currentWorld, target, sceneReady;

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
    progress.textContent = stamps.size + "/" + places.length;
    button.setAttribute("aria-label", "Field journal, " + stamps.size + " of " + places.length + " places stamped");
    const rows = places.map(place => {
      const row = document.createElement("li");
      const title = document.createElement("strong");
      const state = document.createElement("span");
      const clue = document.createElement("p");
      const stamped = stamps.has(place.room);
      const here = place.world === currentWorld;
      if (here) row.setAttribute("aria-current", "location");
      row.classList.toggle("journal-stamped", stamped);
      title.textContent = place.city + " · " + (here && target ? target.name : place.name);
      state.textContent = stamped ? "Stamped" : here && sceneReady && !target ? "Unavailable here" : "Unvisited";
      clue.textContent = place.clue;
      row.append(title, state, clue);
      return row;
    });
    list.replaceChildren(...rows);
  }

  function collapse() {
    panel.hidden = true;
    button.setAttribute("aria-expanded", "false");
  }

  button.addEventListener("click", () => {
    if (!panel.hidden) { collapse(); return; }
    readStamps();
    render();
    panel.hidden = false;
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
    begin(world) {
      target = null;
      currentWorld = world;
      sceneReady = false;
      status.textContent = "";
      collapse();
      readStamps();
      render();
    },
    locate(layout, landmark, groundHeight) {
      const place = places.find(item => item.world === layout.world);
      const room = place && layout.rooms?.find(item => item.id === place.room);
      sceneReady = true;
      if (landmark && Number.isFinite(room?.x) && Number.isFinite(room?.z)) {
        target = {place, x:room.x, z:room.z, y:groundHeight(layout.walkSurfaces, room.x, room.z) ?? 0, name:landmark.name};
      }
      render();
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
