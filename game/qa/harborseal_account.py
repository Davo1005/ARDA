"""In-memory continuity check for an isolated ARDA launcher with loopback mail."""
from http.client import HTTPConnection
from http.cookies import SimpleCookie
import json
import re
import secrets
from uuid import uuid4


class _Account:
    __slots__ = ('_email', '_password', '_profile')

    def __init__(self):
        self._email = 'arda.qa.' + secrets.token_hex(9) + '@gmail.com'
        self._password = secrets.token_urlsafe(24)

    def __repr__(self):
        return '<disposable ARDA account>'


def _session(url):
    match = re.fullmatch(r'http://(?:127\.0\.0\.1|localhost):([1-9][0-9]{0,4})/?', url)
    if not match or int(match[1]) > 65535 or int(match[1]) in (5080, 5081):
        raise ValueError('Use the isolated loopback launcher')
    origin = url.rstrip('/')
    cookies = SimpleCookie()

    def call(path, body=None):
        # Pin the destination to loopback. Never follow redirects or use a proxy.
        connection = HTTPConnection('127.0.0.1', int(match[1]), timeout=10)
        headers = {'Host': origin[7:], 'Origin': origin, 'Content-Type': 'application/json'}
        if cookies:
            headers['Cookie'] = '; '.join(c.key + '=' + c.coded_value for c in cookies.values())
        try:
            connection.request('GET' if body is None else 'POST', '/api/' + path,
                               None if body is None else json.dumps(body).encode(), headers)
            with connection.getresponse() as response:
                if not 200 <= response.status < 300:
                    raise RuntimeError('Unexpected response')
                for value in response.headers.get_all('Set-Cookie', []):
                    cookies.load(value)
                return json.loads(response.read())
        except Exception:
            raise RuntimeError('Launcher account check failed at ' + path) from None
        finally:
            connection.close()

    call('profile', {})
    if call('identity/me')['authenticated'] or call('identity/local-mail')['messages']:
        raise RuntimeError('Expected a fresh guest and empty local mailbox')
    return call


def _profile(call):
    me = call('identity/me')
    if not (me['authenticated'] and me['verified'] and me['profileId']):
        raise RuntimeError('Expected a verified player')
    return me['profileId']


def create(url: str) -> _Account:
    """Register once. Keep the returned handle only in the calling process."""
    call = _session(url)
    account = _Account()
    call('identity/register', dict(email=account._email, password=account._password, requestId=str(uuid4())))
    messages = call('identity/local-mail')['messages']
    if len(messages) != 1:
        raise RuntimeError('Expected a single local verification letter')
    token = re.fullmatch(re.escape(url.rstrip('/')) + r'/account/#token=([a-f0-9]{64})',
                         messages[0]['verificationUrl'])
    if not token or not call('identity/verify', dict(token=token[1], password=''))['signedIn']:
        raise RuntimeError('Local verification did not sign in')
    account._profile = _profile(call)
    return account


def verify(url: str, account: _Account) -> bool:
    """Start with no shared cookies and confirm the original player survived."""
    call = _session(url)
    login = call('identity/login', dict(email=account._email, password=account._password))
    if login['profileId'] != account._profile or _profile(call) != account._profile:
        raise RuntimeError('Account continuity check failed')
    return True
