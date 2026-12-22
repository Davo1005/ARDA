"""Disposable mail and two-tab game checks for a locally extracted server build."""
from contextlib import contextmanager
from email import policy
from email.parser import BytesParser
from hashlib import sha256
from queue import Queue
import re
import secrets
import socketserver
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright, expect
from roundtrip_series import join, focus
from safestop_browser import DRIVER


class Mailbox(socketserver.StreamRequestHandler):
    """In-memory SMTP test double. Accept local input only and never relay any mail."""

    def handle(self):
        self.connection.settimeout(12)

        def respond(text):
            self.wfile.write(text.encode('ascii')+b'\r\n')

        respond('220 localhost ready')
        while True:
            line=self.rfile.readline(2048)
            if not line:
                return
            verb=line.split(maxsplit=1)[0].strip().upper()
            if verb in (b'EHLO',b'HELO'):
                respond('250 localhost')
            elif verb in (b'MAIL',b'RSET',b'NOOP'):
                respond('250 OK')
            elif verb==b'RCPT':
                if self.server.reject:
                    self.server.rejections+=1
                    respond('550 Recipient rejected for local rehearsal')
                else:
                    respond('250 OK')
            elif verb==b'DATA':
                respond('354 Start input')
                raw=bytearray()
                while len(raw)<65536:
                    fragment=self.rfile.readline(2048)
                    if not fragment:
                        return
                    if fragment==b'.\r\n':
                        self.server.messages.put(BytesParser(policy=policy.default).parsebytes(bytes(raw)))
                        respond('250 Received')
                        break
                    raw.extend(fragment)
                else:
                    respond('552 Message too large')
                    return
            elif verb==b'QUIT':
                respond('221 Bye')
                return
            else:
                respond('502 Unsupported')


@contextmanager
def mailbox():
    with socketserver.ThreadingTCPServer(('127.0.0.1',0),Mailbox) as sink:
        sink.messages=Queue()
        sink.reject=False
        sink.rejections=0
        worker=Thread(target=sink.serve_forever,daemon=True)
        worker.start()
        try:
            yield sink
        finally:
            sink.shutdown()
            worker.join(timeout=3)


def register(page, url, sink, name, mode):
    locator=page.locator
    page.goto(url,wait_until='domcontentloaded')
    assert locator('#arda-intro, #arda-intro-replay, #arda-intro-film').count()==0
    locator('#player-name').fill(name)
    locator('#lobby-register').click()
    address='arda.qa.'+secrets.token_hex(9)+'@gmail.com'
    password=secrets.token_urlsafe(24)
    locator('#account-email').fill(address)
    locator('#account-password').fill(password)
    locator('#access-submit').click()
    expect(locator('#verification-panel')).to_be_visible()
    expect(locator('#local-mail')).to_be_hidden()
    assert page.request.get(url+'/api/identity/local-mail').status==404
    if mode=='rejected':
        expect(locator('#verify-instructions')).to_contain_text('declined',timeout=9000)
        assert sink.rejections==1 and sink.messages.empty()
        assert not page.request.get(url+'/api/identity/me').json()['verified']
        return
    message=sink.messages.get(timeout=10)
    assert message['Subject']=='Verify your ARDA account'
    assert str(message['To'])==address and str(message['From'])=='game@arda.invalid'
    body=message.get_content()
    code,=re.findall(r'browser where you started: ([0-9]{8})\b',body)
    link,=re.findall(r'http://[^\s]+/account/#token=[a-fA-F0-9]{64}\b',body)
    assert link.startswith(url+'/account/#token=')
    expect(locator('#verify-code-form')).to_be_visible()
    if mode=='code':
        locator('#verification-code').fill(code)
        locator('#verify-code-form button').click()
    else:
        page.goto(link,wait_until='domcontentloaded')
        locator('#confirm-proof button').click()
    expect(locator('#join')).to_be_visible(timeout=9000)
    page.reload(wait_until='domcontentloaded')
    expect(locator('#join')).to_be_visible()
    state=page.request.get(url+'/api/identity/me').json()
    assert state['verified'] and state['authenticated']
    if mode=='code':
        # Check a fresh browser profile without carrying over the first session.
        fresh=page.context.browser.new_page()
        try:
            fresh.goto(url,wait_until='domcontentloaded')
            fresh.locator('#lobby-signin').click()
            fresh.locator('#account-email').fill(address)
            fresh.locator('#account-password').fill(password)
            fresh.locator('#access-submit').click()
            expect(fresh.locator('#join')).to_be_visible(timeout=9000)
            other=fresh.request.get(url+'/api/identity/me').json()
            assert other['verified'] and other['profileId']==state['profileId']
        finally:
            fresh.close()
    # Strip all account UI before any game screenshot.
    page.goto(url+'/?world=yerevan',wait_until='domcontentloaded')
    expect(locator('#world')).to_have_value('yerevan')
    locator('#player-name').fill(name)


def play(url, sink, out):
    assert urlsplit(url).hostname=='127.0.0.1'
    errors=[]
    trailers=[]
    def new(browser):
        page=browser.new_page(viewport=dict(width=1280,height=800))
        page.set_default_timeout(9000)
        page.add_init_script('('+DRIVER+')()')
        page.on('pageerror',lambda _:errors.append('page exception'))
        page.on('response',lambda r:errors.append(r.status) if r.status>=500 else None)
        page.on('request',lambda r:trailers.append(True) if 'trailer' in r.url.lower() or
                '.mp4' in r.url.lower() else None)
        return page

    def photo(page, name):
        return sha256(page.screenshot(path=out/(name+'.jpg'),quality=88)).hexdigest()

    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        sink.reject=True
        rejected=new(browser)
        register(rejected,url,sink,'Guest','rejected')
        rejected.close()
        sink.reject=False
        peer,actor=new(browser),new(browser)
        register(peer,url,sink,'Copper','link')
        register(actor,url,sink,'Willow','code')
        print('Local mail rejection, link, code, reload and fresh sign-in verified.',flush=True)
        join([peer,actor],'casual','SILVER-HALL')
        focus(actor)
        assert peer.evaluate("audit.state.roomConfig.world==='yerevan' && audit.state.activeCount===2")
        peer.wait_for_function('audit.other?.longAmmo.loaded===12')
        before=photo(actor,'ready')
        actor.keyboard.down('c')
        peer.wait_for_function('audit.other.crouching')
        actor.keyboard.press('Space')
        peer.wait_for_function('audit.other.pulseSequence===1 && audit.other.longAmmo.loaded===11')
        actor.keyboard.up('c')
        # The peer can receive the shot while the shooter's HUD still shows a
        # full magazine. The game accepts R only once that local action is ready.
        actor.wait_for_function('''audit.me.pulseSequence===1 && audit.me.longAmmo.loaded===11 &&
            document.querySelector('#reload-device[aria-disabled="false"]:not([hidden])')!==null''')
        actor.keyboard.press('r')
        assert actor.evaluate("audit.sent.filter(type=>type==='reload').length") == 1
        peer.wait_for_function('audit.other.longAmmo.reloading')
        during=photo(actor,'reload')
        peer.wait_for_function('!audit.other.longAmmo.reloading && audit.other.longAmmo.loaded===12')
        actor.wait_for_function('audit.me.longAmmo.loaded===12 && audit.me.longAmmo.reserve===23')
        actor.keyboard.press('k')
        peer.wait_for_function('audit.other.activeSlot!==19')
        actor.keyboard.down('Shift')
        actor.keyboard.down('w')
        peer.wait_for_function('audit.other.sprinting')
        actor.wait_for_timeout(380)
        sprint=photo(actor,'sprint')
        actor.keyboard.up('w')
        actor.keyboard.up('Shift')
        peer.wait_for_function('!audit.other.sprinting')
        assert actor.evaluate("audit.me.pulseSequence===1 && audit.me.weaponReady")
        assert sink.messages.empty() and not trailers and not errors
        return dict(chrome=browser.version,received=2,rejected=sink.rejections,
                    localMailbox404=True,codeVerified=True,linkVerified=True,returnLogin=True,
                    trailerRequests=0,world='yerevan',activePlayers=2,crouch=True,shots=1,
                    loaded=12,reserve=23,knifeSprint=True,photos=dict(ready=before,reload=during,sprint=sprint))
