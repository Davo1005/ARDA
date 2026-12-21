import {pinPostcard, readPinnedPostcards, removePinnedPostcard} from "./postcard-store.js";

import {postcardMark} from "./postcard-marks.js";
import {downloadPostcard} from "./explore-postcard.js";

export function connectPinnedPostcards({pin, list, empty, status, photoViewer, journalButton, filter, section, panel}) {
  let latest = null;
  let saving = null;
  let request = 0;
  const entries = new Map();

  const caption = document.createElement("span");
  function updateButton() {
    pin.hidden = !latest;
    const pinned = latest && entries.has(latest.id);
    pin.disabled = !latest || saving === latest || pinned;
    pin.toggleAttribute("data-pinned", Boolean(pinned));
    caption.textContent = pinned ? "Pinned" : "Pin postcard";
  }

  function makeEntry(card) {
    const url = URL.createObjectURL(card.png);
    const label = [card.city, card.place].filter(Boolean).join(" · ");
    const row = document.createElement("li");
    const open = document.createElement("button");
    const thumb = document.createElement("img");
    const title = document.createElement("span");
    const remove = document.createElement("button");
    thumb.src = url;
    thumb.alt = "";
    thumb.loading = "lazy";
    title.textContent = label;
    open.type = remove.type = "button";
    open.className = remove.className = "dark-button";
    open.setAttribute("aria-haspopup", "dialog");
    open.setAttribute("aria-controls", "postcard-preview");
    open.setAttribute("aria-label", "Open postcard · " + label);
    open.append(thumb, title);
    const mark = postcardMark(card.world);
    if (mark) open.append(mark);
    open.addEventListener("click", () => photoViewer.show({
      src:url, label, alt:"Postcard from " + label, download:() => downloadPostcard(card.png, card.world),
      restoreFocus:() => open.focus({preventScroll:true})
    }));
    remove.textContent = "Remove";
    remove.setAttribute("aria-label", "Remove pin · " + label);
    remove.addEventListener("click", async () => {
      remove.disabled = true;
      try {
        await removePinnedPostcard(card.id);
        await refresh();
        const next = list.querySelector("button") ?? (pin.hidden || pin.disabled ? filter : pin);
        next.focus({preventScroll:true});
        status.textContent = "Postcard removed.";
      } catch {
        remove.disabled = false;
        status.textContent = "Could not remove this postcard. Try again.";
      }
    });
    row.append(open, remove);
    return {url, row};
  }

  async function refresh() {
    const sequence = ++request;
    try {
      const cards = await readPinnedPostcards();
      if (sequence !== request) return;
      const saved = new Set(cards.map(card => card.id));
      for (const [id, entry] of entries) {
        if (saved.has(id)) continue;
        if (photoViewer.source === entry.url) photoViewer.dismiss(false);
        entry.row.remove();
        URL.revokeObjectURL(entry.url);
        entries.delete(id);
      }
      cards.sort((a,b) => b.created - a.created);
      for (const [index, card] of cards.entries()) {
        if (!entries.has(card.id)) entries.set(card.id, makeEntry(card));
        const row = entries.get(card.id).row;
        if (list.children[index] !== row) list.insertBefore(row, list.children[index] ?? null);
      }
      empty.hidden = cards.length > 0;
      empty.textContent = "No pinned postcards yet.";
      updateButton();
    } catch {
      if (sequence === request) {
        empty.hidden = false;
        empty.textContent = "Pinned postcards could not be loaded from this browser.";
      }
    }
  }

  pin.addEventListener("click", async () => {
    const card = latest;
    if (!card || pin.disabled) return;
    saving = card;
    updateButton();
    try {
      await pinPostcard(card);
      await refresh();
      if (latest === card) status.textContent = "Postcard pinned.";
    } catch {
      if (latest === card) status.textContent = "Could not pin this postcard. Check your browser storage.";
    } finally {
      if (saving === card) saving = null;
      updateButton();
    }
  });

  function refreshVisible() {
    if (!panel.hidden && !section.hidden) refresh();
  }
  journalButton.addEventListener("click", () => queueMicrotask(refreshVisible));
  filter.addEventListener("change", () => queueMicrotask(refreshVisible));
  window.addEventListener("focus", refreshVisible);

  return {
    latest(blob, world, city, place) {
      const id = Array.from(crypto.getRandomValues(new Uint32Array(4)), n => n.toString(16).padStart(8,"0")).join("");
      latest = {id, world, city, place:place ?? null, created:Date.now(), png:blob};
      const mark = postcardMark(world);
      pin.replaceChildren(caption);
      if (mark) pin.prepend(mark);
      if (!panel.hidden && !section.hidden) panel.scrollTop = 0;
      status.textContent = "";
      updateButton();
    },
    clear() {
      latest = null;
      pin.replaceChildren();
      status.textContent = "";
      updateButton();
    }
  };
}
