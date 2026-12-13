import { relayMarkFaces } from "./assets/worlds/opal-viaduct/relay-mark.js";
import { connectZoneHud } from "./zone-hud.js";

const teamNames = { cyan: "Cyan", amber: "Amber" };

// Both arena renderers consume these world-space faces in their regular depth pass.
function connectRelayMarks(arena) {
  const zoneRenderer = arena.zoneRenderer;
  let relay = null;
  let showCarrier = false;
  let carrierY = 0;
  let cached;

  arena.zoneRenderer = {
    facesFor(zone, heightAt) {
      if (!relay) return zoneRenderer.facesFor(zone, heightAt);
      const {status, beacon, target} = relay;
      if (cached && cached.floor === heightAt && cached.status === status &&
          cached.x === beacon.x && cached.z === beacon.z && cached.tx === target?.x &&
          cached.tz === target?.z && cached.show === showCarrier && cached.y === carrierY) {
        return cached.faces;
      }

      const free = status === "free";
      const faces = free ? relayMarkFaces("beacon", beacon, heightAt)
        : relayMarkFaces("destination", target, heightAt);
      if (!free && showCarrier) {
        const floor = heightAt(beacon.x, beacon.z);
        const aboveHead = floor + carrierY + 2.05;
        for (const face of relayMarkFaces("beacon", beacon, floor)) {
          faces.push({...face, points: face.points.map(([x, y, z]) => [
            beacon.x + (x - beacon.x) * 0.34,
            aboveHead + (y - floor) * 0.34,
            beacon.z + (z - beacon.z) * 0.34
          ])});
        }
      }
      cached = {floor: heightAt, status, x: beacon.x, z: beacon.z, tx: target?.x,
        tz: target?.z, show: showCarrier, y: carrierY, faces};
      return faces;
    }
  };

  return (snapshot, carrier, viewer) => {
    relay = snapshot;
    showCarrier = Boolean(carrier && carrier.id !== viewer?.id);
    carrierY = carrier?.y ?? 0;
    if (!relay) cached = null;
  };
}

function setText(node, value) {
  if (node.textContent !== value) node.textContent = value;
}

export function connectObjectiveHud(panel, arena) {
  const updateMarks = connectRelayMarks(arena);
  const zonePanel = panel.ownerDocument.createElement("div");
  const updateZone = connectZoneHud(zonePanel);
  const relayPanel = panel.ownerDocument.createElement("div");
  relayPanel.hidden = true;
  relayPanel.innerHTML = `
    <p class="zone-heading" role="status" aria-atomic="true"><strong data-relay-status></strong></p>
    <p class="zone-direction" data-relay-direction></p>
    <table aria-label="Relay round points">
      <thead><tr><th scope="col">Team</th><th scope="col">Points</th></tr></thead>
      <tbody>
        <tr class="zone-cyan"><th scope="row">Cyan</th><td data-relay-score="cyan"></td></tr>
        <tr class="zone-amber"><th scope="row">Amber</th><td data-relay-score="amber"></td></tr>
      </tbody>
    </table>`;
  panel.replaceChildren(zonePanel, relayPanel);
  panel.hidden = true;
  const status = relayPanel.querySelector("[data-relay-status]");
  const direction = relayPanel.querySelector("[data-relay-direction]");
  const scores = relayPanel.querySelectorAll("[data-relay-score]");

  return (state, viewer) => {
    const relay = state?.roomConfig?.mode === "relay-run" &&
      (state.phase === "playing" || state.phase === "finished") ? state.relay : null;
    const carrier = relay?.carrierId ? state.players.find(p => p.id === relay.carrierId) : null;
    updateMarks(relay, carrier, viewer);
    updateZone(state, viewer);
    relayPanel.hidden = !relay;
    panel.hidden = !relay && zonePanel.hidden;
    if (!relay) {
      panel.setAttribute("aria-label", "Zone Control");
      panel.dataset.control = zonePanel.dataset.control ?? "";
      return;
    }

    panel.setAttribute("aria-label", "Relay Run");
    panel.dataset.control = relay.carrierTeam ?? "free";
    const carrying = relay.status === "carried";
    const mine = carrying && viewer?.id === relay.carrierId;
    let heading = "Beacon free";
    if (carrying) heading = mine ? "You carry the beacon"
      : (carrier?.name || teamNames[relay.carrierTeam]) + " carries the beacon";
    setText(status, heading);
    direction.hidden = state.phase !== "playing";
    let hint = "Pick up the beacon in the center of the bridgehouse.";
    if (carrying && relay.target) {
      const destination = teamNames[relay.carrierTeam] + " destination (" +
        relay.target.x + ", " + relay.target.z + ").";
      hint = mine ? "Carry it to the " + destination : "Beacon headed to the " + destination;
    }
    setText(direction, direction.hidden ? "" : hint);
    for (const cell of scores) setText(cell, String(state.scores[cell.dataset.relayScore]));
  };
}
