"""Check release and fresh input after a long browser task using two real Chrome seats."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory
from time import sleep


DURATION=740
WORLD='yerevan'
DEFAULT=[65,False,False,False]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


# Do not synthesize inputs, modify clocks or interfere with wire data. Stall
# one renderer only. The peer continues receiving real authoritative states.
PROBE="""()=>{
  window.sample=p=>({ammo:[p.longAmmo.loaded,p.longAmmo.reserve,p.pulseSequence],sprint:p.sprinting,
    crouch:p.crouching,position:[p.x,p.y,p.z],slot:p.activeSlot});
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const w=window.testCase,m=JSON.parse(raw);
    if(w&&this===window.ws){
      if(m.type==='input'){
        if(m.sprint||m.forward||m.strafe||m.crouch)w.commands.push([w.phase,'move',m.seenTimeMs]);
      }else if(['pulse','reload','equip','jump'].includes(m.type))w.commands.push([w.phase,m.type]);
    }
    return send.call(this,raw);
  };
  for(const type of ['keydown','keyup']){
    addEventListener(type,e=>{
      if(!window.testCase)return;
      if(!e.isTrusted)throw Error('Native keys required');
      const w=testCase;
      w.edges.push({type,key:e.code,repeat:e.repeat,phase:w.phase,
        queued:w.start<=e.timeStamp&&e.timeStamp<w.end,waitMs:Math.round(performance.now()-e.timeStamp)});
    },true);
  }
  window.startCase=()=>{
    window.testCase={phase:'held',edges:[],commands:[],start:0,end:0};
  };
  window.stall=ms=>{
    const w=testCase;
    setTimeout(()=>{
      w.at=sample(mine);
      w.serverStart=state.inputTimeMs;
      w.start=performance.now();
      while(performance.now()-w.start<ms){}
      w.end=performance.now();
      w.durationMs=Math.round(w.end-w.start);
      w.phase='recover';
    },25);
  };
}"""


def trial(page,peer,team,out):
    cases=[]
    images={}
    page.bring_to_front()
    page.locator('#arena-view').focus()
    if page.locator('#resume').is_visible():
        page.locator('#resume').click()

    def snap(tag):
        file=out/f'{team}-{tag}.png'
        page.screenshot(path=file,mask=[page.locator('#room-display')],mask_color='#18212b')
        images[file.name]=digest(file)

    def wait_stop():
        page.wait_for_function('!mine.crouching&&!mine.sprinting&&mine.weaponReady')
        peer.wait_for_function('!rival.crouching&&!rival.sprinting')
        sleep(.34)
        local=page.evaluate('sample(mine)')
        assert local==peer.evaluate('sample(rival)')
        return local

    for name in ('held','queued'):
        stop_in_task=name=='queued'
        keys=['c'] if stop_in_task else ['ShiftLeft','w']
        stance='crouching' if stop_in_task else 'sprinting'
        page.wait_for_function('mine.weaponReady')
        prior=page.evaluate('sample(mine)')
        page.evaluate('startCase()')
        for key in keys+['Space']:
            page.keyboard.down(key)
        peer.wait_for_function(f"rival.{stance}&&rival.pulseSequence>={prior['ammo'][2]+2}")
        page.wait_for_function(f"mine.{stance}&&mine.pulseSequence>={prior['ammo'][2]+2}")
        snap(name+'-before')
        page.evaluate('ms=>stall(ms)',DURATION)
        if stop_in_task:
            # Chromium timestamps this physical key-up while its renderer is busy.
            sleep(.18)
            page.keyboard.up('Space')
        page.wait_for_function('testCase.end>0 && state.inputTimeMs-testCase.serverStart>=testCase.durationMs')
        current=wait_stop()
        if not stop_in_task:
            page.keyboard.down('Space')
        for key in keys:
            page.keyboard.down(key)
        sleep(.42)
        settled=page.evaluate('sample(mine)')
        snap(name+'-after')
        if not stop_in_task:
            page.keyboard.up('Space')
        for key in reversed(keys):
            page.keyboard.up(key)
        released=wait_stop()
        page.evaluate("testCase.phase='fresh'")
        for key in keys:page.keyboard.down(key)
        peer.wait_for_function(f'rival.{stance}')
        page.wait_for_function(f'mine.{stance}')
        page.keyboard.press('Space')
        peer.wait_for_function(f"rival.pulseSequence==={released['ammo'][2]+1}")
        page.wait_for_function(f"mine.pulseSequence==={released['ammo'][2]+1}")
        fresh=page.evaluate('sample(mine)')
        for key in reversed(keys):page.keyboard.up(key)
        end=wait_stop()
        watch=page.evaluate("""()=>{
          const w=testCase;
          return {durationMs:w.durationMs,at:w.at,commands:w.commands,edges:w.edges,
                advanceMs:state.inputTimeMs-w.serverStart};
        }""")
        page.evaluate('window.testCase=null')
        print(team,name,watch['durationMs'],current['ammo'],fresh['ammo'],
              [e['waitMs'] for e in watch['edges'] if e['queued']],flush=True)
        cases.append(dict(kind=name,prior=prior,current=current,settled=settled,released=released,
                          fresh=fresh,end=end,peerMatched=True,**watch))
    # Also issue an isolated single tap while the renderer is blocked.
    # Distinguish its queued timestamp from the next genuinely fresh edge.
    page.evaluate('startCase()')
    snap('tap-before')
    page.evaluate('ms=>stall(ms)',DURATION)
    sleep(.18)
    page.keyboard.press('Space')
    page.wait_for_function('testCase.end>0 && state.inputTimeMs-testCase.serverStart>=testCase.durationMs')
    quiet=wait_stop()
    snap('tap-after')
    page.evaluate("testCase.phase='fresh'")
    page.keyboard.press('Space')
    peer.wait_for_function(f"rival.pulseSequence==={quiet['ammo'][2]+1}")
    page.wait_for_function(f"mine.pulseSequence==={quiet['ammo'][2]+1}")
    result=wait_stop()
    tap=page.evaluate("""()=>{
      const w=testCase;
      return {durationMs:w.durationMs,at:w.at,commands:w.commands,edges:w.edges,
            advanceMs:state.inputTimeMs-w.serverStart};
    }""")
    page.evaluate('window.testCase=null')
    tap.update(quiet=quiet,end=result,peerMatched=True)
    print(team,'tap',tap['durationMs'],quiet['ammo'],result['ammo'],
          [e['waitMs'] for e in tap['edges'] if e['queued']],flush=True)
    return dict(team=team,cases=cases,tap=tap,images=images)


def play(url,browser,out,run_trial):
    from frontline_load_check import register
    from lastseat_browser import WATCH, IDENTITY, SETTINGS
    from safestop_audio import skip
    room='BC-'+token_hex(4)
    pages=[]
    errors=[]
    for name in ['Mallow','Fern']:
        p=browser.new_page(viewport={'width':1200,'height':760})
        p.set_default_timeout(22000)
        p.on('pageerror',lambda _:errors.append('script'))
        register(p,url)
        p.add_init_script('('+WATCH+')();('+PROBE+')()')
        p.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
        skip(p)
        assert p.evaluate(SETTINGS)==DEFAULT
        p.locator('#player-name').fill(name)
        p.locator('#team-size').select_option('1')
        p.locator('#room-code').fill(room)
        p.locator('#join').click()
        if not pages:p.locator('#inspect-waiting').wait_for(state='visible')
        pages.append(p)
    for p in pages:
        p.wait_for_function("window.state?.phase==='playing'&&state.activeCount===2&&mine&&rival")
    seats=[p.evaluate(IDENTITY) for p in pages]
    rows=[]
    for i,p in enumerate(pages):
        row=run_trial(p,pages[1-i],seats[i][3],out)
        assert seats==[q.evaluate(IDENTITY) for q in pages] and not errors
        assert p.evaluate(SETTINGS)==DEFAULT
        row['sameSeats']=True
        rows.append(row)
    for p in pages:p.context.close()
    return rows


def verify(report):
    """Validate the receipt values without starting browsers or importing Playwright."""
    assert report['sound']==DEFAULT and report['world']==WORLD
    assert sorted(r['team'] for r in report['rows'])==['amber','cyan']
    for row in report['rows']:
        assert row['sameSeats']
        assert set(row['images'])=={f"{row['team']}-{kind}-{stage}.png"
                                   for kind in ('held','queued','tap') for stage in ('before','after')}
        assert [case['kind'] for case in row['cases']]==['held','queued']
        for case in row['cases']+[row['tap']]:
            assert case['durationMs']>=DURATION and case['advanceMs']>=case['durationMs']
            assert case['peerMatched']
            edges=case['edges']
            assert any(e['type']=='keydown' and e['key']=='Space' and e['phase']=='fresh' and not e['repeat']
                       for e in edges)
            assert sum(c[:2]==['fresh','pulse'] for c in case['commands'])==1
            assert not any(c[0]=='recover' for c in case['commands'])
            assert not any(case['end'][k] for k in ('sprint','crouch'))
            assert case['end']['slot']==19
            status=case['released'] if 'kind' in case else case['quiet']
            loaded,reserve,seq=status['ammo']
            assert case['end']['ammo']==[loaded-1,reserve,seq+1]
            queued=[e for e in edges if e['queued']]
            if 'kind' not in case:
                assert any(e['key']=='Space' and e['type']=='keydown' and e['waitMs']>300 for e in queued)
                assert status['ammo']==case['at']['ammo']
                continue
            crouch=case['kind']=='queued'
            if crouch:
                assert any(e['key']=='Space' and e['type']=='keyup' and e['waitMs']>300 for e in queued)
            assert case['current']==case['settled']==case['released']
            assert not status['sprint'] and not status['crouch']
            for stage in ('at','fresh'):
                assert case[stage]['sprint']!=crouch and case[stage]['crouch']==crouch
            assert case['at']['ammo'][2]>=case['prior']['ammo'][2]+2
            accepted=seq-case['prior']['ammo'][2]
            assert accepted<=sum(c[:2]==['held','pulse'] for c in case['commands'])
            assert loaded==case['prior']['ammo'][0]-accepted
            assert case['fresh']['ammo']==case['end']['ammo']
            for code in (['KeyC'] if crouch else ['ShiftLeft','KeyW','Space']):
                assert any(e['key']==code and e['repeat'] and e['phase']=='recover' for e in edges)


def main(run_trial=trial,validate=verify,description=__doc__):
    parser=ArgumentParser(description=description)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',required=True,type=Path)
    parser.add_argument('--offline',action='store_true')
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    assert __debug__ and not out.is_relative_to(game)
    record=json.loads(args.receipt.read_bytes())
    if args.offline:
        doc=json.loads((out/'summary.json').read_bytes())
        assert doc['commit']==record['commit'] and doc['archiveSha256']==record['sha256']
        validate(doc)
        for row in doc['rows']:
            for name,stamp in row['images'].items():assert digest(out/name)==stamp
        return
    from playwright.sync_api import expect,sync_playwright
    from verify_web_package import environment,local_game
    expect.set_options(timeout=18000)
    assert digest(game/'SHA256SUMS')==record['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==record['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        expected,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==expected
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            rows=play(url,browser,out,run_trial)
            report=dict(commit=record['commit'],archiveSha256=record['sha256'],
                        chrome=browser.version,world=WORLD,rows=rows,sound=DEFAULT)
    validate(report)
    raw=json.dumps(report,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|BC-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')


if __name__=='__main__':
    main()
