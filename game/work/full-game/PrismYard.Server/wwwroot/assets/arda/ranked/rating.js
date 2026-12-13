const outcomes = new Map([['win', 'Victory'], ['loss', 'Defeat'], ['draw', 'Draw']]);
const isRating = value => Number.isSafeInteger(value) && value >= 0;

function signedDelta(value) {
  if (value > 0) return '+' + value;
  if (value < 0) return '−' + Math.abs(value);
  return '0';
}

// Web moves this single row between the ranked lobby, queue and final result.
export function mountRankedRating() {
  const row = document.createElement('div');
  row.className = 'ranked-rating';
  const status = document.createElement('p');
  status.className = 'hint';
  status.setAttribute('role', 'status');
  status.setAttribute('aria-atomic', 'true');
  const retry = document.createElement('button');
  retry.type = 'button';
  retry.textContent = 'Retry rating';
  retry.hidden = true;
  row.append(status, retry);

  let matchId = null;
  let request;
  let reading;

  function display(dto) {
    if (dto?.platform !== 'web' || !isRating(dto.rating)) throw Error('Invalid web rating');
    const amount = document.createElement('strong');
    amount.textContent = String(dto.rating);
    if (matchId === null) {
      status.replaceChildren('Your web rating · ', amount);
      return;
    }
    const result = dto.lastResult;
    if (!result || result.matchId !== matchId) {
      status.replaceChildren('Your web rating · ', amount, '. Waiting for this match result.');
      retry.hidden = false;
      return;
    }
    if (!outcomes.has(result.outcome) || !isRating(result.before) ||
        result.after !== dto.rating || result.delta !== result.after - result.before) {
      throw Error('Invalid ranked result');
    }
    status.replaceChildren(outcomes.get(result.outcome) + ' · Web rating ' + result.before + ' → ',
      amount, ' (' + signedDelta(result.delta) + ')');
  }

  async function read(controller) {
    try {
      const response = await fetch('/api/ranked/me', {
        credentials: 'same-origin', cache: 'no-store',
        signal: AbortSignal.any([controller.signal, AbortSignal.timeout(15000)])
      });
      if (controller.signal.aborted) return;
      if (response.status === 401) {
        status.textContent = 'Sign in to see your web rating.';
        return;
      }
      if (!response.ok) throw Error('Rating request failed');
      const dto = await response.json();
      if (!controller.signal.aborted) display(dto);
    } catch {
      if (controller.signal.aborted) return;
      status.textContent = 'Your web rating could not be loaded.';
      retry.hidden = false;
    }
  }

  function refresh() {
    if (!row.parentElement) return;
    request?.abort();
    request = new AbortController();
    status.textContent = 'Loading your web rating…';
    retry.hidden = true;
    reading = read(request);
    return reading;
  }

  function show(host, finalMatchId = null) {
    if (row.parentElement === host && finalMatchId === matchId) return reading;
    host.append(row);
    matchId = finalMatchId;
    return refresh();
  }

  function hide() {
    request?.abort();
    row.remove();
    status.textContent = '';
    retry.hidden = true;
    matchId = null;
    reading = undefined;
  }

  retry.addEventListener('click', refresh);
  // A browser Back from Account may restore a page carrying the previous identity.
  function onPageShow(event) {
    if (event.persisted) refresh();
  }
  window.addEventListener('pageshow', onPageShow);
  return {show, refresh, hide, destroy() {
    hide();
    window.removeEventListener('pageshow', onPageShow);
  }};
}
