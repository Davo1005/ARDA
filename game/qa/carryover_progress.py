"""Rehearse Ranked persistence on a trusted ZIP with offline copies of disposable data."""
from argparse import ArgumentParser
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import secrets
import shutil
import sqlite3
import sys
from tempfile import TemporaryDirectory

QA = Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from verify_web_package import DLL, environment, hashes, local_game

BASE = QA.parent/'verification/arda-worlds'
OUT = BASE/'carryover/progress'
SOURCES = {'player':'portable.json','server':'verification.json'}
TEAMS = ('cyan','amber')
SERIES = [('cyan','amber','cyan'),('amber','amber')]


def read(path):
    return json.loads(path.read_bytes())


def register(page, url):
    from trigger_upgrade import fill
    page.goto(url,wait_until='domcontentloaded')
    pick = page.locator
    if pick('#arda-intro-skip').is_visible():
        pick('#arda-intro-skip').click()
    assert page.evaluate("""async () => {
        await fetch('/api/profile',{method:'POST'});
        return (await fetch('/api/identity/local-mail')).ok;
    }""")
    address = 'arda.qa.'+secrets.token_hex(10)+'@gmail.com'
    password = secrets.token_urlsafe(24)+'Ab4!'
    pick('#player-name').fill('Courier')
    pick('#lobby-register').click()
    fill(page,address,password)
    pick('#local-mail').click()
    pick('#mail-link').click()
    pick('#confirm-proof button').click()
    pick('#join').wait_for(state='visible')
    return address,password,account_id(page,url)


def account_id(page,url):
    data = page.request.get(url+'/api/identity/me').json()
    assert data['verified'] and data['authenticated']
    return data['profileId']


def sign_in(page,url,user):
    from trigger_upgrade import fill
    assert not page.request.get(url+'/api/identity/me').json().get('authenticated')
    page.goto(url+'/account/?view=login',wait_until='domcontentloaded')
    with page.expect_response(url+'/api/identity/login') as response:
        fill(page,user[0],user[1])
    assert response.value.ok and account_id(page,url)==user[2]
    page.goto(url+'/?world=depot',wait_until='domcontentloaded')
    if page.locator('#arda-intro-skip').is_visible():
        page.locator('#arda-intro-skip').click()
    page.locator('#join').wait_for(state='visible')


def read_progress(page,url):
    def get(path):
        response = page.request.get(url+path)
        assert response.ok, path
        return response.json()
    rank = get('/api/ranked/me')
    season = get('/api/pass')
    assert rank['platform']=='web' and season['xpPerMatch']==25
    return rank,season


def verify_credits(rank,season,series,team,match):
    delta = 20 if team==SERIES[series-1][-1] else -20
    before = 1000 if series==1 else 1000-delta
    assert rank['lastResult']==dict(matchId=match,before=before,after=before+delta,delta=delta,
                                    outcome='win' if delta>0 else 'loss')
    assert rank['rating']==before+delta and season['xp']==series*25


class Rehearsal:
    def __init__(self, browser, photos):
        self.browser = browser
        self.photos = photos
        self.users = []
        self.teams = []
        self.history = []
        self.progress = []
        self.images = {}
        self.errors = []

    def photo(self, page, name):
        if not self.photos:
            return
        raw = page.screenshot(path=self.photos/(name+'.jpg'),type='jpeg',quality=88)
        self.images[name] = sha256(raw).hexdigest()

    def play(self, url):
        from continuity_ranked import roster, score
        number = len(self.progress)+1
        entered = []

        def setup(page, origin):
            if number==1:
                self.users.append(register(page,origin))
                rank,season = read_progress(page,origin)
                assert rank['rating']==1000 and not rank['lastResult'] and not season['xp']
            else:
                i = len(entered)
                sign_in(page,origin,self.users[i])
                assert read_progress(page,origin)==self.progress[0][i]
            entered.append(True)

        tabs = roster(self.browser,url,self.errors,prepare=setup)
        assert len(entered)==len({u[2] for u in self.users})==10
        winners = SERIES[number-1]
        print('Playing Ranked series',number,'with ten verified seats.',flush=True)
        for n,winner in enumerate(winners,1):
            for p in tabs:
                p.wait_for_function("n=>audit.state.phase==='playing'&&audit.state.series.round===n",arg=n)
            score(tabs,winner)
            for p in tabs:
                p.wait_for_function("audit.state.phase==='finished'",timeout=8500)
            states = [p.evaluate("""()=>{const s=audit.state;return {
                id:s.matchId,team:audit.me.team,round:s.series.round,history:s.series.history,
                scores:s.scores,winner:s.matchWinner,done:s.matchCompleted,players:s.activeCount
            }}""") for p in tabs]
            first = states[0]
            teams = [s['team'] for s in states]
            assert teams[:2]==list(TEAMS) and all(teams.count(t)==5 for t in TEAMS)
            if not self.teams:
                self.teams = teams
            assert self.teams==teams
            assert all(s==dict(first,team=s['team']) for s in states)
            assert first['players']==10 and first['round']==len(first['history'])==n
            assert first['scores']=={t:3*int(t==winner) for t in TEAMS}
            assert [r['winner'] for r in first['history']]==list(winners[:n])
            assert first['done']==(n==len(winners))
            if n<len(winners):
                tabs[n%2].locator('#restart').press('Enter')
        assert first['winner']==winners[-1] and first['id'] not in self.history
        self.history.append(first['id'])
        results = [read_progress(p,url) for p in tabs]
        for team,(rank,season) in zip(teams,results,strict=True):
            verify_credits(rank,season,number,team,first['id'])
        self.progress.append(results)
        tabs[0].wait_for_function("document.querySelector('#ranked-match').innerText.includes('→')")
        self.photo(tabs[0], 'series-'+str(number))
        for p in tabs[:2]:
            p.locator('#leave').click()
            p.locator('#join').wait_for(state='visible')
        for p in tabs[2:]:
            p.evaluate("seat.close(1000,'Leave room')")
        for p in tabs:
            p.close()
        assert not self.errors
        print('All results agree, ratings and XP confirmed for series',number,flush=True)
        return dict(rounds=list(winners),agreement=10,ratings=[results[i][0]['rating'] for i in (0,1)],
                    xp=results[0][1]['xp'])

    def confirm(self,url,series):
        for i,user in enumerate(self.users):
            page = self.browser.new_page(viewport={'width':1280,'height':800})
            page.set_default_timeout(9000)
            page.on('pageerror',lambda _:self.errors.append('page error'))
            sign_in(page,url,user)
            rank,season = read_progress(page,url)
            assert (rank,season)==self.progress[series-1][i]
            verify_credits(rank,season,series,self.teams[i],self.history[series-1])
            if i==0:
                page.locator('#panorama-mode-menu summary').click()
                page.locator('[name="gameMode"][value="ranked"]').check()
                page.wait_for_function("rating=>document.querySelector('#ranked-lobby strong')?.textContent===String(rating)",
                                       arg=rank['rating'])
                self.photo(page,'restore-'+str(series))
            page.close()
        assert not self.errors
        print('Verified ten fresh logins on restored copy',series,flush=True)

    def check_storage(self,data,count):
        # Work on a disposable copy with the application stopped. No identifiers leave memory.
        with TemporaryDirectory() as temp:
            copied = Path(temp)/'copy'
            shutil.copytree(data,copied)
            paths = sorted(copied.glob('*.sqlite3'))
            assert {'economy.sqlite3','ranked.sqlite3'}<={p.name for p in paths}
            for path in paths:
                with closing(sqlite3.connect(path)) as db:
                    assert db.execute('PRAGMA quick_check').fetchall()==[('ok',)]
            with closing(sqlite3.connect(copied/'ranked.sqlite3')) as db:
                records = dict(db.execute("SELECT match_id,result FROM ranked_matches WHERE platform='web'"))
                expected = set(self.history[:count])
                assert set(records)==expected
                assert dict(db.execute("SELECT match_id,delivered FROM ranked_pass_delivery WHERE platform='web'"))=={
                    k:1 for k in expected}
                for step,match in enumerate(self.history[:count]):
                    played = json.loads(records[match])
                    assert played['MatchId']==match and played['Winner']==SERIES[step][-1]
                    changes = {c['ProfileId']:c for c in played['Changes']}
                    assert len(changes)==len(played['Changes'])==10
                    for i,user in enumerate(self.users):
                        row = changes[user[2]]
                        result = self.progress[step][i][0]['lastResult']
                        assert row['Team']==self.teams[i]
                        assert (row['Before'],row['After'])==(result['before'],result['after'])
                ratings = dict(db.execute("SELECT profile_id,rating FROM ranked_profiles WHERE platform='web'"))
                assert ratings=={u[2]:self.progress[count-1][i][0]['rating'] for i,u in enumerate(self.users)}
        return dict(matches=count, ratings=len(ratings), deliveries=count, changes=count*10,
                    checkedDatabases=[p.name for p in paths])


def rehearse(label,source,output,root):
    from lastseat_fire import prepare
    from playwright.sync_api import sync_playwright
    reference = read(BASE/'dispatchcheck/package'/SOURCES[label])
    app = prepare(source,label,reference,root)
    initial = hashes(app)
    assert initial[DLL]==reference['serverSha256']
    work = root/'main'
    env = environment(work)
    snapshots = []
    results = []
    restores = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        test = Rehearsal(browser,output if label=='server' else None)
        for n in (1,2):
            with local_game(work,app,env,reuse_profile=n>1) as server:
                results.append(test.play('http://127.0.0.1:'+str(server.port)))
            # Copy the entire closed profile, including any write-ahead log.
            origin = work/'profile'
            snapshot = root/('snapshot-'+str(n))
            shutil.copytree(origin,snapshot)
            seal = hashes(snapshot)
            assert seal==hashes(origin)
            test.check_storage(snapshot,n)
            snapshots.append((snapshot,seal))
        advanced = hashes(work/'profile')
        for n,(snapshot,seal) in enumerate(snapshots,1):
            restore = root/('restored-'+str(n))
            data = restore/'profile'
            shutil.copytree(snapshot,data)
            assert hashes(data)==seal
            with local_game(restore,app,environment(restore),reuse_profile=True) as server:
                test.confirm('http://127.0.0.1:'+str(server.port),n)
            storage = test.check_storage(data,n)
            restores.append(dict(freshLogins=10,restoredSeries=n,storage=storage))
            assert hashes(snapshot)==seal and hashes(work/'profile')==advanced
    assert initial==hashes(app)
    assert all(hashes(p)==seal for p,seal in snapshots)
    return dict(archive=reference['sha256'],assembly=initial[DLL],series=results,
                restartLogins=10,restores=restores,pictures=test.images,backupsUnchanged=True,
                advancedProfileUnchanged=True,installationUnchanged=True)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('label',choices=('player','server'))
    parser.add_argument('folder',type=Path)
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists():
        parser.error('Enable assertions and select a fresh output folder')
    args.out.mkdir(parents=True)
    with TemporaryDirectory() as temp:
        report = rehearse(args.label,args.folder.resolve(),args.out,Path(temp).resolve())
    (args.out/'results.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Ranked restart and two offline restores confirmed on',args.label)
