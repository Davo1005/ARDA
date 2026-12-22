"""Exercise the trusted Start-ARDA.py template with in-memory Linux paths and a fake runtime."""
from contextlib import contextmanager
from pathlib import Path, PurePosixPath
import sys
from types import SimpleNamespace


HOME = '/home/test player'
XDG = '/mnt/my saves'
BASE = '/tmp/ARDA local'
SQLITE = '/usr/lib/test/libsqlite3.so.0.8.6'
ORIGIN = 'http://127.0.0.1:5083'
# Case-sensitive Linux environment, with duplicate spellings that configuration
# providers may normalize. All these values are disposable test markers.
HOST = {
    'Kestrel__Endpoints__Other__Url': 'http://127.0.0.1:9981',
    'kEsTrEl:Endpoints:Other:Url': 'http://127.0.0.1:9982',
    'ASPNETCORE_Kestrel__Endpoints__Test__Url': 'http://127.0.0.1:9983',
    'DOTNET_Kestrel:Endpoints:Test:Url': 'http://127.0.0.1:9984',
    'ASPNETCORE_URLS': 'http://127.0.0.1:9985',
    'ASPNETCORE_ENVIRONMENT': 'Development', 'DOTNET_ENVIRONMENT': 'Staging',
    'aspnetcore_environment': 'Development',
    'Identity__Mail__Mode': 'Smtp', 'identity:mail:mode': 'Smtp',
    'Identity__Mail__AllowedRecipient': 'test@example.invalid',
    'Identity:Mail:RestrictedOrigin': 'https://example.invalid',
    'Identity__Mail__Host': 'example.invalid',
    'Moderation__OwnerProfileId': 'test-owner', 'moderation:OwnerProfileId': 'test-owner',
    'ECONOMY_DB_PATH': '/outside/economy', 'SOCIAL_DB_PATH': '/outside/social',
    'Ranked__StorePath': '/outside/ranked', 'ranked:StorePath': '/outside/ranked',
    'Moderation__StorePath': '/outside/mod', 'MODERATION__STOREPATH': '/outside/mod',
    'ASPNETCORE_CONTENTROOT': '/outside/content', 'WebRoot': '/outside/web',
    'UNRELATED_HOST_VALUE': 'do not forward',
}


def _exercise(source, xdg, status):
    parent = dict(HOST, HOME=HOME, PATH='/usr/bin', DOTNET_ROOT='/opt/dotnet',
                  LD_LIBRARY_PATH='/opt/runtime/lib')
    if xdg is not None:
        parent['XDG_DATA_HOME'] = xdg
    original = parent.copy()
    data = PurePosixPath(xdg or HOME + '/.local/share') / 'ARDA/portable-web'
    created, linked, calls, loaded = [], [], [], []
    active = False
    temp = '/tmp/arda-test link'
    link = PurePosixPath(temp) / 'winsqlite3.dll'

    class LinuxPath(PurePosixPath):
        @classmethod
        def home(cls):
            return cls(parent['HOME'])

        def resolve(self):
            assert self.is_absolute()
            return self

        def mkdir(self, *, parents, exist_ok):
            assert parents and exist_ok
            created.append(self)

        def read_text(self):
            assert self == PurePosixPath('/proc/self/maps') and loaded == ['libsqlite3.so.0']
            return ('1000-2000 r-xp 0000 08:02 1 /usr/bin/python3\n'
                    '2000-3000 r--p 0000 08:02 2 ' + SQLITE + '\n')

        def symlink_to(self, target):
            assert active
            linked.append((self, str(target)))

    @contextmanager
    def temporary(*, prefix):
        nonlocal active
        assert prefix == 'arda-' and not active
        active = True
        try:
            yield temp
        finally:
            active = False

    def call(argv, *, env, cwd):
        assert argv == ['dotnet', 'PrismYard.Server.dll', '--urls', ORIGIN]
        assert cwd == PurePosixPath(BASE) and created == [data]
        assert active and linked == [(link, SQLITE)]
        assert env['LD_LIBRARY_PATH'].split(':')[0] == temp
        assert env is not parent and parent == original
        for key in ('HOME', 'PATH', 'DOTNET_ROOT'):
            assert env[key] == original[key]
        expected = dict(Identity__Mail__Mode='Loopback', ASPNETCORE_ENVIRONMENT='Production',
                        ECONOMY_DB_PATH=str(data/'economy.sqlite3'), SOCIAL_DB_PATH=str(data/'social.json'),
                        Ranked__StorePath=str(data/'ranked.sqlite3'),
                        Moderation__StorePath=str(data/'moderation.sqlite3'))
        assert all(env.get(k) == v for k,v in expected.items())
        assert env.get('Moderation__OwnerProfileId', '') == ''
        allowed = set(expected) | {'Moderation__OwnerProfileId', 'DOTNET_ENVIRONMENT'}
        leaked = sorted((set(env) & HOST.keys()) - allowed)
        assert not leaked, 'Inherited host settings: ' + ', '.join(leaked)
        assert env.get('DOTNET_ENVIRONMENT', 'Production') == 'Production'
        calls.append(True)
        return status

    # Do not patch the host process, read /proc, create links or invoke dotnet.
    util = SimpleNamespace(find_library=lambda name: 'libsqlite3.so.0' if name == 'sqlite3' else None)
    ctypes = SimpleNamespace(util=util, CDLL=loaded.append)
    modules = {
        'ctypes': ctypes, 'ctypes.util': ctypes, 'pathlib': SimpleNamespace(Path=LinuxPath),
        'os': SimpleNamespace(environ=parent, pathsep=':'),
        'tempfile': SimpleNamespace(TemporaryDirectory=temporary),
        'subprocess': SimpleNamespace(call=call),
    }
    builtins = dict(__import__=lambda name,*args: modules[name], print=lambda *a,**kw: None,
                    dict=dict, next=next, str=str, filter=filter, set=set, SystemExit=SystemExit,
                    KeyboardInterrupt=KeyboardInterrupt)
    script = BASE + '/Start-ARDA.py'
    try:
        exec(compile(source, script, 'exec'), dict(__file__=script, __name__='__main__',
                                                   __builtins__=builtins))
    except SystemExit as exit_status:
        assert exit_status.code == status
    else:
        raise AssertionError('Missing launcher exit status')
    assert not active and calls == [True] and parent == original


def verify(launcher_source: str):
    """Check the repository-generated launcher. This is a test double for trusted code."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    _exercise(launcher_source, None, 0)
    _exercise(launcher_source, XDG, 17)
    return dict(profiles=2, launches=2, port=5083, blocked=len(HOST))


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from verify_web_package import LINUX
    print(verify(LINUX))
