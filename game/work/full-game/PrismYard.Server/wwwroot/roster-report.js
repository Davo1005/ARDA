const reportsByContainer = new WeakMap();

function createRosterReport(container, identity) {
    const doc = container.ownerDocument;
    const panel = doc.createElement('details');
    panel.innerHTML = `
        <summary>Report player</summary>
        <ul aria-label="Players to report"></ul>
        <form hidden>
            <fieldset>
                <legend></legend>
                <label>Reason
                    <select name="reason" required>
                        <option value="">Choose a reason</option>
                        <option value="harassment">Harassment</option>
                        <option value="spam">Spam</option>
                        <option value="voice">Voice abuse</option>
                        <option value="other">Other</option>
                    </select>
                </label>
                <p>
                    <button type="submit" class="dark-button">Send report</button>
                    <button type="button" class="dark-button">Cancel</button>
                </p>
            </fieldset>
        </form>
        <p role="status" tabindex="-1" hidden></p>`;
    container.replaceChildren(panel);

    const list = panel.querySelector('ul');
    const form = panel.querySelector('form');
    const reason = form.elements.namedItem('reason');
    const [send, cancel] = form.querySelectorAll('button');
    const notice = panel.querySelector('[role="status"]');
    const rows = new Map();
    const emptyMessage = 'No other players in this room.';
    let selected = null, pending = false, round, roundId, previousPlayers = [];

    function message(text) {
        if (notice.textContent !== text) notice.textContent = text;
        notice.hidden = !text;
    }

    function unavailable() {
        if (selected.invalid) return selected.invalid;
        if (!rows.has(selected.id)) return selected.name + ' has left the roster. Choose another player.';
        if (typeof selected.roundId !== 'string' || !selected.roundId.trim())
            return 'The round is not confirmed yet. Reopen the report when the round is ready.';
        if (selected.round !== round || selected.roundId !== roundId)
            return 'The round changed. Select the player in the current roster.';
        return '';
    }

    function selectPlayer(id) {
        const row = rows.get(id);
        selected = { id, name: row.name, label: row.label, round, roundId };
        form.querySelector('legend').textContent = 'Report ' + row.label + ' · Room ' + identity.room + ' · Round ' + round;
        form.reset();
        const problem = unavailable();
        reason.disabled = send.disabled = Boolean(problem);
        cancel.disabled = false;
        message(problem);
        list.hidden = true;
        form.hidden = false;
        (problem ? cancel : reason).focus();
    }

    cancel.addEventListener('click', () => {
        const opener = rows.get(selected.id)?.button ?? panel.querySelector('summary');
        selected = null;
        message(rows.size ? '' : emptyMessage);
        form.hidden = true;
        list.hidden = false;
        opener.focus();
    });

    form.addEventListener('submit', async event => {
        event.preventDefault();
        if (!selected || pending || unavailable() || !form.reportValidity()) return;
        const target = selected;
        pending = true;
        reason.disabled = send.disabled = cancel.disabled = true;
        message('Sending report…');
        try {
            const url = '/api/social/rooms/' + encodeURIComponent(identity.room) + '/reports/' + encodeURIComponent(target.id);
            const response = await fetch(url, {
                method: 'POST', credentials: 'same-origin', cache: 'no-store', signal: AbortSignal.timeout(12000),
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ reason: reason.value, round: target.round, roundId: target.roundId })
            });
            const receipt = await response.json().catch(() => null);
            if (!response.ok) {
                if (response.status === 404 || response.status === 409) {
                    target.invalid = response.status === 404 ? 'The server could not find both players in this room.'
                        : 'The round changed. Select the player in the current roster.';
                    throw new Error(target.invalid);
                }
                if (response.status === 401) throw new Error('Sign in again to report this player.');
                throw new Error(receipt?.error || 'The server could not accept the report.');
            }
            if (!receipt?.reportId || receipt.room !== identity.room || receipt.round !== target.round)
                throw new Error('The server did not confirm a receipt for this room and round.');
            if (!container.contains(panel)) return;
            selected = null;
            form.hidden = true;
            list.hidden = false;
            message('Private report receipt · ' + target.label + ' · Room ' + receipt.room +
                ' · Round ' + receipt.round + ' · ' + receipt.reportId);
            const dialog = container.closest('dialog');
            if (panel.open && (!dialog || dialog.open)) notice.focus();
        } catch (error) {
            if (container.contains(panel)) message(error instanceof TypeError || error.name === 'TimeoutError'
                ? 'Connection interrupted. The report receipt could not be confirmed.' : error.message);
        } finally {
            pending = false;
            if (selected && container.contains(panel)) {
                const problem = unavailable();
                reason.disabled = send.disabled = Boolean(problem);
                cancel.disabled = false;
                if (problem) message(problem);
            }
        }
    });

    function update(state) {
        const currentRound = state.series?.round ?? 1;
        if (round === currentRound && roundId === state.roundId && previousPlayers.length === state.players.length &&
            state.players.every((p, i) => p.id === previousPlayers[i].id && p.name === previousPlayers[i].name &&
                p.team === previousPlayers[i].team && p.isBot === previousPlayers[i].isBot)) return;
        round = currentRound;
        roundId = state.roundId;
        previousPlayers = state.players;
        const ids = new Set();
        const others = state.players.filter(p => p.id && p.id !== identity.id && !p.isBot);
        for (const player of others) {
            ids.add(player.id);
            let row = rows.get(player.id);
            if (!row) {
                const item = doc.createElement('li');
                const button = doc.createElement('button');
                button.type = 'button';
                button.className = 'dark-button';
                const id = player.id;
                button.addEventListener('click', () => selectPlayer(id));
                item.append(button);
                list.append(item);
                row = { item, button };
                rows.set(id, row);
            }
            const team = player.team === 'cyan' ? 'Cyan' : 'Amber';
            const duplicate = others.some(p => p.id !== player.id && p.team === player.team && p.name === player.name);
            const label = player.name + ' (' + team + (duplicate ? ', ' + player.id : '') + ')';
            if (row.label !== label) {
                row.name = player.name;
                row.label = label;
                row.button.textContent = label;
                row.button.setAttribute('aria-label', 'Report player · ' + label);
            }
        }
        for (const [id, row] of rows) if (!ids.has(id)) {
            row.item.remove();
            rows.delete(id);
        }
        if (rows.size && notice.textContent === emptyMessage) message('');
        if (selected) {
            const problem = unavailable();
            if (problem) selected.invalid = problem;
            if (!pending) {
                reason.disabled = send.disabled = Boolean(problem);
                if (problem) message(problem);
            }
        }
        container.hidden = !rows.size && !selected && notice.hidden;
    }
    return { room: identity.room, playerId: identity.id, update };
}

export function updateRosterReport(container, state, identity) {
    if (!container) return;
    let report = reportsByContainer.get(container);
    if (!identity?.id || !identity.room || !state?.players) {
        if (report) container.replaceChildren();
        reportsByContainer.delete(container);
        container.hidden = true;
        return;
    }
    if (!report || report.room !== identity.room || report.playerId !== identity.id) {
        report = createRosterReport(container, identity);
        reportsByContainer.set(container, report);
    }
    report.update(state);
}
