import { createSkinPreview } from '../../../economy/skin-preview.js';
import { deviceForSlot } from '../../../device-ui.js';

const dollars = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
const percent = new Intl.NumberFormat('en-US', { style: 'percent', maximumFractionDigits: 1 });

function loadStyle() {
  if (document.querySelector('link[data-case-art]')) return;
  const link = document.createElement('link');
  link.rel = 'stylesheet';
  link.dataset.caseArt = '';
  link.href = new URL('./reveal.css', import.meta.url).href;
  document.head.append(link);
}

// Content for the shop's confirmation dialog. Its controller owns the accepted
// offer version, purchase request and focus return when the dialog is cancelled.
export function createCaseOfferSummary({ offer, skins, priceVersion, balance }) {
  const credits = offer?.credits ?? offer?.units;
  const totalWeight = skins?.reduce((total, skin) => total + skin.weight, 0);
  if (!Number.isSafeInteger(credits) || credits < 0 || !Number.isSafeInteger(offer.usdCents) ||
      offer.usdCents < 0 || !totalWeight || !skins.every(skin => Number.isFinite(skin.weight) && skin.weight > 0)) {
    throw new Error('Displaying case terms requires the current catalog price and odds.');
  }
  loadStyle();
  const summary = document.createElement('section');
  summary.className = 'py-case-offer';
  summary.setAttribute('aria-label', 'Case price and odds');
  summary.dataset.priceVersion = priceVersion ?? offer.priceVersion ?? '';
  summary.dataset.sku = offer.sku;
  summary.innerHTML = `
    <div class="py-case-price"><strong></strong><span></span></div>
    <p class="py-case-wallet"></p>
    <dl class="py-case-odds" aria-label="Odds of each finish"></dl>
    <p>One skin per case. You can receive another copy of a finish you already own.</p>
    <p class="py-case-provider">Local test provider · Real charge $0.00</p>`;
  summary.querySelector('strong').textContent = credits + ' credits';
  summary.querySelector('.py-case-price span').textContent = dollars.format(offer.usdCents / 100) + ' test price';
  const wallet = summary.querySelector('.py-case-wallet');
  wallet.textContent = 'Opening deducts ' + credits + ' credits from your wallet.';
  if (Number.isSafeInteger(balance)) {
    wallet.textContent = balance >= credits
      ? 'Wallet after opening · ' + balance + ' − ' + credits + ' = ' + (balance - credits) + ' credits'
      : 'Wallet balance ' + balance + ' credits. You need ' + (credits - balance) + ' more.';
  }
  for (const skin of skins) {
    const row = document.createElement('div');
    row.dataset.skin = skin.id;
    const name = document.createElement('dt');
    name.textContent = skin.name;
    const odds = document.createElement('dd');
    odds.textContent = percent.format(skin.weight / totalWeight);
    row.append(name, odds);
    summary.querySelector('dl').append(row);
  }
  return summary;
}

// This view only presents an award that the shop has already matched to a receipt.
export function createCaseRevealView(panel) {
  loadStyle();
  panel.classList.add('py-case-reveal');
  panel.hidden = true;
  panel.innerHTML = `
    <div class="py-case-stage">
      <div class="reveal-art"></div>
      <div class="py-case-lid py-case-lid-top" aria-hidden="true"></div>
      <div class="py-case-lid py-case-lid-bottom" aria-hidden="true"></div>
    </div>
    <div class="py-case-body">
      <p class="py-case-caption">Case result</p>
      <h3 class="reveal-outcome" tabindex="-1" aria-live="polite" aria-atomic="true"></h3>
      <dl class="py-case-ids">
        <div><dt>Item ID</dt><dd data-item></dd></div>
        <div><dt>Receipt ID</dt><dd data-receipt></dd></div>
      </dl>
      <div class="py-case-actions">
        <button type="button" class="secondary reveal-skip">Skip reveal</button>
        <button type="button" class="secondary reveal-replay">Replay reveal</button>
      </div>
    </div>`;
  const art = panel.querySelector('.reveal-art');
  const title = panel.querySelector('.reveal-outcome');
  const ids = panel.querySelector('.py-case-ids');
  const skipButton = panel.querySelector('.reveal-skip');
  const replayButton = panel.querySelector('.reveal-replay');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  let award, timer;
  let previewSlot = 1;

  function finish(focus = false) {
    if (!award) return;
    clearTimeout(timer);
    panel.dataset.phase = 'complete';
    title.textContent = award.skin.name;
    art.removeAttribute('aria-hidden');
    ids.hidden = false;
    skipButton.hidden = true;
    replayButton.hidden = motion.matches;
    if (focus) title.focus();
  }

  function play(focus = false) {
    if (!award) return;
    clearTimeout(timer);
    if (motion.matches) { finish(focus); return; }
    panel.dataset.phase = 'opening';
    art.setAttribute('aria-hidden', 'true');
    title.textContent = 'Opening your case…';
    ids.hidden = true;
    replayButton.hidden = true;
    skipButton.hidden = false;
    if (focus) skipButton.focus();
    timer = setTimeout(() => finish(document.activeElement === skipButton), 1400);
  }

  skipButton.addEventListener('click', () => finish(true));
  replayButton.addEventListener('click', () => play(true));
  motion.addEventListener('change', () => {
    if (!award) return;
    if (motion.matches) finish(document.activeElement === skipButton || document.activeElement === replayButton);
    else if (panel.dataset.phase === 'complete') replayButton.hidden = false;
  });

  function drawAward() {
    art.replaceChildren(createSkinPreview(award.skin, previewSlot));
    panel.dataset.previewSlot = String(previewSlot);
  }

  function setPreviewSlot(slot) {
    if (!deviceForSlot(slot)) return false;
    if (slot !== previewSlot) {
      previewSlot = slot;
      if (award) drawAward();
    }
    return true;
  }

  function show({ receipt, item, skin }, { animate = false, slot = 1 } = {}) {
    if (receipt?.operation !== 'open-case' || !receipt.receiptId || !receipt.itemId ||
        !deviceForSlot(slot) || !skin?.id || skin.id !== receipt.skinId ||
        (item && (item.id !== receipt.itemId || item.skinId !== skin.id))) return false;
    if (award?.receiptId === receipt.receiptId) {
      return award.itemId === receipt.itemId && award.skin.id === skin.id && setPreviewSlot(slot);
    }
    award = { receiptId: receipt.receiptId, itemId: receipt.itemId, skin };
    previewSlot = slot;
    panel.dataset.receiptId = award.receiptId;
    panel.dataset.itemId = award.itemId;
    panel.dataset.skinId = skin.id;
    drawAward();
    panel.querySelector('[data-item]').textContent = award.itemId;
    panel.querySelector('[data-receipt]').textContent = award.receiptId;
    panel.hidden = false;
    if (animate) play(true);
    else finish();
    return true;
  }
  return { show, setPreviewSlot, skip: () => finish(true), replay: () => play(true) };
}
