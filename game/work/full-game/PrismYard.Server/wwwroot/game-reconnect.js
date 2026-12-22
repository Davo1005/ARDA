const storageKey = "prism-yard.room-return.v1";
const banMessage = "You cannot return while your account is banned.";

export function isConfirmedBanClose(failure) {
  return failure?.code === 1008 && failure.reason === "This profile is banned from game rooms.";
}

function validSession(value) {
  return typeof value?.room === "string" && /^[A-Z0-9-]{1,16}$/.test(value.room)
    && typeof value.name === "string" && value.name.trim().length > 0
    && typeof value.world === "string" && Number.isInteger(value.teamSize)
    && typeof value.modelId === "string" && (value.team === "cyan" || value.team === "amber")
    && typeof value.resumeProof === "string" && value.resumeProof.length > 0;
}

function rejection(failure) {
  const reason = [failure?.reason, failure?.message, failure?.code, failure?.kind, failure?.statusText,
    typeof failure === "string" ? failure : ""].filter(Boolean).join(" ")
    .replace(/([a-z])([A-Z])/g, "$1 $2").replace(/[_-]+/g, " ").toLowerCase();
  const status = Number(failure?.status ?? failure?.statusCode ?? reason.match(/\bhttp\s+(\d{3})\b/)?.[1] ?? failure?.code);
  if (/verified (?:profile|account|players only|only)|verification required/.test(reason)) {
    return "This room requires a verified account. Sign in before joining again.";
  }
  if (/\bfull\b|no (?:free |open )?seat|capacity/.test(reason)) {
    return "Your previous team has no open seat. Choose another room or join again later.";
  }
  if (/expir|reservation (?:ended|not found)/.test(reason) || status === 410) {
    return "Your reserved seat has expired. Select Play to request an open seat.";
  }
  if (/proof|invalid (?:resume|return|token)/.test(reason)) return "The server could not verify this return. Select Play to join with your current account.";
  if (/return is no longer available/.test(reason)) {
    return "This return is no longer available. If you’re already playing in another tab, continue there. Otherwise, select Play to request an open seat.";
  }
  if (/already.*(?:active|connected|in use|seat)/.test(reason)) return "This player already has a seat in this room.";
  if (status === 403 || status === 401) return "The server denied this return. Check your account before joining again.";
  if (status === 409) return "The requested seat is unavailable. Select Play to check for an open seat.";
  if (failure?.code === 1008) return "The server declined this return. Check your room access before joining again.";
  return null;
}

// join starts the normal handshake. Its promise can finish once the socket opens:
// only the matching welcome or disconnect callback completes the return attempt.
export function initGameReconnect({button, status, join, storage}) {
  let saved = null;
  let pending = null;
  let connected = false;
  let banConfirmed = false;
  try {
    storage ??= globalThis.sessionStorage;
    const stored = JSON.parse(storage.getItem(storageKey));
    if (validSession(stored)) saved = stored;
    else storage.removeItem(storageKey);
  } catch {
    // A tab with unavailable storage can still return using its in-memory proof.
  }

  function store(session) {
    saved = session;
    try {
      if (session) storage?.setItem(storageKey, JSON.stringify(session));
      else storage?.removeItem(storageKey);
    } catch {
      // The live tab retains its current state.
    }
  }

  function render(message = "") {
    button.hidden = !saved || connected;
    button.disabled = button.hidden || Boolean(pending);
    status.textContent = saved?.mode === "zone-control" && message && !connected
      ? message + " Room mode · Zone Control." : message;
    status.hidden = !message;
  }

  function confirmBan() {
    banConfirmed = true;
    const attempt = pending;
    pending = null;
    store(null);
    render(banMessage);
    attempt?.abort();
  }

  function disconnected(failure) {
    if (banConfirmed || isConfirmedBanClose(failure)) {
      connected = false;
      confirmBan();
      return true;
    }
    const attempt = pending;
    const wasConnected = connected;
    pending = null;
    connected = false;
    attempt?.abort();
    if (!saved) return false;
    const denied = rejection(failure);
    if (denied && wasConnected) {
      render(denied);
    } else if (denied) {
      store(null);
      render(denied);
    } else if (attempt) {
      render("Could not reach your room. Select Return to game to try again.");
    } else {
      render("Connection lost. Select Return to game to check for a seat in " + saved.room + ".");
    }
    return true;
  }

  button.addEventListener("click", async event => {
    if (!saved || pending || connected || event.detail > 1) return;
    const attempt = new AbortController();
    pending = attempt;
    render("Returning to " + saved.room + "…");
    try {
      const { hand, ...selection } = saved;
      await join(selection, attempt.signal);
    } catch (failure) {
      if (pending === attempt) disconnected(failure);
    }
  });
  render(saved ? "Return to " + saved.room + " to request your team seat." : "");

  return {
    // This optional, tab-local hint is for drawing only. Keep it separate
    // from connection parameters and clear it with the existing seat.
    rememberHand(hand) {
      if (saved && hand) store({ ...saved, hand });
    },
    get handHint() {
      const hand = saved?.hand;
      return hand && { team: saved.team, slot: hand.slot, skin: hand.skin, scale: hand.scale };
    },
    joined(welcome, selection) {
      const session = {
        room: welcome.room,
        team: welcome.team,
        name: selection.name,
        world: welcome.roomConfig?.world ?? selection.world,
        mode: welcome.roomConfig?.mode ?? "classic",
        teamSize: Number(welcome.roomConfig?.teamSize ?? selection.teamSize),
        modelId: selection.modelId,
        resumeProof: welcome.returnProof,
        returnWindowSeconds: welcome.returnWindowSeconds
      };
      pending = null;
      connected = true;
      banConfirmed = false;
      store(validSession(session) ? session : null);
      render();
    },
    disconnected,
    cancelPending() {
      if (!pending) return false;
      const attempt = pending;
      pending = null;
      attempt.abort();
      render("Return cancelled. Select Return to game to try again.");
      return true;
    },
    confirmBan,
    clearBan() {
      if (!banConfirmed) return;
      banConfirmed = false;
      render();
    },
    leave() {
      const attempt = pending;
      pending = null;
      connected = false;
      store(null);
      render();
      attempt?.abort();
    }
  };
}
