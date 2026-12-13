import { drawAvatarPreview } from '../avatar-preview.js';
import { connectVoice } from './voice.js';

const el = id => document.getElementById(id);
const voice = connectVoice(el('voice-toggle'), el('talk'), el('voice-status'));
let me, viewed, reportTarget;
let verified = false;
let version = 0, refreshing = false, writing = false, signedOut = false, profileDirty = false;
let chatSignature = '', relationSignature = '';

function notice(text) { el('status').textContent = text; }

function setupReturnToGame() {
    const query = new URLSearchParams(location.search);
    const room = query.get('room'), playerId = query.get('playerId');
    if (!room || !playerId) return;
    el('back-lobby').hidden = true;
    const button = el('return-game');
    button.hidden = false;
    const channel = new BroadcastChannel('prism-yard:return:' + room + ':' + playerId);
    let waiting;
    button.addEventListener('click', () => {
        voice.stop();
        clearTimeout(waiting);
        button.disabled = true;
        channel.postMessage({type: 'return-to-game'});
        waiting = setTimeout(() => {
            button.disabled = false;
            notice('Switch to your original game tab to resume, or open the lobby.');
            el('back-lobby').hidden = false;
        }, 2500);
    });
    channel.addEventListener('message', event => {
        if (!button.disabled || event.data?.type !== 'game-ready') return;
        clearTimeout(waiting);
        button.disabled = false;
        window.close();
        notice('Your original game tab is ready. Switch to it to resume.');
    });
    window.addEventListener('pagehide', () => { clearTimeout(waiting); channel.close(); }, {once:true});
}
setupReturnToGame();

async function api(path, method = 'GET', data) {
    const file = data instanceof File;
    const response = await fetch('/api/social' + path, {
        method, credentials: 'same-origin', cache: 'no-store', signal: AbortSignal.timeout(12000),
        ...(data !== undefined && { headers: { 'Content-Type': file ? data.type : 'application/json' }, body: file ? data : JSON.stringify(data) })
    });
    if (response.status === 401) {
        signedOut = true;
        version++;
        me = viewed = reportTarget = null;
        voice.stop();
        el('report-dialog').close();
        el('hub').hidden = true;
        el('sign-in').hidden = false;
        throw new Error('Your session has changed.');
    }
    const body = await response.json().catch(() => null);
    if (!response.ok) {
        const message = response.status === 429 ? 'Wait a moment before sending another message.' :
            body?.error || 'The request could not be completed (' + response.status + ').';
        const error = new Error(message);
        error.status = response.status;
        throw error;
    }
    return body;
}

const compact = id => 'Player ' + id.slice(-8);
const profileUrl = id => '/social/?profile=' + encodeURIComponent(id) + '#players';
const selectedId = () => new URL(location.href).searchParams.get('profile');

function portrait(id, {avatar, avatarUrl}) {
    const holder = el(id);
    const key = JSON.stringify([avatar, avatarUrl]);
    if (holder.dataset.avatar === key) return;
    holder.replaceChildren();
    holder.dataset.avatar = key;
    holder.hidden = true;
    if (avatar === 'custom' && avatarUrl) {
        const url = new URL(avatarUrl, location.origin);
        if (url.origin !== location.origin) return;
        const picture = new Image();
        picture.alt = 'Uploaded profile picture';
        picture.referrerPolicy = 'no-referrer';
        picture.src = url.href;
        holder.append(picture);
        holder.hidden = false;
        return;
    }
    if (avatar !== 'fitter' && avatar !== 'signal') return;
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 120;
    canvas.setAttribute('role', 'img');
    canvas.setAttribute('aria-label', avatar === 'signal' ? 'Signal profile picture' : 'Fitter profile picture');
    drawAvatarPreview(canvas, avatar);
    holder.replaceChildren(canvas);
    holder.hidden = false;
}

function action(label, group, operation, target) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = label;
    button.className = 'secondary';
    button.addEventListener('click', () => write(async () => {
        const self = await api('/' + group + '/' + encodeURIComponent(target) + '/' + operation, 'POST');
        showSelf(self);
        if (operation === 'block' && viewed?.profileId === target) hideOther('Profile unavailable.');
        notice(label + ' · ' + compact(target) + ' · Done');
    }));
    return button;
}

function openReport(target) {
    reportTarget = target;
    el('report-form').reset();
    el('report-dialog').showModal();
    el('reason').focus();
}

function playerActions(target) {
    const actions = document.createElement('div');
    actions.className = 'actions';
    if (target === me.profileId) return actions;
    if (me.blocked.includes(target)) {
        actions.append(action('Unblock', 'controls', 'unblock', target));
        return actions;
    }
    const friend = (label, operation) => action(label, 'friends', operation, target);
    if (verified && me.incoming.includes(target)) {
        actions.append(friend('Accept', 'accept'), friend('Decline', 'decline'));
    } else if (verified && me.friends.includes(target)) {
        actions.append(friend('Remove friend', 'remove'));
    } else if (verified && me.outgoing.includes(target)) {
        actions.append(document.createTextNode('Request sent'));
    } else if (verified) {
        actions.append(friend('Send friend request', 'request'));
    }
    const muted = me.muted.includes(target);
    const report = document.createElement('button');
    report.type = 'button';
    report.className = 'secondary';
    report.textContent = 'Report';
    report.addEventListener('click', () => openReport(target));
    actions.append(action(muted ? 'Unmute' : 'Mute', 'controls', muted ? 'unmute' : 'mute', target),
        action('Block', 'controls', 'block', target), report);
    return actions;
}

function profileLink(id) {
    const link = document.createElement('a');
    link.href = profileUrl(id);
    link.textContent = compact(id);
    link.title = id;
    link.addEventListener('click', event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        navigate(id);
        el('players').scrollIntoView({ block: 'start' });
    });
    return link;
}

function list(id, entries, empty) {
    const rows = entries.map(target => {
        const row = document.createElement('li');
        row.append(profileLink(target), playerActions(target));
        return row;
    });
    if (!rows.length) {
        const row = document.createElement('li');
        row.className = 'empty';
        row.textContent = empty;
        rows.push(row);
    }
    el(id).replaceChildren(...rows);
}

function showSelf(self) {
    me = self;
    voice.setPolicy(verified, [...me.muted, ...me.blocked]);
    el('hub').hidden = false;
    el('sign-in').hidden = true;
    el('guest-access').hidden = verified;
    el('public-picture').disabled = !verified;
    el('public-description').disabled = !verified;
    el('message').disabled = !verified;
    el('chat-form').querySelector('button').disabled = !verified;
    el('own-name').textContent = compact(me.profileId);
    el('own-bio').textContent = me.description;
    el('profile-id').value = me.profileId;
    const published = me.avatarPublic || me.descriptionPublic;
    el('visibility').textContent = published ? 'Public' : 'Private';
    el('share-link').hidden = !published;
    el('share-link').href = profileUrl(me.profileId);
    portrait('own-portrait', me);
    el('remove-picture').disabled = me.avatar === 'none';
    el('custom-option').hidden = me.avatar !== 'custom';
    if (!profileDirty) {
        el('bio').value = me.description;
        el('avatar').value = me.avatar;
        el('public-description').checked = me.descriptionPublic === true;
        el('public-picture').checked = me.avatarPublic === true;
    }
    const relations = JSON.stringify([verified, me.profileId, me.incoming, me.outgoing, me.friends, me.muted, me.blocked]);
    if (relations !== relationSignature) {
        relationSignature = relations;
        list('requests', [...me.incoming, ...me.outgoing], 'No pending requests.');
        list('friend-list', me.friends, 'No friends yet.');
        list('blocked-list', me.blocked, 'No blocked players.');
        list('muted-list', me.muted, 'No muted players.');
        if (viewed) el('other-actions').replaceChildren(playerActions(viewed.profileId));
        chatSignature = '';
    }
}

function hideOther(message) {
    viewed = null;
    el('other').hidden = true;
    el('other-name').textContent = el('other-bio').textContent = '';
    portrait('other-portrait', {});
    el('other-actions').replaceChildren();
    el('lookup-status').textContent = message;
}

async function loadOther(id, stamp) {
    if (!id) return;
    try {
        const card = await api('/profiles/' + encodeURIComponent(id));
        if (stamp !== version || id !== selectedId()) return;
        if (JSON.stringify(card) === JSON.stringify(viewed)) return;
        viewed = card;
        el('query').value = id;
        el('other-name').textContent = compact(card.profileId);
        el('other-bio').textContent = card.description ?? '';
        el('other-bio').hidden = !card.description;
        portrait('other-portrait', card);
        el('other-actions').replaceChildren(playerActions(card.profileId));
        el('other').hidden = false;
        el('lookup-status').textContent = '';
    } catch (error) {
        if (stamp !== version || id !== selectedId()) return;
        hideOther(error.status === 404 ? 'Profile unavailable.' : 'Could not load this profile.');
        if (error.status !== 404) throw error;
    }
}

function navigate(id) {
    version++;
    const url = new URL(location.href);
    url.searchParams.set('profile', id);
    url.hash = 'players';
    history.pushState(null, '', url);
    hideOther('Opening profile…');
    el('query').value = id;
    loadOther(id, version).catch(error => notice(error.message));
}

function renderChat(messages) {
    const signature = JSON.stringify(messages);
    if (signature === chatSignature) return;
    chatSignature = signature;
    const log = el('messages');
    const follow = log.scrollHeight - log.scrollTop - log.clientHeight < 8;
    const rows = messages.map(message => {
        const row = document.createElement('li');
        row.append(profileLink(message.profileId), document.createTextNode('  ' + message.text));
        if (message.profileId !== me.profileId) {
            const controls = document.createElement('details');
            const summary = document.createElement('summary');
            summary.textContent = 'Player actions';
            controls.append(summary, playerActions(message.profileId));
            row.append(controls);
        }
        return row;
    });
    if (!rows.length) {
        const empty = document.createElement('li');
        empty.textContent = 'No recent messages.';
        rows.push(empty);
    }
    log.replaceChildren(...rows);
    if (follow) log.scrollTop = log.scrollHeight;
}

async function refresh() {
    if (refreshing || writing || signedOut || document.hidden) return;
    refreshing = true;
    const stamp = version;
    try {
        const identityResponse = await fetch('/api/identity/me', {cache: 'no-store', signal: AbortSignal.timeout(12000)});
        if (!identityResponse.ok) throw new Error('Could not check your session.');
        const identity = await identityResponse.json();
        if (!me && !identity.verified) {
            const session = await fetch('/api/profile', {method: 'POST', signal: AbortSignal.timeout(12000)});
            if (!session.ok) throw new Error('Could not open your guest profile.');
        }
        const self = await api('/me');
        if (stamp !== version) return;
        if (me && me.profileId !== self.profileId) {
            location.reload();
            return;
        }
        verified = identity.verified === true && identity.profileId === self.profileId;
        const first = !me;
        showSelf(self);
        if (first) notice('');
        const [chat] = await Promise.all([api('/chat'), loadOther(selectedId(), stamp)]);
        if (stamp === version) renderChat(chat.messages);
    } catch (error) {
        if (stamp === version || signedOut) notice(error.message);
    } finally {
        refreshing = false;
    }
}

async function write(operation) {
    if (writing || !me || signedOut) return;
    writing = true;
    version++;
    try {
        await operation();
    } catch (error) {
        notice(error.message);
    } finally {
        writing = false;
        await refresh();
    }
}

el('profile-form').addEventListener('input', () => { profileDirty = true; });
function profileEdit() {
    return {
        avatar: el('avatar').value,
        description: el('bio').value,
        avatarPublic: verified && el('public-picture').checked,
        descriptionPublic: verified && el('public-description').checked
    };
}
el('profile-form').addEventListener('submit', event => {
    event.preventDefault();
    const edit = profileEdit();
    write(async () => {
        const self = await api('/me', 'PUT', edit);
        profileDirty = JSON.stringify(profileEdit()) !== JSON.stringify(edit);
        showSelf(self);
        notice('Profile saved.');
    });
});
function pictureChanged(self) {
    el('avatar').value = self.avatar;
    if (self.avatar === 'none') el('public-picture').checked = false;
    el('own-portrait').removeAttribute('data-avatar');
    showSelf(self);
    el('picture-form').reset();
}
el('picture-form').addEventListener('submit', event => {
    event.preventDefault();
    const file = el('picture-file').files[0];
    if (!file || !['image/png', 'image/jpeg'].includes(file.type)) return notice('Choose a PNG or JPEG picture.');
    if (file.size > 2 * 1024 * 1024) return notice('Choose a picture of up to 2 MiB.');
    write(async () => {
        pictureChanged(await api('/me/avatar', 'PUT', file));
        notice('Profile picture uploaded.');
    });
});
el('remove-picture').addEventListener('click', () => write(async () => {
    pictureChanged(await api('/me/avatar', 'DELETE'));
    notice('Profile picture removed.');
}));
el('search-form').addEventListener('submit', event => {
    event.preventDefault();
    const id = el('query').value.trim();
    if (id) navigate(id);
});
el('chat-form').addEventListener('submit', event => {
    event.preventDefault();
    const text = el('message').value.trim();
    if (text && verified) write(async () => {
        await api('/chat', 'POST', { text });
        if (el('message').value.trim() === text) el('message').value = '';
        notice('Message sent.');
    });
});
el('cancel-report').addEventListener('click', () => el('report-dialog').close());
el('report-form').addEventListener('submit', event => {
    event.preventDefault();
    const target = reportTarget;
    write(async () => {
        const receipt = await api('/reports/' + encodeURIComponent(target), 'POST', { reason: el('reason').value });
        el('report-dialog').close();
        notice('Report received · ' + receipt.reportId);
    });
});
window.addEventListener('popstate', () => { version++; hideOther(''); refresh(); });
document.addEventListener('visibilitychange', () => { if (!document.hidden) refresh(); });
window.addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
setInterval(refresh, 2500);
refresh();
