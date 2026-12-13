let profileRequest;

async function openProfile() {
    const response = await fetch('/api/profile', {
        method: 'POST',
        credentials: 'same-origin',
        cache: 'no-store',
        signal: AbortSignal.timeout(20000)
    });
    if (!response.ok) throw new Error('Your player profile could not be opened (HTTP ' + response.status + ').');
    const profile = await response.json();
    if (typeof profile.profileId !== 'string' || !profile.profileId.trim()) {
        throw new Error('The server returned an incomplete player profile.');
    }
    return profile;
}

export function ensurePlayerProfile() {
    if (!profileRequest) {
        // Two newly opened tabs must establish the same cookie before either joins a game.
        const request = navigator.locks
            ? navigator.locks.request('prism-yard.full-game.profile', openProfile)
            : openProfile();
        profileRequest = request.catch(error => {
            profileRequest = undefined;
            throw error;
        });
    }
    return profileRequest;
}
