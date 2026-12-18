import {arenaScenicViews} from "./assets/worlds/arena-scenic-views.js";
import {cityScenicViews} from "./assets/worlds/city-scenic-views.js";

const landmarks = {...arenaScenicViews, ...cityScenicViews};

function searchText(value) {
  return value.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase()
    .replace(/['’]/g, "").replace(/[^\p{L}\p{N}]+/gu, " ").trim();
}

export function journalMatcher(query) {
  const words = searchText(query).split(" ").filter(Boolean);
  return text => {
    const label = searchText(text);
    return words.every(word => label.includes(word));
  };
}

export function landmarkRows(worlds, currentWorld, canVisitCurrent, visit, query = "") {
  const matches = journalMatcher(query);
  return [...worlds]
    .filter(([world, city]) => {
      if (!landmarks[world]) return false;
      const {name, note} = landmarks[world];
      return matches([city, name, note].join(" "));
    })
    .sort(([,left], [,right]) => left.localeCompare(right, "en"))
    .map(([world, city]) => {
      const here = world === currentWorld;
      const {name, note} = landmarks[world];
      const row = document.createElement("li");
      if (here) row.setAttribute("aria-current", "location");

      const button = document.createElement("button");
      button.type = "button";
      button.className = "dark-button";
      button.dataset.landmark = world;
      button.disabled = here && !canVisitCurrent;
      button.setAttribute("aria-label", "Visit " + name + " · " + city);
      button.addEventListener("click", () => visit(world, "landmark"));

      const photo = document.createElement("img");
      photo.src = "./assets/field-journal/landmarks/" + world + ".webp";
      photo.alt = "";
      photo.loading = "lazy";
      photo.width = 320;
      photo.height = 192;
      const label = document.createElement("strong");
      label.textContent = name;
      const location = document.createElement("span");
      location.textContent = here && canVisitCurrent === false ? city + " · Unavailable in this edition" : city;
      button.append(photo, label, location);
      if (note && !matches(city + " " + name)) {
        const clue = document.createElement("p");
        clue.textContent = note;
        button.setAttribute("aria-description", note);
        button.append(clue);
      }
      row.append(button);
      return row;
    });
}
