const intro = document.getElementById("arda-intro");
const film = document.getElementById("arda-intro-film");
const skip = document.getElementById("arda-intro-skip");
const replay = document.getElementById("arda-intro-replay");
const status = document.getElementById("arda-intro-status");
const filmVersion = "f700b6d02da7";
const seenKey = "arda.intro.seen." + filmVersion;
const source = "/assets/arda/trailer/arda-last-hope.mp4?v=" + filmVersion;
let returnFocus;

function showTrailer(opener) {
  returnFocus = opener;
  status.textContent = "";
  intro.showModal();
  skip.focus();
  if (film.getAttribute("src") !== source || film.error) {
    film.src = source;
  } else {
    film.currentTime = 0;
  }
  film.play().catch(error => {
    if (intro.open && error.name === "NotAllowedError") {
      status.textContent = "Press Play to start the trailer.";
    }
  });
}

function enterLobby() {
  if (!intro.open) return;
  film.pause();
  intro.close();
  try { sessionStorage.setItem(seenKey, "1"); } catch {}
  returnFocus?.focus({ preventScroll: true });
}

film.addEventListener("ended", enterLobby);
film.addEventListener("playing", () => { status.textContent = ""; });
film.addEventListener("error", () => {
  if (intro.open) status.textContent = "The trailer could not load. Select Skip trailer to enter the lobby.";
});
skip.addEventListener("click", enterLobby);
intro.addEventListener("cancel", event => { event.preventDefault(); enterLobby(); });
replay.addEventListener("click", () => showTrailer(replay));

// The initial markup covers the lobby while the module loads. Promote it to a modal for keyboard users.
intro.close();
let seen = false;
try { seen = sessionStorage.getItem(seenKey) === "1"; } catch {}
if (!seen) {
  film.muted = true;
  showTrailer(document.getElementById("player-name"));
}
