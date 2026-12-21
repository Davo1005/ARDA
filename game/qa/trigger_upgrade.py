"""Rehearse a Windows upgrade and a restore with disposable profiles and verified local ARDA builds."""
from argparse import ArgumentParser
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
from urllib.request import urlopen
from zipfile import ZipFile

import psutil
from playwright.sync_api import sync_playwright

import secrets
from playwright.sync_api import expect
from trigger_return import check
from verify_web_package import hashes, safe


URL='http://127.0.0.1:5083'


def extract(report,destination):
    data=json.loads(report.read_bytes())
    archive=report.parent/data['archive']
    assert archive.parent==report.parent and sha256(archive.read_bytes()).hexdigest()==data['sha256']
    with ZipFile(archive) as z:
        for name in z.namelist():
            safe(name)
        z.extractall(destination)
    files=hashes(destination)
    assert files['SHA256SUMS']==data['inventorySha256']
    claimed={line[66:]:line[:64] for line in (destination/'SHA256SUMS').read_text('utf8').splitlines()}
    assert files==dict(claimed,SHA256SUMS=data['inventorySha256'])
    return data,files


@contextmanager
def launch(directory,user):
    with socket.socket() as port:
        port.bind(('127.0.0.1',5083))
    user.mkdir(exist_ok=True)
    env=dict(os.environ,LOCALAPPDATA=str(user),Logging__LogLevel__Default='Warning')
    with (user.parent/'test.log').open('ab') as log:
        app=psutil.Popen([os.environ['COMSPEC'],'/d','/c','Start-ARDA.cmd'],cwd=directory,env=env,
                         stdout=log,stderr=log,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(120):
                if app.poll() is not None:
                    raise RuntimeError('Launcher exited during startup')
                try:
                    if json.load(urlopen(URL+'/health',timeout=.8))['status']=='ok':
                        break
                except OSError:
                    time.sleep(.15)
            else:
                raise RuntimeError('Launcher did not become ready')
            assert any(p.name()=='dotnet.exe' and Path(p.cwd())==directory for p in app.children())
            yield
        finally:
            if app.poll() is None:
                for child in app.children():
                    if child.name()=='dotnet.exe' and Path(child.cwd())==directory:
                        child.terminate()
                try:
                    app.wait(timeout=6)
                except psutil.TimeoutExpired:
                    app.terminate()
                    app.wait(timeout=5)


def fill(page,email,password):
    page.locator("#account-email").fill(email)
    page.locator("#account-password").fill(password)
    page.locator("#access-submit").click()


def register(page,email,password):
    page.goto(URL,wait_until="domcontentloaded")
    page.locator("#arda-intro-skip").click()
    assert page.evaluate("""async () => {
        await fetch('/api/profile',{method:'POST'});
        return (await fetch('/api/identity/local-mail')).ok;
    }""")
    page.locator("#player-name").fill("UpgradeTest")
    page.locator("#lobby-register").click()
    fill(page,email,password)
    page.locator("#local-mail").click()
    page.locator("#mail-link").click()
    page.locator("#confirm-proof button").click()
    expect(page.locator("#join")).to_be_visible()


def login_if_needed(page,email,password):
    if page.request.get(URL+'/api/identity/me').json().get('authenticated'):
        return False
    page.goto(URL+'/account/?view=login',wait_until='domcontentloaded')
    with page.expect_response(URL+'/api/identity/login') as result:
        fill(page,email,password)
    assert result.value.ok
    return True


def account(page):
    state=page.request.get(URL+'/api/identity/me').json()
    assert state['verified'] and state['authenticated']
    return state['profileId']


def trial(browser,previous,current,root):
    a,b=root/'Previous build',root/'Updated build'
    user,backup,restore=root/'Test profile',root/'Backup',root/'Restored profile'
    first,inventory=extract(previous,a)
    second,new_files=extract(current,b)
    page=browser.new_page()
    email="arda.local.upgrade."+secrets.token_hex(8)+"@gmail.com"
    password=secrets.token_urlsafe(24)+"Ab4!"
    with launch(a,user):
        register(page,email,password)
        original=account(page)
        assert original
    shutil.copytree(user,backup)
    original_files=hashes(backup)
    assert any(f.endswith('economy.sqlite3') for f in original_files)
    with launch(b,user):
        login_upgrade=login_if_needed(page,email,password)
        assert account(page)==original
        match=check(browser,URL)
        assert account(page)==original
    shutil.copytree(backup,restore)
    assert hashes(restore)==original_files
    with launch(a,restore):
        login_restore=login_if_needed(page,email,password)
        assert account(page)==original
    page.close()
    assert original_files==hashes(backup)
    assert hashes(a)==inventory and hashes(b)==new_files
    return dict(previous=first['commit'],current=second['commit'],retainedAccount=True,
                upgradeLogin=login_upgrade,restoreLogin=login_restore,
                restoredAccount=True,backupUnchanged=True,installationsUnchanged=True,
                reloadAfterReturn=match['afterReload'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('previous','current','out'):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    if not __debug__ or os.name!='nt':
        p.error('Use Windows and enable assertions.')
    with tempfile.TemporaryDirectory(prefix="ARDA test ") as folder,sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            result=trial(browser,args.previous,args.current,Path(folder).resolve())
    args.out.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result)
