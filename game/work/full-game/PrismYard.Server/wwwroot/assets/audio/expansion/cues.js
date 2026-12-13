// Original synthesized Prism Yard cues for EXP-AUDIO-F05. Times are seconds, pitches are Hz.
export const sampleRate = 24000;
const turn = Math.PI * 2;

function note(start, duration, from, to, level, harmonic = 0) {
    return { start, duration, from, to, level, harmonic };
}

const scores = {
    'gleam-knife': {
        title: 'Gleam ribbon', duration: 0.16,
        notes: [note(0, 0.14, 530, 1080, 0.30, 0.17), note(0.06, 0.10, 830, 1410, 0.10)]
    },
    'tint-orb': {
        title: 'Three drops of color', duration: 0.30,
        notes: [note(0, 0.14, 420, 345, 0.32, 0.24), note(0.08, 0.14, 565, 468, 0.27, 0.18),
            note(0.16, 0.14, 710, 592, 0.23, 0.12)]
    },
    'aegis-orb': {
        title: 'Shelter chord', duration: 0.36,
        notes: [note(0, 0.36, 247, 262, 0.25, 0.22), note(0.04, 0.32, 362, 392, 0.16, 0.20),
            note(0.10, 0.24, 508, 524, 0.10)]
    },
    'team-beacon': {
        title: 'Map reply', duration: 0.23,
        notes: [note(0, 0.075, 880, 880, 0.25, 0.08), note(0.10, 0.13, 659, 659, 0.29, 0.08)]
    }
};

export const expansionCueIds = Object.freeze(Object.keys(scores));

export function renderExpansionCue(id) {
    const score = scores[id];
    const mix = new Float64Array(Math.round(score.duration * sampleRate));
    for (const tone of score.notes) {
        const start = Math.round(tone.start * sampleRate);
        const length = Math.round(tone.duration * sampleRate);
        const slope = (tone.to - tone.from) / tone.duration;
        for (let i = 0; i < length; i++) {
            const t = i / sampleRate;
            const progress = i / (length - 1);
            const phase = turn * t * (tone.from + 0.5 * slope * t);
            const envelope = Math.sin(Math.PI * progress) ** 2 * Math.exp(-1.4 * progress);
            const wave = Math.sin(phase) + tone.harmonic * Math.sin(2 * phase);
            mix[start + i] += tone.level * envelope * wave;
        }
    }
    const pcm = Int16Array.from(mix, sample => Math.round(sample * 32767));
    return { title: score.title, pcm };
}

export function createExpansionBuffers(context) {
    return Object.fromEntries(expansionCueIds.map(id => {
        const { pcm } = renderExpansionCue(id);
        const buffer = context.createBuffer(1, pcm.length, sampleRate);
        const channel = buffer.getChannelData(0);
        for (let i = 0; i < pcm.length; i++) channel[i] = pcm[i] / 32768;
        return [id, buffer];
    }));
}
