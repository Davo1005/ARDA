// Only signaling goes to the room server. Audio travels on live WebRTC tracks.
export function connectVoice(toggle, talk, status) {
    const query = new URLSearchParams(location.search);
    const room = query.get('room'), playerId = query.get('playerId');
    const base = room && playerId
        ? '/api/social/rooms/' + encodeURIComponent(room) + '/voice/' + encodeURIComponent(playerId) : null;
    const peers = new Map();
    let denied = new Set(), mode = 'off', generation = 0, stream, timer, cursor = 0;
    let permissionChanges = Promise.resolve();

    async function request(suffix, method, data) {
        const response = await fetch(base + suffix, {
            method, cache: 'no-store', credentials: 'same-origin', signal: AbortSignal.timeout(5000),
            ...(data && { headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
        });
        if (!response.ok) {
            if ([401, 403].includes(response.status)) throw new Error('Team voice requires an active, signed-in room seat.');
            throw new Error('Team voice is unavailable (' + response.status + ').');
        }
        return response.json();
    }

    function register(enabled) {
        permissionChanges = permissionChanges.catch(() => {}).then(() => request('', 'PUT', { enabled }));
        return permissionChanges;
    }

    function release() {
        for (const track of stream?.getAudioTracks() || []) track.enabled = false;
        talk.setAttribute('aria-pressed', 'false');
        if (mode === 'on') describe();
    }

    function describe() {
        const connected = [...peers.values()].filter(peer => peer.pc.connectionState === 'connected').length;
        talk.disabled = connected === 0;
        const speaking = stream?.getAudioTracks()[0]?.enabled === true;
        status.textContent = connected === 0 ? 'Voice on · Waiting for a teammate to enable voice.' :
            (speaking ? 'Talking' : 'Ready') + ' · ' + connected + (connected === 1 ? ' teammate' : ' teammates');
    }

    function disconnect(id) {
        const peer = peers.get(id);
        if (!peer) return;
        release();
        peers.delete(id);
        peer.pc.close();
        peer.audio.pause();
        peer.audio.srcObject = null;
        peer.audio.remove();
        if (mode === 'on') describe();
    }

    function stop(message = 'Voice is off.') {
        const active = mode !== 'off';
        mode = 'off';
        generation++;
        clearTimeout(timer);
        release();
        for (const id of peers.keys()) disconnect(id);
        for (const track of stream?.getTracks() || []) track.stop();
        stream = null;
        cursor = 0;
        talk.disabled = true;
        toggle.textContent = 'Enable team voice';
        toggle.setAttribute('aria-pressed', 'false');
        status.textContent = message;
        if (active && base) register(false).catch(() => {});
    }

    function signal(id, kind, payload) {
        return request('/signals', 'POST', { targetPlayerId: id, kind, payload });
    }

    function addPeer(member, stamp) {
        const id = member.playerId;
        const pc = new RTCPeerConnection({ iceServers: [] });
        const audio = document.createElement('audio');
        audio.autoplay = true;
        audio.hidden = true;
        document.body.append(audio);
        const peer = { pc, audio, profile: member.profileId, ice: [], offered: false };
        peers.set(id, peer);
        for (const track of stream.getAudioTracks()) pc.addTrack(track, stream);
        pc.ontrack = event => {
            if (generation !== stamp || peers.get(id) !== peer) return;
            audio.srcObject = new MediaStream([event.track]);
            audio.play().catch(() => { if (peers.get(id) === peer) status.textContent = 'Allow audio playback to hear your team.'; });
        };
        pc.onicecandidate = event => {
            if (!event.candidate || generation !== stamp || peers.get(id) !== peer) return;
            signal(id, 'ice', event.candidate.toJSON()).catch(() => {
                if (peers.get(id) === peer) disconnect(id);
            });
        };
        pc.onconnectionstatechange = () => {
            if (peers.get(id) !== peer) return;
            if (['failed', 'disconnected', 'closed'].includes(pc.connectionState)) disconnect(id);
            else describe();
        };
        return peer;
    }

    async function handleSignal(peer, packet) {
        const { pc } = peer;
        if (packet.kind === 'ice') {
            if (pc.remoteDescription) await pc.addIceCandidate(packet.payload);
            else peer.ice.push(packet.payload);
            return;
        }
        if (packet.kind !== 'offer' && packet.kind !== 'answer') return;
        await pc.setRemoteDescription(packet.payload);
        for (const ice of peer.ice.splice(0)) await pc.addIceCandidate(ice);
        if (packet.kind === 'offer') {
            await pc.setLocalDescription(await pc.createAnswer());
            await signal(packet.fromPlayerId, 'answer', pc.localDescription.toJSON());
        }
    }

    async function poll(stamp) {
        try {
            const state = await request('?after=' + cursor, 'GET');
            if (generation !== stamp) return;
            if (!state.enabled) return stop('Your room voice session ended.');
            const allowed = state.peers.filter(member => !denied.has(member.profileId));
            const ids = new Set(allowed.map(member => member.playerId));
            for (const id of peers.keys()) if (!ids.has(id)) disconnect(id);
            for (const member of allowed) {
                if (generation !== stamp) return;
                const id = member.playerId;
                const peer = peers.get(id) || addPeer(member, stamp);
                // Only one endpoint originates each offer. Both may receive ICE before SDP.
                if (playerId < id && !peer.offered) {
                    peer.offered = true;
                    await peer.pc.setLocalDescription(await peer.pc.createOffer());
                    if (generation !== stamp) return;
                    if (peers.get(id) !== peer) continue;
                    await signal(id, 'offer', peer.pc.localDescription.toJSON());
                }
            }
            for (const packet of state.signals) {
                if (generation !== stamp) return;
                const peer = peers.get(packet.fromPlayerId);
                if (peer) await handleSignal(peer, packet);
            }
            cursor = state.cursor;
            if (generation === stamp) {
                describe();
                timer = setTimeout(() => poll(stamp), 450);
            }
        } catch (error) {
            if (generation === stamp) stop(error.message);
        }
    }

    async function enable() {
        const stamp = ++generation;
        mode = 'starting';
        toggle.textContent = 'Cancel team voice';
        status.textContent = 'Connecting team voice…';
        try {
            await register(true);
            if (generation !== stamp) return;
            const media = await navigator.mediaDevices.getUserMedia({ audio: true, video: false });
            for (const track of media.getAudioTracks()) track.enabled = false;
            if (generation !== stamp) { media.getTracks().forEach(track => track.stop()); return; }
            stream = media;
            for (const track of stream.getAudioTracks()) track.onended = () => stop('Your microphone disconnected.');
            mode = 'on';
            toggle.textContent = 'Disable team voice';
            toggle.setAttribute('aria-pressed', 'true');
            await poll(stamp);
        } catch (error) {
            if (generation === stamp) stop(error.name === 'NotAllowedError' ? 'Microphone access was declined. Voice is off.' : error.message);
        }
    }

    function hold() {
        if (mode !== 'on' || talk.disabled || document.hidden) return;
        stream.getAudioTracks().forEach(track => { track.enabled = true; });
        talk.setAttribute('aria-pressed', 'true');
        describe();
    }
    toggle.disabled = true;
    if (!base) status.textContent = 'Open the player hub from an active room to use team voice.';
    toggle.addEventListener('click', () => mode === 'off' ? enable() : stop());
    talk.setAttribute('aria-pressed', 'false');
    talk.addEventListener('pointerdown', event => {
        if (event.button !== 0 || !event.isPrimary) return;
        talk.setPointerCapture(event.pointerId);
        hold();
    });
    for (const name of ['pointerup', 'pointercancel', 'lostpointercapture', 'blur']) talk.addEventListener(name, release);
    talk.addEventListener('keydown', event => {
        if (!['Space', 'Enter'].includes(event.code)) return;
        event.preventDefault();
        if (!event.repeat) hold();
    });
    talk.addEventListener('keyup', event => {
        if (['Space', 'Enter'].includes(event.code)) { event.preventDefault(); release(); }
    });
    window.addEventListener('blur', release);
    window.addEventListener('pagehide', () => stop());
    document.addEventListener('visibilitychange', () => { if (document.hidden && mode !== 'off') stop(); });
    return {
        stop,
        setPolicy(verified, ids) {
            toggle.disabled = !base || !verified;
            if (!verified && mode !== 'off') stop();
            if (!verified) status.textContent = 'Verify your account and sign in to use team voice.';
            else if (!base) status.textContent = 'Open the player hub from an active room to use team voice.';
            denied = new Set(ids);
            for (const [id, peer] of peers) if (denied.has(peer.profile)) disconnect(id);
        }
    };
}
