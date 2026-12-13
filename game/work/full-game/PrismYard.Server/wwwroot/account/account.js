import {ensurePlayerProfile} from '../player-profile.js';

const byId = id => document.getElementById(id);
const main = document.querySelector('main');
const panels = [...main.querySelectorAll(':scope > section')];
const entryView = new URLSearchParams(location.search).get('view');
const lobbyReturn = '/#account-return';
let registering = true;
let recoveryLogin = false;
let busy = false;
let claimRequests = new Map();
let guestPreviewVersion = 0;
let verificationToken = null;
let verifyingLocalMail = false;
let mailTimer;
let expiryTimer;
let mailView = 0;
const pendingAddressKey = 'prism-yard.pending-registration';

function rememberAddress(profileId,email) {
    try {
        localStorage.setItem(pendingAddressKey,JSON.stringify({profileId,email,until:Date.now()+86400000}));
    } catch { /* Registration still works when storage is disabled. */ }
}
async function recoverAddress() {
    const field = byId('account-email');
    if (!field.value) {
        try {
            const pending = JSON.parse(localStorage.getItem(pendingAddressKey));
            if (pending && pending.until <= Date.now()) localStorage.removeItem(pendingAddressKey);
            else if (pending && pending.profileId === (await ensurePlayerProfile()).profileId) field.value = pending.email;
        } catch { /* The player can always enter the address again. */ }
    }
    access(true);
}

function openVerificationLink() {
    const token = new URLSearchParams(location.hash.slice(1)).get('token');
    if (!token) return false;
    const localLink = byId('mail-link');
    verifyingLocalMail = !byId('verification-panel').hidden && !localLink.hidden && localLink.href === location.href;
    verificationToken = token;
    history.replaceState(null, '', location.pathname);
    byId('confirm-proof').reset();
    byId('confirm-proof').after(byId('new-verification'));
    byId('confirm-back').hidden = false;
    byId('confirm-title').textContent = 'Verify your email';
    byId('confirm-target').textContent = verifyingLocalMail ?
        'Confirm your address using this local test mail. No email was sent to Gmail.' :
        'Confirm the address from your verification email.';
    show('confirm-panel','confirm-title');
    void describePendingLink(token);
    return true;
}
window.addEventListener('hashchange',openVerificationLink);

async function describePendingLink(token) {
    // This status describes the registering browser. The link can also open in a different browser.
    const version = mailView;
    try {
        const mail = await request('mail-status');
        if (version !== mailView || token !== verificationToken) return;
        if (Date.parse(mail.expiresUtc) <= Date.now()) {
            byId('confirm-target').textContent = 'The last link requested in this browser has expired. Request another verification link to continue.';
            byId('confirm-proof').before(byId('new-verification'));
        }
    } catch { /* Verification and recovery are both available without a delivery status. */ }
}

function status(text = '', error = false) {
    byId('account-status').textContent = text;
    byId('account-status').dataset.error = String(error);
}
function show(panel, focus) {
    guestPreviewVersion++;
    clearTimeout(mailTimer);
    clearTimeout(expiryTimer);
    mailView++;
    for (const node of panels) node.hidden = node.id !== panel;
    byId('back-to-game').hidden = panel === 'profile-panel';
    status();
    if (focus) byId(focus).focus();
}
async function request(endpoint, body) {
    const options = {credentials:'same-origin', cache:'no-store'};
    if (body !== undefined) {
        options.method = 'POST';
        options.headers = {'Content-Type':'application/json'};
        options.body = JSON.stringify(body);
    }
    let response;
    try { response = await fetch('/api/identity/' + endpoint, options); }
    catch { throw Object.assign(new Error('Could not reach the account service. Try again.'),{status:0}); }
    const data = response.headers.get('content-type')?.includes('application/json') ? await response.json() : {};
    if (!response.ok && !data.requiresTwoFactor) {
        const fallback = response.status === 401 ? 'Sign-in details were not accepted. Check your password or code.' :
            'The account service could not complete the request. Try again.';
        const error = new Error(data.error || fallback);
        error.status = response.status;
        throw error;
    }
    return data;
}
async function requestMail(endpoint,fields = {}) {
    const body = {...fields,requestId:crypto.randomUUID()};
    try { return await request(endpoint,body); }
    catch (error) {
        if (error.status !== 0) throw error;
        // The server may already have accepted this attempt when the connection dropped.
        return request(endpoint,body);
    }
}
async function act(action) {
    if (busy) return;
    const signOut = byId('sign-out');
    const restoreSignOutFocus = document.activeElement === signOut;
    busy = true;
    main.setAttribute('aria-busy','true');
    status();
    try {
        const result = action();
        if (result instanceof Promise) {
            signOut.disabled = true;
            await result;
        }
    }
    catch (error) { status(error.message, true); }
    finally {
        busy = false;
        signOut.disabled = false;
        main.removeAttribute('aria-busy');
        if (restoreSignOutFocus && !byId('profile-panel').hidden && document.activeElement === document.body)
            signOut.focus();
    }
}
function bind(id, event, action) {
    byId(id).addEventListener(event, e => {
        e.preventDefault();
        void act(action);
    });
}
function setAccessMode(create) {
    registering = create;
    byId('access-title').textContent = create ? 'Create an account' : 'Sign in';
    byId('access-submit').textContent = create ? 'Continue' : 'Sign in';
    byId('password-hint').hidden = !create;
    for (const name of ['email','password']) fieldError(name,'');
    byId('switch-access').textContent = create ? 'Sign in' : 'Create an account';
    const password = byId('account-password');
    password.value = '';
    password.autocomplete = create ? 'new-password' : 'current-password';
    password.minLength = create ? 12 : 1;
}
function access(create) {
    setAccessMode(create);
    show('access-panel','account-email');
}
function setLoginFactor(recovery) {
    recoveryLogin = recovery;
    const code = byId('login-code');
    code.labels[0].textContent = recovery ? 'Recovery code' : 'Authenticator code';
    code.inputMode = recovery ? 'text' : 'numeric';
    code.value = '';
    byId('switch-factor').textContent = recovery ? 'Use an authenticator code' : 'Use a recovery code';
    code.focus();
}
function clearEnrollment() {
    byId('setup-form').reset();
    byId('setup-form').hidden = true;
    byId('enroll-form').reset();
    byId('recovery-panel').hidden = true;
    byId('recovery-codes').replaceChildren();
}
function profile(account) {
    clearEnrollment();
    byId('account-name').textContent = account.displayName?.trim() || 'ARDA player';
    byId('guest-inventory').hidden = true;
    for (const details of byId('profile-panel').querySelectorAll('details')) details.open = false;
    byId('account-case').hidden = true;
    byId('profile-summary').textContent = 'Player ID · ' + account.profileId;
    byId('enroll-form').hidden = account.twoFactorEnabled;
    byId('factor-summary').textContent = account.twoFactorEnabled ?
        'An authenticator is enabled for sign-in.' : 'Add an optional second step to sign-in.';
    show('profile-panel','profile-title');
    claimRequests = new Map();
    void refreshCaseLink();
    void previewGuest();
}
function hasLobbyEntry() {
    if (entryView !== 'login' && entryView !== 'register') return false;
    try {
        const draft = JSON.parse(sessionStorage.getItem('prism-yard.lobby-account-draft'));
        return typeof draft?.name === 'string' && typeof draft.room === 'string';
    } catch { return false; }
}
let caseVersion = 0;
async function refreshCaseLink() {
    const link = byId('account-case');
    const version = ++caseVersion;
    let available = false;
    try {
        const response = await fetch('/api/admin/cases/me',{credentials:'same-origin',cache:'no-store',signal:AbortSignal.timeout(8000)});
        if (response.ok) available = Boolean((await response.json()).case);
    } catch { /* Other account actions remain available. */ }
    if (version === caseVersion) {
        if (available) link.href = '/admin/#own-cases';
        else link.removeAttribute('href');
        link.hidden = !available;
    }
}
window.addEventListener('focus',()=>{if (!byId('profile-panel').hidden) void refreshCaseLink();});
async function signIn(withFactor) {
    const body = {email:byId('account-email').value.trim(),password:byId('account-password').value};
    if (withFactor) body[recoveryLogin ? 'recoveryCode' : 'code'] = byId('login-code').value.trim();
    const result = await request('login',body);
    if (result.requiresTwoFactor) {
        show('factor-panel');
        setLoginFactor(false);
        return;
    }
    byId('login-code').value = '';
    byId('account-password').value = '';
    if (hasLobbyEntry()) {
        location.assign(lobbyReturn);
        return;
    }
    await profile(await request('me'));
}
async function register() {
    const {profileId} = await ensurePlayerProfile();
    const email = byId('account-email').value.trim();
    status('Requesting your verification link…');
    try {
        await requestMail('register',{email,password:byId('account-password').value});
    } catch (error) {
        if (error.status !== 429 && error.status !== 503) throw error;
        if (!await openPendingMail()) throw error;
        byId('account-password').value = '';
        return;
    }
    byId('account-password').value = '';
    if (await openPendingMail()) {
        rememberAddress(profileId,email);
    } else if (!verificationToken) {
        status('Request received. You can sign in or try registration again.');
    }
}
function fieldError(name,message) {
    const field = byId('account-' + name);
    const label = byId(name + '-error');
    label.textContent = message;
    label.hidden = !message;
    if (message) field.setAttribute('aria-invalid','true');
    else field.removeAttribute('aria-invalid');
}
async function submitAccess() {
    const email = byId('account-email');
    const password = byId('account-password');
    const invalidEmail = !email.validity.valid || !/^[a-z0-9.+_-]+@gmail\.com$/i.test(email.value.trim());
    const invalidPassword = password.value.length < (registering ? 12 : 1);
    fieldError('email',invalidEmail ? 'Enter a Gmail address.' : '');
    fieldError('password',invalidPassword ? (registering ? 'Use at least 12 characters.' : 'Enter your password.') : '');
    if (invalidEmail || invalidPassword) {
        (invalidEmail ? email : password).focus();
        return;
    }
    const submit = byId('access-submit');
    submit.disabled = true;
    try {
        if (registering) await register();
        else await signIn(false);
    } finally { submit.disabled = false; }
}
async function openPendingMail() {
    const account = await request('me');
    if (verificationToken || account.status !== 'registered-unverified' || account.authenticated) return false;
    await showMailbox();
    return true;
}
function clearMailLinks() {
    byId('mail-link').hidden = true;
    byId('mail-link').removeAttribute('href');
    byId('local-mail').hidden = true;
    byId('link-expiry').hidden = true;
    byId('verify-code-form').hidden = true;
}
function updateRetry(seconds, sending, version) {
    const deadline = Date.now() + Math.max(0, Number(seconds) || 0) * 1000;
    function tick() {
        if (version !== mailView) return;
        const remaining = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
        byId('resend').disabled = sending || remaining > 0;
        byId('resend-wait').textContent = remaining ? 'Try again in ' + remaining + ' s.' : '';
        if (remaining || sending) mailTimer = setTimeout(sending ? () => refreshMail(version) : tick, sending ? 2000 : 1000);
    }
    tick();
}
async function refreshMail(version) {
    clearTimeout(mailTimer);
    clearTimeout(expiryTimer);
    let mail;
    try { mail = await request('mail-status'); }
    catch {
        if (version !== mailView) return;
        clearMailLinks();
        byId('verify-instructions').textContent = 'Delivery status is unavailable. Refresh the status or request a new link.';
        updateRetry(0,false,version);
        return;
    }
    if (version !== mailView) return;
    clearMailLinks();
    const {transport,outcome} = mail;
    const emailCode = transport === 'smtp' || transport === 'local-smtp';
    byId('resend').textContent = emailCode ? 'Send a new code' : 'Send a new link';
    const expires = Date.parse(mail.expiresUtc);
    const expired = Number.isFinite(expires) && expires <= Date.now();
    const current = Number.isFinite(expires) && !expired;
    const expiry = byId('link-expiry');
    expiry.textContent = current ? 'Your current link expires at ' +
        new Date(expires).toLocaleTimeString([], {hour:'numeric',minute:'2-digit'}) + '.' : '';
    expiry.hidden = !current;
    if (current) expiryTimer = setTimeout(() => {
        if (version === mailView) void refreshMail(version);
    }, expires - Date.now() + 100);
    let text = 'Delivery has not been confirmed. Refresh the status or request a new link.';
    if (outcome === 'sending') text = 'The mail service is processing your request.';
    if (outcome === 'rejected') text = 'The mail service declined the request. Try sending a new link.';
    if (outcome === 'unavailable') text = 'The mail service is unavailable. Try sending a new link when it returns.';
    if (outcome === 'smtp-accepted' && transport === 'smtp')
        text = 'The mail relay accepted your verification email. Check your Gmail inbox and spam folder for the 8-digit code.';
    if (transport === 'loopback' && outcome === 'local-ready') {
        text = 'Your verification link is ready here in your local test mail.';
    }
    if (transport === 'local-smtp' && ['local-ready','smtp-accepted'].includes(outcome)) {
        text = 'The local test mail service accepted your message. Ask the playtest operator for your code or verification link. No email was sent to Gmail.';
    }
    if (expired && (outcome === 'local-ready' || outcome === 'smtp-accepted')) text = emailCode ?
        'Your verification code has expired. Request a new code.' : 'Your verification link has expired. Request a new link.';
    if (transport === 'loopback') text += ' No email was sent to Gmail.';
    byId('local-mail').hidden = transport !== 'loopback' || outcome !== 'local-ready' || !current;
    byId('verify-code-form').hidden = !current || !emailCode;
    if (byId('verify-instructions').textContent !== text) byId('verify-instructions').textContent = text;
    updateRetry(mail.retryAfterSeconds,outcome === 'sending',version);
}
async function showMailbox() {
    clearMailLinks();
    byId('verify-code-form').reset();
    byId('resend').disabled = true;
    byId('resend-wait').textContent = '';
    byId('verify-instructions').textContent = 'Checking delivery status…';
    show('verification-panel','verify-title');
    await refreshMail(mailView);
}
async function resend() {
    if (byId('resend').disabled) return;
    const account = await request('me');
    if (account.authenticated || account.status !== 'registered-unverified') {
        if (account.authenticated) await profile(account);
        else access(true);
        return;
    }
    const version = ++mailView;
    clearTimeout(mailTimer);
    byId('resend').disabled = true;
    byId('resend-wait').textContent = '';
    byId('verify-instructions').textContent = 'Requesting a new verification link…';
    try {
        await requestMail('resend');
    } catch (error) {
        await refreshMail(version);
        if (version === mailView && error.status !== 429) status('The new link could not be requested. Refresh the status and try again.',true);
        return;
    }
    await refreshMail(version);
}
async function openMailbox() {
    const {messages} = await request('local-mail');
    const message = messages?.at(-1);
    if (!message) throw new Error('No current verification email is available. Request a new link or check your inbox.');
    const url = new URL(message.verificationUrl,location.origin);
    if (url.origin !== location.origin || !['/identity/verify','/account/'].includes(url.pathname))
        throw new Error('This verification link could not be opened.');
    const link = byId('mail-link');
    link.href = url.href;
    link.hidden = false;
    link.focus();
}
async function previewGuest() {
    const version = ++guestPreviewVersion;
    for (const id of ['keep-guest','transfer-guest','choice-hint','retry-claim','review-transfer']) byId(id).hidden = true;
    showItems('claim-items',[]);
    showItems('target-items',[]);
    byId('claim-receipt').textContent = '';
    byId('claim-target').textContent = '';
    byId('claim-wallet').textContent = '';
    try {
        const preview = await request('guest/preview');
        if (version !== guestPreviewVersion) return;
        const hasGuestAssets = preview.guest && (preview.guest.balance > 0 || preview.guest.items.length > 0);
        byId('guest-inventory').hidden = !hasGuestAssets && !preview.receipt;
        if (byId('guest-inventory').hidden) return;
        byId('inventory-title').textContent = hasGuestAssets ? 'Guest inventory · ' + preview.guest.items.length +
            (preview.guest.items.length === 1 ? ' item · ' : ' items · ') + preview.guest.balance + ' credits' : 'Guest inventory receipt';
        byId('claim-target').textContent = 'Verified account · ' + preview.targetEmail + ' · ' + preview.target.balance + ' credits';
        showItems('target-items',preview.target.items);
        if (preview.receipt) {
            const action = preview.receipt.choice==='transfer-once' ? 'Transferred' : 'Kept separate';
            byId('claim-receipt').textContent = action + ' · Receipt ' + preview.receipt.receiptId;
        }
        if (!preview.guest) {
            byId('claim-wallet').textContent = 'This browser has no guest inventory available to claim.';
            return;
        }
        byId('claim-wallet').textContent = 'Guest ' + preview.guest.profileId + ' · ' + preview.guest.balance + ' credits';
        showItems('claim-items',preview.guest.items);
        if (preview.receipt || !preview.canTransfer || !hasGuestAssets) return;
        byId('review-transfer').hidden = false;
        byId('keep-guest').hidden = false;
        byId('transfer-guest').hidden = false;
        byId('choice-hint').hidden = false;
    } catch (error) {
        if (version !== guestPreviewVersion) return;
        byId('guest-inventory').hidden = false;
        byId('claim-wallet').textContent = 'Guest inventory could not be loaded.';
        byId('retry-claim').hidden = false;
    }
}
function showItems(listId,items) {
    const list = byId(listId);
    list.hidden = items.length === 0;
    list.replaceChildren(...items.map(item => {
        const li = document.createElement('li');
        li.textContent = item.skinId + ' · ' + item.id;
        return li;
    }));
}
async function claim(choice) {
    if (!claimRequests.has(choice)) claimRequests.set(choice,crypto.randomUUID());
    await request('guest/claim',{choice,requestId:claimRequests.get(choice)});
    void previewGuest();
    status(choice === 'transfer-once' ? 'Guest inventory transferred.' : 'Guest inventory kept separate.');
    byId('profile-title').focus();
}
async function verify(byCode = false) {
    const proof = byCode ? {code:byId('verification-code').value} :
        {token:verificationToken,password:byId('confirm-password').value};
    let result;
    try {
        result = await request('verify',proof);
    } catch (error) {
        if (error.status !== 400) throw error;
        if (byCode) {
            status('That code could not be verified. Check the latest email or request another code.',true);
            byId('verification-code').select();
            return;
        }
        byId('confirm-title').textContent = 'Check your verification link';
        byId('confirm-target').textContent = error.message;
        byId('confirm-proof').before(byId('new-verification'));
        byId('confirm-title').focus();
        return;
    }
    verificationToken = null;
    try { localStorage.removeItem(pendingAddressKey); } catch { /* Storage is optional. */ }
    byId('confirm-password').value = '';
    byId('verify-code-form').reset();
    if (result.verified === true && result.signedIn === true) {
        location.assign(lobbyReturn);
        return;
    }
    byId('verified-result').textContent = verifyingLocalMail ?
        'You verified your account using local test mail. No email was sent to Gmail. Sign in to return to the game.' :
        'Sign in to manage your account and guest inventory.';
    verifyingLocalMail = false;
    show('verified-panel','verified-title');
}

bind('access-form','submit',submitAccess);
for (const name of ['email','password']) byId('account-' + name).addEventListener('input',()=>fieldError(name,''));
bind('switch-access','click',()=>access(!registering));
bind('edit-address','click',recoverAddress);
bind('resend-form','submit',resend);
bind('refresh-mail','click',()=>refreshMail(++mailView));
bind('local-mail','click',openMailbox);
async function returnToRegistration(recover) {
    const account = await request('me');
    verificationToken = null;
    verifyingLocalMail = false;
    if (account.authenticated) return profile(account);
    if (account.status === 'registered-unverified') return showMailbox();
    access(true);
    if (recover) status('Use the browser where you registered to resend your link, or enter your Gmail address and registration password here to request another.');
}
bind('new-verification','click',()=>returnToRegistration(true));
bind('confirm-back','click',()=>returnToRegistration(false));
bind('confirm-proof','submit',verify);
bind('verify-code-form','submit',()=>verify(true));
bind('keep-guest','click',()=>claim('keep-separate'));
bind('transfer-guest','click',()=>claim('transfer-once'));
bind('retry-claim','click',()=>{ void previewGuest(); });
bind('continue-login','click',()=>access(false));
bind('factor-form','submit',async()=>{
    try { await signIn(true); }
    catch(error){byId('login-code').select();throw error;}
});
bind('switch-factor','click',()=>setLoginFactor(!recoveryLogin));
document.querySelector('#factor-panel .back').addEventListener('click',()=>{if(!busy)access(false);});
bind('enroll-form','submit',async()=>{
    const data = await request('totp/setup',{password:byId('enroll-password').value});
    byId('setup-key').value = data.secret;
    byId('enroll-form').hidden = true;
    byId('setup-form').hidden = false;
    byId('setup-key').focus();
});
bind('setup-form','submit',async()=>{
    let data;
    try { data = await request('totp/enable',{password:byId('enroll-password').value,code:byId('setup-code').value}); }
    catch(error){byId('setup-code').select();throw error;}
    clearEnrollment();
    byId('enroll-form').hidden = true;
    byId('factor-summary').textContent = 'An authenticator is enabled for sign-in.';
    const codes = data.recoveryCodes.map(value => {
        const li = document.createElement('li');
        li.textContent = value;
        return li;
    });
    byId('recovery-codes').replaceChildren(...codes);
    byId('recovery-panel').hidden = false;
    byId('recovery-title').focus();
});
bind('dismiss-codes','click',()=>{clearEnrollment();byId('sign-out').focus();});
bind('sign-out','click',async()=>{
    status('Signing out…');
    try { await request('logout',{}); }
    catch {
        status('Sign-out could not be confirmed. Try Sign out again.',true);
        return;
    }
    clearEnrollment();
    access(false);
    status('Signed out.');
});
void act(async()=>{
    if (openVerificationLink()) return;
    setAccessMode(entryView !== 'login');
    let account;
    try { account = await request('me'); }
    catch (error) {
        if (verificationToken) return;
        show('access-panel','account-email');
        throw error;
    }
    if (verificationToken) return;
    if (account.authenticated && hasLobbyEntry()) location.assign(lobbyReturn);
    else if (account.authenticated) await profile(account);
    else if (registering && account.status==='registered-unverified') await showMailbox();
    else show('access-panel','account-email');
});
