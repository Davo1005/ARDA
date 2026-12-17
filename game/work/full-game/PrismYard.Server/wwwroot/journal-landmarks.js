import {arenaScenicViews} from "./assets/worlds/arena-scenic-views.js";
import {cityScenicViews} from "./assets/worlds/city-scenic-views.js";

const landmarks = {...arenaScenicViews, ...cityScenicViews};

export function landmarkRows(worlds, currentWorld, canVisitCurrent, visit) {
  return [...worlds]
    .filter(([world]) => landmarks[world])
    .sort(([,left], [,right]) => left.localeCompare(right, "en"))
    .map(([world, city]) => {
      const here = world === currentWorld;
      const name = landmarks[world].name;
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
      row.append(button);
      return row;
    });
}
