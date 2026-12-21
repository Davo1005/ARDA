"""Compare five modes on the private no-film ZIP. Persist only anonymous score and rule checks."""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from dispatch_stage import reopen
from verify_web_package import environment, hashes, local_game, MODES

QA = Path(__file__).resolve().parent
BASE = QA.parent/'verification/arda-worlds'
ARCHIVE = BASE/'dispatchcheck/package/verification.json'
REFERENCE = BASE/'roundtrip/distribution/modes.json'
REPORT = BASE/'lastseat/modes/results.json'
TEAMS = ('cyan','amber')


def ranked(browser, url):
    from continuity_ranked import roster, score, refresh
    from roundtrip_ranked_result import STATE
    errors = []
    tabs = roster(browser,url,errors)
    rounds = []
    for number,winner in enumerate(('cyan','amber','cyan'),1):
        for page in tabs:
            page.wait_for_function("n=>audit.state.phase==='playing'&&audit.state.series.round===n",arg=number)
        score(tabs,winner)
        for page in tabs:
            page.wait_for_function("audit.state.phase==='finished'",timeout=7000)
        rows = [page.evaluate(STATE) for page in tabs]
        teams = [r['team'] for r in rows]
        assert all(teams.count(t)==5 for t in TEAMS)
        assert teams[:2]==list(TEAMS)
        for row in rows:
            assert row['mode']=='ranked' and row['size']==5 and row['active']==10 and not row['bots']
            assert row['current'] and row['round']==row['history']==number
            assert row['scores']=={k:3*int(k==winner) for k in TEAMS}
            assert row['wins']==dict(cyan=(number+1)//2,amber=number//2)
            assert row['matchCompleted']==(number==3)
            assert row['matchWinner']==('cyan' if number==3 else None)
            assert row['passXP']==(25 if number==3 else 0)
            assert row['rating']==(1000 if number<3 else 1020 if row['team']=='cyan' else 980)
        rounds.append(dict(scores=rows[0]['scores'],wins=rows[0]['wins'],agreeingSeats=len(rows)))
        if number<3:
            tabs[number%2].locator('#restart').press('Enter')
    ratings = {}
    for team,account in zip(teams,refresh(tabs),strict=True):
        delta = 20 if team=='cyan' else -20
        assert account==dict(rating=1000+delta,before=1000,after=1000+delta,delta=delta,
                             outcome='win' if team=='cyan' else 'loss',xp=25)
        ratings[team] = account
    for p in tabs:
        p.close()
    assert not errors
    return dict(rounds=rounds,ratings=ratings,reloaded=len(rows))


def native(work, app, env):
    out = work/'bin'
    report = work/'objective.json'
    config = work/'NuGet.Config'
    config.write_text('<configuration><packageSources><clear/></packageSources></configuration>')
    subprocess.run(['dotnet','build',str(QA/'RoundtripModes/Modes.csproj'),'-c','Release',
                    '--artifacts-path',str(work/'art'),'-o',str(out),'-p:GameDir='+str(app),
                    '-p:RestoreConfigFile='+str(config),'--disable-build-servers'],env=env,check=True)
    subprocess.run(['dotnet',str(out/'BotNavigationChecks.dll'),str(app),str(report)],env=env,check=True)
    result=json.loads(report.read_bytes())
    assert result['checks']==json.loads(REFERENCE.read_bytes())['checks']
    return result


def unranked(browser, url):
    from roundtrip_series import setup, join, center, focus
    from continuity_ranked import score
    errors = []
    tabs = setup(browser,url,errors)
    results = {}
    for mode in ('casual','gun-game'):
        join(tabs,mode,'QA-CASUAL' if mode=='casual' else 'QA-GUN')
        host,peer=tabs
        if mode=='casual':
            score(tabs,'amber')
        else:
            center(host)
            for index,count in enumerate((3,4,3),1):
                center(peer)
                focus(host)
                host.keyboard.down('c')
                host.wait_for_function('audit.me.crouching')
                for _ in range(count):
                    host.wait_for_function('audit.me.weaponReady')
                    host.keyboard.press('Space')
                    host.wait_for_timeout(420)
                host.keyboard.up('c')
                for p in tabs:
                    p.wait_for_function("n=>audit.state.scores.cyan===n",arg=index,timeout=5000)
                    slot = p.evaluate("audit.state.players.find(x=>x.team==='cyan').activeSlot")
                    assert slot==[18,33,33][index-1]
        for p in tabs:
            p.wait_for_function("audit.state.phase==='finished'",timeout=5000)
        views=[p.evaluate("""()=>{
            const s=audit.state;
            return {mode:s.roomConfig.mode,scores:s.scores,winner:s.matchWinner,
                    complete:s.matchCompleted,shots:s.players.reduce((n,p)=>n+p.pulseSequence,0)}
        }""") for p in tabs]
        assert views[0]==views[1]
        results[mode]=views[0]
        print(mode,views[0],flush=True)
        for p in tabs:
            p.locator('#leave').click()
            p.locator('#join').wait_for(state='visible')
    objectives = []
    for index,(mode,world) in enumerate((('zone-control','opal-viaduct'),
                                        ('zone-control','cinder-library'),('relay-run','opal-viaduct'))):
        for i,page in enumerate(tabs):
            page.goto(url,wait_until='domcontentloaded')
            page.evaluate("""async path=>{
                const {ensurePlayerProfile}=await import('./player-profile.js');
                await ensurePlayerProfile();
                window.testSeat=new WebSocket('ws://'+location.host+path);
            }""",f'/ws/QA-WALK{index}?name=Runner{i}&world={world}&gameMode={mode}&size=1')
            page.wait_for_function('audit.state!==undefined')
        for p in tabs:
            p.wait_for_function("audit.state.phase==='playing'")
            p.evaluate("testSeat.send(JSON.stringify({type:'pulse',sequence:1}))")
        for p in tabs:
            p.wait_for_function('audit.state.players.every(x=>x.pulseSequence===1)',timeout=5000)
        views=[p.evaluate("""()=>{
            const s=audit.state;
            return {world:s.roomConfig.world,mode:s.roomConfig.mode,scores:s.scores,
                    teams:s.players.map(x=>x.team).sort(),status:(s.zone||s.relay).status,
                    shots:s.players.reduce((n,p)=>n+p.pulseSequence,0)};
        }""") for p in tabs]
        assert views[0]==views[1]
        print(mode,views[0],flush=True)
        objectives.append(views[0])
        for page in tabs:
            page.evaluate('testSeat.close(1000)')
    assert not errors
    return dict(combat=results,objectives=objectives)


def check(report):
    archive = json.loads(ARCHIVE.read_bytes())
    assert report['archive']==archive['sha256'] and report['server']==archive['serverSha256']
    assert report['native']==json.loads(REFERENCE.read_bytes())['checks']
    assert set(archive['modes'])==MODES=={'ranked',*report['combat'],*(s['mode'] for s in report['objectives'])}
    ranked_data=report['ranked']
    assert ranked_data['reloaded']==10
    assert ranked_data['rounds']==[
        dict(agreeingSeats=10,scores=dict(cyan=c,amber=a),wins=dict(cyan=x,amber=y))
        for c,a,x,y in ((3,0,1,0),(0,3,1,1),(3,0,2,1))]
    assert ranked_data['ratings']=={
        team:dict(before=1000,after=value,rating=value,outcome=result,xp=25,delta=value-1000)
        for team,value,result in (('cyan',1020,'win'),('amber',980,'loss'))}
    assert report['combat']=={
        'casual':dict(mode='casual',scores=dict(cyan=0,amber=3),winner='amber',complete=True,shots=9),
        'gun-game':dict(mode='gun-game',scores=dict(cyan=3,amber=0),winner='cyan',complete=True,shots=10)}
    assert report['objectives']==[
        dict(world=s['key'],mode=s['mode'],scores=dict(cyan=0,amber=0),
             teams=['amber','cyan'],status='empty' if s['mode']=='zone-control' else 'free',shots=2)
        for s in report['native']]


def run(directory):
    from playwright.sync_api import sync_playwright
    with TemporaryDirectory() as temporary:
        work=Path(temporary).resolve()
        archive=json.loads(ARCHIVE.read_bytes())
        assert json.loads((directory/'verification.json').read_bytes())==archive
        record,_=reopen(directory,work)
        app=work/'extracted'
        before=hashes(app)
        env=environment(work)
        obj=native(work,app,env)
        assert obj['sha']==record['serverSha256']
        data=dict(archive=record['sha256'],server=obj['sha'],native=obj['checks'])
        with local_game(work,app,env) as conn, sync_playwright() as pw:
            url=f'http://127.0.0.1:{conn.port}'
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                data['ranked']=ranked(browser,url)
                data.update(unranked(browser,url))
        assert before==hashes(app)
        return data


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path,help='Rehearse a trusted local server ZIP in this directory')
    parser.add_argument('--report',type=Path,default=REPORT)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    data=run(args.archive.resolve()) if args.archive else json.loads(args.report.read_bytes())
    check(data)
    if args.archive:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    print('Verified five modes, Ranked ratings and twelve objective rounds.')
