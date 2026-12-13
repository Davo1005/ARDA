const descriptions = {
  casual: "Play a team match without a rating on the line.",
  ranked: "Queue for a rated five-a-side match.",
  "zone-control": "Hold the zone to score for your team.",
  "relay-run": "Carry the beacon to the next checkpoint.",
  "gun-game": "Advance through the device sequence."
};

export function renderModes(container, modes) {
  const fragment = document.createDocumentFragment();
  for (const mode of modes) {
    const row = document.createElement("div");
    row.className = "arda-mode";
    const label = document.createElement("label");
    const radio = document.createElement("input");
    radio.type = "radio";
    radio.name = "gameMode";
    radio.value = mode.key;
    const name = document.createElement("span");
    name.id = "mode-name-" + mode.key;
    name.textContent = mode.name;
    radio.setAttribute("aria-labelledby", name.id);
    label.append(radio, name);
    const size = document.createElement("small");
    size.dataset.modeSize = "";
    size.id = "mode-size-" + mode.key;
    if (descriptions[mode.key]) {
      const hint = document.createElement("small");
      hint.id = "mode-description-" + mode.key;
      hint.textContent = descriptions[mode.key];
      radio.setAttribute("aria-describedby", hint.id + " " + size.id);
      label.append(hint);
    }
    label.append(size);
    row.append(label);
    if (mode.key === "ranked") {
      const host = document.createElement("div");
      host.id = "ranked-lobby";
      row.append(host);
    }
    fragment.append(row);
  }
  container.replaceChildren(fragment);
}
