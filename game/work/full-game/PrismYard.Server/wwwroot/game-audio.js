import {usesGleamFeedback} from './catalog-use-feedback.js';
import { createExpansionBuffers } from './assets/audio/expansion/cues.js';
import { isAcceptedLongUse } from './long-emitter-feedback.js';
import { SectorAudio } from './sector-audio.js';

const settingsKey = 'prism-yard.game-audio.v1';
const cueIndex = new URL('./assets/audio/kiln-arcade/cues.json', import.meta.url);
const longCueIndex = new URL('./assets/audio/long-emitter/cues.json', import.meta.url);
function expansionCue(key) {
    if (usesGleamFeedback(key)) return 'gleam-knife';
    return key === 'tint-orb' || key === 'aegis-orb' ? key : null;
}

function impactEmitter(impact) {
    return {id: impact.sourceId, spawnSequence: impact.sourceSpawnSequence, deviceKey: impact.deviceKey,
        activeSlot: impact.slot, activeSkinId: impact.skinId,
        pulseSequence: impact.pulseSequence, effectId: impact.id, impactSequence: impact.sequence,
        targetId: impact.targetId, targetSpawnSequence: impact.targetSpawnSequence, outcome: impact.outcome,
        x: impact.x, y: impact.y, z: impact.z};
}

function readSettings() {
    try { return JSON.parse(globalThis.localStorage.getItem(settingsKey)) ?? {}; }
    catch { return {}; }
}

async function loadCues(context, indexUrl, names) {
    const index = await fetch(indexUrl);
    if (!index.ok) throw new Error('Unable to load the game audio cue index');
    const { cues } = await index.json();
    const buffers = await Promise.all(names.map(async name => {
        const response = await fetch(new URL(cues[name].file, indexUrl));
        if (!response.ok) throw new Error('Unable to load the game audio cue ' + name);
        return [name, await context.decodeAudioData(await response.arrayBuffer())];
    }));
    return Object.fromEntries(buffers);
}

export class GameAudio {
    constructor() {
        this.readMix();
        this.players = new Map();
        this.voices = new Set();
        this.seenTeamPings = new Set();
        this.context = null;
        this.environment = new SectorAudio(this);
        // Keep receiving match events in the background, but never replay
        // an old shot or restore gain from a storage event until visible.
        globalThis.document?.addEventListener('visibilitychange', () => this.applyGain());
    }

    async activate(event) {
        if (this.context?.state === 'running' && this.cues && this.longEmitterCues) return true;
        const gesture = event?.isTrusted && ['click', 'keydown', 'pointerdown', 'pointerup', 'touchend'].includes(event.type);
        if (!gesture && !globalThis.navigator?.userActivation?.isActive) return false;
        try {
            if (!this.context) {
                const Audio = globalThis.AudioContext ?? globalThis.webkitAudioContext;
                if (!Audio) return false;
                this.context = new Audio();
                this.master = this.context.createGain();
                this.applyGain();
                this.master.connect(this.context.destination);
                this.mix = this.context.createDynamicsCompressor();
                this.mix.threshold.value = -10;
                this.mix.ratio.value = 8;
                this.mix.connect(this.master);
            }
            // Resume in the activation handler, before waiting for the artwork fetches.
            const resumed = this.context.resume();
            this.expansionCues ??= createExpansionBuffers(this.context);
            this.loading ??= loadCues(this.context, cueIndex, ['swap', 'pulse', 'contact']).then(cues => this.cues = cues).catch(error => {
                this.loading = null;
                throw error;
            });
            this.longLoading ??= loadCues(this.context, longCueIndex, ['long-hit', 'long-empty', 'long-reload-complete'])
                .then(cues => this.longEmitterCues = cues).catch(error => { this.longLoading = null; throw error; });
            await Promise.all([resumed, this.loading, this.longLoading]);
            return this.context.state === 'running';
        } catch {
            return false;
        }
    }

    readMix() {
        const prefs = readSettings();
        this.volume = Number.isFinite(prefs.volume) ? Math.max(0, Math.min(1, prefs.volume)) : 0.65;
        this.muted = prefs.muted === true;
    }

    restoreSettings(key) {
        this.environment.restoreSettings(key);
        if (key !== null && key !== settingsKey) return false;
        this.readMix();
        this.applyGain();
        return true;
    }

    setVolume(value) {
        if (!Number.isFinite(value)) return;
        this.volume = Math.max(0, Math.min(1, value));
        this.saveSettings();
    }

    setMuted(muted) {
        this.muted = Boolean(muted);
        this.saveSettings();
    }

    applyGain() {
        const silent = this.muted || this.volume === 0 || globalThis.document?.hidden;
        if (this.master) this.master.gain.value = silent ? 0 : this.volume;
        if (silent) {
            this.environment.stop();
            this.stopVoices();
        }
    }

    saveSettings() {
        this.applyGain();
        try { globalThis.localStorage.setItem(settingsKey, JSON.stringify({ muted: this.muted, volume: this.volume })); }
        catch { /* The current page still uses the selected mix when storage is unavailable. */ }
    }

    play(cue, emitter, listener, rate = 1) {
        const buffer = this.cues?.[cue] ?? this.expansionCues?.[cue] ?? this.longEmitterCues?.[cue];
        if (this.silentSnapshot || !buffer || this.context?.state !== 'running' || this.muted || this.volume <= 0 || globalThis.document?.hidden) return;
        const dx = emitter.x - listener.x, dz = emitter.z - listener.z;
        const distance = Math.hypot(dx, (emitter.y ?? 0) - (listener.y ?? 0), dz);
        const source = this.context.createBufferSource();
        const gain = this.context.createGain();
        const stereo = this.context.createStereoPanner();
        source.buffer = buffer;
        source.playbackRate.value = rate;
        gain.gain.value = 0.68 / (1 + (distance / 6) ** 2);
        const right = dx * Math.cos(listener.yaw) - dz * Math.sin(listener.yaw);
        stereo.pan.value = distance > 0 ? Math.max(-1, Math.min(1, right / distance)) : 0;
        source.connect(gain);
        gain.connect(stereo);
        stereo.connect(this.mix);
        this.voices.add(source);
        source.onended = () => {
            source.disconnect();
            gain.disconnect();
            stereo.disconnect();
            this.voices.delete(source);
        };
        const contextTime = this.context.currentTime;
        this.environment.duck(buffer.duration/rate);
        source.start(contextTime);
        const epochMs = performance.timeOrigin + performance.now();
        globalThis.dispatchEvent?.(new CustomEvent('prism:audio-cue', { detail: {
            cue, actorId: emitter.id, listenerId: listener.id, spawnSequence: emitter.spawnSequence,
            pulseSequence: emitter.pulseSequence, effectId: emitter.effectId, pingId: emitter.pingId,
            slot: emitter.activeSlot, skinId: emitter.activeSkinId, deviceKey: emitter.deviceKey, impactSequence: emitter.impactSequence, outcome: emitter.outcome,
            targetId: emitter.targetId, targetSpawnSequence: emitter.targetSpawnSequence,
            x: emitter.x, y: emitter.y ?? 0, z: emitter.z, surface: emitter.surface ?? null,
            epochMs, utc: new Date(epochMs).toISOString(), contextTime, pan: stereo.pan.value,
            gain: gain.gain.value, volume: this.volume
        } }));
    }

    playAcceptedPulses(state, player, previousSequence, listener, impacts = []) {
        const releases = new Map();
        const isNewUse = sequence => sequence > previousSequence && sequence <= player.pulseSequence;
        // Several hits or phases can belong to a single use. Keep the first event for its release.
        for (const impact of impacts) {
            if (impact.sourceId !== player.id || impact.sourceSpawnSequence !== player.spawnSequence ||
                !isNewUse(impact.pulseSequence) || releases.has(impact.pulseSequence)) continue;
            releases.set(impact.pulseSequence, { ...impactEmitter(impact), x: player.x, y: player.y, z: player.z });
        }
        for (const effect of state.deviceEffects ?? []) {
            if (effect.sourceId !== player.id || !expansionCue(effect.weaponId) ||
                !isNewUse(effect.pulseSequence) || releases.has(effect.pulseSequence)) continue;
            releases.set(effect.pulseSequence, { ...player, deviceKey: effect.deviceKey ?? effect.weaponId,
                activeSlot: effect.slot ?? player.activeSlot, activeSkinId: effect.skinId ?? player.activeSkinId, x: effect.fromX ?? player.x,
                y: effect.fromY ?? player.y, z: effect.fromZ ?? player.z, effectId: effect.effectId,
                pulseSequence: effect.pulseSequence });
        }
        // Misses can advance the server counter without producing an impact record.
        if (!releases.has(player.pulseSequence) && !isAcceptedLongUse(player)) {
            releases.set(player.pulseSequence, player);
        }
        for (const [, source] of [...releases].sort(([a], [b]) => a - b)) {
            this.play(expansionCue(source.deviceKey) ?? 'pulse', source, listener);
        }
    }

    updateTeamPings(state, listener) {
        for (const ping of state.teamPings ?? []) {
            if (!ping.id || this.seenTeamPings.has(ping.id) || !(ping.remainingMs > 0)) continue;
            const sender = state.players.find(p => p.id === ping.sourceId);
            if (!sender || !listener.team || sender.team !== listener.team ||
                !Number.isFinite(ping.x) || !Number.isFinite(ping.z)) continue;
            this.seenTeamPings.add(ping.id);
            this.play('team-beacon', { ...sender, x: ping.x, z: ping.z, pingId: ping.id }, listener);
        }
    }

    update(state, selfId, acceptedDeviceImpacts = [], silent = false) {
        const listener = state?.players?.find(p => p.id === selfId);
        const finalSnapshot = state?.phase === 'finished' && this.players.size > 0;
        if ((!finalSnapshot && state?.phase !== 'playing') || !listener) {
            if (this.players.size) this.reset();
            return;
        }
        if (this.selfId !== selfId || this.round !== state.series?.round) this.reset();
        // Both this update and the following firearm pass advance their counters.
        // Only voice playback is skipped for an old snapshot.
        this.silentSnapshot = silent;
        this.selfId = selfId;
        this.round = state.series?.round;
        if (state.phase === 'playing') this.updateTeamPings(state, listener);
        const score = (state.scores?.cyan ?? 0) + (state.scores?.amber ?? 0);
        const scored = score > this.score;
        this.score = score;
        const contactTargets = new Set();
        for (const p of state.players) {
            const previous = this.players.get(p.id);
            if (previous && previous.spawnSequence === p.spawnSequence && p.pulseSequence > previous.pulseSequence &&
                isAcceptedLongUse(p) && p.lastLongUse.outcome === 'hit') {
                const use = p.lastLongUse;
                contactTargets.add(use.targetId);
                // LongEmitterFeedback voices this shot and its hit. Preserve earlier
                // shots in the same packet and secondary impacts on other targets.
                if (acceptedDeviceImpacts.length) {
                    acceptedDeviceImpacts = acceptedDeviceImpacts.filter(hit =>
                        hit.sourceId !== p.id || hit.sourceSpawnSequence !== p.spawnSequence ||
                        hit.pulseSequence !== use.pulseSequence || hit.targetId !== use.targetId ||
                        hit.slot !== use.slot || hit.deviceKey !== use.weaponId ||
                        hit.skinId !== use.skinId || hit.outcome !== use.outcome);
                }
            }
        }
        for (const impact of acceptedDeviceImpacts) {
            if (impact.outcome !== 'mark') contactTargets.add(impact.targetId);
        }
        const next = new Map();
        for (const p of state.players) {
            if (!Number.isFinite(p.x) || !Number.isFinite(p.z)) continue;
            const old = this.players.get(p.id);
            const track = { id: p.id, x: p.x, y: p.y, z: p.z, yaw: p.yaw, spawnSequence: p.spawnSequence,
                activeSlot: p.activeSlot,
                pulseSequence: p.pulseSequence, armor: p.armor, hp: p.hp };
            if (old && old.spawnSequence === p.spawnSequence && old.pulseSequence > track.pulseSequence) {
                track.pulseSequence = old.pulseSequence;
            }
            next.set(p.id, track);
            if (!old) continue;
            if (old.spawnSequence !== p.spawnSequence) {
                if (scored && !contactTargets.has(p.id)) this.play('contact', old, listener);
                continue;
            }
            if (p.activeSlot !== old.activeSlot) this.play('swap', p, listener);
            if (p.pulseSequence > old.pulseSequence) {
                this.playAcceptedPulses(state, p, old.pulseSequence, listener, acceptedDeviceImpacts);
            }
            if ((p.hp < old.hp || p.armor < old.armor) && !contactTargets.has(p.id)) this.play('contact', p, listener);
        }
        // F01 passes only new, validated events. Delayed and secondary impacts keep their own IDs.
        for (const impact of acceptedDeviceImpacts) {
            if (impact.outcome !== 'mark') this.play('contact', impactEmitter(impact), listener);
        }
        this.players = next;
        if (finalSnapshot) this.players.clear();
    }

    stopVoices() {
        for (const source of this.voices) source.stop();
        this.voices.clear();
    }

    reset() {
        this.stopVoices();
        this.players.clear();
        this.silentSnapshot = false;
        this.seenTeamPings.clear();
        this.selfId = null;
        this.round = null;
        this.score = 0;
    }
}
