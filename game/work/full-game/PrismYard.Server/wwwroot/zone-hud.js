const teamNames = { cyan: 'Cyan', amber: 'Amber' };
const directions = {
  'opal-viaduct': 'Go to the ring in the center of the bridgehouse.',
  'cinder-library': 'Go to the marked ring in the reading room.'
};

// The existing round-result card owns the winner announcement and replay button.
export function zoneResultReason(state) {
  if (state?.roomConfig?.mode !== 'zone-control' || state.phase !== 'finished') return null;
  const {scores, winner} = state;
  if (!winner) return 'Time expired. Draw, ' + scores.cyan + '–' + scores.amber + '.';
  if (scores[winner] >= 10) return teamNames[winner] + ' reached 10 points.';
  const other = winner === 'cyan' ? 'amber' : 'cyan';
  return 'Time expired. ' + teamNames[winner] + ' leads ' + scores[winner] + '–' + scores[other] + '.';
}

function setText(node, value) {
  if (node.textContent !== value) node.textContent = value;
}

function zoneHint(zone, world, player) {
  if (zone.status === 'contested') return 'Both teams are inside. Scoring is paused.';
  const direction = directions[world];
  if (zone.status === 'empty' && direction) return direction + ' Hold it without opponents to score.';
  const ownerName = teamNames[zone.owner];
  if (zone.status !== 'controlled' || !ownerName || !teamNames[player?.team]) return direction;

  const dx = player.x - zone.x;
  const dz = player.z - zone.z;
  const inside = dx * dx + dz * dz <= zone.radius * zone.radius;
  if (player.team === zone.owner) {
    return inside ? 'Hold the ring to keep scoring.' : 'Join ' + ownerName + ' in the ring to help hold it.';
  }
  return 'Enter the ring to stop ' + ownerName + ' scoring.';
}

export function connectZoneHud(panel) {
  panel.hidden = true;
  panel.innerHTML = `
    <p class="zone-heading" role="status" aria-atomic="true">
      <strong data-zone-status></strong>
    </p>
    <p class="zone-direction"></p>
    <table aria-label="Zone occupancy and round points">
      <thead><tr><th scope="col">Team</th><th scope="col">In zone</th><th scope="col">Points</th></tr></thead>
      <tbody>
        <tr class="zone-cyan"><th scope="row">Cyan</th><td></td><td></td></tr>
        <tr class="zone-amber"><th scope="row">Amber</th><td></td><td></td></tr>
      </tbody>
    </table>`;
  const status = panel.querySelector('[data-zone-status]');
  const direction = panel.querySelector('.zone-direction');
  const rows = Object.keys(teamNames).map(team => {
    const [count, points] = panel.querySelectorAll('.zone-' + team + ' td');
    return {team, count, points};
  });

  return (state, player) => {
    const zone = state?.zone;
    if (state?.roomConfig?.mode !== 'zone-control' || !zone ||
        (state.phase !== 'playing' && state.phase !== 'finished')) {
      panel.hidden = true;
      return;
    }

    const controlled = zone.status === 'controlled' && teamNames[zone.owner];
    panel.dataset.control = controlled ? zone.owner : zone.status;
    let label = 'Zone empty';
    if (controlled) label = teamNames[zone.owner] + ' controls the zone';
    if (zone.status === 'contested') label = 'Zone contested';
    setText(status, label);
    const hint = zoneHint(zone, state.roomConfig.world, player);
    direction.hidden = state.phase !== 'playing' || !hint;
    setText(direction, direction.hidden ? '' : hint);
    for (const {team, count, points} of rows) {
      setText(count, String(zone.counts[team]));
      setText(points, String(state.scores[team]));
    }
    panel.hidden = false;
  };
}
