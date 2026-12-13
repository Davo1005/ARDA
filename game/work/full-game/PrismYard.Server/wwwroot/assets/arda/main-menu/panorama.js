// The room socket stays owned by the game's existing Play and Return controls.
export function mountPanorama({readJson, mute, volume, applyAccountProfile}) {
  const el = id => document.getElementById(id);
  const lobby = el("lobby");
  const rail = el("panorama-rail");
  const copy = el("panorama-copy");
  const link = el("panorama-link");
  let friendRequest = 0;
  let activeProfile = null;
  let invite = "";

  function select(pane) {
    lobby.dataset.view = pane;
    for (const button of rail.querySelectorAll("[data-pane]")) {
      if (button.dataset.pane === pane) button.setAttribute("aria-current", "page");
      else button.removeAttribute("aria-current");
    }
    for (const panel of lobby.querySelectorAll("[data-panel]")) panel.hidden = panel.dataset.panel !== pane;
    if (pane === "friends") void refreshFriends();
    if (pane === "settings") syncAudio();
  }
  rail.addEventListener("click", event => {
    const button = event.target.closest("button[data-pane]");
    if (button) select(button.dataset.pane);
  });
  el("join-form").addEventListener("invalid", () => select("play"), true);

  function syncAudio() {
    el("lobby-mute").checked = mute.checked;
    el("lobby-volume").value = volume.value;
  }
  for (const [lobbyControl, control, event, property] of [
    [el("lobby-mute"), mute, "change", "checked"], [el("lobby-volume"), volume, "input", "value"]
  ]) {
    lobbyControl.addEventListener(event, () => {
      control[property] = lobbyControl[property];
      control.dispatchEvent(new Event(event));
    });
    control.addEventListener(event, syncAudio);
  }
  syncAudio();

  function setRoom(code, data, pending = false) {
    const valid = data?.exists === true;
    const config = data?.roomConfig;
    const url = new URL("/", location.origin);
    url.searchParams.set("room", code);
    if (config?.world) url.searchParams.set("world", config.world);
    const nextInvite = valid ? url.href : "";
    if (nextInvite !== invite) {
      link.hidden = true;
      link.value = "";
      el("panorama-copy-status").textContent = "";
    }
    invite = nextInvite;
    copy.hidden = !invite;
    let status = "No room selected.";
    if (code) {
      status = pending ? "Checking room…" : data?.exists === false ? "Available room code · " + code : "Room details unavailable.";
      if (valid) {
        const parts = [code];
        if (Number.isInteger(data.activeCount)) parts.push(data.activeCount + " active");
        if (Number.isInteger(data.heldCount)) parts.push(data.heldCount + " reserved");
        status = parts.join(" · ");
      }
    }
    if (el("panorama-room-status").textContent !== status) el("panorama-room-status").textContent = status;
  }
  copy.addEventListener("click", async () => {
    const current = invite;
    if (!current) return;
    try {
      await navigator.clipboard.writeText(current);
      if (current === invite) el("panorama-copy-status").textContent = "Room link copied.";
    } catch {
      if (current !== invite) return;
      link.hidden = false;
      link.value = current;
      link.focus();
      link.select();
      el("panorama-copy-status").textContent = "Select and copy the room link.";
    }
  });

  function showFriends(note, rows = []) {
    el("panorama-friend-status").textContent = note;
    el("panorama-friend-list").replaceChildren(...rows);
    el("panorama-friend-summary").textContent = rows.length ? note + " · " + rows.slice(0, 2).map(row => row.textContent).join(", ") : note;
  }
  async function refreshFriends() {
    const request = ++friendRequest;
    try {
      const session = await readJson("/api/identity/me");
      if (request !== friendRequest) return;
      const id = session.authenticated === true && session.verified === true ? session.profileId : null;
      applyAccountProfile(id, session.equippedModelId, session.displayName);
      if (activeProfile !== id) showFriends(id ? "Loading friends…" : "Sign in to see friends.");
      activeProfile = id;
      el("panorama-player").textContent = id ? session.displayName || "Your player" : "Guest";
      if (!id) { showFriends("Sign in to see friends."); return; }
      const self = await readJson("/api/social/me");
      if (request !== friendRequest || self.profileId !== id) return;
      const rows = await Promise.all(self.friends.map(async friend => {
        let name;
        try {
          const publicCard = await readJson("/api/social/profiles/" + encodeURIComponent(friend));
          if (publicCard.profileId === friend) name = publicCard.displayName;
        } catch { /* A private profile can still be a confirmed friend. */ }
        const anchor = document.createElement("a");
        anchor.href = "/social/?profile=" + encodeURIComponent(friend) + "#players";
        anchor.textContent = name || "Player " + friend.slice(-8);
        const row = document.createElement("li");
        row.append(anchor);
        return row;
      }));
      if (request === friendRequest) showFriends(rows.length ? "Friends (" + rows.length + ")" : "No friends yet.", rows);
    } catch {
      if (request === friendRequest) showFriends("Friends unavailable.");
    }
  }
  window.addEventListener("pageshow", refreshFriends);
  window.addEventListener("focus", () => { if (!lobby.hidden) void refreshFriends(); });
  return {setRoom, select};
}
