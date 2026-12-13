const el = id => document.getElementById(id);
const params = new URLSearchParams(location.search);
const setStatus = message => { el('status').textContent = message; };

function setupReturn() {
    const room = params.get('room'), playerId = params.get('playerId');
    if (!room) return;
    el('room').value = room;
    if (!playerId || !window.BroadcastChannel) return;
    const button = el('return-game');
    el('back-lobby').hidden = true;
    button.hidden = false;
    const channel = new BroadcastChannel('prism-yard:return:' + room + ':' + playerId);
    let timeout;
    button.addEventListener('click', () => {
        button.disabled = true;
        channel.postMessage({type: 'return-to-game', source: 'admin'});
        timeout = setTimeout(() => {
            button.disabled = false;
            el('back-lobby').hidden = false;
            setStatus('Switch to the original game tab to resume, or open the lobby.');
        }, 2500);
    });
    channel.addEventListener('message', event => {
        if (!button.disabled || event.data?.type !== 'game-ready') return;
        clearTimeout(timeout);
        button.disabled = false;
        window.close();
        setStatus('Your game is ready in the original tab.');
    });
    window.addEventListener('pagehide', () => { clearTimeout(timeout); channel.close(); }, {once: true});
}

async function request(path, options = {}) {
    const response = await fetch(path, {
        credentials: 'same-origin', cache: 'no-store', signal: AbortSignal.timeout(10000), ...options
    });
    const data = await response.json().catch(() => null);
    if (!response.ok) {
        const error = new Error(data?.error || 'The server returned HTTP ' + response.status + '.');
        error.status = response.status;
        throw error;
    }
    return data;
}

function drawMap(layout, players) {
    const canvas = el('map');
    const located = players.filter(player => Number.isFinite(player.x) && Number.isFinite(player.z));
    canvas.hidden = !layout || !located.length;
    if (canvas.hidden) return;
    const ctx = canvas.getContext('2d');
    const side = canvas.height - 20;
    const scale = side / (2 * layout.halfSize);
    const x = value => canvas.width / 2 + value * scale;
    const z = value => canvas.height / 2 - value * scale;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = '#19252c';
    ctx.fillRect(x(-layout.halfSize), z(layout.halfSize), side, side);
    ctx.strokeStyle = '#557070';
    ctx.strokeRect(x(-layout.halfSize), z(layout.halfSize), side, side);
    ctx.fillStyle = '#485459';
    for (const block of layout.blocks) {
        ctx.fillRect(x(block.x - block.w / 2), z(block.z + block.d / 2), block.w * scale, block.d * scale);
    }
    for (const player of located) {
        const px = x(player.x), pz = z(player.z);
        ctx.fillStyle = player.team === 'cyan' ? '#6ee4ec' : '#ffbd62';
        ctx.beginPath();
        if (player.team === 'cyan') ctx.arc(px, pz, 5, 0, 2 * Math.PI);
        else { ctx.moveTo(px, pz - 6); ctx.lineTo(px - 6, pz + 5); ctx.lineTo(px + 6, pz + 5); ctx.closePath(); }
        ctx.fill();
    }
}

function renderTable(holder, headings, rows) {
    if (!rows.length) {
        holder.textContent = 'No audit entries.';
        return;
    }
    const table = document.createElement('table');
    const head = table.createTHead().insertRow();
    for (const heading of headings) {
        const th = document.createElement('th');
        th.scope = 'col';
        th.textContent = heading;
        head.append(th);
    }
    const body = table.createTBody();
    for (const values of rows) {
        const row = body.insertRow();
        for (const value of values) row.insertCell().textContent = value ?? '—';
    }
    holder.replaceChildren(table);
}

setupReturn();

let identity, selectedRoom = '', layout = null;
let sessionVersion = 0, watchVersion = 0;
let loadingAccess = false, requestPending = false;
let roomsKey = '', auditKey = '', rosterKey = '', watchTimer;
let currentView, arenaView, cameraVersion = 0;
let ownCaseId = '', ownKey = '', assignedKey = '', reportsKey = '';
let signalsKey = '', signalsRound = '';

async function showCamera() {
    const stamp = ++cameraVersion;
    const player = currentView?.players.find(p => p.id === el('follow-player').value);
    const figure = el('follow-view');
    const canvas = el('follow-canvas');
    figure.hidden = !player || !layout;
    el('map').hidden = !figure.hidden || !layout || !currentView?.players.length;
    if (figure.hidden) {
        delete canvas.dataset.playerId;
        if (arenaView) arenaView.ctx.clearRect(0, 0, canvas.width, canvas.height);
        el('follow-caption').textContent = '';
        return;
    }
    try {
        if (!arenaView) {
            const {ArenaView} = await import('../arena.js');
            if (stamp !== cameraVersion) return;
            arenaView = new ArenaView(canvas);
        }
        if (canvas.dataset.playerId !== player.id) {
            arenaView.ctx.clearRect(0, 0, canvas.width, canvas.height);
            delete canvas.dataset.playerId;
            el('follow-caption').textContent = 'Opening ' + player.name + '’s view…';
        }
        await arenaView.setArena(layout);
        if (stamp !== cameraVersion) return;
        arenaView.render(player, currentView.players, player.yaw, performance.now(), false);
        canvas.dataset.playerId = player.id;
        el('follow-caption').textContent = player.name + ' · ' + currentView.world +
            ' · x ' + player.x.toFixed(2) + ' · z ' + player.z.toFixed(2) + ' · yaw ' + player.yaw.toFixed(2);
    } catch (error) {
        if (stamp === cameraVersion) {
            delete canvas.dataset.playerId;
            el('follow-caption').textContent = 'Could not render this world. Choose Room overview to see player positions.';
        }
    }
}

function closeRoom(focus = false) {
    ++watchVersion;
    clearTimeout(watchTimer);
    selectedRoom = '';
    layout = null;
    currentView = null;
    el('follow-player').replaceChildren(new Option('Room overview', ''));
    showCamera();
    rosterKey = '';
    reportsKey = '';
    signalsKey = signalsRound = '';
    el('room-signals').replaceChildren();
    el('reports').replaceChildren();
    el('watch').hidden = true;
    el('watch-title').textContent = '';
    el('map').hidden = true;
    const map = el('map');
    map.getContext('2d').clearRect(0, 0, map.width, map.height);
    el('roster').replaceChildren();
    el('match-summary').textContent = '';
    if (focus) el('room').focus();
}

function applyAccess(me) {
    const changed = me?.profileId !== identity?.profileId || me?.role !== identity?.role ||
        me?.banned !== identity?.banned || me?.room !== identity?.room || me?.reviewOnly !== identity?.reviewOnly;
    const allowed = !me?.banned && ['owner', 'admin'].includes(me?.role);
    if (changed) {
        ++sessionVersion;
        closeRoom();
        roomsKey = auditKey = '';
        el('available-rooms').replaceChildren();
        el('audit').replaceChildren();
        el('action-result').textContent = '';
        el('ban-form').reset();
        el('room').value = params.get('room') || '';
        el('role-form').reset();
        el('assign-form').reset();
        el('decision-assignment').reset();
        el('review-form').reset();
        el('appeal-form').reset();
        ownCaseId = ownKey = assignedKey = '';
        el('own-cases').hidden = el('review-panel').hidden = true;
        el('case-history').replaceChildren();
        el('review-list').replaceChildren();
    }
    identity = me;
    el('role').textContent = me?.role || '';
    el('console').hidden = !allowed;
    el('owner-panel').hidden = me?.role !== 'owner';
    const reviewOnly = me?.role === 'admin' && me.reviewOnly === true;
    el('rooms-panel').hidden = el('ban-panel').hidden = el('audit-panel').hidden = reviewOnly;
    const scoped = me?.role === 'admin' && Boolean(me.room);
    el('room').readOnly = el('ban-room').readOnly = scoped;
    if (scoped) el('room').value = el('ban-room').value = me.room;
    el('account').hidden = Boolean(me);
    if (!me) setStatus('Sign in with a verified moderator account.');
    else if (me.banned && changed) setStatus('Your game access is restricted. You can view your case below.');
    else if (!allowed && changed) setStatus('Your account does not have room moderation access.');
    else if (changed) setStatus('');
    return allowed;
}

function showFailure(error) {
    if (error.status === 401) applyAccess(null);
    else if (error.status === 403) {
        // Hide prior privileged information while the server rechecks the session.
        applyAccess(null);
        setStatus('Your permission has changed. Checking access…');
    } else setStatus(error.message);
}

function showRooms(rooms) {
    const key = JSON.stringify(rooms.map(room => [room.room, room.population, room.capacity]));
    if (key === roomsKey) return;
    roomsKey = key;
    const holder = el('available-rooms');
    const focusedRoom = holder.contains(document.activeElement) ? document.activeElement.dataset.room : null;
    if (!rooms.length) {
        holder.textContent = 'No live rooms.';
        if (focusedRoom) el('room').focus();
        return;
    }
    const list = document.createElement('ul');
    let restoreFocus;
    for (const room of rooms) {
        const row = document.createElement('li');
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'secondary';
        button.dataset.room = room.room;
        button.textContent = 'Watch ' + room.room;
        if (focusedRoom === room.room) restoreFocus = button;
        button.addEventListener('click', () => openRoom(room.room));
        row.append(button, document.createTextNode(' · ' + room.population + '/' + room.capacity + ' players'));
        list.append(row);
    }
    holder.replaceChildren(list);
    if (focusedRoom) (restoreFocus || el('room')).focus({preventScroll: true});
}

function showAudit(entries) {
    const key = JSON.stringify(entries.map(entry => entry.id));
    if (auditKey === key) return;
    auditKey = key;
    const rows = entries.map(entry => {
        const signal = entry.action === 'fair-play-signal';
        return [
            new Date(entry.utc).toISOString(), signal ? 'Fair-play signal' : entry.action, entry.actor, entry.target,
            signal ? explainSignal(entry) : entry.reason, [entry.room, entry.round == null ? null : 'Round ' + entry.round].filter(Boolean).join(' · ')
        ];
    });
    renderTable(el('audit'), ['UTC', 'Action', 'Actor', 'Target', 'Reason', 'Room / round'], rows);
}

function explainSignal(signal) {
    if (signal.rule === 'server-authority' && signal.reason === 'client_claimed_authoritative_state') {
        return 'The game received a client-supplied result. The server kept its own game state.';
    }
    return 'The server recorded a fair-play signal for this player.';
}

function caseDetails(record) {
    const details = document.createElement('dl');
    const fields = [
        ['Case', record.caseId], ['Scope', record.scope], ['Reason', record.reason], ['Status', record.status],
        ['Started (UTC)', record.startedUtc], ['Review due (UTC)', record.reviewUtc],
        ['Expires (UTC)', record.expiresUtc], ['Ended (UTC)', record.endedUtc],
        ['Appeal', record.appealStatus], ['Appeal statement', record.appealReason], ['Decision reason', record.decisionReason],
        ['Decision (UTC)', record.decidedUtc], ['Notification', record.notification]
    ];
    for (const [name, value] of fields) {
        if (!value) continue;
        const term = document.createElement('dt'), description = document.createElement('dd');
        term.textContent = name;
        description.textContent = value;
        details.append(term, description);
    }
    return details;
}

function showOwnCase(record) {
    const key = JSON.stringify(record);
    if (key === ownKey) return;
    ownKey = key;
    ownCaseId = record?.caseId || '';
    el('own-cases').hidden = !record;
    el('case-history').replaceChildren(...(record ? [caseDetails(record)] : []));
    if (record && identity?.role === 'player') setStatus(record.notification || 'Your moderation case is available below.');
    const canAppeal = record?.status === 'active' && record.appealStatus === 'none';
    el('appeal-form').hidden = !canAppeal;
    el('appeal-case').replaceChildren(...(canAppeal ? [new Option(record.caseId, record.caseId)] : []));
    if (!canAppeal) el('appeal-reason').value = '';
}

function showAssigned(cases) {
    const key = JSON.stringify(cases);
    if (key === assignedKey) return;
    assignedKey = key;
    const owner = identity.role === 'owner';
    el('review-panel').hidden = !cases.length && !identity.reviewOnly;
    el('review-form').hidden = owner || !cases.length;
    const select = el('review-case'), selected = select.value;
    const options = [], rows = [];
    for (const entry of cases) {
        const record = entry.case;
        const article = document.createElement('article');
        const heading = document.createElement('h3');
        heading.textContent = 'Appeal from ' + entry.target;
        article.append(heading, caseDetails(record));
        if (owner) {
            const choose = document.createElement('button');
            choose.type = 'button';
            choose.textContent = 'Select case for assignment';
            choose.addEventListener('click', () => {
                el('assign-case').value = record.caseId;
                el('assign-reviewer').focus();
            });
            article.append(choose);
        } else {
            options.push(new Option(record.caseId + ' · ' + entry.target, record.caseId));
        }
        rows.push(article);
    }
    if (rows.length) el('review-list').replaceChildren(...rows);
    else el('review-list').textContent = 'No pending appeals assigned.';
    select.replaceChildren(...options);
    if (options.some(option => option.value === selected)) select.value = selected;
    else el('review-form').reset();
    if (!cases.length) el('assign-case').value = '';
}

function showReports(reports) {
    const visible = identity?.role === 'owner' ? reports : reports.filter(report => report.canDecide === true);
    const key = JSON.stringify(visible);
    if (reportsKey === key) return;
    reportsKey = key;
    const container = el('reports');
    if (!visible.length) { container.textContent = 'No reports assigned for decision.'; return; }
    const list = document.createElement('ul');
    for (const report of visible) {
        const row = document.createElement('li');
        row.append(document.createTextNode('Round ' + report.round + ' · ' + report.reason + ' · ' + report.targetProfileId + ' · ' + report.createdAt));
        const choose = document.createElement('button');
        choose.type = 'button';
        choose.textContent = 'Select report ' + report.reportId;
        choose.addEventListener('click', () => {
            el('ban-room').value = report.room;
            el('ban-report').value = report.reportId;
            el('ban-target').value = report.targetProfileId;
            if (identity?.role === 'owner') {
                el('decision-room').value = report.room;
                el('decision-report').value = report.reportId;
            }
            el('ban-reason').focus();
        });
        row.append(document.createElement('br'), choose);
        for (const signal of report.signals) {
            const info = document.createElement('p');
            info.textContent = signal.utc + ' · ' + explainSignal(signal);
            row.append(info);
        }
        list.append(row);
    }
    container.replaceChildren(list);
}

async function updateSignals(view, stamp) {
    const holder = el('room-signals');
    try {
        const feed = await request('/api/admin/rooms/' + encodeURIComponent(view.room) + '/signals');
        if (stamp !== watchVersion) return;
        if (feed.room !== view.room || feed.round !== view.round || feed.roundId !== view.roundId) {
            signalsKey = '';
            holder.textContent = 'Waiting for the current round.';
            return;
        }
        const rows = feed.signals.map(signal => [signal.utc, signal.playerId, explainSignal(signal)]);
        const key = JSON.stringify(rows);
        if (key === signalsKey) return;
        signalsKey = key;
        if (rows.length) renderTable(holder, ['UTC', 'Player seat', 'Event'], rows);
        else holder.textContent = 'No fair-play signals this round.';
    } catch (error) {
        if (stamp !== watchVersion) return;
        signalsKey = '';
        holder.textContent = 'The current round’s signal feed is unavailable.';
        if (error.status === 401 || error.status === 403) throw error;
    }
}

function showRoom(view) {
    currentView = view;
    if (signalsRound !== view.roundId) {
        signalsRound = view.roundId;
        signalsKey = '';
        el('room-signals').replaceChildren();
    }
    el('watch-title').textContent = 'Watching ' + view.room;
    el('match-summary').textContent = view.world + ' · ' + view.phase + ' · Round ' + view.round +
        ' · Cyan ' + view.scores.cyan + ' – ' + view.scores.amber + ' Amber · ' +
        view.population + '/' + view.capacity + ' players · Observer uses 0 slots';
    drawMap(layout, view.players);
    const key = JSON.stringify(view.players.map(p => [p.id, p.name, p.team, p.profileId, p.isBot]));
    if (key === rosterKey) { showCamera(); return; }
    rosterKey = key;
    const selector = el('follow-player'), previous = selector.value;
    selector.replaceChildren(new Option('Room overview', ''), ...view.players.map(p => new Option(p.name + ' · ' + p.team, p.id)));
    if (view.players.some(p => p.id === previous)) selector.value = previous;
    else if (previous) setStatus('The followed player has left the room.');
    showCamera();
    const rows = view.players.map(player => {
        const row = document.createElement('li');
        row.dataset.playerId = player.id;
        row.dataset.team = player.team;
        row.append(document.createTextNode(player.name + ' · ' + player.team + (player.isBot ? ' · Bot' : '') + ' · Seat ' + player.id));
        if (player.profileId && !player.isBot) {
            const button = document.createElement('button');
            button.className = 'secondary';
            button.type = 'button';
            button.textContent = 'Select ' + player.name;
            button.setAttribute('aria-label', 'Select ' + player.name + ' for moderation');
            button.addEventListener('click', () => {
                el('ban-target').value = player.profileId;
                el('ban-room').value = view.room;
                el('ban-report').value = '';
                el('ban-reason').focus();
            });
            row.append(document.createElement('br'), document.createTextNode('Public ID ' + player.profileId + ' '), button);
        }
        return row;
    });
    el('roster').replaceChildren(...rows);
}

function openRoom(code) {
    if (el('console').hidden) return;
    const room = code.trim().toUpperCase();
    if (!room) { el('room').focus(); return; }
    closeRoom();
    selectedRoom = room;
    el('room').value = room;
    el('ban-room').value = room;
    el('ban-report').value = '';
    el('watch').hidden = false;
    el('watch-title').textContent = 'Opening ' + room + '…';
    el('watch-title').focus();
    pollRoom(watchVersion);
}

async function pollRoom(stamp) {
    if (stamp !== watchVersion) return;
    try {
        if (!document.hidden) {
            const view = await request('/api/admin/rooms/' + encodeURIComponent(selectedRoom));
            if (stamp !== watchVersion) return;
            showRoom(view);
            if (!layout) {
                const geometry = await request('/api/arena?world=' + encodeURIComponent(view.world));
                if (stamp !== watchVersion) return;
                layout = geometry;
                drawMap(layout, view.players);
                showCamera();
            }
            const [result] = await Promise.all([
                request('/api/admin/rooms/' + encodeURIComponent(selectedRoom) + '/reports'), updateSignals(view, stamp)
            ]);
            if (stamp !== watchVersion) return;
            showReports(result.reports);
        }
    } catch (error) {
        if (stamp !== watchVersion) return;
        closeRoom(true);
        if (error.status === 404) setStatus('This room has closed or could not be found.');
        else showFailure(error);
        return;
    }
    if (stamp === watchVersion) watchTimer = setTimeout(() => pollRoom(stamp), 700);
}

async function refreshAccess() {
    if (loadingAccess || document.hidden) return;
    loadingAccess = true;
    try {
        const me = await request('/api/admin/me');
        const moderator = applyAccess(me);
        const stamp = sessionVersion;
        const own = await request('/api/admin/cases/me');
        if (stamp !== sessionVersion) return;
        showOwnCase(own.case);
        if (!moderator) return;
        const roomAccess = me.role === 'owner' || !me.reviewOnly;
        const [live, audit, assigned] = await Promise.all([
            roomAccess ? request('/api/admin/rooms') : {rooms:[]},
            roomAccess ? request('/api/admin/audit') : {entries:[]}, request('/api/admin/cases/assigned')
        ]);
        if (stamp !== sessionVersion) return;
        el('rooms-panel').hidden = el('ban-panel').hidden = !roomAccess;
        el('audit-panel').hidden = !roomAccess && !audit.entries.length;
        if (selectedRoom && !live.rooms.some(r => r.room === selectedRoom)) {
            closeRoom();
            el('ban-form').reset();
            setStatus('This room is no longer available to watch.');
        }
        showRooms(live.rooms);
        showAudit(audit.entries);
        showAssigned(assigned.cases);
    } catch (error) {
        showFailure(error);
    } finally {
        loadingAccess = false;
    }
}

const verbs = {grant:'Grant admin', revoke:'Revoke admin', ban:'Ban player', unban:'Unban player'};

function setWriting(pending) {
    requestPending = pending;
    for (const form of ['ban-form', 'role-form', 'decision-assignment', 'appeal-form', 'assign-form', 'review-form']) {
        for (const button of el(form).querySelectorAll('button')) button.disabled = pending;
    }
}

function post(path, data) {
    return request('/api/admin/' + path, {
        method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(data)
    });
}

async function submitAction(event) {
    event.preventDefault();
    const operation = event.submitter?.value;
    if (!Object.hasOwn(verbs, operation) || requestPending || el('console').hidden) return;
    const roleAction = operation === 'grant' || operation === 'revoke';
    if (roleAction && identity?.role !== 'owner') return;
    const prefix = roleAction ? 'role' : 'ban';
    const target = el(prefix + '-target'), reason = el(prefix + '-reason');
    const data = {targetProfileId: target.value.trim(), reason: reason.value.trim()};
    const room = el(roleAction ? 'role-room' : 'ban-room').value.trim().toUpperCase();
    if (room) data.room = room;
    const reportId = el('ban-report').value.trim();
    if (operation === 'ban' && reportId) data.reportId = reportId;
    if (operation === 'ban' && el('ban-end').value) data.expiresUtc = new Date(el('ban-end').value).toISOString();
    if (operation === 'ban' && identity?.role !== 'owner' && !reportId) {
        setStatus('Select a report from your assigned room.');
        el('ban-report').focus();
        return;
    }
    if (!data.targetProfileId || !data.reason) {
        setStatus('Enter a public player ID and a reason.');
        (data.targetProfileId ? reason : target).focus();
        return;
    }
    const stamp = sessionVersion;
    setWriting(true);
    el('action-result').textContent = '';
    try {
        const result = await post(operation, data);
        if (stamp !== sessionVersion) return;
        const outcome = roleAction ? 'Role ' + result.role : (result.isBanned ? 'Banned' : 'Unbanned');
        el('action-result').textContent = verbs[operation] + ' · ' + data.targetProfileId + ' · ' + outcome +
            (result.caseId ? ' · Case ' + result.caseId : '') + (result.changed ? '' : ' · Already in this state');
        setStatus(el('action-result').textContent);
    } catch (error) {
        if (error.status === 401) applyAccess(null);
        else {
            const message = verbs[operation] + ' failed. ' + error.message;
            el('action-result').textContent = message;
            setStatus(message);
        }
    } finally {
        setWriting(false);
        await refreshAccess();
    }
}

el('ban-form').addEventListener('submit', submitAction);
el('role-form').addEventListener('submit', submitAction);
el('decision-assignment').addEventListener('submit', async event => {
    event.preventDefault();
    if (identity?.role !== 'owner' || requestPending) return;
    const data = {
        assigneeProfileId: el('decision-moderator').value.trim(), room: el('decision-room').value.trim().toUpperCase(),
        reportId: el('decision-report').value.trim(), reason: el('decision-reason').value.trim()
    };
    if (Object.values(data).some(value => !value)) { setStatus('Enter the room, report, moderator and assignment reason.'); return; }
    const stamp = sessionVersion;
    setWriting(true);
    try {
        const result = await post('assign-decision', data);
        if (stamp !== sessionVersion) return;
        const {assignee, room, reportId, target} = result.assignment;
        const message = 'Decision assigned · ' + room + ' · Report ' + reportId + ' · Moderator ' + assignee + ' · Target ' + target;
        el('action-result').textContent = message;
        setStatus(message);
    } catch (error) {
        if (error.status === 401) applyAccess(null);
        else setStatus('Report assignment failed. ' + error.message);
    } finally {
        setWriting(false);
        await refreshAccess();
    }
});
async function submitCase(event) {
    event.preventDefault();
    const form = event.currentTarget;
    if (!identity || requestPending) return;
    const operation = form.id.split('-')[0];
    const caseId = el(operation + '-case').value.trim();
    const reason = el(operation + '-reason').value.trim();
    if (!caseId || !reason) { setStatus('Select a case and enter a reason.'); return; }
    const data = {reason};
    if (operation === 'assign') data.reviewerProfileId = el('assign-reviewer').value.trim();
    if (operation === 'review') data.decision = el('review-decision').value;
    if (operation === 'appeal' && caseId !== ownCaseId) return;
    const stamp = sessionVersion;
    setWriting(true);
    try {
        const result = await post('cases/' + encodeURIComponent(caseId) + '/' + operation, data);
        if (stamp !== sessionVersion) return;
        if (operation === 'appeal') showOwnCase(result.case);
        if (operation === 'assign') el('assign-reviewer').value = '';
        el(operation + '-reason').value = '';
        const message = {appeal:'Appeal submitted', assign:'Reviewer assigned', review:'Decision saved'}[operation];
        setStatus(message + ' · Case ' + caseId);
        if (form.hidden || form.closest('[hidden]')) el('status').focus();
    } catch (error) {
        if (error.status === 401) applyAccess(null);
        else setStatus('The case action failed. ' + error.message);
    } finally {
        setWriting(false);
        await refreshAccess();
    }
}
for (const name of ['appeal', 'assign', 'review']) el(name + '-form').addEventListener('submit', submitCase);
el('watch-form').addEventListener('submit', event => {
    event.preventDefault();
    openRoom(el('room').value);
});
el('stop').addEventListener('click', () => closeRoom(true));
el('follow-player').addEventListener('change', showCamera);
el('refresh').addEventListener('click', refreshAccess);
document.addEventListener('visibilitychange', () => {
    if (!document.hidden) refreshAccess();
});
window.addEventListener('pagehide', () => { ++sessionVersion; closeRoom(); });
window.addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
setInterval(refreshAccess, 3500);
refreshAccess();
