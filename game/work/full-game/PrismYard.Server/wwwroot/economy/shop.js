import { createSkinPreview } from './skin-preview.js';
import { finishFamily } from '../assets/arda/devices/finishes/registry.js';
import { ensurePlayerProfile } from '../player-profile.js';
import { connectCaseReveal } from './case-reveal.js';
import { createCaseOfferSummary } from '../assets/economy/case-art/reveal-view.js';
import { createDeviceSkinPicker } from './device-skin-picker.js';
import { deviceForSlot, deviceSkin, weaponDevices } from '../device-ui.js';

const byId = id => document.getElementById(id);
const caseReveal = connectCaseReveal(byId('case-reveal'));
const picker = createDeviceSkinPicker(byId('device-skin-picker'), () => {
    caseReveal.setPreviewSlot?.(casePreviewSlot());
    if (state) renderState();
});
const operations = ['open-case', 'buy-skin', 'support', 'list', 'buy', 'refund', 'equip', 'cancel'];
const names = {
    'open-case': 'Case opening', 'buy-skin': 'Skin purchase', support: 'Support',
    list: 'Listing', buy: 'Marketplace purchase', refund: 'Refund', equip: 'Equip item', cancel: 'Listing cancellation'
};
let profileId;
let pendingPrefix;
let catalog;
let state;
let busy = false;
let pending;
let previewSkin;
let inventoryPreview;
let latestReceiptId;
let version = 0;
let polling = false;
let pricing;
let review;
let checkout;
const usd = cents => (cents / 100).toLocaleString('en-US', { style: 'currency', currency: 'USD' });

function options(select, entries, empty) {
    const selected = select.value;
    select.replaceChildren(...entries.map(([value, label]) => new Option(label, value)));
    if (entries.some(([value]) => value === selected)) select.value = selected;
    if (!entries.length) select.add(new Option(empty, ''));
}

function listRows(id, labels, empty) {
    byId(id).replaceChildren(...(labels.length ? labels : [empty]).map(label => {
        const row = document.createElement('li');
        row.textContent = label;
        return row;
    }));
}

function skinName(id) {
    return catalog.skins.find(skin => skin.id === id)?.name ?? id;
}

function availableOn(skin, slot) {
    if (!skin) return false;
    if (skin.equipSlot == null) return Boolean(deviceForSlot(slot)?.supportsLegacyFinishes);
    return skin.equipSlot === slot && deviceSkin(slot, skin.id) === skin.id;
}

function caseSkins() { return catalog.skins.filter(skin => skin.weight > 0); }
function deviceArtwork() { return finishFamily(deviceForSlot(picker.slot)?.key)?.finishes ?? []; }
function casePreviewSlot() { return deviceForSlot(picker.slot)?.supportsLegacyFinishes ? picker.slot : 1; }

function receiptDeviceName(receipt) {
    // Equip receipts from the original single-device wallet predate the slot field.
    const slot = receipt.slot ?? (receipt.operation === 'equip' ? 1 : null);
    return slot ? deviceForSlot(slot)?.name ?? 'Slot ' + slot : '';
}

function updateDevicePreviews(skin) {
    const row = byId('device-previews');
    if (row.dataset.skin !== skin.id) {
        const devices = skin.equipSlot == null ? weaponDevices : [deviceForSlot(skin.equipSlot)].filter(Boolean);
        row.replaceChildren(...devices.map(device => {
            const button = document.createElement('button');
            button.type = 'button';
            button.dataset.slot = String(device.slot);
            button.dataset.device = device.key;
            button.setAttribute('aria-controls', 'equip-slot skin-preview case-reveal');
            const preview = createSkinPreview(skin, device.slot);
            preview.setAttribute('aria-hidden', 'true');
            button.append(preview, device.name);
            button.addEventListener('click', () => picker.selectSlot(device.slot));
            return button;
        }));
        row.dataset.skin = skin.id;
    }
    for (const button of row.children) {
        button.setAttribute('aria-pressed', String(Number(button.dataset.slot) === picker.slot));
    }
}

function renderCatalog() {
    picker.setCatalog(catalog.skins);
    const drops = caseSkins();
    const totalWeight = drops.reduce((sum, skin) => sum + skin.weight, 0);
    byId('case-odds').replaceChildren(...drops.map(skin => {
        const row = document.createElement('tr');
        const preview = document.createElement('button');
        preview.type = 'button';
        preview.className = 'secondary';
        preview.textContent = skin.name;
        preview.setAttribute('aria-label', 'Preview ' + skin.name);
        preview.setAttribute('aria-controls', 'case-odds-preview skin-preview');
        preview.addEventListener('click', () => {
            if (!availableOn(skin, picker.slot)) picker.selectSlot(skin.equipSlot ?? 1);
            byId('skin-id').value = skin.id;
            byId('case-odds-preview').hidden = false;
            updateControls();
            byId('case-odds-preview').scrollIntoView({ block: 'nearest' });
        });
        row.insertCell().append(preview);
        row.insertCell().textContent = new Intl.NumberFormat('en', {
            style: 'percent', maximumFractionDigits: 3
        }).format(skin.weight / totalWeight);
        return row;
    }));
    byId('case-price').textContent = catalog.casePrice;
    byId('support-amount').textContent = catalog.supportAmount;
    byId('case-usd').textContent = usd(catalog.casePrice) + ' test USD';
    byId('support-usd').textContent = usd(catalog.supportAmount) + ' test USD';
}

function renderState() {
    const account = profileId;
    const items = state.items.filter(item => item.owner === account);
    const active = state.listings.filter(listing => listing.status === 'active');
    const available = items.filter(item => !active.some(listing => listing.itemId === item.id));
    const itemLabel = item => skinName(item.skinId) + ' · ' + item.id;
    const listingLabel = listing => {
        const item = state.items.find(entry => entry.id === listing.itemId);
        const skinId = listing.skinId ?? item?.skinId;
        return (skinId ? skinName(skinId) : listing.itemId) + ' · ' + listing.price
            + ' credits · Seller ' + listing.seller + ' · ' + listing.id;
    };
    const wallet = state.accounts.find(entry => entry.id === account);
    byId('profile-id').textContent = account;
    byId('profile-id').title = account;
    byId('balance').textContent = wallet.balance;
    const slots = wallet.equippedItemIdsBySlot ?? { 1: wallet.equippedItemId };
    picker.render(slots, available, itemLabel);
    const offers = catalog.skins.filter(skin => availableOn(skin, picker.slot));
    const offerIds = new Set(offers.map(skin => skin.id));
    const previews = deviceArtwork().filter(skin => !offerIds.has(skin.id));
    options(byId('skin-id'), [
        ...offers.map(skin => [skin.id, skin.name]),
        ...previews.map(skin => [skin.id, skin.name + ' · Preview only'])
    ], 'No skins for this device');
    const equipped = items.find(item => item.id === slots[picker.slot]);
    byId('equipped-item').textContent = equipped ? itemLabel(equipped) : 'None';
    listRows('inventory', items.map(itemLabel), 'No items in this account.');
    options(byId('list-item'), available.map(item => [item.id, itemLabel(item)]), 'No items available');
    const compatible = available.filter(item => availableOn(catalog.skins.find(skin => skin.id === item.skinId), picker.slot));
    options(byId('equip-item'), compatible.map(item => [item.id, itemLabel(item)]), 'No items available');
    listRows('marketplace', active.map(listingLabel), 'No active listings.');
    options(byId('cancel-listing'), active.filter(listing => listing.seller === account)
        .map(listing => [listing.id, listingLabel(listing)]), 'No listings to cancel');
    options(byId('buy-listing'), active.filter(listing => listing.seller !== account)
        .map(listing => [listing.id, listingLabel(listing)]), 'No listings to buy');
    const receipts = state.receipts.filter(receipt => receipt.account === account);
    const originals = receipts.filter(receipt => ['open-case', 'buy-skin', 'support', 'buy'].includes(receipt.operation)
        && !state.receipts.some(other => other.referenceReceiptId === receipt.receiptId && other.operation === 'refund'));
    options(byId('refund-receipt'), originals.slice().reverse().map(receipt =>
        [receipt.receiptId, names[receipt.operation] + ' · ' + receipt.amount + ' credits · ' + receipt.receiptId]), 'No receipts to refund');
    const history = byId('receipt-history');
    const followLatest = !history.value || history.value === latestReceiptId;
    latestReceiptId = receipts.at(-1)?.receiptId;
    options(history, receipts.slice().reverse().map(receipt => [
        receipt.receiptId, [names[receipt.operation] ?? receipt.operation, receipt.skinId && skinName(receipt.skinId),
            receiptDeviceName(receipt), receipt.receiptId].filter(Boolean).join(' · ')
    ]), 'No receipts');
    if (followLatest && latestReceiptId) history.value = latestReceiptId;
    renderSelectedReceipt();
    renderPayments();
    updateControls();
}

function describeReceipt(receipt) {
    const heading = receipt.operation === 'support' ? 'Thank you for supporting ARDA.' : names[receipt.operation] ?? receipt.operation;
    const parts = [heading, 'Receipt ' + receipt.receiptId,
        'Account ' + receipt.account, receipt.amount + ' credits'];
    if (receipt.itemId) parts.push('Item ' + receipt.itemId);
    if (receipt.skinId) parts.push(skinName(receipt.skinId));
    const device = receiptDeviceName(receipt);
    if (device) parts.push(device);
    if (receipt.listingId) parts.push('Listing ' + receipt.listingId);
    if (receipt.fee) parts.push('Fee ' + receipt.fee);
    if (receipt.referenceReceiptId) parts.push('Original receipt ' + receipt.referenceReceiptId);
    return parts.join(' · ');
}

function selectedReceipt() {
    return state?.receipts.find(receipt => receipt.account === profileId && receipt.receiptId === byId('receipt-history').value);
}

function renderSelectedReceipt() {
    const receipt = selectedReceipt();
    byId('receipt').textContent = receipt
        ? (receipt.orderId ? paymentDescription(receipt) : describeReceipt(receipt))
        : 'No transactions for this account.';
    byId('receipt-case').hidden = receipt?.operation !== 'open-case';
}

function updateControls() {
    const account = profileId;
    const wallet = state.accounts.find(entry => entry.id === account);
    const balance = wallet.balance;
    const choice = byId('skin-id').value;
    const skin = catalog.skins.find(entry => entry.id === choice && availableOn(entry, picker.slot));
    const artwork = deviceArtwork().find(entry => entry.id === choice);
    const preview = skin ?? (artwork && { ...artwork, equipSlot: picker.slot });
    const listing = state.listings.find(entry => entry.id === byId('buy-listing').value);
    const original = state.receipts.find(entry => entry.receiptId === byId('refund-receipt').value);
    const fee = listing ? Math.floor(listing.price * catalog.feePercent / 100) : 0;
    byId('skin-price').textContent = skin?.price ?? '—';
    byId('skin-usd').textContent = skin ? usd(skin.price) + ' test USD' : '';
    const catalogKey = preview && picker.slot + '/' + preview.id;
    if (preview && catalogKey !== previewSkin) {
        updateDevicePreviews(preview);
        byId('skin-preview').replaceChildren(createSkinPreview(preview, picker.slot));
        previewSkin = catalogKey;
    }
    const oddsPreview = byId('case-odds-preview');
    if (!(skin?.weight > 0)) oddsPreview.hidden = true;
    if (skin && !oddsPreview.hidden && oddsPreview.dataset.preview !== catalogKey) {
        oddsPreview.querySelector('figcaption').textContent = 'Possible case finish · ' + skin.name + ' on ' + deviceForSlot(picker.slot).name;
        byId('case-odds-art').replaceChildren(createSkinPreview(skin, picker.slot));
        oddsPreview.dataset.preview = catalogKey;
    }
    const item = state.items.find(entry => entry.id === byId('equip-item').value);
    const acquired = byId('item-acquisition');
    acquired.hidden = !item?.acquisitionReceiptId;
    acquired.textContent = item?.acquisitionReceiptId ? 'Acquisition receipt ' + item.acquisitionReceiptId : '';
    const ownedSkin = catalog.skins.find(entry => entry.id === item?.skinId);
    const ownedKey = ownedSkin && [picker.slot, ownedSkin.id, item.id].join('/');
    if (ownedKey !== inventoryPreview) {
        const preview = byId('inventory-skin-preview');
        preview.replaceChildren(...(ownedSkin ? [createSkinPreview(ownedSkin, picker.slot)] : []));
        preview.dataset.itemId = item?.id ?? '';
        preview.dataset.skinId = ownedSkin?.id ?? '';
        preview.dataset.slot = picker.slot;
        inventoryPreview = ownedKey;
    }
    byId('buy-price').textContent = listing?.price ?? '—';
    byId('buy-fee').textContent = listing ? fee : '—';
    byId('seller-net').textContent = listing ? listing.price - fee : '—';
    const refundUnavailable = original ? refundRestriction(original) : '';
    byId('refund-effect').textContent = original
        ? refundUnavailable || refundEffect(original) : 'Choose an original receipt to see its refund.';
    const can = {
        'open-case': balance >= catalog.casePrice, 'buy-skin': availableOn(skin, picker.slot) && balance >= skin.price,
        support: balance >= catalog.supportAmount, list: byId('list-item').value && byId('listing-price').validity.valid
            && Number.isSafeInteger(byId('listing-price').valueAsNumber) && byId('listing-price').valueAsNumber > 0,
        buy: listing && balance >= listing.price, refund: original && !refundUnavailable,
        equip: item?.owner === account && availableOn(ownedSkin, picker.slot) && item.id !==
            (wallet.equippedItemIdsBySlot ?? { 1: wallet.equippedItemId })[picker.slot],
        cancel: byId('cancel-listing').value
    };
    for (const operation of operations) byId(operation).disabled = busy || Boolean(pending) || !can[operation];
}

function refundEffect(receipt) {
    const credit = 'Return ' + receipt.amount + ' credits to account ' + receipt.account;
    if (receipt.operation === 'buy') return credit + ', return the item to the seller, and reverse the sale and fee.';
    if (receipt.itemId) return credit + ' and remove the purchased item if it is still eligible.';
    return credit + '.';
}

function refundRestriction(receipt) {
    if (!receipt.itemId) return '';
    const item = state.items.find(entry => entry.id === receipt.itemId);
    if (item?.owner !== receipt.account || (item.acquisitionReceiptId && item.acquisitionReceiptId !== receipt.receiptId)) {
        return 'This receipt belongs to an earlier owner or ownership period and cannot be refunded.';
    }
    if (state.listings.some(entry => entry.itemId === item.id && entry.status === 'active')) {
        return 'Cancel the active listing before requesting a refund.';
    }
    return '';
}

function actionFields(operation) {
    switch (operation) {
        case 'buy-skin': return { skinId: byId('skin-id').value };
        case 'list': return { itemId: byId('list-item').value, price: byId('listing-price').valueAsNumber };
        case 'buy': return { listingId: byId('buy-listing').value };
        case 'refund': return { receiptId: byId('refund-receipt').value };
        case 'equip': return { itemId: byId('equip-item').value, slot: picker.slot };
        case 'cancel': return { listingId: byId('cancel-listing').value };
        default: return {};
    }
}

async function api(path, action, method = action ? 'POST' : 'GET') {
    const response = await fetch('/api/economy/' + path, {
        method, cache: 'no-store', signal: AbortSignal.timeout(20000),
        ...(action && { headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(action) })
    });
    const body = await response.json().catch(() => null);
    if (!response.ok) {
        const message = body?.message ?? body?.error ?? body?.title;
        const error = new Error(typeof message === 'string' ? message : 'The shop returned HTTP ' + response.status + '.');
        if (method === 'POST') error.actionStatus = response.status;
        throw error;
    }
    if (!body) throw new Error('The shop response could not be read.');
    return body;
}

function notice(message, retry) {
    const status = byId('status');
    status.textContent = message;
    if (!retry) return;
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = pending ? 'Retry same request' : 'Refresh shop';
    button.addEventListener('click', retry, { once: true });
    status.append(' ', button);
}

function restorePending() {
    pending = null;
    for (const key of Object.keys(localStorage).filter(key => key.startsWith(pendingPrefix))) {
        const raw = localStorage.getItem(key);
        if (!raw) continue;
        const action = JSON.parse(raw);
        const received = state.receipts.find(entry => entry.account === profileId && entry.requestId === action.requestId);
        if (received) localStorage.removeItem(key);
        else pending ??= action;
    }
    if (pending) notice('Your profile has an unconfirmed ' + names[pending.operation].toLowerCase() + '.', () => submit(pending));
}

async function refresh() {
    if (busy) return;
    version++;
    busy = true;
    for (const operation of operations) byId(operation).disabled = true;
    notice('Loading shop…');
    try {
        const profile = await ensurePlayerProfile();
        profileId = profile.profileId;
        pendingPrefix = 'prism-yard.full-game.pending.' + profileId + '.';
        [catalog, state] = await Promise.all([catalog ?? api('catalog'), api('state')]);
        await loadPricing();
        restoreCheckout();
        renderCatalog();
        notice('');
        restorePending();
        renderState();
        if (!checkout && !byId('payment-status').textContent) showSelectedPaymentStatus();
        const lastCase = state.receipts.findLast(receipt => receipt.operation === 'open-case');
        if (lastCase) caseReveal.showReceipt(lastCase, catalog, state.items, casePreviewSlot());
    } catch (error) {
        state = null;
        notice('Shop could not be loaded. ' + error.message, refresh);
    } finally {
        busy = false;
        if (state) { updateControls(); renderPayments(); }
    }
}

async function submit(action) {
    if (busy || !action) return;
    version++;
    busy = true;
    updateControls();
    notice('Confirming ' + names[action.operation].toLowerCase() + '…');
    try {
        localStorage.setItem(pendingPrefix + action.requestId, JSON.stringify(action));
        pending = action;
        const result = await api('actions', action);
        const receipt = result.receipt ?? result;
        if (receipt.requestId !== action.requestId || receipt.account !== profileId || !receipt.receiptId) {
            throw new Error('The receipt could not be matched to this request.');
        }
        state = result.state ?? await api('state');
        localStorage.removeItem(pendingPrefix + action.requestId);
        pending = null;
        notice('');
        restorePending();
        renderState();
        byId('receipt-history').value = receipt.receiptId;
        renderSelectedReceipt();
        if (receipt.operation === 'open-case') caseReveal.showReceipt(receipt, catalog, state.items, casePreviewSlot(), true);
        if (!pending) notice(names[action.operation] + ' confirmed. Receipt ' + receipt.receiptId + '.');
    } catch (error) {
        if ([400, 404, 409, 422].includes(error.actionStatus)) {
            localStorage.removeItem(pendingPrefix + action.requestId);
            pending = null;
            try { state = await api('state'); renderState(); } catch { /* Keep the last displayed state. */ }
        }
        const instruction = pending ? ' The original request ID will be reused.' : '';
        notice(names[action.operation] + ' could not be confirmed. ' + error.message + instruction,
            pending ? () => submit(pending) : refresh);
    } finally {
        busy = false;
        updateControls();
        renderPayments();
    }
}

for (const operation of operations) {
    byId(operation).addEventListener('click', event => {
        event.preventDefault();
        if (busy || pending || event.detail > 1) return;
        if (['open-case', 'buy-skin', 'support'].includes(operation)) openReview(operation);
        else submit({ operation, requestId: crypto.randomUUID(), ...actionFields(operation) });
    });
}
byId('receipt-history').addEventListener('change', renderSelectedReceipt);
byId('receipt-case').addEventListener('click', () => {
    const receipt = selectedReceipt();
    if (receipt?.operation === 'open-case' && caseReveal.showReceipt(receipt, catalog, state.items, casePreviewSlot())) {
        byId('case-reveal').focus();
    }
});
byId('continue-free').form.addEventListener('submit', event => {
    event.preventDefault();
    if (window.parent === window) location.assign('/');
    else window.parent.postMessage({ type: 'economy:continue-free' }, location.origin);
});
async function syncState() {
    if (busy || polling || !state || document.hidden) return;
    const current = version;
    polling = true;
    try {
        const fresh = await api('state');
        if (current === version && !busy && JSON.stringify(state) !== JSON.stringify(fresh)) {
            state = fresh;
            renderState();
        }
    } catch {
        // The explicit checkout still requires a receipt from the server.
    } finally {
        polling = false;
    }
}

for (const id of ['skin-id', 'list-item', 'buy-listing', 'refund-receipt', 'listing-price', 'cancel-listing', 'equip-item']) {
    byId(id).addEventListener('input', () => { if (state) updateControls(); });
}
async function loadPricing() {
    try {
        const next = await api('checkout/catalog');
        if (next.provider !== 'local-simulator' || next.realPaymentsEnabled !== false || next.currency !== 'USD') {
            throw new Error('The local test provider is unavailable.');
        }
        pricing = next;
        const packs = next.offers.filter(offer => offer.sku.startsWith('topup-'));
        const donations = next.offers.filter(offer => offer.sku === 'support-usd-test');
        options(byId('topup-sku'), packs.map(p => [p.sku, p.units + ' credits · ' + usd(p.usdCents)]), 'No credit packs');
        options(byId('donation-amount'), donations.map(p => [String(p.usdCents), usd(p.usdCents)]), 'No donation amounts');
    } catch (error) {
        pricing = null;
        byId('payment-status').textContent = 'Test checkout could not load. ' + error.message;
    }
}

function quote(operation) {
    if (!pricing) throw new Error('Refresh the shop to load the current test pricing.');
    let offer;
    const external = operation === 'topup' || operation === 'donation';
    if (external) {
        offer = pricing.offers.find(p => operation === 'topup' ? p.sku === byId('topup-sku').value
            : p.sku === 'support-usd-test' && String(p.usdCents) === byId('donation-amount').value);
        if (!offer) throw new Error('Choose a current checkout offer.');
    } else {
        const skin = catalog.skins.find(s => s.id === byId('skin-id').value);
        if (operation === 'buy-skin' && !availableOn(skin, picker.slot)) throw new Error('Choose a finish available for this device.');
        const price = operation === 'support' ? catalog.supportAmount : operation === 'open-case' ? catalog.casePrice : skin.price;
        offer = { sku: operation === 'support' ? 'support' : operation === 'open-case' ? 'skin-case' : skin.id,
            units: price, usdCents: price };
    }
    return { ...offer, pricingVersion: pricing.pricingVersion, operation, external,
        odds: operation === 'open-case' ? caseSkins().map(s => [s.id, s.weight]) : undefined };
}

function openReview(operation) {
    try {
        review = quote(operation);
        const balance = state.accounts.find(entry => entry.id === profileId).balance;
        const box = byId('review-terms');
        const title = operation === 'topup' ? 'Wallet top-up' : operation === 'donation' ? 'Direct USD support' : names[operation];
        byId('review-title').textContent = title;
        if (operation === 'open-case') {
            box.replaceChildren(createCaseOfferSummary({ offer: review, skins: caseSkins(), priceVersion: review.pricingVersion, balance }));
        } else {
            const delta = review.external ? review.units : -review.units;
            const description = operation === 'buy-skin' ? 'Receive one ' + skinName(review.sku) + ' item.'
                : operation === 'topup' ? 'Receive ' + review.units + ' test credits.' : 'Optional support. No item or gameplay benefit.';
            box.textContent = [description, 'Test price ' + usd(review.usdCents), 'Wallet ' + balance + ' → ' + (balance + delta)
                + ' credits (' + (delta > 0 ? '+' : '') + delta + ')', 'Real charge $0.00', review.pricingVersion].join(' · ');
        }
        byId('review-status').textContent = '';
        byId('accept-offer').textContent = review.external ? 'Enter test checkout' : 'Confirm with credits';
        if (!byId('offer-review').open) byId('offer-review').showModal();
    } catch (error) {
        notice(error.message, refresh);
    }
}

function paymentDescription(receipt) {
    return [receipt.status, receipt.sku, 'Selected ' + usd(receipt.usdCents), 'Settled ' + usd(receipt.settledCents),
        'Wallet change ' + receipt.walletDelta + ' credits', 'Real charge ' + usd(receipt.realChargeCents),
        receipt.pricingVersion, 'Order ' + receipt.orderId, 'Receipt ' + receipt.receiptId,
        receipt.referenceReceiptId && 'Original ' + receipt.referenceReceiptId].filter(Boolean).join(' · ');
}

function showPaymentStatus(receipt) {
    const message = receipt.sku === 'support-usd-test' && receipt.status === 'succeeded'
        ? 'Thank you for supporting ARDA. Receipt ' + receipt.receiptId + '.'
        : paymentDescription(receipt);
    const status = byId('payment-status');
    if (status.textContent !== message) status.textContent = message;
}

function showSelectedPaymentStatus() {
    const selected = state.receipts.find(r => r.receiptId === byId('payment-receipts').value);
    if (selected) showPaymentStatus(selected);
}

function checkoutPrefix() { return 'prism-yard.checkout.' + profileId + '.'; }

function restoreCheckout() {
    checkout = null;
    for (const key of Object.keys(localStorage).filter(key => key.startsWith(checkoutPrefix()))) {
        const saved = JSON.parse(localStorage.getItem(key));
        if (!saved) continue;
        const completed = state.receipts.some(receipt => receipt.orderId && receipt.requestId === saved.terms.requestId);
        if (completed) localStorage.removeItem(key);
        else checkout ??= saved;
    }
}

function renderPayments() {
    const locked = busy || !pricing || Boolean(checkout);
    for (const id of ['topup-sku', 'donation-amount', 'review-topup', 'review-donation']) byId(id).disabled = locked;
    byId('payment-order').hidden = !checkout;
    if (checkout) {
        const t = checkout.terms;
        byId('order-terms').textContent = [t.sku, usd(t.usdCents), 'Wallet +' + t.units + ' credits',
            t.pricingVersion, 'Real charge $0.00', checkout.orderId && 'Order ' + checkout.orderId].filter(Boolean).join(' · ');
        byId('pay-confirm').textContent = checkout.orderId ? 'Confirm test payment' : 'Resume test checkout';
        byId('pay-confirm').disabled = busy || checkout.stale || checkout.decision === 'cancel';
        byId('pay-cancel').disabled = busy || !checkout.orderId || checkout.decision === 'confirm';
    }
    const receipts = state.receipts.filter(r => r.orderId).slice().reverse();
    byId('payment-history').hidden = !receipts.length;
    options(byId('payment-receipts'), receipts.map(r => [r.receiptId, r.sku + ' · ' + r.status + ' · ' + r.receiptId]), 'No test payments');
    const chosen = receipts.find(r => r.receiptId === byId('payment-receipts').value);
    byId('payment-receipt').textContent = chosen ? paymentDescription(chosen) : '';
    byId('pay-refund').disabled = busy || !chosen || chosen.status !== 'succeeded'
        || receipts.some(r => r.referenceReceiptId === chosen.receiptId);
}

async function pay(step) {
    if (busy) return;
    const current = checkout;
    const selected = state.receipts.find(r => r.receiptId === byId('payment-receipts').value);
    if (step === 'refund' ? !selected : !current) return;
    busy = true;
    version++;
    updateControls();
    renderPayments();
    const key = current && checkoutPrefix() + current.terms.requestId;
    try {
        let result;
        if (step === 'open') {
            localStorage.setItem(key, JSON.stringify(current));
            result = await api('checkout', current.terms);
            if (!result.orderId || result.account !== profileId || result.provider !== 'local-simulator' ||
                Object.entries(current.terms).some(([field, value]) => result[field] !== value)) {
                throw new Error('The checkout order differs from the accepted terms.');
            }
            current.orderId = result.orderId;
            localStorage.setItem(key, JSON.stringify(current));
            byId('payment-status').textContent = 'Review your order before confirming.';
        } else {
            const orderId = step === 'refund' ? selected.orderId : current.orderId;
            if (step !== 'refund') {
                current.decision = step;
                localStorage.setItem(key, JSON.stringify(current));
            }
            result = await api('checkout/' + encodeURIComponent(orderId) + '/' + step, undefined, 'POST');
            if (result.orderId !== orderId || (!result.receiptId && result.status !== 'cancelled')) throw new Error('Checkout response could not be matched.');
            if (result.receiptId) showPaymentStatus(result);
            else byId('payment-status').textContent = 'Order ' + orderId + ' cancelled. Real charge $0.00.';
        }
        state = await api('state');
        if (step !== 'refund' && result.status !== 'pending') { localStorage.removeItem(key); checkout = null; }
        restoreCheckout();
        renderState();
        if (result.receiptId) byId('payment-receipts').value = result.receiptId;
    } catch (error) {
        if (error.actionStatus === 409 && step !== 'refund') {
            if (step === 'open') { localStorage.removeItem(key); checkout = null; }
            else {
                current.decision = null;
                current.stale = error.message.includes('current checkout offer');
                localStorage.setItem(key, JSON.stringify(current));
            }
            await loadPricing();
        }
        byId('payment-status').textContent = error.message;
    } finally {
        busy = false;
        updateControls();
        renderPayments();
    }
}

byId('review-topup').addEventListener('click', () => openReview('topup'));
byId('review-donation').addEventListener('click', () => openReview('donation'));
byId('close-offer').addEventListener('click', () => byId('offer-review').close());
byId('accept-offer').addEventListener('click', async () => {
    if (!review || busy || byId('accept-offer').disabled) return;
    const agreed = review;
    byId('accept-offer').disabled = true;
    try {
        await loadPricing();
        if (!agreed.external) catalog = await api('catalog');
        if (!byId('offer-review').open || review !== agreed) return;
        if (JSON.stringify(agreed) !== JSON.stringify(quote(agreed.operation))) {
            openReview(agreed.operation);
            byId('review-status').textContent = 'The offer changed. Review the new terms before confirming.';
            return;
        }
        byId('offer-review').close();
        if (agreed.external) {
            const { sku, units, usdCents, pricingVersion } = agreed;
            checkout = { terms: { sku, units, usdCents, pricingVersion, requestId: crypto.randomUUID() } };
            await pay('open');
        } else {
            await submit({ operation: agreed.operation, requestId: crypto.randomUUID(), sku: agreed.sku,
                units: agreed.units, usdCents: agreed.usdCents, pricingVersion: agreed.pricingVersion,
                ...(agreed.operation === 'buy-skin' && { skinId: agreed.sku }) });
        }
    } catch (error) { byId('review-status').textContent = error.message; }
    finally { byId('accept-offer').disabled = false; }
});
byId('pay-confirm').addEventListener('click', () => pay(checkout?.orderId ? 'confirm' : 'open'));
byId('pay-cancel').addEventListener('click', () => pay('cancel'));
byId('pay-refund').addEventListener('click', () => pay('refund'));
byId('payment-receipts').addEventListener('change', () => {
    renderPayments();
    showSelectedPaymentStatus();
});
window.addEventListener('focus', syncState);
document.addEventListener('visibilitychange', syncState);
setInterval(syncState, 5000);
refresh();
