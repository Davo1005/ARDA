const stylesheet = new URL('./pass.css', import.meta.url).href;

export function mountArdaPass(container) {
  if (container.querySelector('.arda-pass')) return;
  const doc = container.ownerDocument;
  if (!doc.querySelector('link[data-arda-pass-style]')) {
    const link = doc.createElement('link');
    link.rel = 'stylesheet';
    link.href = stylesheet;
    link.dataset.ardaPassStyle = '';
    doc.head.append(link);
  }

  const disclosure = container.closest('details');
  const isOpen = () => !disclosure || disclosure.open;
  const panel = doc.createElement('section');
  panel.className = 'arda-pass';
  panel.setAttribute('aria-label', 'Season 1 progress and reward');
  panel.innerHTML = `
    <div class="arda-pass__body">
      <div data-pass="progress" hidden>
        <div class="arda-pass__stats">
          <div class="arda-pass__label"><strong>Season progress</strong><span class="arda-pass__xp"></span></div>
          <progress class="arda-pass__progress" aria-label="Season progress"></progress>
          <p><strong class="arda-pass__level"></strong> · <span data-pass="rate"></span></p>
          <p data-pass="hint"></p>
        </div>
        <div class="arda-pass__reward">
          <figure><img src="/assets/arda/pass/ember-long.png" alt="Amber and rust stripes on the Long emitter" width="640" height="360" loading="lazy"><figcaption>Ember on Long emitter</figcaption></figure>
          <div class="arda-pass__item">
            <p>Level 1 · Cosmetic finish</p>
            <h3 data-pass="reward">Ember</h3><p>Free · 0 credits</p>
            <button data-pass="claim" type="button" class="dark-button" disabled>Claim Ember</button>
            <a data-pass="inventory" href="/economy/#equip-item" hidden>Open inventory</a>
          </div>
        </div>
      </div>
      <p class="arda-pass__status" role="status"></p>
      <a data-pass="login" href="/account/" hidden>Sign in</a>
      <button data-pass="retry" class="text-button" type="button" hidden>Retry</button>
    </div>`;
  container.append(panel);

  const part = name => panel.querySelector('[data-pass="' + name + '"]');
  const progress = part('progress');
  const meter = panel.querySelector('progress');
  const claim = part('claim');
  const status = panel.querySelector('[role="status"]');
  const retry = part('retry');
  const login = part('login');
  const inventory = part('inventory');
  let state;
  let requestVersion = 0;
  let claiming = false;

  function notice(text, action) {
    if (status.textContent !== text) status.textContent = text;
    login.hidden = action !== 'login';
    retry.hidden = action !== 'retry';
  }

  function render(data) {
    if (data?.skinId !== 'ember' || !Number.isInteger(data.xp) || data.xp < 0 ||
        !Number.isInteger(data.requiredXp) || data.requiredXp <= 0 ||
        !Number.isInteger(data.xpPerMatch) || data.xpPerMatch <= 0 ||
        !Number.isInteger(data.level) || data.level < 0 ||
        typeof data.claimed !== 'boolean' || typeof data.canClaim !== 'boolean') {
      throw new Error('Incomplete pass state.');
    }
    state = data;
    progress.hidden = false;
    panel.querySelector('.arda-pass__level').textContent = 'Level ' + data.level;
    panel.querySelector('.arda-pass__xp').textContent = data.xp <= data.requiredXp ?
      data.xp + ' / ' + data.requiredXp + ' XP' : data.xp + ' XP';
    meter.max = data.requiredXp;
    meter.value = Math.min(data.xp, data.requiredXp);
    meter.setAttribute('aria-valuetext', meter.value + ' of ' + data.requiredXp + ' XP');
    part('rate').textContent = 'Earn ' + data.xpPerMatch + ' XP for each completed web match.';
    const matches = Math.ceil(Math.max(0, data.requiredXp - data.xp) / data.xpPerMatch);
    const hint = part('hint');
    hint.hidden = data.claimed;
    hint.textContent = matches > 0
      ? 'Finish ' + matches + ' more ' + (matches === 1 ? 'match' : 'matches') + ' to unlock Ember.'
      : 'Level 1 complete.';
    part('reward').textContent = data.claimed ? 'Ember claimed' : 'Ember';
    claim.hidden = data.claimed;
    claim.disabled = !data.canClaim || data.claimed;
    inventory.hidden = !data.claimed;
    notice('');
  }

  async function update(isClaim = false) {
    if (!isOpen() || claiming || (isClaim && !state?.canClaim)) return;
    const version = ++requestVersion;
    claiming = isClaim;
    claim.disabled = true;
    retry.disabled = true;
    if (isClaim || !state) notice(isClaim ? 'Claiming Ember…' : 'Loading season progress…');
    let reconcile = false;
    try {
      const response = await fetch(isClaim ? '/api/pass/claim' : '/api/pass', {
        method: isClaim ? 'POST' : 'GET', credentials: 'same-origin', cache: 'no-store',
        signal: AbortSignal.timeout(12000)
      });
      if (version !== requestVersion || !isOpen()) return;
      if (response.status === 401) {
        state = null;
        progress.hidden = true;
        notice('Sign in to view your season progress.', 'login');
      } else if (isClaim && response.status === 409) {
        reconcile = true;
      } else {
        if (!response.ok) throw new Error('Pass request failed.');
        const data = await response.json();
        if (version !== requestVersion || !isOpen()) return;
        render(data);
        if (isClaim && data.claimed) {
          notice('Ember is in your inventory.');
          if (doc.activeElement === claim || doc.activeElement === doc.body) inventory.focus();
        }
      }
    } catch {
      if (version !== requestVersion || !isOpen()) return;
      state = null;
      progress.hidden = true;
      notice(isClaim ? 'Claim status is unavailable. Retry to check your inventory.' :
        'Season progress is unavailable.', 'retry');
    } finally {
      if (isClaim) claiming = false;
      if (version === requestVersion) retry.disabled = false;
      if (isClaim && isOpen() && (reconcile || version !== requestVersion)) void update();
    }
  }

  disclosure?.addEventListener('toggle', () => {
    ++requestVersion;
    state = null;
    progress.hidden = true;
    notice('');
    if (isOpen()) void update();
  });
  claim.addEventListener('click', () => void update(true));
  retry.addEventListener('click', () => void update());
  login.addEventListener('click', event => {
    const accountLink = doc.getElementById('lobby-account');
    if (accountLink && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
      event.preventDefault();
      accountLink.click();
    }
  });

  // Refresh an open pass when the player returns from a match or another tab.
  let wasOffscreen = false;
  const observer = new IntersectionObserver(([entry]) => {
    if (entry.isIntersecting && wasOffscreen && isOpen()) void update();
    wasOffscreen = !entry.isIntersecting;
  });
  observer.observe(panel);
  doc.addEventListener('visibilitychange', () => { if (!doc.hidden) void update(); });
  if (isOpen()) void update();
}
