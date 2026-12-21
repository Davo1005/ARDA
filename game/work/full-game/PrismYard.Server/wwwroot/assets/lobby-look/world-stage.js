import { approaches } from "../sector-profiles.js";
import { lobbyLandmarkPose } from "./landmark-poses.js";
import { walkSurfaceHeight } from "../../solo-camera.js";
import { SoftwareWorld } from "../../world-renderer.js";

// The editorial artwork and the playable room preview have different sources.
const stage = document.querySelector("[data-world-stage]");
const explore = document.getElementById("inspect-lobby");
const dock = stage?.querySelector(".lobby-explore");
let arena;
let queued = false;

// A closing Glaze visit has already prepared the ordinary mesh. Give only
// that mesh to a cold Canvas preview. Its camera, depth and pixels start fresh.
export function prepareLobbyReturn(view) {
  if (!queued || !arena || arena.depot || arena.software || arena.world !== "seoul") return;
  if (!view?.inspectTray || view.depot || !view.software || !view.tray || !view.trayMeshes) return;
  if (view.world !== arena.world || view.scene !== arena.scene || view.trayLighting?.scene !== arena.scene ||
      !view.layout.mapRevision || view.layout.mapRevision !== arena.layout.mapRevision ||
      view.environmentDetail !== arena.environmentDetail) return;
  try {
    const geometry = view.tray(view.scene);
    if (view.trayMeshes.get(geometry) === view.software.mesh) {
      arena.software = new SoftwareWorld(geometry, view.trayMeshes);
    }
  } catch {
    // Closing must still release the visit. The lobby can build its own mesh.
    arena.software = null;
  }
}

if (stage && explore && dock) {
  const kindLabel = { selected: "Selected world", invite: "Invite preview", sample: "Sample world" };
  const artwork = document.querySelector(".tide-study img");
  if (artwork) {
    artwork.fetchPriority = "high";
    artwork.addEventListener("error", () => { artwork.hidden = true; });
  }
  const caption = document.querySelector(".tide-study figcaption");
  if (caption) {
    const attribution = document.createElement("span");
    attribution.textContent = "Concept art ·";
    caption.replaceChildren(attribution, document.createTextNode(" Saffron Tideworks"));
  }
  const title = stage.querySelector("#game-title");
  const kind = stage.querySelector(".overline");

  const thumbnail = document.createElement("canvas");
  thumbnail.className = "stage-viewport";
  thumbnail.setAttribute("role", "img");
  thumbnail.hidden = true;
  const copy = document.createElement("div");
  copy.className = "stage-action";
  const status = document.createElement("span");
  status.className = "stage-status";
  copy.append(explore, status);
  dock.replaceChildren(copy);
  stage.prepend(thumbnail);

  let selectedKey;
  let previewRequest;
  let renderFrame;
  // Collapse resize, outfit and first-paint requests behind Explore. A new
  // selection clears the pending frame even if its layout is still loading.
  const panel = document.getElementById("inspect-panel");
  panel?.addEventListener("close", () => {
    if (!panel.open && queued) renderFrame?.();
  });

  function previewFailed() {
    renderFrame = null;
    queued = false;
    thumbnail.hidden = true;
    status.textContent = "World preview unavailable.";
  }

  const defaultPose = { x: 0, z: -5, yaw: Math.PI };

  async function showPreview() {
    const { worldKey, worldName, previewKind } = explore.dataset;
    stage.dataset.worldKey = worldKey || "";
    kind.textContent = kindLabel[previewKind] ?? "";
    title.textContent = worldName || "World preview";
    explore.setAttribute("aria-label", (previewKind === "sample" ? "Explore sample world" : "Explore world") +
      (worldName ? " · " + worldName : ""));
    explore.textContent = "Explore world";
    thumbnail.setAttribute("aria-label", worldName ? worldName + " game preview" : "Game preview");
    if (worldKey === selectedKey) return;
    selectedKey = worldKey;
    previewRequest?.abort();
    queued = false;
    renderFrame = null;
    thumbnail.hidden = true;
    status.textContent = "";
    if (!worldKey || worldKey === "yerevan") return;
    const request = new AbortController();
    previewRequest = request;
    try {
      const [response, { ArenaView }] = await Promise.all([
        fetch("/api/arena?world=" + encodeURIComponent(worldKey), {signal: request.signal}),
        import("../../arena.js")
      ]);
      if (!response.ok) throw new Error("World preview unavailable");
      const layout = await response.json();
      if (request.signal.aborted) return;
      if (layout.world !== worldKey) throw new Error("World preview changed");
      arena ??= new ArenaView(thumbnail);
      await arena.setArena(layout);
      if (request.signal.aborted) return;
      const pose = (arena.scene?.frontline && approaches[worldKey]) ?? lobbyLandmarkPose(layout.mapId) ?? arena.scene?.scenicView ?? defaultPose;
      const camera = { id: "lobby-camera", ...pose, y: walkSurfaceHeight(layout.walkSurfaces, pose.x, pose.z) ?? 0 };
      renderFrame = () => {
        if (panel?.open) {
          queued = true;
          return;
        }
        queued = false;
        thumbnail.hidden = false;
        try {
          arena.render(camera, [], camera.yaw, performance.now(), false);
        } catch {
          previewFailed();
        }
      };
      renderFrame();
    } catch {
      if (!request.signal.aborted) previewFailed();
    }
  }
  new MutationObserver(showPreview).observe(explore, {
    attributes: true, attributeFilter: ["data-world-key", "data-world-name", "data-preview-kind"]
  });
  new ResizeObserver(() => { if (thumbnail.clientWidth && !thumbnail.hidden) renderFrame?.(); }).observe(thumbnail);
  document.getElementById("outfit")?.addEventListener("change", () => renderFrame?.());
  showPreview();
}
